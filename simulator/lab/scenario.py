"""One private script per imported session. Only committed operations enter the platform."""
from datetime import datetime, timedelta, timezone
import json
import re
import secrets

SCHEMA = "lab-scenario/1"
MAX_STEPS = 500
MAX_BYTES = 4 * 1024 * 1024
DEFAULT_OFFSET = "+07:00"


class Invalid(ValueError):
    """Safe to display. Never quote step content. Only validated display names may appear."""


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


def parse(raw):
    if not isinstance(raw, str) or len(raw.encode("utf-8", "replace")) > MAX_BYTES:
        raise Invalid("Hãy chọn một tệp JSON tối đa 4 MiB.")
    try:
        doc = json.loads(raw.lstrip("\ufeff"), object_pairs_hook=unique)
    except json.JSONDecodeError as exc:
        raise Invalid(f"Không đọc được JSON ở dòng {exc.lineno}, cột {exc.colno}. Hãy kiểm tra dấu câu. Hoặc lưu lại bằng nút Lưu thành tệp.") from None
    except (UnicodeError, ValueError, RecursionError):
        raise Invalid("Không đọc được tệp. Hãy lưu lại dưới dạng JSON UTF-8.") from None
    validate(doc)
    return doc


def local(value, at):
    if isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?", value):
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            pass
    raise Invalid(f"Bước {at} có ngày giờ sai. Hãy dùng dạng 2026-01-08T20:05.")


def validate(doc, *, check_order=True):
    check_object(doc, "Tệp")
    if (not isinstance(doc, dict) or doc.get("schema") != SCHEMA or doc.get("hu_cau") is not True
            or set(doc) != {"schema", "hu_cau", "mui_gio", "nguoi", "su_kien"}):
        raise Invalid("Đây không phải tệp hội thoại của Lab. Hãy chọn tệp đã lưu bằng nút Lưu thành tệp.")
    offset = doc["mui_gio"]
    if not isinstance(offset, str) or not re.fullmatch(r"[+-](?:(?:0[0-9]|1[0-3]):[0-5][0-9]|14:00)", offset):
        raise Invalid("Hãy ghi múi giờ theo dạng +07:00.")
    people = doc["nguoi"]
    if not isinstance(people, list) or len(people) != 2:
        raise Invalid("Hãy chọn một cuộc trò chuyện hai người.")
    for key, p in zip("AB", people):
        check_object(p, f"Người {key}")
        if (not isinstance(p, dict) or set(p) - {"id", "ten", "bao_ve"} or p.get("id") != key
                or not isinstance(p.get("ten"), str) or not 1 <= len(p["ten"]) <= 40
                or p["ten"] != p["ten"].strip() or not isinstance(p.get("bao_ve", False), bool)):
            raise Invalid(f"Hãy kiểm tra người {key}, ghi tên từ 1 đến 40 ký tự và chọn đúng trạng thái bảo vệ.")
    if not any(p.get("bao_ve") for p in people):
        raise Invalid("Hãy chọn ít nhất một người cần bảo vệ.")
    steps = doc["su_kien"]
    if not isinstance(steps, list) or not 1 <= len(steps) <= MAX_STEPS:
        raise Invalid(f"Hãy chọn hội thoại có từ 1 đến {MAX_STEPS} bước.")
    active, count, last = {}, 0, None
    for n, step in enumerate(steps, 1):
        check_object(step, f"Bước {n}")
        if not isinstance(step, dict) or step.get("tu") not in ("A", "B"):
            raise Invalid(f"Bước {n} ghi sai người gửi. Dùng A cho {people[0]['ten']}, B cho {people[1]['ten']}.")
        when = local(step.get("luc"), n)
        if check_order and last and when < last:
            if step["luc"][:16] == steps[n-2]["luc"][:16]:
                # Equal visible minutes are ordered by the file, never by hidden fractions.
                step["luc"] = steps[n-2]["luc"]
                when = last
            else:
                raise Invalid(f"Bước {n} sớm hơn bước {n-1}. Hãy chỉnh lại giờ của một trong hai bước.")
        last = when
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
        text = step.get("chu")
        if not isinstance(text, str) or not 1 <= len(text) <= 2000 or text != text.strip():
            raise Invalid(f"Bước {n} cần 1 đến 2.000 ký tự, không có khoảng trắng thừa ở hai đầu.")
        if "tra_loi" in step and (not isinstance(step["tra_loi"], str) or step["tra_loi"] not in active):
            raise Invalid(f"Bước {n} phải trả lời một tin đã gửi và chưa bị thu hồi.")
        active[step["tin"]] = step["tu"]


def summary(doc):
    steps = doc["su_kien"]
    return {"nguoi": doc["nguoi"], "so_tin": sum("tin" in s for s in steps), "tong": len(steps),
            "tu": steps[0]["luc"], "den": steps[-1]["luc"], "mui_gio": doc["mui_gio"]}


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
        return status

    def advance(self, session, expected, all_steps):
        if type(expected) is not int or not 0 <= expected <= self.position or type(all_steps) is not bool:
            raise Invalid("Vị trí không hợp lệ. Hãy tải lại phiên.")
        # A stale single click targets the original step. A retried batch resumes up to the same end.
        end = len(self.steps) if all_steps else min(expected + 1, len(self.steps))
        for index in range(self.position, end):
            step = self.steps[index]
            request = f"scenario-{self.position}-{secrets.token_hex(12)}"
            if "thu_hoi" in step:
                session.withdraw(step["tu"], step["thu_hoi"], request)
            else:
                reply = {"tin": step["tra_loi"]} if "tra_loi" in step else None
                session.send(step["tu"], step["chu"], request, reply=reply)
            if self.position != index + 1:
                raise RuntimeError("Playback did not advance by one step")
        return self.status()


def export(session, times=None):
    if session.v3:
        raise Invalid("Phiên có ba người. Hãy tạo phiên hai người để lưu thành tệp.")
    if not session.v2 or session.legacy:
        raise Invalid("Định dạng phiên cũ chưa được hỗ trợ. Hãy tạo phiên hai người mới.")
    if session.playback and session.playback.pending:
        raise Invalid("Hãy hiện hết các bước trước khi lưu.")
    people = [{"id": p["id"], "ten": p["ten"], **({"bao_ve": True} if p["bao_ve"] else {})}
              for p in session.people]
    steps = []
    sent = {}
    # Include the open tick. The platform diagnostic export only covers closed ticks.
    for op in session.ops:
        for e in op["du_lieu"].get("nen_tang", []):
            kind = e["loai"]
            if kind in ("mo_hoi_thoai", "bien_nhan"):
                continue
            n = len(steps) + 1
            if kind == "sua":
                # Text-only sends were checked below. Edits preserve their parts and reply links.
                sent[e["tin"]]["chu"] = e["phan"][0]["noi_dung"]
                continue
            if kind not in ("tin", "thu_hoi_tin") or (kind == "thu_hoi_tin" and e["tin"] not in session.retained):
                raise Invalid(f"Bước {n} dùng quyền đọc cũ hoặc thao tác chưa hỗ trợ. Hãy dùng phiên mới.")
            if e["id"] not in session.event_time:
                raise Invalid(f"Bước {n} thiếu giờ. Hãy dùng phiên mới có đủ ngày giờ.")
            step = {"luc": session.event_time[e["id"]][:-6], "tu": e["nguoi_gui"]}
            if kind == "thu_hoi_tin":
                step["thu_hoi"] = e["tin"]
            else:
                if len(e["phan"]) != 1 or e["phan"][0]["loai"] != "chu":
                    raise Invalid(f"Bước {n} có tệp hoặc tin thoại. Hãy dùng phiên chỉ có tin chữ.")
                sent[e["tin"]] = step
                step.update(tin=e["tin"], chu=e["phan"][0]["noi_dung"])
                if "tra_loi" in e:
                    step["tra_loi"] = e["tra_loi"]["tin"]
            steps.append(step)
    if times is not None:
        if not isinstance(times, list) or len(times) != len(steps):
            raise Invalid("Số bước đã thay đổi. Hãy đóng và mở lại bảng chỉnh giờ.")
        for step, value in zip(steps, times):
            step["luc"] = value
    doc = {"schema": SCHEMA, "hu_cau": True, "nguoi": people, "su_kien": steps,
           "mui_gio": session.playback.offset if session.playback else DEFAULT_OFFSET}
    validate(doc, check_order=times is not None)
    if len(json.dumps(doc, ensure_ascii=False, indent=2).encode()) + 1 > MAX_BYTES:
        raise Invalid("Tệp vượt quá 4 MiB. Hãy dùng hội thoại ngắn hơn.")
    return doc
