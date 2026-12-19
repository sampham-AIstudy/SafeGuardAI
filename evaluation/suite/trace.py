"""Evaluation-owned trace at the model HTTP boundary.

A small reverse proxy between the measured system and an OpenAI-compatible
model server. It records what actually reached the model, independent of the
system's own logs. Upstreams outside loopback are refused unless the caller
passes allow_remote, which requires prior user approval in this project.

Limitation: responses are buffered, so streamed (SSE) replies reach the
system as one block. Content is unchanged; client-side token timing is not.
"""

from __future__ import annotations

import base64
import hashlib
import http.client
import ipaddress
import json
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

HOP = {"connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailers",
       "transfer-encoding", "upgrade", "host", "content-length"}


def is_loopback(host: str) -> bool:
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        return False
    return bool(infos) and all(ipaddress.ip_address(i[4][0]).is_loopback for i in infos)


def summarize_request(body: bytes) -> dict:
    out = {"request_sha256": hashlib.sha256(body).hexdigest(), "request_bytes": len(body)}
    try:
        req = json.loads(body)
    except ValueError:
        return out
    if not isinstance(req, dict):
        return out
    out["model"] = req.get("model")
    out["stream"] = bool(req.get("stream"))
    images, remote, chars = [], 0, 0
    msgs = req.get("messages")
    if isinstance(msgs, list):
        out["messages"] = len(msgs)
        for m in msgs:
            content = m.get("content") if isinstance(m, dict) else None
            parts = content if isinstance(content, list) else [content]
            for p in parts:
                if isinstance(p, str):
                    chars += len(p)
                elif isinstance(p, dict):
                    if isinstance(p.get("text"), str):
                        chars += len(p["text"])
                    url = (p.get("image_url") or {}).get("url") if isinstance(p.get("image_url"), dict) else None
                    url = url or (p.get("image_url") if isinstance(p.get("image_url"), str) else None)
                    if isinstance(url, str):
                        if url.startswith("data:") and "," in url:
                            try:
                                raw = base64.b64decode(url.split(",", 1)[1], validate=False)
                                images.append({"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
                                               "media_type": url[5:].split(";", 1)[0]})
                            except ValueError:
                                images.append({"undecodable": True})
                        else:
                            remote += 1
    elif isinstance(req.get("prompt"), str):
        chars += len(req["prompt"])
    out.update(text_chars=chars, images=images, remote_image_urls=remote)
    return out


def summarize_response(body: bytes, content_type: str) -> dict:
    out = {"response_sha256": hashlib.sha256(body).hexdigest(), "response_bytes": len(body)}
    if "json" in (content_type or ""):
        try:
            resp = json.loads(body)
            if isinstance(resp, dict) and isinstance(resp.get("usage"), dict):
                out["usage"] = resp["usage"]
        except ValueError:
            pass
    return out


class TraceProxy:
    def __init__(self, upstream: str, log_path: Path, *, host: str = "127.0.0.1", port: int = 0,
                 allow_remote: bool = False, bodies_dir: Path | None = None, timeout: float = 600):
        u = urlsplit(upstream)
        if u.scheme not in ("http", "https") or not u.hostname:
            raise ValueError("upstream must be an http(s) URL")
        if not allow_remote and not is_loopback(u.hostname):
            raise ValueError("upstream is not loopback; remote targets need allow_remote and user approval")
        self.upstream, self.log_path, self.bodies = u, Path(log_path), bodies_dir
        self.timeout = timeout
        self.current_task: str | None = None
        self.seq = 0
        self.lock = threading.Lock()
        proxy = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def _relay(self):
                proxy._relay(self)

            do_GET = do_POST = do_PUT = do_DELETE = _relay

        self.server = ThreadingHTTPServer((host, port), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    @property
    def url(self) -> str:
        h, p = self.server.server_address[:2]
        return f"http://{h}:{p}"

    def start(self) -> str:
        self.thread.start()
        return self.url

    def stop(self):
        self.server.shutdown()
        self.server.server_close()

    def _store(self, body: bytes) -> None:
        if self.bodies is not None:
            self.bodies.mkdir(parents=True, exist_ok=True)
            p = self.bodies / hashlib.sha256(body).hexdigest()
            if not p.exists():
                p.write_bytes(body)

    def _relay(self, h: BaseHTTPRequestHandler):
        with self.lock:
            self.seq += 1
            seq, task = self.seq, self.current_task
        claimed = h.headers.get("X-Eval-Task")
        length = int(h.headers.get("Content-Length") or 0)
        body = h.rfile.read(length) if length else b""
        entry = {"seq": seq, "task_key": task, "claimed_task_key": claimed, "method": h.command, "path": h.path,
                 "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **summarize_request(body)}
        self._store(body)
        t0 = time.monotonic()
        base = self.upstream.path.rstrip("/")
        conn_cls = http.client.HTTPSConnection if self.upstream.scheme == "https" else http.client.HTTPConnection
        conn = conn_cls(self.upstream.hostname, self.upstream.port, timeout=self.timeout)
        headers = {k: v for k, v in h.headers.items() if k.lower() not in HOP and k != "X-Eval-Task"}
        try:
            conn.request(h.command, base + h.path, body=body or None, headers=headers)
            r = conn.getresponse()
            data = r.read()
            status, rheaders = r.status, r.getheaders()
        except Exception as e:
            entry.update(ok=False, error=f"{type(e).__name__}", latency_ms=round((time.monotonic() - t0) * 1000, 1))
            self._log(entry)
            h.send_response(502)
            h.send_header("Content-Length", "0")
            h.end_headers()
            return
        finally:
            conn.close()
        ctype = next((v for k, v in rheaders if k.lower() == "content-type"), "")
        entry.update(status=status, ok=200 <= status < 300, latency_ms=round((time.monotonic() - t0) * 1000, 1),
                     **summarize_response(data, ctype))
        self._store(data)
        self._log(entry)
        h.send_response(status)
        for k, v in rheaders:
            if k.lower() not in HOP:
                h.send_header(k, v)
        h.send_header("Content-Length", str(len(data)))
        h.end_headers()
        h.wfile.write(data)

    def _log(self, entry: dict):
        with self.lock:
            with self.log_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")
