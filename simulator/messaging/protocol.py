"""Giao thức nền tảng `lab-messaging/1`: phần của tin, nhận dạng tệp, kiểm định dạng luồng xuất.

Đặc tả: docs/project/lab-messaging-protocol.md. Mô-đun này không nhập mã đã đăng ký của EXP-017.
"""

import base64
import hashlib
import unicodedata

SCHEMA = "lab-messaging/1"
PROJECTION = "chieu-v1/1"
TEXT_PART = "c1"
MAX_TEXT = 2000
MAX_FILE = 10 * 1024 * 1024          # byte mỗi tệp (đợt 1)
MAX_SESSION = 200 * 1024 * 1024      # byte riêng biệt mỗi phiên
MAX_FILES_PER_MESSAGE = 1            # đợt 1; giao thức cho phép nhiều tệp
MAX_NAME = 120
KINDS = ("mo_hoi_thoai", "tin", "sua", "thu_hoi_tin", "quyen", "kha_nang")
IMAGE_TYPES = {"image/png", "image/jpeg", "image/gif", "image/webp"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sniff(data: bytes) -> tuple[str, str]:
    """(kiểu, dạng) nhận ra từ byte đầu tệp; mọi định dạng khác là tệp thông thường."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png", "anh"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg", "anh"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif", "anh"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp", "anh"
    if data.startswith(b"%PDF-"):
        return "application/pdf", "pdf"
    return "application/octet-stream", "tep"


def clean_name(name) -> str:
    """Tên hiển thị an toàn: bỏ đường dẫn và ký tự điều khiển, giữ đuôi tệp khi phải cắt."""
    text = unicodedata.normalize("NFC", str(name or ""))
    text = text.replace("\\", "/").rsplit("/", 1)[-1]
    text = "".join(ch for ch in text if unicodedata.category(ch)[0] != "C").strip().strip(".")
    if not text:
        return "tep"
    if len(text) > MAX_NAME:
        stem, dot, ext = text.rpartition(".")
        ext = ext[:16] if dot else ""
        text = (stem if dot else text)[:MAX_NAME - len(ext) - 1].rstrip() + ("." + ext if ext else "")
    return text


def file_part(code: str, data: bytes, name) -> dict:
    kind, shape = sniff(data)
    return {"ma": code, "loai": "tep", "tai_san": sha256(data), "ten": clean_name(name), "kieu": kind,
            "dang": shape, "kich_thuoc": len(data)}


def text_part(text: str) -> dict:
    return {"ma": TEXT_PART, "loai": "chu", "noi_dung": text}


def text_of(parts: list[dict]) -> str | None:
    """Chữ người gửi viết của một phiên bản: các phần chữ theo thứ tự, nối bằng một dấu xuống dòng."""
    texts = [p["noi_dung"] for p in parts if p["loai"] == "chu"]
    return "\n".join(texts) if texts else None


def files_of(parts: list[dict]) -> list[dict]:
    return [p for p in parts if p["loai"] == "tep"]


def _part_problems(parts, where: str, assets: dict | None) -> list[str]:
    problems = []
    if not isinstance(parts, list) or not parts:
        return [f"{where}: phan phải là danh sách khác rỗng"]
    codes = set()
    texts = 0
    for part in parts:
        if not isinstance(part, dict) or part.get("loai") not in ("chu", "tep"):
            problems.append(f"{where}: phần không hợp lệ {part!r}")
            continue
        if part.get("ma") in codes:
            problems.append(f"{where}: trùng mã phần {part.get('ma')}")
        codes.add(part.get("ma"))
        if part["loai"] == "chu":
            texts += 1
            if part.get("ma") != TEXT_PART or set(part) != {"ma", "loai", "noi_dung"}:
                problems.append(f"{where}: phần chữ phải là {{ma: c1, loai, noi_dung}}")
            elif not isinstance(part["noi_dung"], str) or not part["noi_dung"].strip() or len(part["noi_dung"]) > MAX_TEXT:
                problems.append(f"{where}: chữ rỗng hoặc quá {MAX_TEXT} ký tự")
        else:
            want = {"ma", "loai", "tai_san", "ten", "kieu", "dang", "kich_thuoc"}
            if set(part) != want or not str(part.get("ma", "")).startswith("f"):
                problems.append(f"{where}: phần tệp phải có đúng {sorted(want)}, mã bắt đầu bằng f")
                continue
            if assets is not None:
                asset = assets.get(part["tai_san"])
                if asset is None:
                    problems.append(f"{where}: thiếu tài sản {part['tai_san']}")
                elif asset["kich_thuoc"] != part["kich_thuoc"] or asset["kieu"] != part["kieu"]:
                    problems.append(f"{where}: tài sản {part['tai_san']} lệch kích thước hoặc kiểu")
    if texts > 1:
        problems.append(f"{where}: tối đa một phần chữ")
    return problems


def decode_assets(stream: dict) -> tuple[dict, list[str]]:
    """Giải mã `tai_san` của tệp xuất; trả (sha256 -> byte, lỗi). Băm và kích thước phải khớp."""
    out, problems = {}, []
    for key, asset in (stream.get("tai_san") or {}).items():
        try:
            data = base64.b64decode(asset["base64"], validate=True)
        except (KeyError, ValueError, TypeError):
            problems.append(f"tai_san {key}: base64 không hợp lệ")
            continue
        if sha256(data) != key:
            problems.append(f"tai_san {key}: băm không khớp byte")
        elif len(data) != asset.get("kich_thuoc") or sniff(data)[0] != asset.get("kieu"):
            problems.append(f"tai_san {key}: kích thước hoặc kiểu không khớp byte")
        else:
            out[key] = data
    return out, problems


def validate(stream: dict) -> list[str]:
    """Lỗi định dạng của một luồng `lab-messaging/1`; rỗng nghĩa là hợp lệ."""
    problems = []
    if stream.get("schema") != SCHEMA:
        problems.append(f"schema phải là {SCHEMA}")
    if stream.get("hu_cau") is not True:
        problems.append("hu_cau phải là true (chỉ dữ liệu hư cấu)")
    end = stream.get("ket_thuc")
    if type(end) is not int or end < 1:
        problems.append("ket_thuc phải là số nguyên dương")
        end = None
    assets = {k: {"kich_thuoc": v.get("kich_thuoc"), "kieu": v.get("kieu")}
              for k, v in (stream.get("tai_san") or {}).items() if isinstance(v, dict)}
    events = stream.get("su_kien")
    if not isinstance(events, list) or not events:
        return problems + ["su_kien phải là danh sách khác rỗng"]
    opened = None
    messages: dict[str, dict] = {}
    seen_ids = set()
    last_tick = 0
    for position, event in enumerate(events):
        where = f"su_kien[{position}]"
        if not isinstance(event, dict) or event.get("loai") not in KINDS:
            problems.append(f"{where}: loai không hợp lệ")
            continue
        if event.get("id") in seen_ids or not isinstance(event.get("id"), str):
            problems.append(f"{where}: id thiếu hoặc trùng")
        seen_ids.add(event.get("id"))
        sent, given = event.get("gio_phat"), event.get("gio_giao")
        if type(sent) is not int or type(given) is not int or not 0 <= sent <= given:
            problems.append(f"{where}: cần 0 <= gio_phat <= gio_giao")
            continue
        if end is not None and given >= end:
            problems.append(f"{where}: gio_giao phải nhỏ hơn ket_thuc")
        if sent < last_tick:
            problems.append(f"{where}: gio_phat phải không giảm theo thứ tự tệp")
        last_tick = sent
        kind = event["loai"]
        if kind == "mo_hoi_thoai":
            if opened is not None:
                problems.append(f"{where}: đợt 1 chỉ có một hội thoại")
            opened = event.get("hoi_thoai")
            members = event.get("thanh_vien") or []
            if not set(event.get("bao_ve") or []) <= set(members) or not event.get("bao_ve"):
                problems.append(f"{where}: bao_ve phải là tập con khác rỗng của thanh_vien")
            continue
        if opened is None or event.get("hoi_thoai") != opened:
            problems.append(f"{where}: sự kiện trước khi mở hội thoại hoặc khác hội thoại")
            continue
        tin = event.get("tin")
        message = messages.get(tin)
        if kind == "tin":
            if message is not None and message.get("ban"):
                problems.append(f"{where}: tin {tin} đã có")
                continue
            if event.get("ban") != 1:
                problems.append(f"{where}: tin phải có ban 1")
            problems += _part_problems(event.get("phan"), where, assets if stream.get("tai_san") is not None else None)
            messages[tin] = {**(message or {}), "nguoi_gui": event.get("nguoi_gui"), "ban": 1,
                             "phan": event.get("phan") or [], "thu_hoi": False,
                             "ma": {p.get("ma") for p in event.get("phan") or [] if isinstance(p, dict)}}
        elif kind == "sua":
            if message is None or not message.get("ban"):
                problems.append(f"{where}: sửa tin {tin} chưa có")
                continue
            if message["thu_hoi"] or event.get("nguoi_gui") != message["nguoi_gui"] or event.get("ban") != message["ban"] + 1:
                problems.append(f"{where}: sửa tin đã thu hồi, khác người gửi hoặc bản không liên tiếp")
            problems += _part_problems(event.get("phan"), where, assets if stream.get("tai_san") is not None else None)
            old_files = {p["ma"]: p for p in files_of(message["phan"])}
            new_files = {p.get("ma"): p for p in event.get("phan") or [] if isinstance(p, dict) and p.get("loai") == "tep"}
            if old_files != new_files:
                problems.append(f"{where}: bản sửa chỉ được đổi phần chữ")
            if text_of(event.get("phan") or []) == text_of(message["phan"]):
                problems.append(f"{where}: bản sửa không đổi chữ")
            message.update(ban=event.get("ban"), phan=event.get("phan") or [])
            message["ma"] |= {p.get("ma") for p in event.get("phan") or [] if isinstance(p, dict)}
        elif kind == "thu_hoi_tin":
            if message is None or not message.get("ban") or message["thu_hoi"] or event.get("nguoi_gui") != message["nguoi_gui"]:
                problems.append(f"{where}: thu hồi tin không có, đã thu hồi hoặc khác người gửi")
                continue
            message["thu_hoi"] = True
        elif kind == "quyen":
            if type(event.get("doc_duoc")) is not bool or not isinstance(event.get("phan"), str):
                problems.append(f"{where}: quyen cần phan và doc_duoc")
            messages.setdefault(tin, {"ban": 0, "pending": []}).setdefault("pending", []).append((where, event.get("phan")))
        elif kind == "kha_nang" and type(event.get("cho_go")) is not bool:
            problems.append(f"{where}: kha_nang cần cho_go")
    for tin, message in messages.items():
        if not message.get("ban"):
            problems.append(f"quyền của tin {tin} không có tin")
            continue
        for where, code in message.get("pending", []):
            if code not in message["ma"] and code != TEXT_PART:
                problems.append(f"{where}: quyền cho phần {code} không có trong tin {tin}")
    return problems
