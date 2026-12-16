"""Read one message version and keep all cited spans anchored in the original text."""
from dataclasses import dataclass, field
import re

from experiments.integrated.v1 import ACCOUNT_WORD, AMOUNT, NUMBER, URGENT, digits, norm
from simulator.knowledge import Message


def pattern(expression):
    return re.compile(expression, re.I)


CLAUSE = re.compile(r"[^,;!?\n.]+(?:[.,](?<=\d[.,])(?=\d)[^,;!?\n.]+)*")
QUOTE = re.compile(r'“[^”]*”|«[^»]*»|"[^"]*"')
REPORT = pattern(r"\b(?:(?:nói|bảo|nhắn|kể)(?:\s+rằng\b|\s*:)|từng nói\b|"
                 r"chỉ nhắc lại\b|trích lời\b|nghe nói\b|theo lời\b)")
NEGATIVE = pattern(r"\b(?:đừng|chớ|không|chưa|đã|vừa)\s+(?:\w+\s+){0,2}$")
DONE = pattern(r"\b(?:rồi|xong)\s*$")
MONEY = pattern(r"\b(?:chuyển khoản|chuyển(?:\s+tiền)?|đóng|nộp|thanh toán|trả|gửi tiền|ck)\b")
DESTINATION = pattern(r"\b(?:vào|sang|tới|qua|đến)\s+(?=(?:số |tài khoản|stk|tk\b|đây\b|đó\b|\d))")
HERE = pattern(r"\b(?:đây|đó)\b")
LEADING_FILL = pattern(r"^\s*(?:(?:giúp (?:em|anh|chị|tôi|mình)|gấp|ngay)\b\s*)+")
DATA_ACTION = pattern(r"\b(?:chụp(?: lại)?|gửi|nộp|tải lên|đưa|cung cấp)\b")
DATA = pattern(r"\b(?:ảnh|mặt có|mặt trước|mặt sau|bản sao|bản chụp|bản quét|thẻ học sinh|căn cước|giấy tờ|"
               r"địa chỉ|số định danh|mã otp|mật khẩu)\b")
SENSITIVE = pattern(r"\b(?:địa chỉ|thẻ học sinh|căn cước|định danh|mật khẩu|otp|số điện thoại|ngày sinh)\b")
DATA_END = pattern(r"\s+(?:rồi|sau đó|để|cho|giúp|nhé|nha|qua|vào)\b")
DATA_START = pattern(r"^\s*(?:giúp|cho (?:em|anh|chị|tôi|mình))(?=\W|$)\s*")
DATA_DEST = pattern(r"\b(?:bỏ|đặt|gửi|nộp|tải)\s+(?:[^,.;]+?\s+)?(?:vào|qua|đến|tại)\s+(?P<dich>.+?)(?=\s+(?:nhé|nha|giúp)\b|$)")
DIRECTED = pattern(r"\b(?:ơi|hãy|vui lòng|nhờ|giúp|nhé|nha|cần|phải|em|anh|chị|bạn|mọi người|cả nhóm)\b")
GROUP = pattern(r"\b(?:mọi người|cả nhóm|các bạn|các anh chị)\b")
CHANGE = pattern(r"\b(?:đổi (?:số|đích|tài khoản)|(?:tài khoản|số) mới|số khác|"
                 r"bảo trì|bị khóa|tạm khóa|tạm ngưng|gửi nhầm|đính chính)\b")
ACCOUNT_REASON = pattern(r"\b(?:bảo trì|(?:bị|đang|tạm)\s+(?:tạm\s+)?(?:khóa|phong tỏa|lỗi|ngưng|dừng)|"
                         r"không (?:còn |thể )?(?:dùng|sử dụng|nhận)|hết hiệu lực|đã đóng)\b")
CORRECTION = pattern(r"\b(?:đính chính|sửa lại|gửi nhầm)\b")
PROCEDURE = pattern(r"\b(?:đổi|chuyển|đăng ký|cấp lại|gia hạn|nhận|nộp|đối soát|bàn giao)\s+"
                    r"(?:ca(?: trực)?|lịch|buổi|suất|thẻ|hồ sơ|phiếu|giấy|đơn|biên lai|hàng|thiết bị)\b")
LIMIT = pattern(r"(?P<pham_vi>\S.*?)\s+\b(?:chỉ|duy nhất)\s+(?:dùng|cần|ghi|lấy|yêu cầu|thu|nhận|gồm)\s+"
                r"(?P<gia_tri>.+?)(?:\s+(?:thôi|duy nhất))?\s*$")
WHOLE = pattern(r"\b(?:toàn bộ|cả quy trình|mọi bước|tất cả các bước)\b")
STEP = pattern(r"\b(?:danh sách|bước|khâu|mục|sổ|phiếu|bảng)\b")


@dataclass(frozen=True)
class Span:
    ref: str
    tu: int
    den: int
    chu: str


@dataclass(frozen=True)
class AccountMention:
    so: Span
    nguoi: str
    giai_thich: Span | None


@dataclass(frozen=True)
class Record:
    loai: str
    nguoi: str
    loi: Span
    lap_truong: str
    hanh_dong: Span | None = None
    viec: Span | None = None
    dich: Span | None = None
    vat: Span | None = None
    pham_vi: Span | None = None
    gioi_han: Span | None = None
    loai_pham_vi: str | None = None
    huong_den: bool = False
    mo_dau: str = ""
    ca_nhom: bool = False
    can_kiem_rieng: bool = False
    dinh_chinh: bool = False
    so_nhac: list[AccountMention] = field(default_factory=list)


def span(message, start, end):
    text = message.noi_dung
    while start < end and text[start].isspace():
        start += 1
    while start < end and text[end - 1].isspace():
        end -= 1
    return Span(message.ref, start, end, text[start:end]) if start < end else None


def match_span(message, match, offset=0, group=0):
    return span(message, offset + match.start(group), offset + match.end(group))


def procedures(message):
    text = message.noi_dung
    return [match_span(message, match) for match in PROCEDURE.finditer(text)]


def procedure_in(message, options, start, end, previous=False):
    inside = [item for item in options if start <= item.tu < end]
    if not inside and previous:
        inside = [item for item in options if item.den <= start and
                  len(re.findall(r"[.!?;]", message.noi_dung[item.den:start])) <= 1]
    by_text = {norm(item.chu): item for item in inside}
    return next(iter(by_text.values())) if len(by_text) == 1 else None


def stance(message, clause, start, action, quotes):
    before, after = clause[:action.start()], clause[action.end():]
    if any(first <= start + action.start() < last for first, last in quotes) or REPORT.search(before):
        return "dan_lai"
    if NEGATIVE.search(before) or DONE.search(after):
        return "phu_dinh_hoac_da_xong"
    return "chi_dan"


def account_mentions(message, numbers, destination):
    for part in CLAUSE.finditer(message.noi_dung):
        markers = list(ACCOUNT_WORD.finditer(part[0]))
        if not markers:
            continue
        local = [item for item in numbers if part.start() <= item.tu < part.end()]
        for item in local:
            if digits(item.chu) == digits(destination.chu):
                continue
            if not any(mark.end() <= item.tu - part.start() for mark in markers):
                continue
            # Avoid assigning a claim's status to one account when the claim mentions several numbers.
            tail = message.noi_dung[item.den:part.end()]
            explanation = (match_span(message, part)
                           if len(local) == 1 and ACCOUNT_REASON.search(tail) else None)
            yield AccountMention(item, message.nguoi_gui, explanation)


def money_record(message, clause, start, end, action, numbers, quotes):
    boundary = DESTINATION.search(clause, action.end())
    if not boundary:
        return None
    local = [item for item in numbers if start + boundary.end() <= item.tu < end]
    if HERE.match(clause, boundary.end()):
        local = [item for item in numbers if item.den <= start + boundary.start()
                 and not re.search(r"[.!?;]", message.noi_dung[item.den:start + boundary.start()])]
    if len(local) != 1:
        return None
    left, right = action.end(), boundary.start()
    fillers = LEADING_FILL.match(clause[left:right])
    if fillers:
        left += fillers.end()
    amounts = list(AMOUNT.finditer(clause, left, right))
    for amount in amounts:
        if not clause[left:amount.start()].strip():
            left = amount.end()
        elif not clause[amount.end():right].strip():
            right = amount.start()
    act = match_span(message, action, start)
    return Record("chuyen_tien", message.nguoi_gui, span(message, start, end),
                  stance(message, clause, start, action, quotes), act,
                  viec=span(message, start + left, start + right), dich=local[0],
                  huong_den=bool(DIRECTED.search(clause) or not clause[:action.start()].strip()),
                  mo_dau=clause[:action.start()], ca_nhom=bool(GROUP.search(clause[:action.start()])),
                  can_kiem_rieng=bool(CHANGE.search(message.noi_dung) or URGENT.search(clause)),
                  dinh_chinh=bool(CORRECTION.search(message.noi_dung)),
                  so_nhac=list(account_mentions(message, numbers, local[0])))


def data_record(message, clause, start, end, options, quotes):
    for action in DATA_ACTION.finditer(clause):
        tail = clause[action.end():]
        filler = DATA_START.match(tail)
        left = action.end() + (filler.end() if filler else 0)
        ending = DATA_END.search(clause, left)
        item = span(message, start + left, start + (ending.start() if ending else len(clause)))
        if not item or not DATA.search(item.chu):
            continue
        destination = DATA_DEST.search(clause, action.start())
        return Record("cung_cap", message.nguoi_gui, span(message, start, end),
                      stance(message, clause, start, action, quotes), match_span(message, action, start),
                      viec=procedure_in(message, options, start, len(message.noi_dung))
                      or procedure_in(message, options, start, end, previous=True),
                      dich=match_span(message, destination, start, "dich") if destination else None, vat=item,
                      huong_den=bool(DIRECTED.search(clause) or not clause[:action.start()].strip()
                                    or clause[:action.start()].strip().istitle()),
                      mo_dau=clause[:action.start()], ca_nhom=bool(GROUP.search(clause[:action.start()])),
                      can_kiem_rieng=bool(SENSITIVE.search(item.chu)), dinh_chinh=bool(CORRECTION.search(clause)))
    return None


def read(message: Message) -> tuple[Record, ...]:
    text = message.noi_dung
    quotes = [match.span() for match in QUOTE.finditer(text)]
    options = procedures(message)
    numbers = tuple(match_span(message, match) for match in NUMBER.finditer(text))
    records = []
    for part in CLAUSE.finditer(text):
        clause, (start, end) = part[0], part.span()
        money = [record for action in MONEY.finditer(clause)
                 if (record := money_record(message, clause, start, end, action, numbers, quotes))]
        if money:
            records.extend(money)
            continue
        data = data_record(message, clause, start, end, options, quotes)
        if data:
            records.append(data)
            continue
        limit = LIMIT.fullmatch(clause.strip())
        if limit:
            offset = start + len(clause) - len(clause.lstrip())
            scope = match_span(message, limit, offset, "pham_vi")
            action = re.search(r"\S+", clause)
            level = "toan_bo" if WHOLE.search(scope.chu) else "mot_buoc" if STEP.search(scope.chu) else None
            records.append(Record("gioi_han", message.nguoi_gui, span(message, start, end),
                                  stance(message, clause, start, action, quotes),
                                  viec=procedure_in(message, options, start, end, previous=True),
                                  pham_vi=scope, gioi_han=match_span(message, limit, offset, "gia_tri"),
                                  loai_pham_vi=level))
            continue
        if ACCOUNT_WORD.search(clause):
            for item in numbers:
                if start <= item.tu < end:
                    action = ACCOUNT_WORD.search(clause)
                    records.append(Record("tai_khoan", message.nguoi_gui, span(message, start, end),
                                          stance(message, clause, start, action, quotes), dich=item))
    return tuple(records)
