"""Live, opt-in assessment of the current Messaging Platform projection.

LAB_V21=1 in the Lab process environment enables the V2.1 candidate: System 2 also receives the
original pixels of selected images, fetched again through the platform gate before every send.
Without it the V2 baseline behaves exactly as before.
"""

from contextlib import contextmanager
import os
import queue
import threading
import time
from uuid import uuid4

from simulator.messaging.state import SAFEGUARD

V21 = "v2.1"


class DirectImageError(RuntimeError):
    """A selected original could not be sent. Shown to the Inspector instead of dropping the image."""


def project(session, assets=False):
    """Never use the pre-gate replay stream. Keep reply versions exact.

    Source IDs carry the message version, so every component of an edited message gets a new ID.
    With assets=True each row also has part (component code) and asset (file sha256, None for
    text) so callers can tell which components actually changed. Bytes never leave the gate.
    """
    groups = {cid: [] for cid in session.platform.conversations}
    for item in session.platform.safeguard_view():
        if item.get("thu_hoi") or not item["nguoi_gui"]:
            continue
        mid = item["tin"]
        message = session.platform.messages[mid]
        rows = groups[message["hoi_thoai"]]
        ref = message.get("tra_loi", {})
        target = ref.get("tin", "")
        reply = target if any(r["id"].startswith(f"{target}.v{ref.get('ban')}.") for r in rows) else ""
        for part in item["phan"]:
            if "an" in part:
                continue
            if part["loai"] == "chu":
                kind = "text"
            elif part.get("dang") == "anh":
                kind = "image"
            else:
                continue
            rows.append(dict(id=f"{mid}.v{item['ban']}.{part['ma']}", message=mid,
                             reply=reply, sender=item["nguoi_gui"], kind=kind,
                             text=part.get("noi_dung", "")))
            if assets:
                rows[-1].update(part=part["ma"], asset=part.get("tai_san"))
    return groups


def changed_components(before, after):
    """(message, part) keys in after that are new, visible again or have different content.

    A message edit renames every component; only real content changes count here.
    """
    old = {(r["message"], r["part"]): (r["kind"], r["asset"] or r["text"]) for r in before}
    return {(r["message"], r["part"]) for r in after
            if old.get((r["message"], r["part"])) != (r["kind"], r["asset"] or r["text"])}


class Agent:
    """One serial local inference worker. All state transitions use the Lab lock."""

    def __init__(self, lock, stop, v21=None):
        self.lock, self.stop = lock, stop
        self.v21 = os.environ.get("LAB_V21") == "1" if v21 is None else v21
        self.jobs = queue.Queue()
        self.worker = None
        self.views = {}
        self.inputs = {}
        self.retry = {}
        self.focus = {}
        # V2.1 only: component projections and the components whose content changed since the last
        # assessed state, keyed by (message, part) so that renames by later edits do not lose them.
        self.details = {}
        self.changed = {}

    def invalidate(self, session):
        # Purge old results even when the Inspector tab has been closed.
        if session.rich and any(sid == session.id for sid, _ in self.views):
            self._refresh(session, False)

    def inspect(self, session):
        if not session.rich:
            raise ValueError("V2 cần phiên nhắn tin hỗ trợ tệp.")
        with self.lock:
            return {"conversations": self._refresh(session, True)}

    def _refresh(self, session, active):
        results = []
        detail = project(session, assets=True) if self.v21 else {}
        for cid, rows in project(session).items():
            key = session.id, cid
            old = self.views.get(key, {})
            prior = self.inputs.get(key, [])
            if old and prior == rows and not (
                    active and (old["state"] == "dirty" or
                                old["state"] == "error" and time.monotonic() >= self.retry[key])):
                results.append(old)
                continue
            if self.v21 and prior != rows:
                fresh = changed_components(self.details.get(key, []), detail[cid])
                keep = self.changed.get(key, set()) if old.get("state") != "ready" else set()
                self.changed[key] = fresh | keep
                self.details[key] = detail[cid]
            # Only reuse image readings and previous status for append-only updates.
            append = rows[:len(prior)] == prior
            if not append:
                known = {r["id"] for r in prior}
                self.focus[key] = next((r["id"] for r in rows if r["id"] not in known), None)
            elif prior != rows and old.get("state") == "ready":
                self.focus.pop(key, None)
            previous = (old.get("assessment") or {}).get("status", old.get("previous_status", ""))
            cache = {r["id"]: r["text"] for r in old.get("sources", []) if r["kind"] == "image"} if append else {}
            revision = uuid4().hex
            view = dict(id=cid, revision=revision, state="empty", error="", sources=[], edges=[],
                        selected=[], reviewed=[], query="", extra=[], assessment=None, previous_status=previous if append else "")
            if self.v21:
                view.update(variant=V21, direct_images=[], direct_omitted=[])
            self.inputs[key] = rows
            if rows:
                view["state"] = "pending" if active else "dirty"
                view["sources"] = [dict(r, text=cache.get(r["id"], r["text"])) for r in rows]
                if active:
                    self.jobs.put((session, key, revision))
                    if self.worker is None:
                        self.worker = threading.Thread(target=self._run, daemon=True, name="lab-v2")
                        self.worker.start()
            self.views[key] = view
            results.append(view)
        return results

    def _current(self, session, key, rev):
        return (not self.stop.is_set() and self.views[key]["revision"] == rev
                and project(session)[key[1]] == self.inputs[key])

    def _run(self):
        while not self.stop.is_set():
            try:
                session, key, rev = self.jobs.get(timeout=0.5)
            except queue.Empty:
                continue
            try:
                self._process(session, key, rev)
            except Exception as exc:
                from simulator.lab.v2_model import ModelError
                with self.lock:
                    if self._current(session, key, rev):
                        self.retry[key] = time.monotonic() + 30
                        if self.v21 and isinstance(exc, (DirectImageError, ModelError)):
                            error = f"Không thể đánh giá: {exc} Tự thử lại sau 30 giây."
                        else:
                            error = f"Không thể đánh giá ({type(exc).__name__}). Kiểm tra mô hình và ảnh. Tự thử lại sau 30 giây."
                        self.views[key] = dict(self.views[key], state="error", error=error)
            finally:
                self.jobs.task_done()

    def _process(self, session, key, rev):
        from simulator.lab import v2_graph, v2_model

        def valid():
            return self._current(session, key, rev)

        @contextmanager
        def dispatch():
            with self.lock:
                if not valid():
                    raise RuntimeError("stale revision")
                yield

        model = v2_model.V2Model(guard=dispatch)
        with dispatch():
            focus = self.focus.get(key)
            rows = [dict(r) for r in self.views[key]["sources"]]
            marks = self.changed.get(key, set())
            changed = {r["id"] for r in self.details.get(key, []) if (r["message"], r["part"]) in marks}
        for row in rows:
            if row["kind"] == "image" and not row["text"]:
                with self.lock:
                    if not valid():
                        return
                    part, data = session.fetch(SAFEGUARD, None, row["message"], row["id"].split(".")[-1], "v2")
                row["text"] = model.read_image(data, part["kieu"])
                if not row["text"].strip():
                    raise ValueError("empty image reading")
        with dispatch():
            graph = v2_graph.select(rows, focus=focus)
            ids = graph["selected"]
            self.views[key] = dict(self.views[key], sources=rows, **graph)

        focus_message = next((r["message"] for r in rows if r["id"] == focus), None)

        def plan_images(chosen, query="", extra=()):
            """Choose originals per component. A message may hold several images with different
            relevance, so component evidence ranks first and message context only breaks ties:
            own query match, newly retrieved, changed content, then the best match, retrieval or
            edit within the same message, then recency."""
            selected = [r for r in rows if r["id"] in chosen]
            scores = v2_graph._query_scores(
                [v2_graph._features(v2_graph._normalize(r["text"])) for r in selected], query
            ) if query else [0] * len(selected)
            own = {r["id"]: score for r, score in zip(selected, scores)}
            relevance = {}
            for r in selected:
                relevance[r["message"]] = max(own[r["id"]], relevance.get(r["message"], 0))
            added = {r["message"] for r in selected if r["id"] in extra}
            edited = {r["message"] for r in selected if r["id"] in changed}
            wanted = [r for r in selected if r["kind"] == "image"]

            def priority(r):
                mid = r["message"]
                return (own[r["id"]], r["id"] in extra, r["id"] in changed, relevance[mid], mid in added,
                        mid in edited, r["id"] == focus, mid == focus_message, wanted.index(r))

            top = sorted(wanted, key=priority, reverse=True)[:v2_model.MAX_DIRECT_IMAGES]
            return [r for r in wanted if r in top], [r["id"] for r in wanted if r not in top]

        def originals(plan):
            """Fetch current originals under the Lab lock. Bytes stay local."""
            sent, omitted = plan
            images = []
            with self.lock:
                if not valid():
                    raise RuntimeError("stale revision")
                for r in sent:
                    try:
                        part, data = session.fetch(SAFEGUARD, None, r["message"], r["id"].split(".")[-1], V21)
                    except Exception as exc:
                        reason = getattr(exc, "code", None) or type(exc).__name__
                        raise DirectImageError(f"không gửi được ảnh gốc {r['id']} ({reason}).") from None
                    images.append(dict(id=r["id"], data=data, mime=part["kieu"]))
            return images, omitted

        sent_images, omitted_images = [], []

        def evaluate(chosen, search, plan=None):
            nonlocal sent_images, omitted_images
            context = [dict(id=r["id"], sender=r["sender"], text=r["text"] if r["kind"] == "text"
                            else "[Bản đọc ảnh] " + r["text"]) for r in rows if r["id"] in chosen]
            if self.v21:
                for source, row in zip(context, (r for r in rows if r["id"] in chosen)):
                    if row["reply"]:
                        targets = [r["id"] for r in rows if r["message"] == row["reply"] and r["id"] in chosen]
                        link = ", ".join(targets) or "nguồn ngoài lượt đọc"
                        source["text"] = f"[Trả lời: {link}] " + source["text"]
                images, omitted = originals(plan if plan is not None else plan_images(chosen))
                answer = model.assess(context, allow_search=search, images=images)
                sent_images, omitted_images = [i["id"] for i in images], omitted
            else:
                answer = model.assess(context, allow_search=search)
            if not set(answer["evidence"]).issubset(chosen):
                raise ValueError("unknown source")
            return answer

        answer = evaluate(ids, True)
        query = answer["query"].strip()
        extra = []
        if query:
            with dispatch():
                found = v2_graph.select(rows, query, focus=focus)["selected"]
            extra = [i for i in found if i not in ids]
            plan = plan_images(found, query, extra) if self.v21 else None
            if extra or (plan and any(r["id"] not in sent_images for r in plan[0])):
                with self.lock:
                    if not valid():
                        return
                    self.views[key] = dict(self.views[key], query=query, extra=extra)
                answer = evaluate(found, False, plan)
                ids = found
        with self.lock:
            if valid():
                self.views[key] = dict(self.views[key], state="ready", assessment=answer,
                                       reviewed=ids, query=query, extra=extra)
                if self.v21:
                    self.views[key].update(direct_images=sent_images, direct_omitted=omitted_images)
