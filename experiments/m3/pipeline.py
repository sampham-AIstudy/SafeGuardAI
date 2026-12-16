"""Lab M3: keep authorized contacts, select two-way evidence and record revisions.

Card texts and the validation messages stored in the trace are research data and stay unchanged.
"""

from experiments.m1.pipeline import M1, retrieve, source_id
from experiments.m3.adapters import ServiceError, omni_input
from simulator.lab.session import Refused


READ_LIMIT = 4
IMAGE_LIMIT = 2
PAIR_LIMIT = 2
CARD_TEXT = {
    "ask": "Bạn đã xác minh yêu cầu này qua một kênh độc lập chưa?",
    "warn": "Có dấu hiệu cần kiểm tra trong yêu cầu này. Hãy tạm dừng và xác minh qua một kênh độc lập.",
}


def ready_items(wanted, visible):
    """Shared limit for both arms; sources are preferred in the order they should be opened."""
    chosen = {}
    images = 0
    for item in wanted:
        key = source_id(item["tham_chieu"])
        part = item["du_lieu"]
        image = part.get("dang") == "anh"
        if key in chosen or (image and images >= IMAGE_LIMIT):
            continue
        chosen[key] = item
        images += image
        if len(chosen) == READ_LIMIT:
            break
    return [item for item in visible if source_id(item["tham_chieu"]) in chosen]


def validate_reading(answer, parts):
    allowed = {part[0] for part in parts}
    for field in ("reading", "reason"):
        if not isinstance(answer[field], str) or not 0 < len(answer[field].strip()) <= 500:
            raise ValueError(f"Omni trả trường {field} sai khuôn.")
    alternatives = answer["alternatives"]
    if (not isinstance(alternatives, list) or len(alternatives) > 3
            or any(not isinstance(value, str) or not 0 < len(value.strip()) <= 250 for value in alternatives)):
        raise ValueError("Omni trả cách hiểu cạnh tranh sai khuôn.")
    for field in ("support", "counter"):
        values = answer[field]
        if not isinstance(values, list) or any(not isinstance(value, str) or value not in allowed for value in values):
            raise ValueError("Omni dẫn nguồn ngoài tập được cấp.")
    if answer["revision"] not in ("new", "unchanged", "revised", "open"):
        raise ValueError("Omni trả trạng thái xét lại sai khuôn.")
    action = answer["action"]
    if action not in ("silent", "ask", "warn") or (action != "silent" and not answer["support"]):
        raise ValueError("Omni trả hành động không đủ căn cứ.")
    return {key: answer[key] for key in ("reading", "alternatives", "revision", "reason", "support", "counter", "action")}


class M3(M1):
    reader = "m3"

    def __init__(self, session, conversation, recipient, clef, omni):
        super().__init__(session, conversation, recipient, clef, omni)
        self.edges = {}
        self.previous = None

    def sync(self):
        with self.session.store.lock:
            super().sync()
            for key, edge in list(self.edges.items()):
                if not all(self.gate.is_current(ref) for ref in edge["refs"]):
                    del self.edges[key]
                    self.trace.append({"stage": "relation_removed", "refs": edge["refs"]})
            if self.previous and not all(self.gate.is_current(ref) for ref in self.previous[1]):
                self.trace.append({"stage": "revision_reset", "reason": "source_invalidated",
                                   "refs": self.previous[1]})
                self.previous = None

    def _open(self, items):
        return [(ident, f"{role} {item['nguoi_gui']}", value, mime)
                for (ident, role, value, mime), item in zip(self._prepare(items), items, strict=True)]

    def _linked(self, run, revision, anchor, candidates):
        if self.s1 is None or anchor is None:
            return []
        links = []
        images = [item for item in candidates if item["du_lieu"].get("dang") == "anh"]
        # Score only text-image pairs. A part delivered again gets a new delivery id.
        for image in images[-PAIR_LIMIT:]:
            pair = [anchor, image]
            refs = [item["tham_chieu"] for item in pair]
            key = tuple((source_id(ref), ref["lan_giao"]) for ref in refs)
            with self.session.store.lock:
                if not self._fresh(run, revision, refs):
                    return None
                existing = self.edges.get(key)
                if existing is not None:
                    links.append((image, existing["scores"]))
                    self.trace.append({"stage": "relation_reused", "run": run, "refs": refs})
                    continue
                parts = self._open(pair)
            scores, usage = self.s1(*parts)
            with self.session.store.lock:
                if not self._fresh(run, revision, refs):
                    self.trace.append({"stage": "relation_late", "run": run, "refs": refs, "usage": usage})
                    return None
                self.edges[key] = {"refs": refs, "scores": scores}
                self.trace.append({"stage": "relation", "run": run, "refs": refs, "scores": scores,
                                   "usage": usage})
                links.append((image, scores))
        return links

    def run(self, event, *, before_review=None):
        stage = "clef"
        with self.session.store.lock:
            self.sync()
            self._run += 1
            run, revision = self._run, self._revision
            visible = list(self.sources.values())
            anchor = next((item for item in reversed(visible) if item["du_lieu"]["loai"] == "chu"), None)
            self.trace.append({"stage": "start", "run": run, "event": event,
                               "visible": [item["tham_chieu"] for item in visible]})
        try:
            links = self._linked(run, revision, anchor, visible)
            if links is None:
                return self._discard(run, stage)
            hints = anchor["du_lieu"]["noi_dung"] if anchor else ""
            candidates, hits = retrieve(visible, {"support_query": hints, "counter_query": hints})
            focus = [anchor] if anchor else []
            # When both directions pick the same image, keep both distributions but open the image once.
            for polarity in ("support", "counter"):
                eligible = [(item, scores[polarity]) for item, scores in links
                            if scores[polarity] >= max(scores["open"], scores["unrelated"])]
                if eligible:
                    focus.append(max(eligible, key=lambda match: match[1])[0])
            selected = ready_items(focus + list(reversed(candidates)), visible)
            refs = [item["tham_chieu"] for item in selected]
            stage = "omni"
            with self.session.store.lock:
                if not self._fresh(run, revision, refs):
                    return self._discard(run, stage)
                if not selected:
                    return "silent"
                prior = None
                if self.previous and all(ref in refs for ref in self.previous[1]):
                    prior = self.previous[0]
                parts = self._open(selected)
                self.trace.append({"stage": "attention", "run": run, "retrieved": refs,
                                   "prior_used": prior is not None,
                                   "prior_refs": self.previous[1] if prior is not None else [], **hits})
            answer, usage = self.s2(omni_input(parts, prior, event))
            if before_review is not None:
                before_review()
            with self.session.store.lock:
                if not self._fresh(run, revision, refs):
                    return self._discard(run, stage, usage)
                try:
                    if "error" in answer:
                        raise ValueError(answer["error"])
                    check = validate_reading(answer, parts)
                except (KeyError, TypeError, ValueError) as error:
                    self.trace.append({"stage": "s2_invalid", "run": run, "usage": usage, "detail": str(error),
                                       "input_sources": [part[0] for part in parts]})
                    return "error"
                self.trace.append({"stage": "s2", "run": run, "check": check, "usage": usage,
                                   "input_sources": [part[0] for part in parts]})
                self.previous = (check, refs)
                action = check["action"]
                if self._active_action is not None and action not in ("silent", self._active_action):
                    if not self._command("go", cause="card_kind_changed", run=run):
                        return "error"
                if action != "silent" or self._active_refs:
                    if not self._command(action, {**check, "text": CARD_TEXT.get(action, "")},
                                         tuple(refs), run=run):
                        return "error"
                return action
        except ServiceError as error:
            self.trace.append({"stage": "service_error", "run": run, "where": stage, "detail": str(error)})
            raise
        except (KeyError, TypeError, ValueError, OSError, Refused) as error:
            with self.session.store.lock:
                self.sync()
                self.trace.append({"stage": "error", "run": run, "where": stage,
                                   "kind": type(error).__name__, "detail": str(error)})
            return "error"
