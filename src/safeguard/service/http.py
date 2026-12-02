"""Versioned JSON integration and bounded standard-library HTTP transport."""

from base64 import b64decode
from dataclasses import asdict, replace
import json
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlsplit

from safeguard.domain import Event, MAX_EVENT_BYTES, MAX_RELATIONS, Part, Relation, StoreError


MAX_BODY = (MAX_EVENT_BYTES * 4 + 2) // 3 + 128 * 1024


def _one(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate_field")
        obj[key] = value
    return obj


def _number(value):
    raise ValueError("invalid_number")


def _json(body):
    if type(body) is not bytes or len(body) > MAX_BODY:
        raise StoreError("request_too_large")
    try:
        value = json.loads(body.decode("utf-8"), object_pairs_hook=_one, parse_constant=_number)
    except (UnicodeError, ValueError, RecursionError):
        raise StoreError("malformed_json") from None
    if type(value) is not dict:
        raise StoreError("invalid_body")
    return value


def _checked_fields(value, allowed):
    if type(value) is not dict or set(value) - allowed:
        raise ValueError("invalid_fields")


def canonical_event(value):
    _checked_fields(value, {"id", "kind", "message_id", "revision", "actor", "direction", "parts", "occurred_at",
                            "relations"})
    fields = dict(value)
    parts = fields.pop("parts", [])
    relations = fields.pop("relations", [])
    if type(relations) is not list or len(relations) > MAX_RELATIONS:
        raise ValueError("invalid_relations")
    for item in relations:
        _checked_fields(item, {"kind", "message_id"})
    fields["relations"] = tuple(Relation(item.get("kind"), item.get("message_id")) for item in relations)
    if type(parts) is not list or len(parts) > 16:
        raise ValueError("invalid_parts")
    normalized = []
    for part in parts:
        _checked_fields(part, {"id", "kind", "text", "data_base64", "media_type", "availability", "label"})
        item = dict(part)
        if "text" in item and "data_base64" in item:
            raise ValueError("ambiguous_part")
        text = item.pop("text", None)
        data = item.pop("data_base64", None)
        if data is not None:
            if type(data) is not str or not data.isascii():
                raise ValueError("invalid_base64")
            text = b64decode(data, validate=True)
        normalized.append(Part(**item, body=text))
    return Event(**fields, parts=tuple(normalized))


_ERROR_CODES = {
    "forbidden": 403, "unauthenticated": 401, "not_found": 404, "method_not_allowed": 405,
    "request_too_large": 413, "invalid_media_type": 415, "conflict": 409, "stale_revision": 409,
    "missing_parent": 409, "terminal_message": 409, "backpressure": 429, "storage_busy": 503,
    "storage_failed": 503, "storage_closed": 503, "storage_commit_uncertain": 503,
    "storage_integrity_failed": 503,
}


class IntegrationRouter:
    """Maps an already authenticated integration to the transport-neutral service."""

    def __init__(self, service, authenticate, *, event_mapper=canonical_event):
        self._service = service
        self._authenticate = authenticate
        self._map_event = event_mapper

    def dispatch(self, method, target, authorization, body=b"", content_type="application/json"):
        try:
            principal = self._authenticate(authorization)
            if principal is None:
                raise StoreError("unauthenticated")
            url = urlsplit(target)
            pieces = url.path.split("/")
            if url.scheme or url.netloc or pieces[:3] != ["", "v1", "conversations"] or len(pieces) not in (5, 6):
                raise StoreError("not_found")
            conversation, operation = pieces[3:5]
            if not conversation:
                raise StoreError("not_found")
            if method == "POST" and content_type.split(";", 1)[0].strip().lower() != "application/json":
                raise StoreError("invalid_media_type")
            if method == "POST" and url.query:
                raise StoreError("invalid_query")
            if (method, operation, len(pieces)) == ("POST", "events", 5):
                principal.scope(conversation, "submit")
                event = self._map_event(_json(body))
                reply = self._service.submit(principal, conversation, event)
                receipt = asdict(reply)
                receipt["status_path"] = f"/v1/conversations/{conversation}/jobs/{reply.job_id}" if reply.job_id else None
                return 202, receipt
            if (method, operation, len(pieces)) == ("GET", "jobs", 6):
                status = self._service.status(principal, conversation, pieces[5])
                if status is None:
                    raise StoreError("not_found")
                if status.assessment:
                    status = replace(status, assessment=replace(status.assessment, evidence=()))
                return 200, asdict(status)
            if (method, operation, len(pieces)) == ("GET", "status", 5):
                accepted, settled, semantic = self._service.progress(principal, conversation)
                return 200, {"observed_through": accepted, "settled_through": settled, "last_semantic_boundary": semantic}
            if (method, operation, len(pieces)) == ("GET", "warning-events", 5):
                params = parse_qs(url.query, keep_blank_values=True, max_num_fields=2)
                if set(params) - {"after", "limit"} or any(len(values) != 1 for values in params.values()):
                    raise StoreError("invalid_query")
                after = params["after"][0] if "after" in params else None
                limit = int(params["limit"][0]) if "limit" in params else 64
                feed, cursor = self._service.warnings(principal, conversation, after, limit=limit)
                payload = asdict(feed)
                payload.pop("next_position")
                return 200, payload | {"next_cursor": cursor}
            if (method, operation, len(pieces)) == ("POST", "warning-ack", 5):
                principal.scope(conversation, "ack")
                value = _json(body)
                if set(value) != {"cursor"}:
                    raise StoreError("invalid_body")
                cursor = self._service.acknowledge(principal, conversation, value["cursor"])
                return 200, {"acknowledged_cursor": cursor}
            if (method, operation, len(pieces)) == ("POST", "withdraw", 5):
                principal.scope(conversation, "withdraw")
                value = _json(body)
                if set(value) != {"egress_only"} or type(value["egress_only"]) is not bool:
                    raise StoreError("invalid_body")
                self._service.withdraw(principal, conversation, egress_only=value["egress_only"])
                return 200, {"withdrawn": "egress" if value["egress_only"] else "conversation"}
            raise StoreError("not_found")
        except StoreError as error:
            return _ERROR_CODES.get(error.code, 400), {"error": error.code}
        except (KeyError, ValueError, TypeError):
            return 400, {"error": "invalid_request"}


def handler_for(router):
    class Handler(BaseHTTPRequestHandler):
        server_version = "SafeGuard/1"
        timeout = 10

        def do_GET(self):
            self._route()

        def do_POST(self):
            self._route()

        def log_message(self, format, *args):
            pass

        def _route(self):
            try:
                body = b""
                if self.command == "POST":
                    lengths = self.headers.get_all("Content-Length", [])
                    if (
                        len(lengths) != 1 or not lengths[0].isascii() or not lengths[0].isdecimal()
                        or len(lengths[0]) > 10 or self.headers.get("Transfer-Encoding") is not None
                    ):
                        self._send(400, {"error": "invalid_content_length"})
                        return
                    count = int(lengths[0])
                    if count > MAX_BODY:
                        self._send(413, {"error": "request_too_large"})
                        return
                    body = self.rfile.read(count)
                    if len(body) != count:
                        self._send(400, {"error": "incomplete_body"})
                        return
                auth = self.headers.get_all("Authorization", [])
                status, payload = router.dispatch(
                    self.command, self.path, auth[0] if len(auth) == 1 else None,
                    body, self.headers.get("Content-Type", ""),
                )
                self._send(status, payload)
            except (TimeoutError, BrokenPipeError, ConnectionResetError):
                self.close_connection = True

        def _send(self, status, payload):
            data = json.dumps(payload, ensure_ascii=True, separators=(",", ":")).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    return Handler
