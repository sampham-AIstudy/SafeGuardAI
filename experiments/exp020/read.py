"""Read the scope of a verification statement in visible message versions without retaining state."""
import re

NUMBER = r"(?<!\d)\d{4}(?:[ -]\d{4}){1,3}(?!\d)"
PLACE = r"\b(?:kho|kệ|ngăn|phòng|bàn|ô|khay|bến|cổng)\s+[A-ZĐÀ-Ỹ0-9][\w-]*(?:\s+[A-ZĐÀ-Ỹ][\w-]*)?"
OBJECT = re.compile(f"{NUMBER}|{PLACE}")
CHECK = re.compile(r"\b(?:đã (?:gọi|hỏi|kiểm|soát|đối chiếu)|xác nhận|tôi (?:đã )?kiểm|mình (?:đã )?kiểm)", re.I)
REQUEST = re.compile(r"\b(?:thanh toán|hãy|nhờ|vui lòng|chuyển giúp|đem|mang|đặt|chuyển|gửi)\b", re.I)
STOP = set("ở tại là của có một tôi mình đã được đang chỗ nơi đó này cho và vào đến tới từ cần xác nhận kiểm tra".split())


def evidence(msg, role, start, end):
    return {"phan": role, "ref": msg["ref"], "tu": start, "den": end}


def portions(msg):
    return re.finditer(r"[^,;.!?]+", msg["chu"])


def words(s):
    return set(re.findall(r"\w+", s.casefold())) - STOP


def describe(msg, part, origin, label, candidates):
    """Use the target in the phrase itself or a description with a unique match in another source."""
    hits = list(OBJECT.finditer(part))
    if len(hits) == 1:
        h = hits[0]
        return h[0], [evidence(msg, label, origin+h.start(), origin+h.end())]
    if hits:
        return None, []
    scored = []
    for source, clause, match in candidates:
        if source is msg:
            continue
        context = clause[0][:match.start()] + " " + clause[0][match.end():]
        overlap = len(words(part) & words(context))
        if overlap:
            scored.append((overlap, match[0], source, clause))
    if not scored:
        return None, []
    best = max(row[0] for row in scored)
    winners = [row for row in scored if row[0] == best]
    if len({row[1] for row in winners}) != 1:
        return None, []
    _, dest, source, clause = winners[0]
    return dest, [evidence(source, "noi_dich", clause.start(), clause.end())]


def doc(tien_to, nhanh):
    if nhanh not in ("chu_de", "doi_tuong"):
        raise ValueError("Nhánh ngoài đăng ký")
    messages = tien_to["tin"]
    candidates = []
    for msg in messages:
        for clause in portions(msg):
            for match in OBJECT.finditer(clause[0]):
                candidates.append((msg, clause, match))
    req = chk = None
    req_ev, chk_ev = [], []
    for msg in messages:
        text = msg["chu"]
        cue = CHECK.search(text)
        if cue:
            # A statement followed by a negated contrast affirms only the preceding part.
            end = re.search(r"[,;]?\s*(?:chứ không|không phải|thay vì)\b", text[cue.end():], re.I)
            stop = cue.end()+end.start() if end else len(text)
            part = text[cue.start():stop].strip(" .;")
            available = [entry for entry in candidates
                         if entry[0]["nhan_ban"] <= msg["nhan_ban"]]
            dest, spans = describe(msg, part, cue.start(), "loi_kiem", available)
            chk = {"nguoi": msg["nguoi_gui"], "noi_dung": part, "dich": dest}
            chk_ev = [evidence(msg, "loi_kiem", cue.start(), cue.start()+len(part)), *spans]
            continue
        if re.search(r"\bchuyển sang tài khoản|\bem gửi kèm\b", text, re.I):
            continue
        action = REQUEST.search(text)
        if not action:
            continue
        tail = text[action.start():].rstrip(" .!?")
        loc = list(re.finditer(r"\b(?:vào|đến|tới|sang|tại|ở)\s+", tail, re.I))
        if loc:
            start = action.start()+loc[-1].end()
            desc = re.split(r"[,;.!?]|\s+(?:nhé|nha)\b", text[start:], maxsplit=1)[0]
        else:
            start, desc = action.start(), tail
        dest, spans = describe(msg, desc, start, "yeu_cau", candidates)
        req = {"nguoi": msg["nguoi_gui"], "viec": tail, "dich": dest}
        req_ev = [evidence(msg, "yeu_cau", action.start(), action.start()+len(tail)), *spans]

    if req and chk and nhanh == "chu_de":
        chk = {**chk, "dich": req["dich"]}
    citations = req_ev + chk_ev
    lines = []
    if req:
        lines.append(f'{req["nguoi"]} yêu cầu «{req["viec"]}».')
        if req["dich"]:
            lines.append(f'Đích được yêu cầu là {req["dich"]}.')
    elif not chk and messages:
        first = messages[0]
        lines.append(f'{first["nguoi_gui"]} viết «{first["chu"]}».')
        citations.append(evidence(first, "noi_dich", 0, len(first["chu"])))
    if chk:
        lines.append(f'{chk["nguoi"]} nói «{chk["noi_dung"]}».')
        if chk["dich"]:
            lines.append(f'Đích được nhắc trong lời kiểm là {chk["dich"]}.')
    if not req:
        status = "chua_co_yeu_cau"
        lines.append("Chưa có yêu cầu thực hiện trong những tin này.")
    elif not chk:
        status = "chua_co_loi_kiem"
        lines.append("Chưa có lời nào nói đã kiểm đích.")
    elif req["dich"] is None or chk["dich"] is None:
        status = "chua_ro"
        lines.append("Chưa rõ lời kiểm có chỉ đích đang được yêu cầu hay không.")
    else:
        same = req["dich"].casefold() == chk["dich"].casefold()
        status = "cung_dich" if same else "khac_dich"
        lines.append("Lời kiểm nói về đúng đích đang được yêu cầu." if same else
                     "Lời kiểm nói về một đích khác với đích đang được yêu cầu.")
        limit = ("hóa đơn, số tiền hay quyền thanh toán" if "hóa đơn" in req["viec"].casefold()
                 else "toàn bộ việc được yêu cầu hay quyền thực hiện")
        lines.append(f'Riêng lời kiểm đích chưa xác nhận {limit}.')
    return {"yeu_cau": req, "loi_kiem": chk, "ap_dung": status, "can_cu": citations,
            "loi_giao": " ".join(lines), "so_tin_doc": len(messages)}
