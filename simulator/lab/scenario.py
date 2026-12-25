"""One private script per imported session. Only committed operations enter the platform.

lab-scenario/1 is plain JSON: two people, text, replies and recalls.
lab-scenario/2 is one binary file that also carries attachments, voice, a third person and forwarding:
    MAGIC, the JSON length (8 bytes, big-endian), UTF-8 JSON, then the bytes of each entry of "tep" in order.
Nothing is compressed and no path or file name is used to store bytes, so unpacked size equals file size.
"""
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
import json
import re
import secrets

from simulator.messaging import protocol

SCHEMA = "lab-scenario/1"
SCHEMA2 = "lab-scenario/2"
MAGIC = b"LABKB\x00\x02\n"
MAX_STEPS = 500
MAX_BYTES = 4 * 1024 * 1024
MAX_JSON_2 = 24 * 1024 * 1024        # Bound the untrusted manifest by bytes, independently of attachments.
MAX_PACKAGE = len(MAGIC) + 8 + MAX_JSON_2 + protocol.MAX_SESSION
DEFAULT_OFFSET = "+07:00"
NOT_OURS = "Đây không phải tệp hội thoại của Lab. Hãy chọn tệp đã lưu bằng nút Lưu thành tệp."
TOO_LARGE = "Tệp quá lớn. Hãy chọn tệp đã lưu bằng nút Lưu thành tệp."
BROKEN = "Tệp bị cắt hoặc hỏng. Hãy chọn bản gốc của tệp."
UNREADABLE = "Không đọc được tệp. Hãy chọn tệp đã lưu bằng nút Lưu thành tệp."


class Invalid(ValueError):
    """Safe to display. Never quote step content. Only validated display and file names may appear."""


class Duplicate(dict):
    """Flag duplicate fields without losing the step number during JSON decoding."""


def unique(pairs):
    obj = dict(pairs)
    return obj if len(obj) == len(pairs) else Duplicate(obj)


def check_object(obj, label):
    if isinstance(obj, Duplicate):
        raise Invalid(f"{label} có trường bị lặp. Hãy giữ mỗi trường một lần.")
    if isinstance(obj, dict) and any(isinstance(v, str) and re.search(r"[\ud800-\udfff]", v) for v in obj.values()):
        raise Invalid(f"{label} có ký tự không hợp lệ. Hãy lưu lại dưới dạng JSON UTF-8.")


def _decode(text):
    try:
        return json.loads(text, object_pairs_hook=unique)
    except json.JSONDecodeError as exc:
        raise Invalid(f"Không đọc được JSON ở dòng {exc.lineno}, cột {exc.colno}. Hãy kiểm tra dấu câu. Hoặc lưu lại bằng nút Lưu thành tệp.") from None
    except (UnicodeError, ValueError, RecursionError):
        raise Invalid("Không đọc được tệp. Hãy lưu lại dưới dạng JSON UTF-8.") from None


def parse(raw):
    """Check a lab-scenario/1 text."""
    if not isinstance(raw, str) or len(raw.encode("utf-8", "replace")) > MAX_BYTES:
        raise Invalid("Hãy chọn một tệp JSON tối đa 4 MiB.")
    if not raw.lstrip("\ufeff").strip():
        raise Invalid("Tệp này trống. Hãy chọn tệp đã lưu bằng nút Lưu thành tệp.")
    doc = _decode(raw.lstrip("\ufeff"))
    if isinstance(doc, dict) and doc.get("schema") == SCHEMA2:
        raise Invalid(NOT_OURS)   # Version 2 only travels with its bytes.
    validate(doc)
    return doc


def read(stream, size):
    """Check a whole scenario file of either version before anything is stored.

    Return the document and {sha256: (offset, length)} for the bytes that follow the JSON.
    Only one file's bytes are in memory at a time.
    """
    stream.seek(0)
    head = stream.read(len(MAGIC))
    if head != MAGIC:
        if size > MAX_BYTES:
            raise Invalid(TOO_LARGE)
        try:
            text = (head + stream.read()).decode("utf-8")
        except UnicodeDecodeError:
            raise Invalid(UNREADABLE) from None
        return parse(text), {}
    if size > MAX_PACKAGE:
        raise Invalid(TOO_LARGE)
    field = stream.read(8)
    length = int.from_bytes(field, "big")
    offset = len(MAGIC) + 8
    if len(field) != 8 or not 0 < length <= size - offset:
        raise Invalid(BROKEN)
    if length > MAX_JSON_2:
        raise Invalid(TOO_LARGE)
    try:
        text = stream.read(length).decode("utf-8")
    except UnicodeDecodeError:
        raise Invalid(BROKEN) from None
    doc = _decode(text)
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA2:
        raise Invalid(NOT_OURS)
    validate(doc)
    offset += length
    index = {}
    for item in doc["tep"]:
        data = stream.read(item["kich_thuoc"])
        if (len(data) != item["kich_thuoc"] or protocol.sha256(data) != item["sha256"]
                or protocol.sniff(data, protocol.SCHEMA2)[0] != item["kieu"]):
            raise Invalid(_damaged(doc, item["sha256"]))
        index[item["sha256"]] = (offset, len(data))
        offset += len(data)
    if offset != size:
        raise Invalid(BROKEN)
    return doc, index


def _recalled(steps):
    return {step["thu_hoi"] for step in steps if "thu_hoi" in step}


def first_use(doc, sha):
    """Step number and a name that is safe to show for one asset. A recalled message never names its files."""
    recalled = _recalled(doc["su_kien"])
    for n, step in enumerate(doc["su_kien"], 1):
        for item in step.get("tep", []):
            if item["sha256"] == sha:
                return n, "một tệp của tin đã thu hồi" if step["tin"] in recalled else item["ten"]
    return 0, "một tệp"


def _damaged(doc, sha):
    n, name = first_use(doc, sha)
    return f"Bước {n} thiếu hoặc hỏng {name}. Hãy chọn bản gốc của tệp."


def local(value, at):
    if isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?", value):
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            pass
    raise Invalid(f"Bước {at} có ngày giờ sai. Hãy dùng dạng 2026-01-08T20:05.")


def _moment(steps, n, last, check_order):
    """Parse the time of step n and keep the file order monotonic."""
    step = steps[n - 1]
    when = local(step.get("luc"), n)
    if check_order and last and when < last:
        if step["luc"][:16] == steps[n-2]["luc"][:16]:
            # Equal visible minutes are ordered by the file, never by hidden fractions.
            step["luc"] = steps[n-2]["luc"]
            return last
        raise Invalid(f"Bước {n} sớm hơn bước {n-1}. Hãy chỉnh lại giờ của một trong hai bước.")
    return when


def _header(doc, schema, fields):
    check_object(doc, "Tệp")
    if (not isinstance(doc, dict) or doc.get("schema") != schema or doc.get("hu_cau") is not True
            or set(doc) != fields):
        raise Invalid(NOT_OURS)
    offset = doc["mui_gio"]
    if not isinstance(offset, str) or not re.fullmatch(r"[+-](?:(?:0[0-9]|1[0-3]):[0-5][0-9]|14:00)", offset):
        raise Invalid("Hãy ghi múi giờ theo dạng +07:00.")


def _person(key, p):
    check_object(p, f"Người {key}")
    if (not isinstance(p, dict) or set(p) - {"id", "ten", "bao_ve"} or p.get("id") != key
            or not isinstance(p.get("ten"), str) or not 1 <= len(p["ten"]) <= 40
            or p["ten"] != p["ten"].strip() or not isinstance(p.get("bao_ve", False), bool)):
        raise Invalid(f"Hãy kiểm tra người {key}, ghi tên từ 1 đến 40 ký tự và chọn đúng trạng thái bảo vệ.")


def _text(step, n):
    text = step.get("chu")
    if not isinstance(text, str) or not 1 <= len(text) <= 2000 or text != text.strip():
        raise Invalid(f"Bước {n} cần 1 đến 2.000 ký tự, không có khoảng trắng thừa ở hai đầu.")


def _steps(doc, limit=None):
    steps = doc["su_kien"]
    if not isinstance(steps, list) or not steps or (limit and len(steps) > limit):
        if not limit:
            raise Invalid("Hãy chọn hội thoại có ít nhất một bước.")
        raise Invalid(f"Hãy chọn hội thoại có từ 1 đến {limit} bước.")
    return steps


def validate(doc, *, check_order=True):
    if isinstance(doc, dict) and doc.get("schema") == SCHEMA2:
        return _validate_files(doc, check_order)
    _header(doc, SCHEMA, {"schema", "hu_cau", "mui_gio", "nguoi", "su_kien"})
    people = doc["nguoi"]
    if not isinstance(people, list) or len(people) != 2:
        raise Invalid("Hãy chọn một cuộc trò chuyện hai người.")
    for key, p in zip("AB", people):
        _person(key, p)
    if not any(p.get("bao_ve") for p in people):
        raise Invalid("Hãy chọn ít nhất một người cần bảo vệ.")
    steps = _steps(doc, MAX_STEPS)
    active, count, last = {}, 0, None
    for n, step in enumerate(steps, 1):
        check_object(step, f"Bước {n}")
        if not isinstance(step, dict) or step.get("tu") not in ("A", "B"):
            raise Invalid(f"Bước {n} ghi sai người gửi. Dùng A cho {people[0]['ten']}, B cho {people[1]['ten']}.")
        last = _moment(steps, n, last, check_order)
        if "thu_hoi" in step:
            ref = step["thu_hoi"]
            if (set(step) != {"tu", "luc", "thu_hoi"} or not isinstance(ref, str)
                    or active.get(ref) != step["tu"]):
                raise Invalid(f"Bước {n} chỉ được thu hồi một tin còn hiển thị do chính người này gửi.")
            del active[ref]
            continue
        if set(step) - {"tu", "luc", "tin", "chu", "tra_loi"}:
            raise Invalid(f"Bước {n} có phần chưa hỗ trợ. Hãy dùng tin chữ, trả lời hoặc thu hồi.")
        count += 1
        if step.get("tin") != f"m{count}":
            raise Invalid(f"Bước {n} cần mã tin m{count}. Hãy đánh số tin theo thứ tự gửi.")
        _text(step, n)
        if "tra_loi" in step and (not isinstance(step["tra_loi"], str) or step["tra_loi"] not in active):
            raise Invalid(f"Bước {n} phải trả lời một tin đã gửi và chưa bị thu hồi.")
        active[step["tin"]] = step["tu"]


def _assets(table, step_count):
    """The bytes a version 2 file promises, checked against per-file and per-session limits."""
    if not isinstance(table, list) or len(table) > step_count * protocol.MAX_FILES_PER_MESSAGE_2:
        raise Invalid(NOT_OURS)
    assets, total = {}, 0
    for item in table:
        check_object(item, "Danh sách tệp")
        if (not isinstance(item, dict) or set(item) != {"sha256", "kich_thuoc", "kieu"}
                or not isinstance(item["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", item["sha256"])
                or item["sha256"] in assets or not isinstance(item["kieu"], str)
                or type(item["kich_thuoc"]) is not int or item["kich_thuoc"] < 1):
            raise Invalid(NOT_OURS)
        if item["kich_thuoc"] > protocol.MAX_FILE:
            raise Invalid(TOO_LARGE)
        total += item["kich_thuoc"]
        assets[item["sha256"]] = item
    if total > protocol.MAX_SESSION:
        raise Invalid(TOO_LARGE)
    return assets


def _files(step, n, assets):
    """Check the attachments of one sending step."""
    files = step["tep"]
    if not isinstance(files, list) or not 1 <= len(files) <= protocol.MAX_FILES_PER_MESSAGE_2:
        raise Invalid(f"Bước {n} có từ 1 đến {protocol.MAX_FILES_PER_MESSAGE_2} tệp.")
    total = 0
    for item in files:
        check_object(item, f"Bước {n}")
        if (not isinstance(item, dict) or set(item) - {"sha256", "ten", "nguon"}
                or not isinstance(item.get("sha256"), str) or item["sha256"] not in assets):
            raise Invalid(f"Bước {n} trỏ tới một tệp không có trong danh sách.")
        name = item.get("ten")
        if not isinstance(name, str) or len(name) > protocol.MAX_NAME or protocol.clean_name(name) != name:
            raise Invalid(f"Bước {n} có tên tệp không hợp lệ.")
        asset = assets[item["sha256"]]
        if "nguon" in item and (item["nguon"] != protocol.VOICE or not asset["kieu"].startswith("audio/")):
            raise Invalid(f"Bước {n} có tin thoại không phải tệp âm thanh.")
        total += asset["kich_thuoc"]
    if total > protocol.MAX_MESSAGE_BYTES_2:
        raise Invalid(f"Bước {n} có tệp vượt quá 25 MiB cho một tin.")


def _validate_files(doc, check_order):
    _header(doc, SCHEMA2, {"schema", "hu_cau", "mui_gio", "nguoi", "tep", "su_kien"})
    people = doc["nguoi"]
    if not isinstance(people, list) or len(people) not in (2, 3):
        raise Invalid("Hãy chọn một cuộc trò chuyện hai hoặc ba người.")
    ids = "ABC"[:len(people)]
    for key, p in zip(ids, people):
        _person(key, p)
    protected = {p["id"] for p in people if p.get("bao_ve")}
    if any(not protected & {"A", other} for other in ids[1:]):
        raise Invalid("Mỗi cuộc cần ít nhất một người được bảo vệ.")
    three = len(people) == 3
    steps = _steps(doc)
    assets = _assets(doc["tep"], len(steps))
    active, codes, used, count, last = {}, {}, set(), 0, None
    for n, step in enumerate(steps, 1):
        check_object(step, f"Bước {n}")
        if not isinstance(step, dict) or not isinstance(step.get("tu"), str) or step["tu"] not in list(ids):
            raise Invalid(f"Bước {n} ghi sai người gửi.")
        sender = step["tu"]
        last = _moment(steps, n, last, check_order)
        if "thu_hoi" in step:
            ref = step["thu_hoi"]
            if (set(step) != {"tu", "luc", "thu_hoi"} or not isinstance(ref, str)
                    or ref not in active or active[ref][0] != sender):
                raise Invalid(f"Bước {n} chỉ được thu hồi một tin còn hiển thị do chính người này gửi.")
            del active[ref]
            continue
        base = {"tu", "luc", "tin", "den"} if three else {"tu", "luc", "tin"}
        count += 1
        tin = f"m{count}"
        if step.get("tin") != tin:
            raise Invalid(f"Bước {n} cần mã tin {tin}. Hãy đánh số tin theo thứ tự gửi.")
        receiver = step.get("den") if three else ("B" if sender == "A" else "A")
        # A shares one conversation with B and one with C.
        if not isinstance(receiver, str) or receiver not in list(ids) or receiver == sender or "A" not in (sender, receiver):
            raise Invalid(f"Bước {n} ghi sai người nhận.")
        pair = {sender, receiver}
        if "chuyen_tiep" in step:
            ref = step["chuyen_tiep"]
            check_object(ref, f"Bước {n}")
            if (not three or set(step) != base | {"chuyen_tiep"} or not isinstance(ref, dict)
                    or set(ref) != {"tin", "phan"} or not isinstance(ref["tin"], str) or ref["tin"] not in active):
                raise Invalid(f"Bước {n} chỉ được chuyển tiếp một tin còn hiển thị.")
            origin = active[ref["tin"]][1]
            if origin == pair or sender not in origin:
                raise Invalid(f"Bước {n} chỉ được chuyển tiếp tin từ cuộc kia của người gửi.")
            picked = ref["phan"]
            # Same order as in the source, each part once.
            if (not isinstance(picked, list) or not picked
                    or picked != [code for code in codes[ref["tin"]] if code in picked]):
                raise Invalid(f"Bước {n} chọn phần không có trong tin được chuyển tiếp.")
            codes[tin] = picked
        else:
            if set(step) - (base | {"chu", "tep", "tra_loi"}):
                raise Invalid(f"Bước {n} có phần chưa hỗ trợ.")
            if "chu" in step or "tep" not in step:
                _text(step, n)
            if "tep" in step:
                _files(step, n, assets)
                used.update(item["sha256"] for item in step["tep"])
            codes[tin] = (["c1"] if "chu" in step else []) + [f"f{i}" for i in range(1, len(step.get("tep", [])) + 1)]
            if "tra_loi" in step:
                ref = step["tra_loi"]
                if not isinstance(ref, str) or ref not in active or active[ref][1] != pair:
                    raise Invalid(f"Bước {n} phải trả lời một tin đã gửi trong cùng cuộc và chưa bị thu hồi.")
        active[tin] = (sender, pair)
    if used != set(assets):
        raise Invalid("Tệp có dữ liệu không thuộc tin nào. Hãy chọn bản gốc của tệp.")


def contents(steps):
    """Text and (part code, file) pairs that each sending step shows, with forwards resolved."""
    out = {}
    for step in steps:
        if "tin" not in step:
            continue
        if "chuyen_tiep" in step:
            ref = step["chuyen_tiep"]
            text, files = out[ref["tin"]]
            out[step["tin"]] = (text if "c1" in ref["phan"] else None,
                                [(code, item) for code, item in files if code in ref["phan"]])
        else:
            out[step["tin"]] = (step.get("chu"), [(f"f{i}", item) for i, item in enumerate(step.get("tep", []), 1)])
    return out


def shape(item, asset):
    """The dang and nguon that Chat uses to label a file."""
    kind = asset["kieu"]
    if kind in protocol.IMAGE_TYPES:
        form = "anh"
    elif kind == "application/pdf":
        form = "pdf"
    else:
        form = {"audio": "am_thanh", "video": "video"}.get(kind.split("/")[0], "tep")
    return {"dang": form, "ten": item["ten"], "nguon": item.get("nguon")}


def summary(doc):
    steps = doc["su_kien"]
    out = {"nguoi": doc["nguoi"], "so_tin": sum("tin" in s for s in steps), "tong": len(steps),
           "tu": steps[0]["luc"], "den": steps[-1]["luc"], "mui_gio": doc["mui_gio"]}
    if doc["schema"] == SCHEMA2:
        if len(doc["nguoi"]) == 3:
            out["so_cuoc"] = 2
        assets = {item["sha256"]: item for item in doc["tep"]}
        counts = {"anh": 0, "tep": 0, "thoai": 0}
        for _, files in contents(steps).values():   # Forwarded copies count again.
            for _, item in files:
                label = shape(item, assets[item["sha256"]])
                counts["thoai" if label["nguon"] else "anh" if label["dang"] == "anh" else "tep"] += 1
        if any(counts.values()):
            out["tep"] = counts
    return out


def pack(doc):
    """Bytes before the file contents of a version 2 file."""
    text = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    if len(text) > MAX_JSON_2:
        raise Invalid("Hội thoại quá dài nên chưa lưu được. Hãy dùng hội thoại ngắn hơn.")
    return MAGIC + len(text).to_bytes(8, "big") + text


def real_time(ns):
    if ns is not None:
        zone = timezone(timedelta(hours=7))
        return datetime.fromtimestamp(ns // 10**9, zone).replace(microsecond=ns % 10**9 // 1000).isoformat()


class Playback:
    def __init__(self, doc):
        self.steps = doc["su_kien"]
        self.offset = doc["mui_gio"]
        self.position = 0
        self.finished_at = None
        self.conversation = None   # Of the last step shown.
        self.three = len(doc["nguoi"]) == 3

    @property
    def pending(self):
        return self.position < len(self.steps)

    def applied(self, event, wall):
        # Derive both the cursor and time from the same committed operation on reload.
        if event["loai"] not in ("tin", "thu_hoi_tin", "sua", "quyen"):
            return None
        if self.pending:
            step = self.steps[self.position]
            self.position += 1
            self.conversation = event.get("hoi_thoai")
            if not self.pending:
                self.finished_at = wall
            return step["luc"] + self.offset
        # Manual continuation follows the last story clock, even across a restart.
        elapsed = timedelta(microseconds=max(0, wall - self.finished_at) // 1000)
        last = datetime.fromisoformat(self.steps[-1]["luc"] + self.offset)
        return (last + min(elapsed, datetime.max.replace(tzinfo=last.tzinfo) - last)).isoformat()

    def status(self):
        status = {"buoc": self.position, "tong": len(self.steps), "luc": None}
        if self.position:
            step = self.steps[self.position - 1]
            status.update(luc=step["luc"], tin=step.get("tin") or step["thu_hoi"], thu_hoi="thu_hoi" in step)
            if self.three:
                status["hoi_thoai"] = self.conversation
        return status

    def advance(self, session, expected, all_steps, lock=None):
        """Show the next step, or all of them. The lock is taken per step so other sessions keep going."""
        if type(expected) is not int or not 0 <= expected <= self.position or type(all_steps) is not bool:
            raise Invalid("Vị trí không hợp lệ. Hãy tải lại phiên.")
        # A stale single click targets the original step. A retried batch resumes up to the same end.
        end = len(self.steps) if all_steps else min(expected + 1, len(self.steps))
        # "Show all" is one action to the operator: wait for the disk once at its end, not at every step.
        try:
            while True:
                with lock or nullcontext():
                    if self.position >= end:
                        return self.status()
                    index = self.position
                    with session.store.batch() if all_steps else nullcontext():
                        self._play(session, index, f"scenario-{index}-{secrets.token_hex(12)}")
                    if self.position != index + 1:
                        raise RuntimeError("Playback did not advance by one step")
        finally:
            if all_steps:     # Also when a step failed: the ones before it are shown as sent.
                with lock or nullcontext():
                    session.store.sync()

    def _play(self, session, index, request):
        step = self.steps[index]
        sender = step["tu"]
        if "thu_hoi" in step:
            session.withdraw(sender, step["thu_hoi"], request)
            return
        conv = None
        if self.three:
            conv = next(c["hoi_thoai"] for c in session.platform.conversations.values()
                        if set(c["thanh_vien"]) == {sender, step["den"]})
        if "chuyen_tiep" in step:
            ref = step["chuyen_tiep"]
            session.forward(sender, ref["tin"], conv, ref["phan"], request)
            return
        files = []
        for item in step.get("tep", []):
            data = session._blob(item["sha256"])
            if data is None or protocol.sha256(data) != item["sha256"]:
                raise Invalid(f"Bước {index + 1}: một tệp không còn đủ dữ liệu trong Lab nên chưa hiện được.")
            files.append({"ten": item["ten"], "du_lieu": data, "nguon": item.get("nguon")})
        reply = {"tin": step["tra_loi"]} if "tra_loi" in step else None
        session.send(sender, step.get("chu", ""), request, files=files, reply=reply, conv=conv)


def _stable_name(name):
    while (cleaned := protocol.clean_name(name)) != name:
        name = cleaned
    return name


def export(session, times=None):
    """Build the document to save: version 1 when it can hold the session, otherwise version 2."""
    if not session.v2 or session.legacy:
        raise Invalid("Định dạng phiên cũ chưa được hỗ trợ. Hãy tạo phiên mới.")
    if session.playback and session.playback.pending:
        raise Invalid("Hãy hiện hết các bước trước khi lưu.")
    people = [{"id": p["id"], "ten": p["ten"].strip(), **({"bao_ve": True} if p["bao_ve"] else {})}
              for p in session.people]
    steps, sent, assets = [], {}, {}
    # Include the open tick. The platform diagnostic export only covers closed ticks.
    for op in session.ops:
        for e in op["du_lieu"].get("nen_tang", []):
            kind = e["loai"]
            if kind in ("mo_hoi_thoai", "bien_nhan"):
                continue
            n = len(steps) + 1
            if kind == "sua":
                # Edits change the text only and keep the files and the reply link. Save the final wording.
                text = next((p["noi_dung"] for p in e["phan"] if p["loai"] == "chu"), None)
                if text is None:
                    sent[e["tin"]].pop("chu", None)
                else:
                    sent[e["tin"]]["chu"] = text
                continue
            if kind not in ("tin", "thu_hoi_tin") or (kind == "thu_hoi_tin" and e["tin"] not in session.retained):
                raise Invalid(f"Bước {n} dùng quyền đọc cũ hoặc thao tác chưa hỗ trợ. Hãy dùng phiên mới.")
            if e["id"] not in session.event_time:
                raise Invalid(f"Bước {n} thiếu giờ. Hãy dùng phiên mới có đủ ngày giờ.")
            step = {"luc": session.event_time[e["id"]][:-6], "tu": e["nguoi_gui"]}
            if kind == "thu_hoi_tin":
                step["thu_hoi"] = e["tin"]
                steps.append(step)
                continue
            sent[e["tin"]] = step
            step["tin"] = e["tin"]
            if session.v3:
                step["den"] = next(m for m in session.platform.members(e["hoi_thoai"]) if m != e["nguoi_gui"])
            if "chuyen_tiep" in e:
                step["chuyen_tiep"] = {"tin": e["chuyen_tiep"]["tin"], "phan": [p["ma"] for p in e["phan"]]}
            else:
                for part in e["phan"]:
                    if part["loai"] == "chu":
                        step["chu"] = part["noi_dung"]
                        continue
                    item = {"sha256": part["tai_san"], "ten": _stable_name(part["ten"])}
                    if "nguon" in part:
                        item["nguon"] = part["nguon"]
                    step.setdefault("tep", []).append(item)
                    assets[part["tai_san"]] = {"sha256": part["tai_san"], "kich_thuoc": part["kich_thuoc"],
                                               "kieu": part["kieu"]}
                if "tra_loi" in e:
                    step["tra_loi"] = e["tra_loi"]["tin"]
            steps.append(step)
    shown = contents(steps)
    for n, step in enumerate(steps, 1):
        ref = step.get("chuyen_tiep")
        if ref and "c1" in ref["phan"] and shown[ref["tin"]][0] is None:
            why = (f"Bước {n} chuyển tiếp phần chữ của tin {ref['tin'][1:]}, nhưng phần đó đã bị xóa khi sửa. "
                   "Chưa lưu được.")
            if any(other.get("thu_hoi") == ref["tin"] for other in steps):
                raise Invalid(why + " Tin gốc đã thu hồi nên không gõ lại được chữ đó.")
            # Its files are still there, so its author can give it a caption again.
            at, source = next((m, s) for m, s in enumerate(steps, 1) if s.get("tin") == ref["tin"])
            names = {p["id"]: p["ten"] for p in people}
            raise Invalid(f"{why} Để lưu được, đóng vai {names[source['tu']]}, trong cuộc với {names[source['den']]}, "
                          f"bấm “Thêm chú thích” ở tin của bước {at} rồi gõ lại chữ.")
    if times is not None:
        if not isinstance(times, list) or len(times) != len(steps):
            raise Invalid("Số bước đã thay đổi. Hãy đóng và mở lại bảng chỉnh giờ.")
        for step, value in zip(steps, times):
            step["luc"] = value
    offset = session.playback.offset if session.playback else DEFAULT_OFFSET
    if not session.v3 and not assets and len(steps) <= MAX_STEPS:
        doc = {"schema": SCHEMA, "hu_cau": True, "nguoi": people, "su_kien": steps, "mui_gio": offset}
        if len(json.dumps(doc, ensure_ascii=False, indent=2).encode()) + 1 <= MAX_BYTES:
            validate(doc, check_order=times is not None)
            return doc
    doc = {"schema": SCHEMA2, "hu_cau": True, "nguoi": people, "mui_gio": offset,
           "tep": list(assets.values()), "su_kien": steps}
    validate(doc, check_order=times is not None)
    return doc
