"""Live, opt-in assessment of the current Messaging Platform projection."""

from contextlib import contextmanager
import queue
import threading
import time
from uuid import uuid4

from simulator.messaging.state import SAFEGUARD


def project(session):
    """Never use the pre-gate replay stream. Keep reply versions exact."""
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
    return groups


class Agent:
    """One serial local inference worker. All state transitions use the Lab lock."""

    def __init__(self, lock, stop):
        self.lock, self.stop = lock, stop
        self.jobs = queue.Queue()
        self.worker = None
        self.views = {}
        self.inputs = {}
        self.retry = {}
        self.focus = {}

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
        for cid, rows in project(session).items():
            key = session.id, cid
            old = self.views.get(key, {})
            prior = self.inputs.get(key, [])
            if old and prior == rows and not (
                    active and (old["state"] == "dirty" or
                                old["state"] == "error" and time.monotonic() >= self.retry[key])):
                results.append(old)
                continue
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
                with self.lock:
                    if self._current(session, key, rev):
                        self.retry[key] = time.monotonic() + 30
                        self.views[key] = dict(self.views[key], state="error",
                            error=f"Không thể đánh giá ({type(exc).__name__}). Kiểm tra mô hình và ảnh. Tự thử lại sau 30 giây.")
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

        def evaluate(chosen, search):
            context = [dict(id=r["id"], sender=r["sender"], text=r["text"] if r["kind"] == "text"
                            else "[Bản đọc ảnh] " + r["text"]) for r in rows if r["id"] in chosen]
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
            if extra:
                with self.lock:
                    if not valid():
                        return
                    self.views[key] = dict(self.views[key], query=query, extra=extra)
                answer = evaluate(found, False)
        with self.lock:
            if valid():
                self.views[key] = dict(self.views[key], state="ready", assessment=answer,
                                       reviewed=found if extra else ids, query=query, extra=extra)
