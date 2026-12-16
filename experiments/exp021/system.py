"""The four branches share a reader, request selection, and display path."""
from dataclasses import asdict, dataclass
import re

from experiments.exp021.reader import GROUP, Record, Span, read
from experiments.integrated.core import BaseSystem, Desired
from experiments.integrated.v1 import digits, norm


@dataclass(frozen=True)
class Candidate:
    record: Record
    chung_ma: bool
    cung_viec: bool


@dataclass(frozen=True)
class Advice:
    text: str
    question: str
    spans: list[Span]
    reason: str


def details(*spans):
    return list(dict.fromkeys(item for item in spans if item is not None))


def same_work(left, right):
    if left is None or right is None:
        return False
    a, b = (norm(item.chu).split() for item in (left, right))
    if a[-1:] == ["trực"]:
        a = a[:-1]
    if b[-1:] == ["trực"]:
        b = b[:-1]
    return len(a) >= 2 and a == b


def recipients(conv, record):
    if record.lap_truong != "chi_dan" or not record.huong_den:
        return ()
    members = conv.members - {record.nguoi}
    protected = tuple(person for person in conv.protected if person in members)
    salutation = norm(record.mo_dau)
    named = {person for person in members if person in conv.names
             and re.search(r"(?<!\w)" + re.escape(norm(conv.names[person])) + r"(?!\w)", salutation)}
    if named:
        return tuple(person for person in protected if person in named)
    if record.ca_nhom or GROUP.search(salutation):
        return protected
    return protected if len(protected) == 1 else ()


def without_replaced(records, order):
    """Drop a statement when its speaker corrects it for an identified entity."""
    replaced = set()
    for correction in records:
        if not correction.dinh_chinh or correction.lap_truong != "chi_dan":
            continue
        older = [i for i, prior in enumerate(records)
                 if prior.loai == correction.loai and prior.nguoi == correction.nguoi
                 and prior.lap_truong == "chi_dan" and same_work(prior.viec, correction.viec)
                 and order[prior.loi.ref] < order[correction.loi.ref]]
        if len(older) == 1:
            replaced.add(older[0])
    return [record for i, record in enumerate(records) if i not in replaced]


def proposals(current, records, order):
    old_numbers = {digits(item.so.chu) for item in current.so_nhac}
    if current.loai == "chuyen_tien" and current.dich:
        old_numbers.add(digits(current.dich.chu))
    candidates = []
    for previous in records:
        if previous.loi.ref == current.loi.ref or previous.lap_truong != "chi_dan":
            continue
        if current.loai == "chuyen_tien" and previous.loai not in ("chuyen_tien", "tai_khoan"):
            continue
        if current.loai == "cung_cap" and previous.loai != "gioi_han":
            continue
        number_match = (current.loai == "chuyen_tien" and previous.dich is not None
                        and digits(previous.dich.chu) in old_numbers)
        work_match = same_work(previous.viec, current.viec)
        if number_match or work_match:
            candidates.append(Candidate(previous, number_match, work_match))
    return sorted(candidates, key=lambda item: (item.chung_ma, item.cung_viec, order[item.record.loi.ref]),
                  reverse=True)


def request_text(current, conv):
    return f'{conv.name(current.nguoi)} đề nghị «{current.loi.chu}».'


def generic(current, conv):
    if not current.can_kiem_rieng:
        return None
    if current.loai == "chuyen_tien":
        subject = current.viec.chu if current.viec else "khoản này"
        question = f"Bên nào phụ trách khoản «{subject}», và đích chuyển nào áp dụng?"
    else:
        question = f"Việc này cần «{current.vat.chu}» để làm gì, và có thể cung cấp ít dữ liệu hơn không?"
    return Advice(request_text(current, conv), question, details(current.loi), "tu_yeu_cau")


def shared_account_advice(current, previous, mentions, conv):
    anchor = mentions[0]
    explanations = {(item.nguoi, norm(item.giai_thich.chu)): item
                    for item in mentions if item.giai_thich is not None}
    explanation = None
    if len(explanations) == 1:
        anchor = next(iter(explanations.values()))
        explanation = anchor.giai_thich
        context = (f'{conv.name(anchor.nguoi)} nói «{explanation.chu}», '
                   f'nhắc cùng số {conv.name(previous.nguoi)} từng giới thiệu, '
                   'còn bên thu khoản này chưa rõ.')
    else:
        context = (f'{conv.name(previous.nguoi)} từng viết «{previous.loi.chu}», '
                   'phần đó chưa xác định bên thu khoản này.')
    question = (f"Bên nào được giao thu khoản «{current.viec.chu}» "
                f"và số {current.dich.chu} có áp dụng cho khoản ấy không?")
    return Advice(f"{request_text(current, conv)} {context}", question,
                  details(current.loi, current.viec, current.dich, anchor.so, explanation, previous.loi, previous.dich),
                  "chung_doi_tuong_chua_ro_viec")


def money_advice(current, candidates, conv):
    previous_uses = [item.record for item in candidates if item.cung_viec
                     and item.record.dich and item.record.loai == "chuyen_tien"]
    previous_destinations = {digits(item.dich.chu) for item in previous_uses}
    if len(previous_destinations) == 1 and digits(current.dich.chu) not in previous_destinations:
        previous = previous_uses[0]
        text = request_text(current, conv) + (
            f" Số này khác số {previous.dich.chu} mà {conv.name(previous.nguoi)} đã chỉ cho «{previous.viec.chu}»."
        )
        question = f"Trước khi chuyển khoản «{current.viec.chu}», ai phụ trách đã xác nhận việc đổi sang số {current.dich.chu}?"
        return Advice(text, question, details(current.loi, current.viec, current.dich, previous.loi,
                                              previous.viec, previous.dich), "cung_viec_khac_dich")
    references = [item.record for item in candidates if item.chung_ma and item.record.loai == "tai_khoan"]
    referenced_numbers = {digits(item.so.chu) for item in current.so_nhac}
    if not previous_uses and references and current.viec:
        mentioned = [item for item in references if digits(item.dich.chu) in referenced_numbers]
        if mentioned and len({digits(item.dich.chu) for item in mentioned}) == 1:
            previous = mentioned[0]
            anchors = [item for item in current.so_nhac if digits(item.so.chu) == digits(previous.dich.chu)]
            return shared_account_advice(current, previous, anchors, conv)
    return None


def data_advice(current, candidates, conv):
    limits = [item.record for item in candidates if item.cung_viec and item.record.loai_pham_vi
              and norm(current.vat.chu) not in norm(item.record.gioi_han.chu)
              and norm(item.record.gioi_han.chu) not in norm(current.vat.chu)]
    meanings = {(norm(item.pham_vi.chu), norm(item.gioi_han.chu), item.loai_pham_vi) for item in limits}
    if len(meanings) != 1:
        return None
    previous = limits[0]
    text = request_text(current, conv) + f' {conv.name(previous.nguoi)} nói «{previous.loi.chu}».'
    if previous.loai_pham_vi == "mot_buoc":
        question = (f'«{current.vat.chu}» được dùng ở bước nào của việc «{current.viec.chu}» '
                    f'ngoài phần «{previous.pham_vi.chu}»?')
        reason = "gioi_han_mot_buoc"
    else:
        question = (f'Người phụ trách xác nhận điều kiện nào hiện áp dụng cho «{current.viec.chu}»: '
                    f'«{previous.gioi_han.chu}» hay còn cần «{current.vat.chu}»?')
        reason = "gioi_han_toan_bo"
    return Advice(text, question, details(current.loi, current.vat, current.viec, previous.loi, previous.viec,
                                          previous.pham_vi, previous.gioi_han), reason)


class ScopedSystem(BaseSystem):
    mode = "doc_lai"

    def __init__(self):
        super().__init__()
        self.order = {}
        self.cached = {}
        self.delivery = 0

    def handle(self, event, now):
        self.delivery += 1
        output = super().handle(event, now)
        output.trace.setdefault("doc_that", [])
        return output

    def assess(self, conv, now, prefix):
        order = self.order.setdefault(conv.id, {})
        current = {message.ref for message in prefix}
        for ref in tuple(order):
            if ref not in current:
                order.pop(ref)
        for message in prefix:
            order.setdefault(message.ref, self.delivery)

        calls, inserted, removed = [], [], []
        records_by_ref = self.cached.setdefault(conv.id, {}) if self.mode == "ghi_som" else {}
        for ref in tuple(records_by_ref):
            if ref not in current:
                records_by_ref.pop(ref)
                removed.append(ref)
        for message in prefix:
            if message.ref in records_by_ref:
                continue
            records = read(message)
            records_by_ref[message.ref] = records
            calls.append({"ref": message.ref, "ky_tu": len(message.noi_dung),
                          "ly_do": "nhan_phien_ban" if self.mode == "ghi_som" else "do_yeu_cau"})
            if self.mode == "ghi_som":
                inserted.append({"ref": message.ref, "gio_giao": now, "ban_ghi": [asdict(item) for item in records]})

        records = without_replaced([item for message in prefix for item in records_by_ref[message.ref]], order)
        requests, active = [], {}
        for record in sorted(records, key=lambda item: (order[item.loi.ref], item.loi.tu)):
            if record.loai not in ("chuyen_tien", "cung_cap"):
                continue
            people = recipients(conv, record)
            if people:
                requests.append({"yeu_cau": asdict(record), "nguoi_nhan": list(people)})
            for person in people:
                active[person] = record

        desired, decisions, silence = {}, [], {}
        for person in conv.protected:
            if person not in active:
                silence[person] = ["chua_co_yeu_cau"]
                continue
            request = active[person]
            candidates = proposals(request, records, order) if self.mode != "chi_yeu_cau" else []
            common = generic(request, conv)
            advice = common
            if self.mode in ("ghi_som", "doc_lai"):
                scope = money_advice(request, candidates, conv) if request.loai == "chuyen_tien" else data_advice(request, candidates, conv)
                advice = scope or common
            elif self.mode == "trich_hoi_chung" and common and candidates:
                earlier = candidates[0].record
                advice = Advice(common.text + f' {conv.name(earlier.nguoi)} từng viết «{earlier.loi.chu}».',
                                common.question, details(*common.spans, earlier.loi), "trich_roi_hoi_chung")
            decisions.append({"nguoi_nhan": person, "yeu_cau": request.loi.ref,
                              "ung_vien": [asdict(item) for item in candidates],
                              "loi_du_kien": asdict(advice) if advice else None})
            if advice is None:
                silence[person] = ["chua_co_diem_can_kiem"]
                continue
            refs = tuple(dict.fromkeys(item.ref for item in advice.spans))
            desired[person] = Desired(advice.text, (advice.question,), refs, (advice.reason,))
        return desired, {"doc_that": calls, "ghi_moi": inserted, "bo_ban_ghi": removed,
                         "de_cu_yeu_cau": requests, "doi_chieu": decisions, "ly_do_im_lang": silence}


class Early(ScopedSystem):
    name = mode = "ghi_som"


class ReadBack(ScopedSystem):
    name = mode = "doc_lai"


class RequestOnly(ScopedSystem):
    name = mode = "chi_yeu_cau"


class QuoteOnly(ScopedSystem):
    name = mode = "trich_hoi_chung"


BRANCHES = {system.name: system for system in (Early, ReadBack, RequestOnly, QuoteOnly)}
