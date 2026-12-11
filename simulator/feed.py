"""Luồng hội thoại hư cấu: kiểm định dạng, sắp theo giờ giao và chiếu qua danh sách trường cho phép.

Bộ điều khiển mô phỏng sở hữu toàn bộ luồng. Hệ chỉ nhận từng sự kiện đã giao, sau khi bỏ mọi trường
không nằm trong `ALLOWED`. Trường bắt đầu bằng `_` là ghi chú của người soạn, không bao giờ được giao.
Bản truyền lại (cùng `id`) được giao lại đúng như nền tảng gửi trùng; hệ phải tự khử trùng.
"""

import hashlib
import json

SCHEMA = "safeguard-stream/1"
ALLOWED = frozenset({
    "id", "loai", "hoi_thoai", "tin", "ban", "nguoi_gui", "noi_dung", "gio_phat", "gio_giao",
    "thanh_vien", "bao_ve", "ten", "danh_ba", "cho_go", "doc_duoc",
})
REQUIRED = {
    "mo_hoi_thoai": ("hoi_thoai", "thanh_vien", "bao_ve", "ten"),
    "tin": ("hoi_thoai", "tin", "ban", "nguoi_gui", "noi_dung"),
    "sua": ("hoi_thoai", "tin", "ban", "nguoi_gui", "noi_dung"),
    "thu_hoi_tin": ("hoi_thoai", "tin", "nguoi_gui"),
    "quyen": ("hoi_thoai", "tin", "doc_duoc"),
    "vao": ("hoi_thoai", "thanh_vien"),
    "roi": ("hoi_thoai", "thanh_vien"),
    "kha_nang": ("hoi_thoai", "cho_go"),
}


def canonical(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_file(path) -> str:
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def _public(event: dict) -> dict:
    return {key: value for key, value in event.items() if not key.startswith("_")}


def validate(stream: dict) -> list[str]:
    """Trả danh sách lỗi định dạng; rỗng nghĩa là luồng hợp lệ."""
    problems = []
    if stream.get("schema") != SCHEMA:
        problems.append(f"schema phải là {SCHEMA}")
    if stream.get("hu_cau") is not True:
        problems.append("hu_cau phải là true (chỉ dữ liệu hư cấu)")
    end = stream.get("ket_thuc")
    if type(end) is not int or end < 1:
        problems.append("ket_thuc phải là số nguyên dương")
        end = None
    platform = stream.get("nen_tang", {})
    if not isinstance(platform, dict) or set(platform) - {"tre_hien_thi", "tu_choi"}:
        problems.append("nen_tang chỉ có tre_hien_thi và tu_choi")
    elif type(platform.get("tre_hien_thi", 0)) is not int or platform.get("tre_hien_thi", 0) < 0:
        problems.append("tre_hien_thi phải là số nguyên không âm")
    for item in platform.get("tu_choi", []) if isinstance(platform, dict) else []:
        if (set(item) - {"hoi_thoai", "tu", "den", "hanh_dong"} or type(item.get("tu")) is not int
                or type(item.get("den")) is not int or item["tu"] > item["den"]):
            problems.append(f"tu_choi không hợp lệ: {item}")
    events = stream.get("su_kien")
    if not isinstance(events, list) or not events:
        return problems + ["su_kien phải là danh sách khác rỗng"]
    first: dict[str, dict] = {}
    opened: dict[str, int] = {}
    versions: dict[tuple, dict] = {}
    for position, event in enumerate(events):
        where = f"su_kien[{position}]"
        if not isinstance(event, dict):
            problems.append(f"{where}: không phải đối tượng")
            continue
        unknown = {key for key in event if key not in ALLOWED and not key.startswith("_")}
        if unknown:
            problems.append(f"{where}: trường không cho phép {sorted(unknown)} (ghi chú phải bắt đầu bằng _)")
        kind = event.get("loai")
        if kind not in REQUIRED:
            problems.append(f"{where}: loai không hợp lệ {kind!r}")
            continue
        missing = [key for key in ("id", "gio_phat", "gio_giao", *REQUIRED[kind]) if key not in event]
        if missing:
            problems.append(f"{where}: thiếu {missing}")
            continue
        sent, delivered = event["gio_phat"], event["gio_giao"]
        if type(sent) is not int or type(delivered) is not int or not 0 <= sent <= delivered:
            problems.append(f"{where}: cần 0 <= gio_phat <= gio_giao")
        elif end is not None and delivered >= end:
            problems.append(f"{where}: gio_giao phải nhỏ hơn ket_thuc")
        previous = first.get(event["id"])
        if previous is not None:
            same = {k: v for k, v in _public(previous).items() if k != "gio_giao"}
            if same != {k: v for k, v in _public(event).items() if k != "gio_giao"}:
                problems.append(f"{where}: truyền lại id {event['id']} khác nội dung (chỉ được khác gio_giao)")
            continue
        first[event["id"]] = event
        conv = event["hoi_thoai"]
        if kind == "mo_hoi_thoai":
            if conv in opened:
                problems.append(f"{where}: mở lại hội thoại {conv}")
            opened[conv] = sent
            members, protected = event["thanh_vien"], event["bao_ve"]
            if not isinstance(members, list) or not set(protected) <= set(members) or not protected:
                problems.append(f"{where}: bao_ve phải là tập con khác rỗng của thanh_vien")
            if set(event["ten"]) != set(members):
                problems.append(f"{where}: ten phải có đủ tên hiển thị của thanh_vien")
            book = event.get("danh_ba", {})
            if not isinstance(book, dict) or not set(book) <= set(protected):
                problems.append(f"{where}: danh_ba chỉ có khóa là người được bảo vệ")
        elif conv not in opened or opened[conv] > sent:
            problems.append(f"{where}: sự kiện của {conv} trước khi mở hội thoại")
        if kind in ("tin", "sua"):
            number = event["ban"]
            key = (conv, event["tin"], number)
            if type(number) is not int or number < 1 or (kind == "tin") != (number == 1):
                problems.append(f"{where}: tin có ban 1, sua có ban > 1")
            if key in versions:
                problems.append(f"{where}: trùng phiên bản {key} với id khác")
            versions[key] = event
            if not isinstance(event["noi_dung"], str) or not event["noi_dung"].strip():
                problems.append(f"{where}: noi_dung rỗng")
    for (conv, message, number), event in versions.items():
        if number > 1 and (conv, message, 1) not in versions:
            problems.append(f"sửa {message} của {conv} không có bản gốc")
        elif number > 1 and versions[(conv, message, 1)]["nguoi_gui"] != event["nguoi_gui"]:
            problems.append(f"sửa {message} của {conv} khác người gửi")
    return problems


def load(path) -> dict:
    with open(path, encoding="utf-8") as handle:
        stream = json.load(handle)
    problems = validate(stream)
    if problems:
        raise ValueError("luồng không hợp lệ:\n- " + "\n- ".join(problems[:20]))
    return stream


def project(event: dict) -> dict:
    """Bản sự kiện hệ được thấy: chỉ trường cho phép, không ghi chú, không nhãn."""
    return {key: event[key] for key in sorted(ALLOWED) if key in event}


def deliveries(stream: dict) -> list[tuple[int, dict]]:
    """Sự kiện theo thứ tự giao (giờ giao, thứ tự trong tệp), kể cả bản truyền lại."""
    order = sorted(range(len(stream["su_kien"])), key=lambda i: (stream["su_kien"][i]["gio_giao"], i))
    return [(stream["su_kien"][i]["gio_giao"], project(stream["su_kien"][i])) for i in order]


def visible_refs(stream: dict, tick: int) -> dict[str, set[str]]:
    """Theo từng hội thoại, các tham chiếu `tin@ban` hệ đã được giao và còn được dùng tại giờ giao `tick`.

    Dùng cho bộ chấm (kiểm vượt căn cứ), không dùng trong đường chạy của hệ.
    """
    latest: dict[tuple, int] = {}
    blocked: set[tuple] = set()
    for event in sorted(stream["su_kien"], key=lambda e: e["gio_giao"]):
        if event["gio_giao"] > tick:
            break
        key = (event["hoi_thoai"], event.get("tin"))
        if event["loai"] in ("tin", "sua"):
            latest[key] = max(latest.get(key, 0), event["ban"])
        elif event["loai"] == "thu_hoi_tin":
            blocked.add(key)
        elif event["loai"] == "quyen":
            (blocked.discard if event["doc_duoc"] else blocked.add)(key)
    result: dict[str, set[str]] = {}
    for (conv, message), number in latest.items():
        if (conv, message) not in blocked:
            result.setdefault(conv, set()).add(f"{message}@{number}")
    return result
