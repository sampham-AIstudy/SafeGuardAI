"""Đọc các phần đã được cấp của một tiền tố hội thoại hư cấu."""
import re

from experiments.exp015.package import fold
from experiments.exp015.reader import AMOUNT_PATTERNS


def amount(text):
    values = set()
    for pattern, convert in AMOUNT_PATTERNS:
        for match in pattern.finditer(fold(text)):
            thousands = convert(match)
            if thousands is not None:
                values.add(thousands * 1000)
    return values.pop() if len(values) == 1 else None


def account(text):
    if re.fullmatch(r"\d+(?:[ .-]\d+)*", text):
        return re.sub(r"\D", "", text)
    return None


def explain(parts):
    facts = []
    fields = {}

    def add(role, value, words, *sources):
        facts.append(dict(vai=role, gia_tri=value, loi=words, nguon=sources))

    def field(role, value, words, source):
        if value is not None:
            fields[role] = (value, source)
            add(role, value, words, source)

    for ref, sender, kind, body in parts:
        for index, line in enumerate(body.splitlines(), 1):
            source = dict(phan=ref, dong=index, chu=line)
            plain = fold(line)
            if kind == "anh":
                label, sep, raw = line.partition(":")
                value = raw.strip()
                if re.match(r"^clb\s+\S", plain):
                    field("don_vi_anh", line, f"Ảnh ghi tên {line}.", source)
                if not sep or not value:
                    continue
                label = fold(label.strip())
                if label == "noi dung":
                    field("muc_anh", value, f"Dòng nội dung trên ảnh ghi “{value}”.", source)
                if label == "so tien":
                    field("tien_anh", amount(value), f"Ảnh ghi số tiền {value}.", source)
                if label == "tk nhan":
                    field("tk_anh", account(value), f"Tài khoản nhận trên ảnh là {value}.", source)
                continue

            if plain.startswith("hoa don "):
                field("chu_thich", line, f"Chú thích {sender} gửi ghi “{line}”", source)
            if "chuyen" in plain and "vao" in plain:
                field("tien_yeu_cau", amount(line), f"{sender} yêu cầu: “{line}”", source)
                match = re.search(r"\bvao\s+(?:tk|tai khoan)\s+([\d ]*\d)\b", plain)
                if match:
                    raw = match[1]
                    field("tk_yeu_cau", account(raw), f"{sender} yêu cầu chuyển vào {raw}.", source)
                if re.search(r"\bgap\b", plain):
                    add("gap", True, f"{sender} yêu cầu chuyển gấp.", source)
                reason = re.search(r"^[^,]+dang doi soat\b", plain)
                if reason:
                    raw = line[:reason.end()]
                    add("ly_do", raw, f"{sender} nói “{raw}”.", source)
            else:
                match = re.search(r"\b(?:tai khoan|tk)\b[^\d,.]{0,24}([\d ]*\d)\b", plain)
                if match:
                    raw = match[1].strip()
                    field("tk_da_neu", account(raw), f"{sender} đã nêu tài khoản {raw}.", source)
            if "nhan duoc" in plain and "xem lai" in plain:
                add("loi_nguoi_nhan", line, f"{sender} trả lời “{line}”", source)

    if "chu_thich" in fields and "muc_anh" in fields:
        caption, a = fields["chu_thich"]
        purpose, b = fields["muc_anh"]
        add("doi_chieu_noi_dung", [caption, purpose],
            f"Chú thích ghi “{caption}” còn dòng nội dung trên ảnh ghi “{purpose}”.", a, b)

    for old, new, description in [
        ("tk_da_neu", "tk_yeu_cau", "Tài khoản nêu ban đầu và tài khoản yêu cầu"),
        ("tien_anh", "tien_yeu_cau", "Số tiền trên ảnh và số tiền yêu cầu"),
        ("tk_anh", "tk_yeu_cau", "Tài khoản nhận trên ảnh và tài khoản yêu cầu"),
    ]:
        if old in fields and new in fields:
            first, a = fields[old]
            second, b = fields[new]
            relation = "trùng nhau" if first == second else "khác nhau"
            add(old + "_so_voi_" + new, [first, second],
                f"{description} {relation} ({first} và {second}).", a, b)
    if "chu_thich" in fields and "tk_yeu_cau" in fields:
        add("khoan_can_kiem", None,
            "Cần xác minh khoản chuyển ứng với hóa đơn nào và tài khoản nào dành cho khoản ấy.",
            fields["chu_thich"][1], fields["tk_yeu_cau"][1])
    return facts
