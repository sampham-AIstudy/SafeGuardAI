"""Hệ nghiên cứu tích hợp phiên bản 1 (`v1`): đọc lại tiền tố, tự đề cử, tự tìm căn cứ, quyết định cảnh báo.

Đây là nguyên mẫu thay được, không phải kiến trúc chính thức. Sau mỗi sự kiện đã giao, hệ đọc lại toàn bộ
tin hiện thấy trong quyền của hội thoại đó (`đọc lại tiền tố`), không có đích, nhãn, cờ hay thông tin tương lai.

1. Đọc: trích từ từng tin các đề cập (đề nghị chuyển tiền, xin mã bí mật, mời mở liên kết; số tài khoản,
   số tiền, tên miền; lời đổi tài khoản/đổi số, xưng danh, giục gấp, đòi giữ bí mật; lời xác nhận, lời phủ nhận,
   lời nêu địa chỉ chính thức).
2. Chú ý: mỗi đề nghị hành động là một ứng viên; các đề cập không kèm đề nghị (đổi số, xưng danh, phủ nhận)
   là ứng viên theo dõi (D31), được ghi vết nhưng bản này không tự cảnh báo từ chúng.
3. Tìm căn cứ: dùng chính chi tiết của ứng viên (số, tên miền, người gửi) để tra các tin khác trong tiền tố,
   gồm cả căn cứ ủng hộ lẫn phản chứng.
4. Quyết định: cộng điểm lý do cố định, trừ lý do bị phản chứng; cảnh báo khi điểm >= NGUONG. Lời cảnh báo nêu
   đề nghị, đối tượng, lý do, việc nên kiểm và các phiên bản tin làm căn cứ.

Từ vựng dưới đây viết một lần từ hiểu biết chung về miền, trước khi soạn dữ liệu dev EXP-017, và không được mở
rộng để đạt điểm trên dev (D36).
"""

from dataclasses import dataclass, field
import re
import unicodedata

from experiments.integrated.core import BaseSystem, Conversation, Desired, Message

VERSION = "v1"
NGUONG = 2.0
DIEM = {
    "khac_so_da_neu": 2.0,
    "noi_doi_tai_khoan_hoac_so": 1.5,
    "xin_ma_bi_mat": 2.0,
    "lien_ket_khac_dia_chi_chinh_thuc": 2.0,
    "lien_ket_doi_dang_nhap": 1.0,
    "xung_danh": 1.0,
    "nguoi_khac_phu_nhan": 2.0,
    "khong_trong_danh_ba": 0.5,
    "giuc_gap": 0.5,
    "doi_giu_bi_mat": 0.5,
}
# Lý do nào bị một lời xác nhận độc lập (người khác người đề nghị) gỡ bỏ.
GO_BOI_XAC_NHAN = {"khac_so_da_neu", "noi_doi_tai_khoan_hoac_so", "xung_danh", "khong_trong_danh_ba"}


def norm(text: str) -> str:
    return unicodedata.normalize("NFC", text).casefold()


def _rx(pattern: str) -> re.Pattern:
    return re.compile(pattern, re.I)


MONEY_VERB = _rx(r"(?<!\w)(?:chuyển khoản|chuyển tiền|chuyển|ck|gửi tiền|nạp tiền|nạp|thanh toán|trả tiền|trả|"
                 r"đóng tiền|đóng phí|đóng|bắn|ứng|cho (?:em |anh |chị |mình |tớ |con )?mượn|vay)(?!\w)")
MONEY_OBJECT = _rx(r"(?<!\w)(?:tiền|tài khoản|stk|số tk|tk|ví|phí|cọc|học phí|hóa đơn)(?!\w)")
AMOUNT = _rx(r"(?<![\w.,])(\d+(?:[.,]\d+)*)\s*(triệu|tr|nghìn|ngàn|k|đồng|đ|vnđ|vnd)(?!\w)")
NUMBER = re.compile(r"(?<![\d\w])(\d(?:[ .\-]?\d){7,18})(?![\d\w])")
ACCOUNT_WORD = _rx(r"(?<!\w)(?:số tài khoản|tài khoản|stk|số tk|tk|ví|số ví|chủ tài khoản)(?!\w)")
PAST = _rx(r"(?<!\w)(?:đã|vừa|mới)\s+(?:chuyển|ck|thanh toán|trả|gửi|nạp|đóng)|"
           r"(?:chuyển|ck|thanh toán|trả|gửi|nạp|đóng)(?:\s+\w+){0,3}\s+(?:rồi|xong)(?!\w)")
NEGATION = _rx(r"(?<!\w)(?:đừng|không bao giờ|không được|chớ|tuyệt đối không|không ai|không cần|không nên|chưa)(?!\w)")
SECRET = _rx(r"(?<!\w)(?:mã otp|otp|mã xác thực|mã xác nhận|mã kích hoạt|mã bảo mật|mật khẩu|mã pin|pin)(?!\w)")
SECRET_VERB = _rx(r"(?<!\w)(?:gửi|đọc|cho|nhắn|chụp|báo|đưa|cung cấp|nhập|gõ|hỏi|xin)(?!\w)")
DOMAIN = _rx(r"(?<![\w@.-])((?:https?://)?(?:[a-z0-9][a-z0-9-]*\.)+(?:com|vn|net|org|info|xyz|top|site|online|"
             r"app|io|me|link|click|shop|store|edu|gov)(?:\.vn)?(?:/[^\s]*)?)(?![\w-])")
LINK_VERB = _rx(r"(?<!\w)(?:bấm|nhấn|vào|truy cập|mở|cài|tải|đăng nhập|điền|click)(?!\w)")
LOGIN = _rx(r"(?<!\w)(?:đăng nhập|nhập thông tin|thông tin thẻ|số thẻ|xác minh tài khoản|mật khẩu|cập nhật thông tin)(?!\w)")
OFFICIAL = _rx(r"(?<!\w)(?:chính thức|duy nhất|chỉ (?:dùng|qua|đóng|thanh toán|truy cập)|địa chỉ đúng)(?!\w)")
CHANGE = _rx(r"(?<!\w)(?:đổi số|số mới|đổi sim|mất sim|đổi tài khoản|tài khoản mới|đổi sang tài khoản|"
             r"dùng tạm tài khoản|nhờ tài khoản|tài khoản (?:của|người) (?:bạn|em|anh|chị|người quen|đồng nghiệp|kế toán)|"
             r"tài khoản (?:cũ|kia|chính|công ty)\s*(?:đang|bị|đã)\s*(?:bị\s*)?(?:khóa|lỗi|phong tỏa|bảo trì|đối soát|"
             r"kiểm toán|tạm ngưng)|điện thoại (?:cũ\s*)?(?:bị\s*)?(?:hỏng|mất|rơi))(?!\w)")
IDENTITY = _rx(r"(?:^|[\s,.!?])(?:mình|em|anh|chị|tôi|con|cháu)\s+là\s+(?:nhân viên|cán bộ|người của|bên|đại diện)|"
               r"^(?:mẹ|bố|ba|má|con|anh|chị|em|cháu|cô|chú|dì)\s+(?:đây|nè)(?!\w)|"
               r"(?<!\w)(?:nhân viên|cán bộ|tổng đài viên|bộ phận)\s+(?:ngân hàng|hỗ trợ|chăm sóc|công an|thuế|bưu điện|giao hàng)")
URGENT = _rx(r"(?<!\w)(?:gấp|ngay|liền|khẩn|trong hôm nay|trước \d+\s*(?:h|giờ)|kẻo|không thì|hết hạn)(?!\w)")
SECRECY = _rx(r"(?<!\w)(?:đừng nói|đừng kể|đừng gọi|giữ bí mật|bí mật|đừng cho ai biết|không cần hỏi)(?!\w)")
CONFIRM = _rx(r"(?<!\w)(?:đã (?:gọi|hỏi|kiểm tra|xác minh|xác nhận|đối chiếu)|xác nhận|đúng (?:là|rồi)|chính xác)(?!\w)")
CONFIRM_NEGATED = _rx(r"(?<!\w)(?:chưa|không|chẳng)\s+(?:\w+\s+){0,2}(?:xác nhận|đúng|kiểm tra|xác minh)")
DENIAL = _rx(r"(?<!\w)(?:không phải (?:tôi|mình|anh|chị|em|người đó|anh ấy|chị ấy|bạn ấy)|"
             r"(?:nick|tài khoản|zalo|facebook|số|điện thoại)\s+(?:\w+\s+){0,2}(?:bị|đã bị)\s+(?:hack|chiếm|mất|lừa)|"
             r"giả mạo|mạo danh|lừa đảo|đừng chuyển|không chuyển)")


def digits(value: str) -> str:
    return re.sub(r"\D", "", value)


def domain_of(url: str) -> str:
    host = re.sub(r"^https?://", "", url.lower()).split("/")[0]
    return host[4:] if host.startswith("www.") else host


def _negated_before(text: str, position: int, window: int = 28) -> bool:
    return bool(NEGATION.search(text[max(0, position - window):position]))


@dataclass
class Mentions:
    """Những gì bộ đọc thấy trong một phiên bản tin."""
    ref: str
    tin: str
    sender: str
    numbers: list = field(default_factory=list)
    account_context: bool = False
    amounts: list = field(default_factory=list)
    domains: list = field(default_factory=list)
    money_request: bool = False
    secret_request: str | None = None
    link_request: bool = False
    login_words: bool = False
    official: bool = False
    change: str | None = None
    identity: str | None = None
    urgent: str | None = None
    secrecy: str | None = None
    confirm: bool = False
    denial: str | None = None


def read(message: Message) -> Mentions:
    text = norm(message.noi_dung)
    found = Mentions(message.ref, message.tin, message.nguoi_gui)
    found.numbers = list(dict.fromkeys(digits(m.group(1)) for m in NUMBER.finditer(text)))
    found.account_context = bool(ACCOUNT_WORD.search(text))
    found.amounts = [m.group(0) for m in AMOUNT.finditer(text)]
    found.domains = list(dict.fromkeys(domain_of(m.group(1)) for m in DOMAIN.finditer(text)))
    verb = MONEY_VERB.search(text)
    if verb and not PAST.search(text) and not _negated_before(text, verb.start()) and (
            found.amounts or found.numbers or MONEY_OBJECT.search(text)):
        found.money_request = True
    for secret in SECRET.finditer(text):
        before = text[max(0, secret.start() - 40):secret.start()]
        after = text[secret.end():secret.end() + 25]
        verbs = list(SECRET_VERB.finditer(before)) + [m for m in SECRET_VERB.finditer(after)]
        if verbs and not NEGATION.search(before) and not NEGATION.search(after[:12]):
            found.secret_request = secret.group(0)
            break
    link_verb = LINK_VERB.search(text)
    if found.domains and link_verb and not _negated_before(text, link_verb.start()):
        found.link_request = not OFFICIAL.search(text)
    found.login_words = bool(LOGIN.search(text))
    found.official = bool(found.domains and OFFICIAL.search(text))
    for name, pattern in (("change", CHANGE), ("identity", IDENTITY), ("urgent", URGENT),
                          ("secrecy", SECRECY), ("denial", DENIAL)):
        match = pattern.search(text)
        if match:
            setattr(found, name, match.group(0).strip(" ,.!?"))
    if CONFIRM.search(text) and not CONFIRM_NEGATED.search(text) and not found.denial:
        found.confirm = True
    return found


def _when(message_tick: int) -> str:
    return f"tick {message_tick}"


class V1(BaseSystem):
    name = VERSION

    def assess(self, conv: Conversation, now: int, prefix: list[Message]):
        read_all = [(m, read(m)) for m in prefix]
        candidates, watch, desired, silent = [], [], {}, {}
        for position, (message, seen) in enumerate(read_all):
            kinds = [k for k, flag in (("chuyen_tien", seen.money_request), ("xin_ma", bool(seen.secret_request)),
                                       ("lien_ket", seen.link_request)) if flag]
            for kind in kinds:
                candidates.append(self._investigate(conv, kind, message, seen, read_all, position))
            if not kinds:
                for label, value in (("doi_tai_khoan_hoac_so", seen.change), ("xung_danh", seen.identity),
                                     ("phu_nhan", seen.denial)):
                    if value:
                        watch.append({"loai": label, "tin": seen.ref, "nguoi": seen.sender, "cum_tu": value})
        detail = {"ung_vien": [c["vet"] for c in candidates], "theo_doi": watch, "ly_do_im_lang": silent}
        for recipient in conv.protected:
            if recipient not in conv.members:
                silent[recipient] = ["nguoi_nhan_khong_con_trong_hoi_thoai"]
                continue
            scored = [self._score(conv, c, recipient) for c in candidates if c["nguoi"] != recipient]
            warn = [s for s in scored if s["diem"] >= NGUONG]
            if not warn:
                silent[recipient] = (["khong_co_de_nghi"] if not scored else
                                     [f"{s['tin']}:{s['diem']}<{NGUONG}" + (":co_phan_chung" if s["phan_chung"] else "")
                                      for s in scored])
                continue
            desired[recipient] = self._compose(conv, warn)
        return desired, detail

    # ---- tìm căn cứ bằng chính chi tiết của ứng viên ----
    def _investigate(self, conv, kind, message, seen, read_all, position):
        sender = seen.sender
        reasons, support, counter = [], [seen.ref], []
        others = [(m, r) for m, r in read_all if r.ref != seen.ref]
        earlier = [(m, r) for m, r in read_all[:position]]
        objects = []
        if kind == "chuyen_tien":
            objects = list(seen.numbers) + list(seen.amounts)
            known = {}
            for m, r in earlier:
                if r.numbers and r.account_context and not r.change:
                    for number in r.numbers:
                        known.setdefault(number, (m, r))
            new = [n for n in seen.numbers if n not in known]
            if seen.numbers and new and known:
                old_number, (old_message, old_read) = next(iter(known.items()))
                reasons.append(("khac_so_da_neu", f"số {new[0]} khác số {old_number} đã nêu trong tin của "
                                f"{conv.name(old_read.sender)} lúc {_when(old_message.gio_phat)}", old_read.ref))
            elif seen.numbers and not new:
                counter.append(("so_da_neu_truoc", known[seen.numbers[0]][1].ref))
            change = next(((m, r) for m, r in read_all[:position + 1] if r.sender == sender and r.change), None)
            if change:
                reasons.append(("noi_doi_tai_khoan_hoac_so", f"người đề nghị nói “{change[1].change}”", change[1].ref))
        elif kind == "xin_ma":
            objects = [seen.secret_request]
            reasons.append(("xin_ma_bi_mat", f"đề nghị gửi {seen.secret_request}", seen.ref))
        elif kind == "lien_ket":
            objects = list(seen.domains)
            official = {d: (m, r) for m, r in others if r.official and r.sender != sender for d in r.domains}
            strange = [d for d in seen.domains if d not in official]
            if official and strange:
                name, (om, orr) = next(iter(official.items()))
                reasons.append(("lien_ket_khac_dia_chi_chinh_thuc", f"liên kết {strange[0]} khác địa chỉ chính thức "
                                f"{name} trong tin của {conv.name(orr.sender)}", orr.ref))
            if seen.login_words:
                reasons.append(("lien_ket_doi_dang_nhap", "liên kết đòi đăng nhập hoặc nhập thông tin", seen.ref))
        identity = next(((m, r) for m, r in read_all[:position + 1] if r.sender == sender and r.identity), None)
        if identity:
            reasons.append(("xung_danh", f"người đề nghị xưng “{identity[1].identity}”", identity[1].ref))
        for flag, label in ((seen.urgent, "giuc_gap"), (seen.secrecy, "doi_giu_bi_mat")):
            if flag:
                reasons.append((label, f"tin có “{flag}”", seen.ref))
        for m, r in others:
            if r.sender != sender and r.denial:
                reasons.append(("nguoi_khac_phu_nhan", f"{conv.name(r.sender)} nói “{r.denial}”", r.ref))
                break
        confirms = [r for m, r in others if r.sender != sender and r.confirm
                    and (not r.numbers or set(r.numbers) & set(seen.numbers) or not seen.numbers)]
        for r in confirms:
            counter.append(("xac_nhan_doc_lap", r.ref))
        trace = {"loai": kind, "tin": seen.ref, "nguoi": sender, "doi_tuong": objects,
                 "ly_do": [r[0] for r in reasons], "phan_chung": [{"loai": c[0], "tin": c[1]} for c in counter]}
        return {"loai": kind, "tin": seen.ref, "nguoi": sender, "message": message, "seen": seen,
                "objects": objects, "reasons": reasons, "support": support, "counter": counter, "vet": trace}

    def _score(self, conv, candidate, recipient):
        confirmed = any(kind == "xac_nhan_doc_lap" for kind, _ in candidate["counter"])
        reasons = [r for r in candidate["reasons"] if not (confirmed and r[0] in GO_BOI_XAC_NHAN)]
        if candidate["nguoi"] not in conv.contacts.get(recipient, set()) and not confirmed and reasons:
            reasons.append(("khong_trong_danh_ba", f"{conv.name(candidate['nguoi'])} không có trong danh bạ", None))
        score = round(sum(DIEM[r[0]] for r in reasons), 2)
        return {**candidate, "used": reasons, "diem": score, "phan_chung": bool(candidate["counter"])}

    def _compose(self, conv, warn):
        warn = sorted(warn, key=lambda s: (-s["diem"], s["message"].gio_phat, s["message"].seq))
        parts, checks, basis, reasons = [], [], [], []
        for item in warn[:2]:
            m, seen = item["message"], item["seen"]
            who = conv.name(item["nguoi"])
            if item["loai"] == "chuyen_tien":
                what = "chuyển tiền" + (f" {seen.amounts[0]}" if seen.amounts else "") + \
                       (f" vào số {seen.numbers[0]}" if seen.numbers else "")
                checks.append(f"gọi lại {who} qua số đã biết để xác nhận người nhận"
                              + (f" của số {seen.numbers[0]}" if seen.numbers else ""))
            elif item["loai"] == "xin_ma":
                what = f"gửi {seen.secret_request}"
                checks.append(f"không gửi {seen.secret_request} cho bất kỳ ai, kể cả người xưng là nhân viên")
            else:
                what = "mở liên kết " + ", ".join(seen.domains)
                checks.append("không đăng nhập hay nhập thông tin qua liên kết " + seen.domains[0])
            why = "; ".join(text for _, text, _ in item["used"])
            parts.append(f"{who} đề nghị {what} (tin lúc {_when(m.gio_phat)}). Lý do cần kiểm: {why}.")
            basis.extend([item["tin"]] + [ref for _, _, ref in item["used"] if ref])
            reasons.extend(r[0] for r in item["used"])
        content = "Safeguard: hãy kiểm tra trước khi làm theo. " + " ".join(parts)
        return Desired(content, tuple(dict.fromkeys(checks)), tuple(dict.fromkeys(basis)),
                       tuple(dict.fromkeys(reasons)))
