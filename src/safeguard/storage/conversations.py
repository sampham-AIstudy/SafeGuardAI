"""Exclusive transactional storage for the conversation service's fixture profile."""

from bisect import bisect_left, bisect_right, insort
from contextlib import contextmanager
from dataclasses import asdict
from hashlib import sha256
import json
import re
import sqlite3
from threading import RLock
import unicodedata
from uuid import uuid4

from safeguard.domain import (
    Assessment, Change, EgressPolicy, EvidenceRef, Feed, Job, JobStatus, Notice, Observation,
    Part, Receipt, Relation, Scope, StoreError, claims_from_dict, decode_assessment, encode_assessment, event_digest,
    projection_digest,
)
from safeguard.storage.local import LocalDatabase, StorageError, StorageLimits


_MAX = 2**63 - 1


def _pack(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def _scope_key(scope):
    return _pack([scope.tenant, scope.source, scope.account, scope.conversation]).decode()


def _terms(text):
    text = unicodedata.normalize("NFC", text).casefold()
    return set(re.findall(r"[^\W_]+", text)) | set(re.findall(r"[^\W_]+(?:[-_][^\W_]+)+", text))


class _MemoryIndex:
    """Each partition has a sorted position index and immutable record bytes."""

    def __init__(self):
        self.partitions = {}
        self.undo = None

    def get(self, key):
        group, seq = key[:-1], key[-1]
        partition = self.partitions.get(group)
        return partition[1].get(seq) if partition else None

    def put(self, key, value):
        if self.undo is not None and key not in self.undo:
            self.undo[key] = self.get(key)
        group, seq = key[:-1], key[-1]
        if value is None and group not in self.partitions:
            return
        positions, records = self.partitions.setdefault(group, ([], {}))
        if value is None:
            if seq in records:
                del records[seq]
                positions.pop(bisect_left(positions, seq))
            if not positions:
                del self.partitions[group]
        else:
            if seq not in records:
                insort(positions, seq)
            records[seq] = value

    def rows(self, group, low, high, limit, descending):
        positions, records = self.partitions.get(group, ([], {}))
        start = bisect_left(positions, low)
        end = bisect_right(positions, high)
        if descending:
            selected = reversed(positions[max(start, end - limit):end])
        else:
            selected = positions[start:min(end, start + limit)]
        return [(seq, records[seq]) for seq in selected]

    @contextmanager
    def transaction(self):
        self.undo = {}
        try:
            yield
        except BaseException:
            undo, self.undo = self.undo, None
            for key, old in undo.items():
                self.put(key, old)
            raise
        finally:
            self.undo = None

    def close(self):
        self.partitions.clear()


class _SQLiteIndex:
    """All original BLOBs and scoped ordered indexes use the same SQLite transaction."""

    def __init__(self, path, max_database_bytes):
        self.owner = LocalDatabase(root=path, kind="conversation-service-v1",
                                   limits=StorageLimits(max_database_bytes, 2))
        try:
            # LocalDatabase owns the hardened directory and flock for this entire lifetime.
            self.owner.db.close()
            self.owner.db = sqlite3.connect(f"/proc/self/fd/{self.owner.fd}/metadata.sqlite",
                                            isolation_level=None, check_same_thread=False, timeout=2)
            self.db = self.owner.db
            self.db.execute("PRAGMA synchronous=FULL")
            page = self.db.execute("PRAGMA page_size").fetchone()[0]
            self.db.execute(f"PRAGMA max_page_count={max_database_bytes // page}")
            self.db.execute("""CREATE TABLE IF NOT EXISTS conversation_records (
                scope TEXT NOT NULL, family TEXT NOT NULL, subject TEXT NOT NULL,
                seq INTEGER NOT NULL, value BLOB NOT NULL,
                PRIMARY KEY(scope, family, subject, seq)) WITHOUT ROWID""")
        except BaseException:
            self.owner.close()
            raise

    def get(self, key):
        row = self.db.execute("""SELECT value FROM conversation_records
            WHERE scope=? AND family=? AND subject=? AND seq=?""", key).fetchone()
        return row[0] if row else None

    def put(self, key, value):
        if value is None:
            self.db.execute("""DELETE FROM conversation_records
                WHERE scope=? AND family=? AND subject=? AND seq=?""", key)
        else:
            self.db.execute("INSERT OR REPLACE INTO conversation_records VALUES (?,?,?,?,?)", (*key, value))

    def rows(self, group, low, high, limit, descending):
        order = "DESC" if descending else "ASC"
        return self.db.execute(f"""SELECT seq,value FROM conversation_records
            WHERE scope=? AND family=? AND subject=? AND seq BETWEEN ? AND ?
            ORDER BY seq {order} LIMIT ?""", (*group, low, high, limit)).fetchall()

    def transaction(self):
        return self.owner.transaction()

    def close(self):
        self.owner.close()


class _Conversations:
    def __init__(self, index, *, max_pending=256, max_scope_pending=32, control_reserve=8,
                 max_attempts=3, max_view_blob_bytes=16 * 1024 * 1024, fault=None):
        self._index = index
        self._lock = RLock()
        self._closed = False
        self.max_pending = max_pending
        self.max_scope_pending = max_scope_pending
        self.control_reserve = control_reserve
        self.max_attempts = max_attempts
        self.max_view_blob_bytes = max_view_blob_bytes
        self.fault = fault
        try:
            if any(type(n) is not int or not 1 <= n <= 65536 for n in (max_pending, max_scope_pending, control_reserve, max_attempts)):
                raise ValueError("invalid queue bounds")
            if type(max_view_blob_bytes) is not int or max_view_blob_bytes < 0:
                raise ValueError("invalid view byte bound")
            with self._transaction():
                while rows := self._rows("", "running", limit=128):
                    for ticket, job_id in rows:
                        key = self._get("", "location", job_id)
                        row = self._get(key, "job", job_id)
                        if row["attempt"] >= self.max_attempts:
                            result = Assessment("unavailable", "attempts_exhausted")
                            self._index.put((key, "assessment", job_id, 0), encode_assessment(result).encode())
                            self._complete(key, self._meta(key), row, "unavailable")
                            continue
                        self._put("", "running", "", None, ticket)
                        self._put(key, "running", "", None)
                        row["state"] = "queued"
                        self._put(key, "job", job_id, row)
                        self._ready(key)
        except BaseException:
            self.close()
            raise

    @contextmanager
    def _transaction(self, label=None):
        with self._lock:
            if self._closed:
                raise StoreError("storage_closed")
            committing = False
            try:
                with self._index.transaction():
                    yield
                    if label and self.fault:
                        self.fault(f"before_{label}_commit")
                    committing = True
                if label and self.fault:
                    self.fault(f"after_{label}_commit")
            except sqlite3.Error as exc:
                raise StoreError("storage_commit_uncertain" if committing else "storage_failed") from exc

    def _get(self, scope, family, subject="", seq=0):
        value = self._index.get((scope, family, subject, seq))
        return json.loads(value) if value is not None else None

    def _put(self, scope, family, subject, value, seq=0):
        self._index.put((scope, family, subject, seq), _pack(value) if value is not None else None)

    def _rows(self, scope, family, subject="", *, low=0, high=_MAX, limit=1, descending=False):
        return [(seq, json.loads(value)) for seq, value in
                self._index.rows((scope, family, subject), low, high, limit, descending)]

    def _meta(self, key):
        return self._get(key, "scope") or dict(head=0, generation=1, settled=0, semantic=0,
                                               feed=0, floor=0, pending=0, withdrawn=False, egress=True)

    def _ready(self, key):
        if not self._get(key, "running"):
            for _, job_id in self._rows(key, "queue"):
                row = self._get(key, "job", job_id)
                self._put("", "ready", "", key, row["ticket"])

    def _parts(self, key, event, position):
        parts = []
        for part in event.parts:
            item = asdict(part)
            if isinstance(part.body, bytes):
                item["body"] = None
                item["digest"] = sha256(part.body).hexdigest()
                item["size"] = len(part.body)
                item["blob_position"] = position
                self._index.put((key, "blob", part.id, position), part.body)
            parts.append(item)
        return parts

    def _resolve_part(self, key, part, message_position, boundary, include_outgoing):
        if part["availability"] == "pending":
            resolution = self._get(key, "resolution", part["id"], message_position)
            if (resolution and resolution["position"] <= boundary
                    and (include_outgoing or resolution["direction"] == "incoming")):
                return resolution["part"]
        return part

    def _snapshot(self, key, record, boundary, byte_budget, kinds=None, include_outgoing=True):
        parts = []
        for original in record["parts"]:
            if kinds is not None and original["kind"] not in kinds:
                continue
            item = dict(self._resolve_part(key, original, record["position"], boundary, include_outgoing))
            if "blob_position" in item:
                position = item.pop("blob_position")
                size = item.pop("size")
                digest = item.pop("digest")
                if size <= byte_budget:
                    body = self._index.get((key, "blob", item["id"], position))
                    if not isinstance(body, bytes) or len(body) != size or sha256(body).hexdigest() != digest:
                        raise StoreError("storage_integrity_failed")
                    item["body"] = body
                    byte_budget -= size
                else:
                    item["availability"] = "unavailable"
            parts.append(Part(**item))
        observation = Observation(record["position"], record["message_id"], record["revision"],
                                  record["actor"], record["direction"], tuple(parts),
                                  tuple(Relation(kind, target) for kind, target in record.get("relations", ())))
        return observation, byte_budget

    def _cleanup_snapshot(self, key, old):
        pos = old["position"]
        self._put(key, "recent", "", None, pos)
        for term in old["terms"]:
            self._put(key, "token", term, None, pos)
        for part in old["parts"]:
            resolution = self._get(key, "resolution", part["id"], pos)
            if resolution:
                self._put(key, "resolution", part["id"], None, pos)
            for item in (part, resolution["part"] if resolution else {}):
                if "blob_position" in item:
                    self._index.put((key, "blob", item["id"], item["blob_position"]), None)

    def _supersede(self, key, meta):
        count = meta["pending"]
        for position, job_id in self._rows(key, "queue", limit=count):
            row = self._get(key, "job", job_id)
            row["state"] = "superseded"
            self._put(key, "job", job_id, row)
            self._put(key, "queue", "", None, position)
            self._put("", "ready", "", None, row["ticket"])
            self._put("", "running", "", None, row["ticket"])
            self._put("", "location", job_id, None)
        self._put(key, "running", "", None)
        total = self._get("", "pending") or 0
        self._put("", "pending", "", total - count)
        meta.update(generation=meta["generation"] + 1, settled=meta["head"], pending=0)

    def _publish(self, key, meta, notice_id, version, action, claims, reason):
        pos = meta["feed"] + 1
        if reason != "source_invalidated" and (previous := self._get(key, "active")):
            # Remember claims that a correction removed, so later jobs do not reassert them from the same evidence.
            kept = {(c.code, c.actor, c.object, c.refs) for c in claims}
            removed = [asdict(c) for c in claims_from_dict(previous["claims"])
                       if (c.code, c.actor, c.object, c.refs) not in kept]
            if removed:
                self._put(key, "defeated", "", [*(self._get(key, "defeated") or []), *removed][-64:])
        change = Change(pos, notice_id, version, action, tuple(claims), reason)
        self._put(key, "change", "", asdict(change) | {"generation": meta["generation"]}, pos)
        active = None if action == "retracted" else asdict(Notice(notice_id, version, tuple(claims)))
        self._put(key, "active", "", active)
        self._put(key, "notice_version", notice_id, version)
        meta["feed"] = pos

    def _invalidate(self, key, meta, message_id=None):
        current = self._active(key)
        if current:
            retained = tuple(c for c in current.claims if message_id is not None
                             and all(ref.message_id != message_id for ref in c.refs))
            if retained != current.claims:
                self._publish(key, meta, current.id, current.version + 1,
                              "updated" if retained else "retracted", retained, "source_invalidated")

    def _alias(self, key, event, digest, receipt):
        self._put(key, "event", event.id, {"digest": digest, "receipt": asdict(receipt)})
        return receipt

    def _write_message(self, key, event, position, digest, receipt):
        parts = self._parts(key, event, position)
        terms = sorted({term for p in parts if p["kind"] == "text" for term in _terms(p["body"])})
        record = dict(position=position, message_id=event.message_id, revision=event.revision,
                      actor=event.actor, direction=event.direction, occurred_at=event.occurred_at,
                      parts=parts, terms=terms, deleted=event.kind == "delete", digest=digest,
                      receipt=asdict(receipt))
        if event.relations:
            record["relations"] = [[item.kind, item.message_id] for item in event.relations]
        self._put(key, "message", event.message_id, record)
        if not record["deleted"]:
            self._put(key, "recent", "", event.message_id, position)
            for term in terms:
                self._put(key, "token", term, event.message_id, position)
        return record

    def admit(self, scope, event):
        key = _scope_key(scope)
        digest = event_digest(event)
        with self._transaction("admit"):
            meta = self._meta(key)
            if meta["withdrawn"]:
                raise StoreError("forbidden")
            known = self._get(key, "event", event.id)
            if known:
                if known["digest"] != digest:
                    raise StoreError("conflict")
                return Receipt(**known["receipt"])
            old = self._get(key, "message", event.message_id)
            resolution = event.kind == "resolve"
            part = event.parts[0] if resolution else None
            if resolution:
                if not old:
                    raise StoreError("missing_parent")
                if old["deleted"] or old["revision"] != event.revision:
                    raise StoreError("stale_revision")
                parent = next((p for p in old["parts"] if p["id"] == part.id), None)
                if not parent or parent["kind"] != part.kind or parent["media_type"] != part.media_type:
                    raise StoreError("conflict")
                earlier = self._get(key, "resolution", part.id, old["position"])
                if earlier:
                    if earlier["digest"] != digest:
                        raise StoreError("conflict")
                    return self._alias(key, event, digest, Receipt(**earlier["receipt"]))
                if parent["availability"] != "pending":
                    same = (parent["availability"] == part.availability and
                            parent.get("digest") == (sha256(part.body).hexdigest() if part.body is not None else None))
                    if not same:
                        raise StoreError("conflict")
                    return self._alias(key, event, digest, Receipt(**old["receipt"]))
            elif old:
                if old["revision"] == event.revision and old["digest"] == digest:
                    return self._alias(key, event, digest, Receipt(**old["receipt"]))
                if old["revision"] == event.revision:
                    raise StoreError("conflict")
                if old["revision"] > event.revision or old["deleted"]:
                    raise StoreError("stale_revision")
            if event.kind == "delete" or (old and not resolution):
                self._supersede(key, meta)
                self._invalidate(key, meta, event.message_id)
            total = self._get("", "pending") or 0
            capacity = self.max_pending + (self.control_reserve if event.kind == "delete" else 0)
            if total >= capacity or meta["pending"] >= self.max_scope_pending:
                raise StoreError("backpressure")
            position = meta["head"] + 1
            job_id = uuid4().hex
            receipt = Receipt(event.id, position, job_id, "accepted")
            if resolution:
                parts = self._parts(key, event, position)
                self._put(key, "resolution", part.id, {"position": position, "part": parts[0],
                          "receipt": asdict(receipt), "digest": digest, "actor": event.actor,
                          "direction": event.direction, "occurred_at": event.occurred_at}, old["position"])
            else:
                if old:
                    self._cleanup_snapshot(key, old)
                self._write_message(key, event, position, digest, receipt)
            ticket = (self._get("", "ticket") or 0) + 1
            self._put("", "ticket", "", ticket)
            row = dict(id=job_id, position=position, generation=meta["generation"], attempt=0,
                       ticket=ticket, state="queued", dispatches=0, trigger=event.message_id)
            self._put(key, "job", job_id, row)
            self._put(key, "queue", "", job_id, position)
            meta.update(head=position, pending=meta["pending"] + 1)
            self._put(key, "scope", "", meta)
            self._put("", "pending", "", total + 1)
            self._ready(key)
            return self._alias(key, event, digest, receipt)

    def claim_next(self):
        with self._transaction():
            ready = self._rows("", "ready")
            if not ready:
                return None
            ticket, key = ready[0]
            _, job_id = self._rows(key, "queue")[0]
            row = self._get(key, "job", job_id)
            self._put("", "ready", "", None, ticket)
            self._put("", "running", "", job_id, ticket)
            self._put("", "location", job_id, key)
            self._put(key, "running", "", job_id)
            row.update(state="running", attempt=row["attempt"] + 1, attempt_egress=False)
            self._put(key, "job", job_id, row)
            return Job(job_id, Scope(*json.loads(key)), row["position"], row["generation"], row["attempt"])

    def _owned(self, key, job):
        row = self._get(key, "job", job.id)
        if (row and row["state"] == "running" and row["attempt"] == job.attempt
                and row["generation"] == job.generation and row["position"] == job.position):
            return row
        return None

    def configure_egress(self, scope, policy):
        """Install a trusted scope policy for observations admitted from now on."""
        if type(policy) is not EgressPolicy:
            raise ValueError("invalid_egress_policy")
        key = _scope_key(scope)
        entry = asdict(policy) | {"kinds": sorted(policy.kinds)}
        with self._transaction():
            meta = self._meta(key)
            if meta["withdrawn"] or not meta["egress"]:
                raise StoreError("forbidden")
            existing = meta.get("external_egress")
            if existing is not None and existing["policy"] != entry:
                raise StoreError("egress_policy_conflict")
            if existing is None:
                meta["external_egress"] = {"policy": entry, "first_position": meta["head"] + 1}
                self._put(key, "scope", "", meta)

    @staticmethod
    def _egress(meta, recipient):
        entry = meta.get("external_egress")
        if (meta["withdrawn"] or not meta["egress"] or entry is None
                or entry["policy"]["recipient"] != recipient):
            raise StoreError("egress_denied")
        fields = entry["policy"]
        return EgressPolicy(**(fields | {"kinds": frozenset(fields["kinds"])})), entry["first_position"]

    def external_egress(self, job, recipient):
        key = _scope_key(job.scope)
        with self._transaction():
            if not self._owned(key, job):
                raise StoreError("fenced")
            return self._egress(self._meta(key), recipient)

    def reserve_dispatch(self, job, *, limit=2, local=False, recipient=None, refs=(), request_sha256=None):
        key = _scope_key(job.scope)
        with self._transaction():
            row = self._owned(key, job)
            if not row:
                raise StoreError("fenced")
            meta = self._meta(key)
            if meta["withdrawn"] or (not local and not meta["egress"]):
                raise StoreError("forbidden")
            if recipient is not None:
                if local or type(refs) is not tuple or len(refs) > 64 or any(type(ref) is not EvidenceRef for ref in refs):
                    raise StoreError("invalid_dispatch_projection")
                if type(request_sha256) is not str or not re.fullmatch(r"[a-f0-9]{64}", request_sha256):
                    raise StoreError("invalid_dispatch_digest")
                policy, first_position = self._egress(meta, recipient)
                messages = {mid: self._get(key, "message", mid) for mid in {ref.message_id for ref in refs}}
                for ref in refs:
                    record = messages[ref.message_id]
                    part = self._part_for_ref(key, ref, job.position, record, policy.allow_outgoing)
                    if (not part or part["kind"] not in policy.kinds or record["position"] < first_position
                            or (record["direction"] == "outgoing" and not policy.allow_outgoing)):
                        raise StoreError("egress_denied")
            if row["dispatches"] >= limit:
                raise StoreError("dispatch_limit")
            row["dispatches"] += 1
            if not local or recipient is not None:
                row["attempt_egress"] = True
            if recipient is not None:
                row.setdefault("external_dispatches", []).append({
                    "ordinal": row["dispatches"], "attempt": job.attempt, "recipient": recipient,
                    "request_sha256": request_sha256, "projection_sha256": projection_digest(refs),
                })
            self._put(key, "job", job.id, row)
            return row["dispatches"]

    @contextmanager
    def evidence_access(self, job, ref):
        """Fence a short local source or cache access against edits and withdrawal."""
        key = _scope_key(job.scope)
        with self._transaction():
            if not self._owned(key, job) or not self._eligible(key, ref, job.position):
                raise StoreError("evidence_fenced")
            yield

    def view(self, job, *, recent, terms=(), preferred_terms=(), anchors=(), matches=0,
             include_outgoing=True, before=None, kinds=None, first_position=1, related=()):
        if (not 0 <= recent <= 128 or not 0 <= matches <= 128 or len(terms) + len(preferred_terms) > 64
                or len(anchors) > 128 or len(related) > 32 or before is not None and (type(before) is not int or before < 1)
                or type(first_position) is not int or first_position < 1):
            raise StoreError("invalid_projection")
        key = _scope_key(job.scope)
        with self._transaction():
            row = self._owned(key, job)
            if not row:
                raise StoreError("fenced")
            ids = {row["trigger"]} if before is None else set()
            upper = job.position if before is None else min(job.position, before - 1)
            tail = self._rows(key, "recent", low=first_position, high=upper, limit=recent, descending=True)
            ids.update(mid for _, mid in tail)
            historical_end = tail[-1][0] - 1 if tail else upper
            indexed = {}
            preferred = {unicodedata.normalize("NFC", term).casefold() for term in preferred_terms}
            for term in {unicodedata.normalize("NFC", t).casefold() for t in terms} | preferred:
                for entry in self._rows(key, "token", term, low=first_position, high=historical_end,
                                        limit=matches, descending=True):
                    indexed[entry] = indexed.get(entry, False) or term in preferred
            for _, mid in sorted(indexed, key=lambda entry: (indexed[entry], entry[0]), reverse=True):
                if mid in ids:
                    continue
                record = self._get(key, "message", mid)
                if record and not record["deleted"] and (include_outgoing or record["direction"] != "outgoing"):
                    ids.add(mid)
                    matches -= 1
                    if not matches:
                        break
            anchored = set()
            for message_id in related:
                # Structural targets named by the application; scope and position fences still apply below.
                if self._get(key, "message", message_id):
                    ids.add(message_id)
                    anchored.add(message_id)
            for ref in anchors:
                record = self._get(key, "message", ref.message_id)
                if record and record["revision"] == ref.revision:
                    ids.add(ref.message_id)
                    anchored.add(ref.message_id)
            records = (self._get(key, "message", mid) for mid in ids)
            visible = [
                r for r in records if r and not r["deleted"] and first_position <= r["position"] <= job.position
                and (include_outgoing or r["direction"] != "outgoing")
            ]
            visible.sort(key=lambda r: (r["message_id"] != row["trigger"], r["message_id"] not in anchored,
                                        -r["position"]))
            remaining = self.max_view_blob_bytes
            observations = []
            for record in visible:
                observation, remaining = self._snapshot(key, record, job.position, remaining, kinds, include_outgoing)
                if kinds is not None and not observation.parts:
                    continue
                observations.append(observation)
            return tuple(sorted(observations, key=lambda obs: obs.position))

    def _active(self, key):
        row = self._get(key, "active")
        return Notice(row["id"], row["version"], claims_from_dict(row["claims"])) if row else None

    def active(self, scope):
        with self._transaction():
            return self._active(_scope_key(scope))

    def defeated(self, scope):
        """Claims a supported correction removed from the warning, most recent last."""
        with self._transaction():
            return claims_from_dict(self._get(_scope_key(scope), "defeated") or [])

    def _part_for_ref(self, key, ref, position, record, include_outgoing=True):
        if not record or record["deleted"] or record["position"] > position or record["revision"] != ref.revision:
            return None
        part = next((p for p in record["parts"] if p["id"] == ref.part_id), None)
        if part:
            part = self._resolve_part(key, part, record["position"], position, include_outgoing)
        return part if part and part["availability"] == "available" else None

    def _eligible(self, key, ref, position):
        record = self._get(key, "message", ref.message_id)
        return self._part_for_ref(key, ref, position, record) is not None

    def _complete(self, key, meta, row, state):
        row["state"] = state
        self._put(key, "job", row["id"], row)
        self._put(key, "running", "", None)
        self._put("", "running", "", None, row["ticket"])
        self._put("", "location", row["id"], None)
        self._put(key, "queue", "", None, row["position"])
        self._put("", "pending", "", self._get("", "pending") - 1)
        meta.update(settled=row["position"], pending=meta["pending"] - 1)
        self._put(key, "scope", "", meta)
        self._ready(key)

    def finish(self, job, assessment, proposal=None):
        key = _scope_key(job.scope)
        with self._transaction("finish"):
            row = self._owned(key, job)
            if not row:
                return False
            meta = self._meta(key)
            if (row.get("attempt_egress", bool(row["dispatches"])) and not meta["egress"]
                    and (assessment.status != "unavailable" or proposal is not None)):
                return False
            claims = (*assessment.claims, *assessment.counter, *(proposal.claims if proposal else ()))
            refs = {ref for c in claims for ref in c.refs} | {r.ref for r in assessment.evidence}
            if any(not c.refs for c in claims) or any(not self._eligible(key, ref, job.position) for ref in refs):
                return False
            if proposal:
                old = self._active(key)
                version = old.version if old else 0
                if proposal.expected_version != version:
                    return False
                if proposal.action == "created":
                    if old or self._get(key, "notice_version", proposal.notice_id):
                        return False
                elif proposal.action in ("updated", "retracted"):
                    if not old or old.id != proposal.notice_id:
                        return False
                else:
                    return False
                self._publish(key, meta, proposal.notice_id, version + 1, proposal.action,
                              proposal.claims, proposal.reason)
            self._index.put((key, "assessment", job.id, 0), encode_assessment(assessment).encode())
            if assessment.status == "evaluated":
                meta["semantic"] = job.position
            state = "unavailable" if assessment.status == "unavailable" else "completed"
            self._complete(key, meta, row, state)
            return True

    def expire(self, job):
        return self.finish(job, Assessment("unavailable", "attempt_expired"))

    def job_status(self, scope, job_id):
        key = _scope_key(scope)
        with self._transaction():
            row = self._get(key, "job", job_id)
            if not row:
                return None
            meta = self._meta(key)
            result = None
            if not meta["withdrawn"] and row["generation"] == meta["generation"]:
                value = self._index.get((key, "assessment", job_id, 0))
                if value is not None:
                    result = decode_assessment(value)
            return JobStatus(job_id, row["state"], row["position"], result)

    def watermarks(self, scope):
        with self._transaction():
            meta = self._meta(_scope_key(scope))
            return meta["head"], meta["settled"], meta["semantic"]

    def withdraw(self, scope, *, egress_only=False):
        key = _scope_key(scope)
        with self._transaction():
            meta = self._meta(key)
            meta["egress"] = False
            meta.pop("external_egress", None)
            if not egress_only and not meta["withdrawn"]:
                meta["withdrawn"] = True
                self._supersede(key, meta)
                self._invalidate(key, meta)
            self._put(key, "scope", "", meta)

    def feed(self, scope, consumer, after, *, limit=64):
        if type(limit) is not int or not 1 <= limit <= 128:
            raise StoreError("invalid_cursor")
        key = _scope_key(scope)
        with self._transaction():
            meta = self._meta(key)
            if type(after) is not int or after < 0 or after > meta["feed"]:
                raise StoreError("invalid_cursor")
            delivered = self._get(key, "delivered", consumer) or 0
            if after > delivered:
                raise StoreError("invalid_cursor")
            reset = after < meta["floor"]
            current = self._active(key) if reset else None
            changes = []
            if not reset:
                for _, row in self._rows(key, "change", low=after+1, limit=limit):
                    generation = row.pop("generation")
                    claims = claims_from_dict(row["claims"])
                    visible = tuple(c for c in claims if not meta["withdrawn"]
                                    and all(self._eligible(key, r, meta["head"]) for r in c.refs))
                    if visible != claims or meta["withdrawn"] or (not claims and generation != meta["generation"]):
                        row["reason"] = "source_invalidated"
                    changes.append(Change(**(row | {"claims": visible})))
            pos = meta["feed"] if reset else changes[-1].position if changes else after
            if pos > delivered:
                self._put(key, "delivered", consumer, pos)
            return Feed(tuple(changes), pos, reset, (current,) if current else ())

    def ack(self, scope, consumer, position):
        key = _scope_key(scope)
        with self._transaction():
            if type(position) is not int or not 0 <= position <= (self._get(key, "delivered", consumer) or 0):
                raise StoreError("invalid_cursor")
            saved = self._get(key, "ack", consumer) or 0
            if position > saved:
                self._put(key, "ack", consumer, position)
            return max(position, saved)

    def trim_feed(self, scope, through):
        key = _scope_key(scope)
        with self._transaction():
            meta = self._meta(key)
            if type(through) is not int or not 0 <= through <= meta["feed"]:
                raise StoreError("invalid_cursor")
            for position in range(meta["floor"] + 1, through + 1):
                self._put(key, "change", "", None, position)
            meta["floor"] = max(meta["floor"], through)
            self._put(key, "scope", "", meta)

    def close(self):
        with self._lock:
            if not self._closed:
                self._closed = True
                self._index.close()


class MemoryConversationStore(_Conversations):
    def __init__(self, **options):
        super().__init__(_MemoryIndex(), **options)


class SQLiteConversationStore(_Conversations):
    def __init__(self, path, *, max_database_bytes=128 * 1024 * 1024, **options):
        try:
            super().__init__(_SQLiteIndex(path, max_database_bytes), **options)
        except (StorageError, sqlite3.Error, OSError) as exc:
            raise StoreError(getattr(exc, "code", "storage_failed")) from exc

    def import_observations(self, observations, report):
        """Seed a fresh target and verify readback in the same transaction as its receipt."""
        with self._transaction("import"):
            if self._index.db.execute("SELECT 1 FROM conversation_records LIMIT 1").fetchone():
                raise StoreError("migration_target_not_empty")
            for scope, event, position in observations:
                key = _scope_key(scope)
                meta = self._meta(key)
                if (event.kind != "upsert" or position != meta["head"] + 1
                        or self._get(key, "message", event.message_id) is not None
                        or self._get(key, "event", event.id) is not None):
                    raise StoreError("invalid_import_observation")
                receipt = Receipt(event.id, position, None, "imported")
                digest = event_digest(event)
                self._write_message(key, event, position, digest, receipt)
                record = self._get(key, "message", event.message_id)
                readback, _ = self._snapshot(key, record, position, self.max_view_blob_bytes)
                expected = Observation(position, event.message_id, event.revision, event.actor,
                                       event.direction, event.parts, event.relations)
                if readback != expected or record["digest"] != digest or record["occurred_at"] != event.occurred_at:
                    raise StoreError("import_verification_failed")
                self._alias(key, event, digest, receipt)
                meta.update(head=position, settled=position, egress=False)
                self._put(key, "scope", "", meta)
            self._put("", "legacy_import", "", report)
