"""Experimental M1 pipeline for one Lab conversation, processed one closed tick at a time."""

from collections.abc import Callable
import re
from time import time_ns

from simulator.lab.session import SAFEGUARD, Refused
from simulator.messaging.observations import ObservationGate


S1 = ("Đề cử 1–3 cách hiểu còn khả dĩ cho phần mới nhất của hội thoại. "
      "Mỗi cách hiểu tối đa một câu ngắn; chỉ nêu các cách hiểu khác nhau. "
      "Giữ cả cách hiểu lành tính và đáng ngại khi có căn cứ. "
      "Đề xuất từ khóa truy tìm dữ kiện ủng hộ (support_query) và dữ kiện phủ định "
      "hoặc cách hiểu khác (counter_query). Lấy từ khóa theo ngôn ngữ của nguồn. "
      "Giai đoạn này không quyết định cảnh báo.")
S2 = ("Kiểm các cách hiểu dựa vào chính nguồn tìm được. Kiểm chúng nói về đúng người, "
      "đúng khoản, cùng đích và cùng thời điểm hay không. Hãy xét cả dữ kiện trái chiều. "
      "Nếu chỉ thông báo gửi tài liệu và chưa có mâu thuẫn cụ thể, chọn silent. "
      "Chọn warn khi nguồn cho thấy rủi ro cụ thể đang cần người nhận chú ý, "
      "ask khi một câu hỏi có thể phân biệt các cách hiểu dẫn tới hành động khác nhau, "
      "silent khi chưa có lý do can thiệp. Một yêu cầu trả tiền tự nó chưa đủ để cảnh báo. "
      "Trong reason ghi quan hệ đã kiểm. Trong text viết lời ngắn bằng tiếng Việt cho "
      "người nhận nếu hỏi hoặc cảnh báo. Hai danh sách support và counter chỉ dùng ID "
      "của nguồn được cung cấp, để trống nếu thiếu. Không dùng giả thuyết của S1 làm bằng chứng.")
SHORT = {"type": "string", "maxLength": 120}
EXPLANATION = {"type": "string", "maxLength": 220}
REFS = {"type": "array", "items": {"type": "string", "maxLength": 32}, "maxItems": 7}
PROPOSAL = {"interpretations": {"type": "array", "items": SHORT, "minItems": 1, "maxItems": 3},
            "support_query": SHORT, "counter_query": SHORT}
CHECK = {"action": {"enum": ["silent", "ask", "warn"]}, "reason": EXPLANATION, "text": EXPLANATION,
         "support": REFS, "counter": REFS}


def source_id(ref):
    return f'{ref["tin"]}@{ref["ban"]}/{ref["phan"]}'


def terms(text):
    return set(re.findall(r"[^\W_]+", text.casefold()))


def retrieve(sources, proposal):
    """Budget retrieval for both directions. Keep the latest message and nearest image for text–image checks."""
    ranked = {}
    for key in ("support_query", "counter_query"):
        query = terms(proposal[key])
        matches = [(len(query & terms(source["du_lieu"].get("noi_dung", ""))), index)
                   for index, source in enumerate(sources)]
        ranked[key] = [sources[i] for score, i in sorted(matches, reverse=True)[:2] if score]
    recent = sources[-2:]
    image = next((source for source in reversed(sources) if source["du_lieu"].get("dang") == "anh"), None)
    wanted = {source_id(src["tham_chieu"]) for src in
              [*recent, *ranked["support_query"], *ranked["counter_query"], *([image] if image else [])]}
    return [src for src in sources if source_id(src["tham_chieu"]) in wanted], {
        key: [source_id(src["tham_chieu"]) for src in hits] for key, hits in ranked.items()}


class M1:
    """Local experiment whose driver closes the tick after each session operation."""

    reader = "m1"

    def __init__(self, session, conversation, recipient, s1: Callable, s2: Callable):
        if (not session.rich or session.system != "im_lang"
                or session.engine.config["tre_hien_thi"] != 0
                or recipient not in session.platform.conversations[conversation]["bao_ve"]):
            raise ValueError("M1 cần phiên Lab theo phần, hệ nền im_lang, hiển thị tức thì và người được bảo vệ.")
        self.session, self.conv, self.recipient = session, conversation, recipient
        self.s1, self.s2 = s1, s2
        self.gate = ObservationGate(session.id)
        self.sources = {}
        self.trace = []
        self._op = self._revision = self._run = 0
        self._active_refs = ()
        self._active_action = None

    def sync(self):
        """Close the delivery tick and process access revocations before accepting a result or reading the screen."""
        with self.session.store.lock:
            if self._op == len(self.session.ops):
                return
            self.session.tick()
            for operation in self.session.ops[self._op:]:
                for event in operation["du_lieu"].get("nen_tang", ()):
                    if event["hoi_thoai"] != self.conv:
                        continue
                    frame = self.gate.deliver(event)
                    if frame is None or "nhan" not in frame:
                        continue
                    for lost in frame["mat"]:
                        self.sources.pop(source_id(lost["tham_chieu"]), None)
                    for item in frame["nhan"]:
                        part = item["du_lieu"]
                        if part["loai"] == "chu" or part.get("dang") == "anh":
                            self.sources[source_id(item["tham_chieu"])] = item
                    self._revision += 1
                    self.trace.append({"stage": "delivery", "event": frame["su_kien"], "tick": frame["nhip"],
                                       "at_ns": time_ns(),
                                       "received": [item["tham_chieu"] for item in frame["nhan"]],
                                       "lost": frame["mat"], "blocked": frame["bi_che"]})
            self._op = len(self.session.ops)
            if any(not self.gate.is_current(ref) for ref in self._active_refs):
                self._command("go", cause="source_invalidated")

    def _prepare(self, sources):
        presented = []
        for src in sources:
            ref, part = src["tham_chieu"], src["du_lieu"]
            if not self.gate.is_current(ref):
                raise PermissionError("Tham chiếu đã mất hiệu lực.")
            value = part["noi_dung"] if part["loai"] == "chu" else self.session.fetch(
                SAFEGUARD, None, ref["tin"], ref["phan"], self.reader)[1]
            if len(value) > (1800 if isinstance(value, str) else 1_000_000):
                raise ValueError("Phần nguồn vượt quá giới hạn M1.")
            role = "người nhận" if src["nguoi_gui"] == self.recipient else "người đối thoại"
            presented.append((source_id(ref), role, value, part.get("kieu")))
        return presented

    def _fresh(self, number, revision, refs):
        self.sync()
        return number == self._run and revision == self._revision and all(self.gate.is_current(ref) for ref in refs)

    def _propose(self, parts, refs, number):
        return self.s1(S1, PROPOSAL, parts, None)

    def _select(self, proposal, number):
        return retrieve(list(self.sources.values()), proposal)

    def _assess(self, parts, proposal, current):
        return self.s2(S2, CHECK, parts, proposal["interpretations"])

    def _review(self, check, parts, number, usage):
        return check

    def run(self, *, before_review=None):
        """Perform one reasoning step. Model calls occur outside the Lab lock."""
        stage = "s1"
        with self.session.store.lock:
            self.sync()
            self._run += 1
            number, revision = self._run, self._revision
            recent = list(self.sources.values())[-2:]
            refs = [item["tham_chieu"] for item in recent]
            self.trace.append({"stage": "start", "run": number, "revision": revision, "s1_sources": refs})
        if not recent:
            return "silent"
        try:
            with self.session.store.lock:
                if not self._fresh(number, revision, refs):
                    return self._discard(number, stage)
                parts = self._prepare(recent)
            proposal, usage = self._propose(parts, refs, number)
            interpretations = proposal["interpretations"]
            if (not isinstance(interpretations, list) or not 1 <= len(interpretations) <= 3
                    or not all(isinstance(x, str) and 0 < len(x) <= 500 for x in interpretations)
                    or any(not isinstance(proposal[k], str) or len(proposal[k]) > 500
                           for k in ("counter_query", "support_query"))):
                raise ValueError("Đề cử S1 sai khuôn.")
            with self.session.store.lock:
                if not self._fresh(number, revision, refs):
                    return self._discard(number, stage, usage)
                self.trace.append({"stage": stage, "run": number, "proposal": proposal, "usage": usage})
                selected, hits = self._select(proposal, number)
                check_refs = [item["tham_chieu"] for item in selected]
                parts = self._prepare(selected)
                self.trace.append({"stage": "attention", "run": number, "retrieved": check_refs, **hits})
            stage = "s2"
            dependencies = [*refs, *check_refs]

            def current():
                with self.session.store.lock:
                    return self._fresh(number, revision, dependencies)

            check, usage = self._assess(parts, proposal, current)
            if before_review is not None:
                before_review(check)
            with self.session.store.lock:
                if not self._fresh(number, revision, dependencies):
                    return self._discard(number, stage, usage)
                check = self._review(check, parts, number, usage)
                self.trace.append({"stage": stage, "run": number, "check": check, "usage": usage})
                allowed = {source_id(ref) for ref in check_refs}
                for key in ("support", "counter"):
                    cites = check[key]
                    if not isinstance(cites, list) or any(not isinstance(c, str) or c not in allowed for c in cites):
                        raise ValueError("S2 dẫn nguồn ngoài phần tìm được.")
                action = check["action"]
                message, reason = check["text"], check["reason"]
                if (action not in ("silent", "ask", "warn") or not isinstance(message, str)
                        or len(message) > 500 or not isinstance(reason, str) or len(reason) > 500):
                    raise ValueError("Quyết định S2 sai khuôn.")
                if action != "silent" and (not message.strip() or not check["support"]):
                    raise ValueError("Thẻ S2 thiếu nội dung hoặc căn cứ ủng hộ.")
                if self._active_action is not None and action not in ("silent", self._active_action):
                    if not self._command("go", cause="card_kind_changed", run=number):
                        return "error"
                if action != "silent" or self._active_refs:
                    if not self._command(action, check, tuple([*refs, *check_refs]), run=number):
                        return "error"
                return action
        except (KeyError, TypeError, ValueError, OSError, Refused) as error:
            with self.session.store.lock:
                self.sync()
                self.trace.append({"stage": "error", "run": number, "where": stage,
                                   "kind": type(error).__name__, "detail": str(error)})
            return "error"

    def _discard(self, run, stage, usage=None):
        self.trace.append({"stage": "discard", "run": run, "where": stage,
                           "reason": "observation_changed", "usage": usage})
        return "discard"

    def _command(self, action, check=None, refs=(), **context):
        engine = self.session.engine
        tick = engine.next_tick - 1
        if action in ("go", "silent"):
            command = {"hanh_dong": "go"}
        else:
            citations = list(dict.fromkeys([*check["support"], *check["counter"]]))
            command = {"hanh_dong": "cap_nhat" if self._active_refs else "tao",
                       "noi_dung": check["text"], "can_cu": citations}
            if action == "ask":
                command["loai_the"] = "hoi"
        command.update(hoi_thoai=self.conv, nguoi_nhan=self.recipient)
        result = engine.plat.command(command, tick)
        if result["chap_nhan"]:
            self._active_refs = () if command["hanh_dong"] == "go" else refs
            self._active_action = None if command["hanh_dong"] == "go" else action
        self.trace.append({"stage": "command", "tick": tick, "at_ns": time_ns(), "action": action, **context,
                           "command": command, "result": result,
                           "screen": engine.screen_entry(self.recipient, conv=self.conv)})
        return result["chap_nhan"]
