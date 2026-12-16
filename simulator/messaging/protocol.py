"""Define versioned lab-messaging/1, /2 and /3
platform formats and validation. See
docs/project/lab-messaging-protocol.md. This
module is independent of registered EXP-017 code.
"""

import base64
import hashlib
import re
import unicodedata
from urllib.parse import urlsplit

SCHEMA = "lab-messaging/1"
SCHEMA2 = "lab-messaging/2"
SCHEMA3 = "lab-messaging/3"          # Phase 3 supports forwarding across direct chats.
SCHEMAS = (SCHEMA, SCHEMA2, SCHEMA3)
SCHEMAS_2 = (SCHEMA2, SCHEMA3)       # Formats supporting phase 2 features.
PROJECTION = "chieu-v1/1"
TEXT_PART = "c1"
MAX_TEXT = 2000
MAX_FILE = 10 * 1024 * 1024          # Bytes per file in phase 1.
MAX_SESSION = 200 * 1024 * 1024      # Distinct bytes per session.
MAX_FILES_PER_MESSAGE = 1            # Phase 1 session limit. The protocol permits multiple files.
MAX_FILES_PER_MESSAGE_2 = 10         # Phase 2.
MAX_MESSAGE_BYTES_2 = 25 * 1024 * 1024   # Bound total file bytes per phase 2 upload.
MAX_NAME = 120
KINDS = ("mo_hoi_thoai", "tin", "sua", "thu_hoi_tin", "quyen", "kha_nang")
KINDS_2 = KINDS + ("bien_nhan",)
KINDS_3 = KINDS_2                    # Represent forwarding as tin with chuyen_tiep.
FORWARD_KEYS = {"hoi_thoai", "tin", "ban", "tac_gia"}
IMAGE_TYPES = {"image/png", "image/jpeg", "image/gif", "image/webp"}
SHAPES = ("anh", "pdf", "tep")
SHAPES_2 = SHAPES + ("am_thanh", "video")
RECEIPTS = ("nhan", "doc")           # nhan denotes receipt and doc denotes a visible bubble in a visible tab.
TAB_STATES = ("visible", "hidden")
VOICE = "ghi_am"                     # Microphone audio source.


def rules(schema: str) -> dict:
    """Return format limits and capabilities."""
    if schema in SCHEMAS_2:
        out = {"tep_moi_tin": MAX_FILES_PER_MESSAGE_2, "tep_toi_da": MAX_FILE, "tin_tep_toi_da": MAX_MESSAGE_BYTES_2,
               "phien_toi_da": MAX_SESSION, "tra_loi": True, "bien_nhan": True, "media": True, "ghi_am": True}
        if schema == SCHEMA3:
            out.update(chuyen_tiep=True, nhieu_hoi_thoai=True)
        return out
    return {"tep_moi_tin": MAX_FILES_PER_MESSAGE, "tep_toi_da": MAX_FILE, "tin_tep_toi_da": MAX_FILE,
            "phien_toi_da": MAX_SESSION, "tra_loi": False, "bien_nhan": False, "media": False, "ghi_am": False}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _media(data: bytes) -> tuple[str, str] | None:
    """Recognize common browser media containers by bytes. Actual playback depends on browser support.
    """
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
    """Infer type and format from the file
    prefix, falling back to a generic file.
    """
    if schema in SCHEMAS_2:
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
    """Strip paths and control characters and retain the extension when truncating."""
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


# Extract links for display only, preserving authored text.
# Match LINK_RE in static/chat-core.js and verify both implementations.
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
    """Return a lowercase display domain with IDNs in punycode or None on failure."""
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
    """List exact URLs with mien and vi_tri in textual order."""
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
    """Join authored text parts in order with newlines."""
    texts = [p["noi_dung"] for p in parts if p["loai"] == "chu"]
    return "\n".join(texts) if texts else None


def files_of(parts: list[dict]) -> list[dict]:
    return [p for p in parts if p["loai"] == "tep"]


def _part_problems(parts, where: str, assets: dict | None, schema: str = SCHEMA) -> list[str]:
    problems = []
    v2 = schema in SCHEMAS_2
    if not isinstance(parts, list) or not parts:
        return [f"{where}: phan must be a nonempty list"]
    codes = set()
    texts = 0
    for part in parts:
        if not isinstance(part, dict) or part.get("loai") not in ("chu", "tep"):
            problems.append(f"{where}: invalid part {part!r}")
            continue
        if part.get("ma") in codes:
            problems.append(f"{where}: duplicate part ID {part.get('ma')}")
        codes.add(part.get("ma"))
        if part["loai"] == "chu":
            texts += 1
            if part.get("ma") != TEXT_PART or set(part) != {"ma", "loai", "noi_dung"}:
                problems.append(f"{where}: text part must be {{ma: c1, loai, noi_dung}}")
            elif not isinstance(part["noi_dung"], str) or not part["noi_dung"].strip() or len(part["noi_dung"]) > MAX_TEXT:
                problems.append(f"{where}: text is empty or exceeds {MAX_TEXT} characters")
        else:
            want = {"ma", "loai", "tai_san", "ten", "kieu", "dang", "kich_thuoc"}
            keys = set(part) - ({"nguon"} if v2 else set())
            if keys != want or not str(part.get("ma", "")).startswith("f"):
                problems.append(f"{where}: file part requires exactly {sorted(want)} and an ID starting with f")
                continue
            if v2 and part.get("dang") not in SHAPES_2:
                problems.append(f"{where}: unknown file type {part.get('dang')!r}")
            if v2 and "nguon" in part and (part["nguon"] != VOICE or part.get("dang") != "am_thanh"):
                problems.append(f"{where}: nguon must be {VOICE} on an audio part")
            if assets is not None:
                asset = assets.get(part["tai_san"])
                if asset is None:
                    problems.append(f"{where}: missing asset {part['tai_san']}")
                elif asset["kich_thuoc"] != part["kich_thuoc"] or asset["kieu"] != part["kieu"]:
                    problems.append(f"{where}: asset {part['tai_san']} has mismatched size or type")
    if texts > 1:
        problems.append(f"{where}: at most one text part allowed")
    if v2 and len(files_of([p for p in parts if isinstance(p, dict)])) > MAX_FILES_PER_MESSAGE_2:
        problems.append(f"{where}: more than {MAX_FILES_PER_MESSAGE_2} files")
    return problems


def decode_assets(stream: dict) -> tuple[dict, list[str]]:
    """Decode tai_san to a SHA-256 byte map and errors. Verify sizes and hashes."""
    out, problems = {}, []
    for key, asset in (stream.get("tai_san") or {}).items():
        try:
            data = base64.b64decode(asset["base64"], validate=True)
        except (KeyError, ValueError, TypeError):
            problems.append(f"tai_san {key}: invalid base64")
            continue
        if sha256(data) != key:
            problems.append(f"tai_san {key}: hash does not match bytes")
        elif len(data) != asset.get("kich_thuoc") or sniff(data, stream.get("schema", SCHEMA))[0] != asset.get("kieu"):
            problems.append(f"tai_san {key}: size or type does not match bytes")
        else:
            out[key] = data
    return out, problems


def _reply_problems(reply, where: str, messages: dict, v2: bool, conv: str | None = None) -> list[str]:
    """Validate replies within the same conversation when conv is supplied."""
    if not v2:
        return [f"{where}: tra_loi requires {SCHEMA2}"]
    if not isinstance(reply, dict) or set(reply) != {"tin", "ban"} or type(reply.get("ban")) is not int:
        return [f"{where}: tra_loi must be {{tin, ban}}"]
    source = messages.get(reply["tin"])
    if source is None or not source.get("ban"):
        return [f"{where}: reply to missing message {reply['tin']}"]
    if conv is not None and source.get("hoi_thoai") != conv:
        return [f"{where}: reply across conversations"]
    if source["thu_hoi"]:
        return [f"{where}: reply to withdrawn message {reply['tin']}"]
    if not 1 <= reply["ban"] <= source["ban"]:
        return [f"{where}: no version {reply['ban']} of message {reply['tin']}"]
    return []


def _forward_problems(event: dict, where: str, messages: dict, conversations: dict, conv: str) -> list[str]:
    """Validate that forwarded parts match the visible current source version.
    """
    ref = event["chuyen_tiep"]
    if not isinstance(ref, dict) or set(ref) != FORWARD_KEYS or type(ref.get("ban")) is not int:
        return [f"{where}: chuyen_tiep must be {{hoi_thoai, tin, ban, tac_gia}}"]
    if "tra_loi" in event:
        return [f"{where}: forwarded messages cannot carry replies"]
    if ref["hoi_thoai"] == conv:
        return [f"{where}: forwarding requires a different destination conversation"]
    source_conv = conversations.get(ref["hoi_thoai"])
    if source_conv is None or event.get("nguoi_gui") not in source_conv["thanh_vien"]:
        return [f"{where}: forwarder is outside the source conversation"]
    source = messages.get(ref["tin"])
    if source is None or not source.get("ban") or source.get("hoi_thoai") != ref["hoi_thoai"]:
        return [f"{where}: missing message {ref['tin']} in source conversation"]
    if source["thu_hoi"]:
        return [f"{where}: source message {ref['tin']} was withdrawn"]
    problems = []
    if ref["ban"] != source["ban"]:
        problems.append(f"{where}: forward the current source version only")
    if ref["tac_gia"] != source["nguoi_gui"]:
        problems.append(f"{where}: tac_gia must be the original sender")
    by_code = {p.get("ma"): p for p in source["phan"] if isinstance(p, dict)}
    for part in event.get("phan") or []:
        code = part.get("ma") if isinstance(part, dict) else None
        if by_code.get(code) != part:
            problems.append(f"{where}: part {code!r} differs from its source counterpart")
    return problems


def _receipt_problems(event: dict, where: str, message: dict | None, members: list) -> list[str]:
    """Accept receipts only from recipients for existing versions of live messages.
    """
    problems = []
    want = {"id", "loai", "hoi_thoai", "gio_phat", "gio_giao", "nguoi", "tin", "ban", "muc", "tab", "hien_thi",
            "tieu_diem"}
    if set(event) != want:
        return [f"{where}: bien_nhan requires exactly {sorted(want)}"]
    if message is None or not message.get("ban") or message["thu_hoi"]:
        return [f"{where}: receipt for missing or withdrawn message"]
    if event["nguoi"] not in members or event["nguoi"] == message["nguoi_gui"]:
        problems.append(f"{where}: receipt must come from a recipient in this conversation")
    if type(event["ban"]) is not int or not 1 <= event["ban"] <= message["ban"]:
        problems.append(f"{where}: receipt for nonexistent version")
    if event["muc"] not in RECEIPTS or event["hien_thi"] not in TAB_STATES or type(event["tieu_diem"]) is not bool:
        problems.append(f"{where}: invalid muc, hien_thi or tieu_diem")
    elif event["muc"] == "doc" and event["hien_thi"] != "visible":
        problems.append(f"{where}: read receipt requires a visible tab")
    if not isinstance(event["tab"], str) or not 0 < len(event["tab"]) <= 64:
        problems.append(f"{where}: tab must be a string of 1–64 characters")
    key = (event["ban"], event["nguoi"], event["muc"])
    if key in message["bien_nhan"]:
        problems.append(f"{where}: duplicate receipt")
    message["bien_nhan"].add(key)
    return problems


def validate(stream: dict) -> list[str]:
    """Return format
    violations for
    /1, /2 or /3,
    empty on
    success.
    """
    problems = []
    schema = stream.get("schema")
    if schema not in SCHEMAS:
        problems.append(f"schema must be {SCHEMA}, {SCHEMA2} or {SCHEMA3}")
        schema = SCHEMA
    v2 = schema in SCHEMAS_2
    multi = schema == SCHEMA3
    kinds = KINDS_3 if multi else KINDS_2 if v2 else KINDS
    if stream.get("hu_cau") is not True:
        problems.append("hu_cau must be true (fictional data only)")
    end = stream.get("ket_thuc")
    if type(end) is not int or end < 1:
        problems.append("ket_thuc must be a positive integer")
        end = None
    assets = {k: {"kich_thuoc": v.get("kich_thuoc"), "kieu": v.get("kieu")}
              for k, v in (stream.get("tai_san") or {}).items() if isinstance(v, dict)}
    events = stream.get("su_kien")
    if not isinstance(events, list) or not events:
        return problems + ["su_kien must be a nonempty list"]
    conversations: dict[str, dict] = {}
    messages: dict[str, dict] = {}
    seen_ids = set()
    last_tick = 0
    for position, event in enumerate(events):
        where = f"su_kien[{position}]"
        if not isinstance(event, dict) or event.get("loai") not in kinds:
            problems.append(f"{where}: invalid loai")
            continue
        if event.get("id") in seen_ids or not isinstance(event.get("id"), str):
            problems.append(f"{where}: missing or duplicate id")
        seen_ids.add(event.get("id"))
        sent, given = event.get("gio_phat"), event.get("gio_giao")
        if type(sent) is not int or type(given) is not int or not 0 <= sent <= given:
            problems.append(f"{where}: expected 0 <= gio_phat <= gio_giao")
            continue
        if end is not None and given >= end:
            problems.append(f"{where}: gio_giao must be less than ket_thuc")
        if sent < last_tick:
            problems.append(f"{where}: gio_phat must be nondecreasing in file order")
        last_tick = sent
        kind = event["loai"]
        conv = event.get("hoi_thoai")
        if kind == "mo_hoi_thoai":
            members = event.get("thanh_vien") or []
            if not multi and conversations:
                problems.append(f"{where}: phase 1 supports only one conversation")
            if multi and (not isinstance(conv, str) or conv in conversations):
                problems.append(f"{where}: missing or reused conversation ID")
            if multi and (not isinstance(members, list) or len(members) != 2 or len(set(members)) != 2):
                problems.append(f"{where}: expected exactly two distinct conversation members")
            if not set(event.get("bao_ve") or []) <= set(members) or not event.get("bao_ve"):
                problems.append(f"{where}: bao_ve must be a nonempty subset of thanh_vien")
            if multi and set(event.get("ten") or {}) != set(members):
                problems.append(f"{where}: ten must include display names for all thanh_vien")
            if not multi:          # As in earlier phases, the last opened conversation replaces its predecessor.
                conversations.clear()
            conversations.setdefault(conv, {"thanh_vien": list(members) if isinstance(members, list) else []})
            continue
        if conv not in conversations:
            problems.append(f"{where}: event before opening or in a different conversation")
            continue
        members = conversations[conv]["thanh_vien"]
        tin = event.get("tin")
        message = messages.get(tin)
        if multi and kind not in ("kha_nang",) and message is not None and message.get("hoi_thoai", conv) != conv:
            problems.append(f"{where}: message {tin} belongs to {message.get('hoi_thoai')} instead of {conv}")
            continue
        if kind == "tin":
            if message is not None and message.get("ban"):
                problems.append(f"{where}: message {tin} already exists")
                continue
            if event.get("ban") != 1:
                problems.append(f"{where}: tin requires ban 1")
            if multi and event.get("nguoi_gui") not in members:
                problems.append(f"{where}: sender is outside the conversation")
            problems += _part_problems(event.get("phan"), where, assets if stream.get("tai_san") is not None else None,
                                       schema)
            if "tra_loi" in event:
                problems += _reply_problems(event["tra_loi"], where, messages, v2, conv if multi else None)
            if "chuyen_tiep" in event:
                if multi:
                    problems += _forward_problems(event, where, messages, conversations, conv)
                else:
                    problems.append(f"{where}: chuyen_tiep requires {SCHEMA3}")
            messages[tin] = {**(message or {}), "nguoi_gui": event.get("nguoi_gui"), "ban": 1,
                             "phan": event.get("phan") or [], "thu_hoi": False,
                             "ma": {p.get("ma") for p in event.get("phan") or [] if isinstance(p, dict)},
                             "bien_nhan": set(), "hoi_thoai": conv, "chuyen_tiep": "chuyen_tiep" in event}
        elif kind == "sua":
            if message is None or not message.get("ban"):
                problems.append(f"{where}: edit of missing message {tin}")
                continue
            if message["thu_hoi"] or event.get("nguoi_gui") != message["nguoi_gui"] or event.get("ban") != message["ban"] + 1:
                problems.append(f"{where}: edit after withdrawal, by a different sender or with a nonconsecutive version")
            if message.get("chuyen_tiep"):
                problems.append(f"{where}: forwarded copies cannot be edited")
            problems += _part_problems(event.get("phan"), where, assets if stream.get("tai_san") is not None else None,
                                       schema)
            if "tra_loi" in event or "chuyen_tiep" in event:
                problems.append(f"{where}: reply and forwarding relations require a tin event")
            old_files = {p["ma"]: p for p in files_of(message["phan"])}
            new_files = {p.get("ma"): p for p in event.get("phan") or [] if isinstance(p, dict) and p.get("loai") == "tep"}
            if old_files != new_files:
                problems.append(f"{where}: only text can change in an edit")
            if text_of(event.get("phan") or []) == text_of(message["phan"]):
                problems.append(f"{where}: edit leaves text unchanged")
            message.update(ban=event.get("ban"), phan=event.get("phan") or [])
            message["ma"] |= {p.get("ma") for p in event.get("phan") or [] if isinstance(p, dict)}
        elif kind == "thu_hoi_tin":
            if message is None or not message.get("ban") or message["thu_hoi"] or event.get("nguoi_gui") != message["nguoi_gui"]:
                problems.append(f"{where}: withdrawal of missing or withdrawn message or by a different sender")
                continue
            message["thu_hoi"] = True
        elif kind == "quyen":
            if type(event.get("doc_duoc")) is not bool or not isinstance(event.get("phan"), str):
                problems.append(f"{where}: quyen requires phan and doc_duoc")
            entry = messages.setdefault(tin, {"ban": 0, "pending": []})
            entry.setdefault("pending", []).append((where, event.get("phan")))
            if multi:
                entry.setdefault("hoi_thoai", conv)
        elif kind == "kha_nang" and type(event.get("cho_go")) is not bool:
            problems.append(f"{where}: kha_nang requires cho_go")
        elif kind == "bien_nhan":
            problems += _receipt_problems(event, where, message, members)
    for tin, message in messages.items():
        if not message.get("ban"):
            problems.append(f"permission for missing message {tin}")
            continue
        for where, code in message.get("pending", []):
            if code not in message["ma"] and code != TEXT_PART:
                problems.append(f"{where}: permission targets absent part {code} of message {tin}")
    return problems
