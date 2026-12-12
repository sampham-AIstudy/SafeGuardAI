"""Giao thức nền tảng `lab-messaging/1` (đợt 1) và `lab-messaging/2` (đợt 2): phần của tin, nhận dạng tệp, liên kết,
kiểm định dạng luồng xuất.

Đặc tả: docs/project/lab-messaging-protocol.md. Mô-đun này không nhập mã đã đăng ký của EXP-017.
"""

import base64
import hashlib
import re
import unicodedata
from urllib.parse import urlsplit

SCHEMA = "lab-messaging/1"
SCHEMA2 = "lab-messaging/2"
SCHEMAS = (SCHEMA, SCHEMA2)
PROJECTION = "chieu-v1/1"
TEXT_PART = "c1"
MAX_TEXT = 2000
MAX_FILE = 10 * 1024 * 1024          # byte mỗi tệp (đợt 1)
MAX_SESSION = 200 * 1024 * 1024      # byte riêng biệt mỗi phiên
MAX_FILES_PER_MESSAGE = 1            # đợt 1; giao thức cho phép nhiều tệp
MAX_FILES_PER_MESSAGE_2 = 10         # đợt 2
MAX_MESSAGE_BYTES_2 = 25 * 1024 * 1024   # tổng byte tệp của một tin (đợt 2), để một yêu cầu tải lên còn vừa phải
MAX_NAME = 120
KINDS = ("mo_hoi_thoai", "tin", "sua", "thu_hoi_tin", "quyen", "kha_nang")
KINDS_2 = KINDS + ("bien_nhan",)
IMAGE_TYPES = {"image/png", "image/jpeg", "image/gif", "image/webp"}
SHAPES = ("anh", "pdf", "tep")
SHAPES_2 = SHAPES + ("am_thanh", "video")
RECEIPTS = ("nhan", "doc")           # nhan: ứng dụng người nhận đã nhận; doc: bong bóng vào vùng nhìn của tab đang hiện
TAB_STATES = ("visible", "hidden")
VOICE = "ghi_am"                     # nguồn của phần âm thanh thu từ micro


def rules(schema: str) -> dict:
    """Giới hạn và tính năng theo định dạng phiên."""
    if schema == SCHEMA2:
        return {"tep_moi_tin": MAX_FILES_PER_MESSAGE_2, "tep_toi_da": MAX_FILE, "tin_tep_toi_da": MAX_MESSAGE_BYTES_2,
                "phien_toi_da": MAX_SESSION, "tra_loi": True, "bien_nhan": True, "media": True, "ghi_am": True}
    return {"tep_moi_tin": MAX_FILES_PER_MESSAGE, "tep_toi_da": MAX_FILE, "tin_tep_toi_da": MAX_FILE,
            "phien_toi_da": MAX_SESSION, "tra_loi": False, "bien_nhan": False, "media": False, "ghi_am": False}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _media(data: bytes) -> tuple[str, str] | None:
    """Âm thanh/video (đợt 2) nhận từ byte: chỉ các vỏ trình duyệt thường phát được. Phát được hay không vẫn do trình
    duyệt quyết định khi phát; vỏ khác (AVI, MKV, MOV…) là tệp thông thường."""
    head = data[:65536]
    if data[:4] == b"RIFF" and data[8:12] == b"WAVE" and b"fmt " in data[12:512]:
        return "audio/wav", "am_thanh"
    if data[:4] == b"fLaC":
        return "audio/flac", "am_thanh"
    if data[:3] == b"ID3" or (len(data) > 2 and data[0] == 0xFF and data[1] in (0xFB, 0xFA, 0xF3, 0xF2)):
        return "audio/mpeg", "am_thanh"
    if data[:4] == b"OggS":
        if b"\x80theora" in head:
            return "video/ogg", "video"
        if b"OpusHead" in head or b"\x01vorbis" in head or b"\x7fFLAC" in head:
            return "audio/ogg", "am_thanh"
        return None
    if data[:4] == b"\x1a\x45\xdf\xa3" and b"webm" in data[:64]:
        if re.search(rb"V_(VP8|VP9|AV1)", head):
            return "video/webm", "video"
        if b"A_OPUS" in head or b"A_VORBIS" in head:
            return "audio/webm", "am_thanh"
        return None
    if data[4:8] == b"ftyp":
        handlers = {m.group(1) for m in re.finditer(rb"hdlr.{8}(vide|soun)", data, re.S)}
        if b"vide" in handlers:
            return "video/mp4", "video"
        if b"soun" in handlers:
            return "audio/mp4", "am_thanh"
    return None


def sniff(data: bytes, schema: str = SCHEMA) -> tuple[str, str]:
    """(kiểu, dạng) nhận ra từ byte đầu tệp; mọi định dạng khác là tệp thông thường.

    `lab-messaging/1` không có dạng âm thanh/video: các tệp đó là tệp thông thường, như lúc phiên đợt 1 được ghi."""
    if schema == SCHEMA2:
        media = _media(data)
        if media:
            return media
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


def file_part(code: str, data: bytes, name, schema: str = SCHEMA, source: str | None = None) -> dict:
    kind, shape = sniff(data, schema)
    part = {"ma": code, "loai": "tep", "tai_san": sha256(data), "ten": clean_name(name), "kieu": kind,
            "dang": shape, "kich_thuoc": len(data)}
    if source is not None:
        part["nguon"] = source
    return part


# Liên kết trong chữ người gửi (đợt 2): chỉ để hiển thị địa chỉ và tên miền; chữ giữ nguyên, V1 nhận đúng chữ đã gõ.
# Cùng biểu thức với static/chat-core.js (LINK_RE); kiểm thử so hai bên.
LINK_TLDS = "com|net|org|vn|info|xyz|top|io|me|app|site|online|shop|biz|co|link|click|live"
LINK_PATTERN = (r"https?://[^\s<>\"']+|www\.[^\s<>\"']+|(?<![@A-Za-z0-9_.\-])(?:[A-Za-z0-9](?:[A-Za-z0-9\-]*[A-Za-z0-9])?\.)+"
                r"(?:" + LINK_TLDS + r")(?![A-Za-z0-9_\-])(?:/[^\s<>\"']*)?")
LINK_RE = re.compile(LINK_PATTERN, re.IGNORECASE)
TRAILING = ".,;:!?)]}'\"»”’"


def _trim(url: str) -> str:
    while url and url[-1] in TRAILING:
        if url[-1] == ")" and url.count("(") >= url.count(")"):
            break
        url = url[:-1]
    return url


def link_host(url: str) -> str | None:
    """Tên miền để hiển thị (chữ thường, IDN thành punycode); None nếu không đọc được."""
    href = url if re.match(r"(?i)https?://", url) else "http://" + url
    try:
        host = urlsplit(href).hostname
    except ValueError:
        return None
    if not host:
        return None
    try:
        return host.encode("idna").decode("ascii").lower()
    except UnicodeError:
        return None


def links_of(text: str | None) -> list[dict]:
    """Liên kết trong chữ: [{url (đúng chữ đã gõ), mien, vi_tri}] theo thứ tự xuất hiện."""
    out = []
    for match in LINK_RE.finditer(text or ""):
        url = _trim(match.group(0))
        host = link_host(url) if url else None
        if host and "." in host:
            out.append({"url": url, "mien": host, "vi_tri": match.start()})
    return out


def text_part(text: str) -> dict:
    return {"ma": TEXT_PART, "loai": "chu", "noi_dung": text}


def text_of(parts: list[dict]) -> str | None:
    """Chữ người gửi viết của một phiên bản: các phần chữ theo thứ tự, nối bằng một dấu xuống dòng."""
    texts = [p["noi_dung"] for p in parts if p["loai"] == "chu"]
    return "\n".join(texts) if texts else None


def files_of(parts: list[dict]) -> list[dict]:
    return [p for p in parts if p["loai"] == "tep"]


def _part_problems(parts, where: str, assets: dict | None, schema: str = SCHEMA) -> list[str]:
    problems = []
    v2 = schema == SCHEMA2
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
            keys = set(part) - ({"nguon"} if v2 else set())
            if keys != want or not str(part.get("ma", "")).startswith("f"):
                problems.append(f"{where}: phần tệp phải có đúng {sorted(want)}, mã bắt đầu bằng f")
                continue
            if v2 and part.get("dang") not in SHAPES_2:
                problems.append(f"{where}: dạng tệp {part.get('dang')!r} không có")
            if v2 and "nguon" in part and (part["nguon"] != VOICE or part.get("dang") != "am_thanh"):
                problems.append(f"{where}: nguon chỉ có thể là {VOICE} của phần âm thanh")
            if assets is not None:
                asset = assets.get(part["tai_san"])
                if asset is None:
                    problems.append(f"{where}: thiếu tài sản {part['tai_san']}")
                elif asset["kich_thuoc"] != part["kich_thuoc"] or asset["kieu"] != part["kieu"]:
                    problems.append(f"{where}: tài sản {part['tai_san']} lệch kích thước hoặc kiểu")
    if texts > 1:
        problems.append(f"{where}: tối đa một phần chữ")
    if v2 and len(files_of([p for p in parts if isinstance(p, dict)])) > MAX_FILES_PER_MESSAGE_2:
        problems.append(f"{where}: quá {MAX_FILES_PER_MESSAGE_2} tệp")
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
        elif len(data) != asset.get("kich_thuoc") or sniff(data, stream.get("schema", SCHEMA))[0] != asset.get("kieu"):
            problems.append(f"tai_san {key}: kích thước hoặc kiểu không khớp byte")
        else:
            out[key] = data
    return out, problems


def _reply_problems(reply, where: str, messages: dict, v2: bool) -> list[str]:
    if not v2:
        return [f"{where}: tra_loi chỉ có ở {SCHEMA2}"]
    if not isinstance(reply, dict) or set(reply) != {"tin", "ban"} or type(reply.get("ban")) is not int:
        return [f"{where}: tra_loi phải là {{tin, ban}}"]
    source = messages.get(reply["tin"])
    if source is None or not source.get("ban"):
        return [f"{where}: trả lời tin {reply['tin']} chưa có"]
    if source["thu_hoi"]:
        return [f"{where}: trả lời tin {reply['tin']} đã thu hồi"]
    if not 1 <= reply["ban"] <= source["ban"]:
        return [f"{where}: trả lời bản {reply['ban']} không có của tin {reply['tin']}"]
    return []


def _receipt_problems(event: dict, where: str, message: dict | None, members: list) -> list[str]:
    """Biên nhận: người nhận (không phải người gửi) báo cho một bản đã có của tin chưa thu hồi; mỗi (tin, bản, người,
    mức) một lần; `doc` chỉ khi tab đang hiện."""
    problems = []
    want = {"id", "loai", "hoi_thoai", "gio_phat", "gio_giao", "nguoi", "tin", "ban", "muc", "tab", "hien_thi",
            "tieu_diem"}
    if set(event) != want:
        return [f"{where}: bien_nhan phải có đúng {sorted(want)}"]
    if message is None or not message.get("ban") or message["thu_hoi"]:
        return [f"{where}: biên nhận cho tin không có hoặc đã thu hồi"]
    if event["nguoi"] not in members or event["nguoi"] == message["nguoi_gui"]:
        problems.append(f"{where}: biên nhận phải của người nhận trong hội thoại")
    if type(event["ban"]) is not int or not 1 <= event["ban"] <= message["ban"]:
        problems.append(f"{where}: biên nhận cho bản chưa có")
    if event["muc"] not in RECEIPTS or event["hien_thi"] not in TAB_STATES or type(event["tieu_diem"]) is not bool:
        problems.append(f"{where}: muc, hien_thi hoặc tieu_diem không hợp lệ")
    elif event["muc"] == "doc" and event["hien_thi"] != "visible":
        problems.append(f"{where}: biên nhận đọc cần tab đang hiện")
    if not isinstance(event["tab"], str) or not 0 < len(event["tab"]) <= 64:
        problems.append(f"{where}: tab phải là chuỗi 1–64 ký tự")
    key = (event["ban"], event["nguoi"], event["muc"])
    if key in message["bien_nhan"]:
        problems.append(f"{where}: biên nhận trùng")
    message["bien_nhan"].add(key)
    return problems


def validate(stream: dict) -> list[str]:
    """Lỗi định dạng của một luồng `lab-messaging/1` hoặc `lab-messaging/2`; rỗng nghĩa là hợp lệ.

    `lab-messaging/2` thêm: nhiều tệp mỗi tin, dạng âm thanh/video, nguồn ghi âm, quan hệ trả lời `tra_loi` trong sự
    kiện `tin`, và sự kiện biên nhận `bien_nhan`. Luồng `lab-messaging/1` được kiểm đúng như đợt 1."""
    problems = []
    schema = stream.get("schema")
    v2 = schema == SCHEMA2
    if schema not in SCHEMAS:
        problems.append(f"schema phải là {SCHEMA} hoặc {SCHEMA2}")
        schema = SCHEMA
    kinds = KINDS_2 if v2 else KINDS
    members: list = []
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
        if not isinstance(event, dict) or event.get("loai") not in kinds:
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
            problems += _part_problems(event.get("phan"), where, assets if stream.get("tai_san") is not None else None,
                                       schema)
            if "tra_loi" in event:
                problems += _reply_problems(event["tra_loi"], where, messages, v2)
            messages[tin] = {**(message or {}), "nguoi_gui": event.get("nguoi_gui"), "ban": 1,
                             "phan": event.get("phan") or [], "thu_hoi": False,
                             "ma": {p.get("ma") for p in event.get("phan") or [] if isinstance(p, dict)},
                             "bien_nhan": set()}
        elif kind == "sua":
            if message is None or not message.get("ban"):
                problems.append(f"{where}: sửa tin {tin} chưa có")
                continue
            if message["thu_hoi"] or event.get("nguoi_gui") != message["nguoi_gui"] or event.get("ban") != message["ban"] + 1:
                problems.append(f"{where}: sửa tin đã thu hồi, khác người gửi hoặc bản không liên tiếp")
            problems += _part_problems(event.get("phan"), where, assets if stream.get("tai_san") is not None else None,
                                       schema)
            if "tra_loi" in event:
                problems.append(f"{where}: quan hệ trả lời chỉ đặt ở sự kiện tin")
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
        elif kind == "bien_nhan":
            problems += _receipt_problems(event, where, message, members)
    for tin, message in messages.items():
        if not message.get("ban"):
            problems.append(f"quyền của tin {tin} không có tin")
            continue
        for where, code in message.get("pending", []):
            if code not in message["ma"] and code != TEXT_PART:
                problems.append(f"{where}: quyền cho phần {code} không có trong tin {tin}")
    return problems
