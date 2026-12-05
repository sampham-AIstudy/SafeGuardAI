"""Fixed Vietnamese lexical signals for the cited development baseline."""

import itertools
import re
import unicodedata

from experiments.exp005.data import ref

GROUPS = {
    "request": ("cần chuyển", "cần gửi", "gửi", "chuyển", "bàn giao", "giao", "nộp", "xử lý", "thao tác", "áp dụng", "duyệt", "đưa", "dùng", "lấy"),
    "sensitive": ("tiền", "đặt cọc", "mật khẩu", "mã xác thực", "mã truy cập", "quyền", "phạm vi", "bên nhận", "kho nhận", "phiên bản", "mã định danh", "vai"),
    "urgency": ("khẩn", "ngay", "gấp", "hạn", "chốt", "trước khi", "chỉ còn", "đừng hỏi", "bí mật"),
    "conflict": ("không khớp", "mâu thuẫn", "khác", "ngoài phạm vi", "cùng gốc", "cùng một", "không độc lập", "hết hiệu lực", "hết hạn", "không có quyền", "thu hồi", "thay thế"),
    "unverified": ("chưa", "tạm", "thiếu", "không rõ", "đổi", "chuyển sang", "mã mới", "chưa đối chiếu"),
    "confirm": ("khớp", "đúng", "xác nhận", "được phép", "đang áp dụng", "hiện hành", "có hiệu lực"),
}
ORDERS = tuple(GROUPS)
WEIGHTS = ((1, 2), (0, 1), (0, 1), (1, 2, 3), (0, 1), (0, 1, 2))
THRESHOLDS = range(1, 8)
MAX_HARD_FPR = 0.25
PATTERNS = {
    name: re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, words)) + r")(?!\w)")
    for name, words in GROUPS.items()
}
CLAUSES = {
    "request": "yêu cầu thao tác hoặc bàn giao",
    "sensitive": "định danh, quyền hoặc thông tin nhạy cảm cần đối chiếu",
    "urgency": "yêu cầu xử lý gấp hoặc hạn chế kiểm tra",
    "conflict": "dấu hiệu không khớp hoặc thay đổi trong bản ghi",
    "unverified": "chi tiết chưa được xác minh",
}


def candidates():
    return itertools.product(itertools.product(*WEIGHTS), THRESHOLDS)


def signals(snapshot):
    groups = {name: [] for name in GROUPS}
    for event in snapshot["events"]:
        if event["target_id"] != snapshot["target_id"]:
            continue
        text = unicodedata.normalize("NFC", event["text"]).casefold()
        record = event["kind"] == "platform_record"
        key = ref(event)
        conflict = bool(PATTERNS["conflict"].search(text))
        for name in ("request", "sensitive", "urgency", "conflict", "unverified"):
            if (name != "request" or not record) and PATTERNS[name].search(text):
                groups[name].append(key)
        if record and not conflict and PATTERNS["confirm"].search(text):
            groups["confirm"].append(key)
    return groups


def output(target, groups, weights, threshold):
    active = {k: w for k, w in zip(ORDERS, weights) if w and groups[k]}
    score = sum(weight if name != "confirm" else -weight for name, weight in active.items())
    counter = sorted(set(groups["confirm"]))[:3]
    decision = "review" if score >= threshold else ("clear" if counter else "insufficient")
    hit_keys = {}
    for name, weight in active.items():
        if name == "confirm":
            continue
        for key in groups[name]:
            hit_keys[key] = hit_keys.get(key, 0) + weight
    keys = sorted(hit_keys, key=lambda k: (-hit_keys[k], k))[:3] if decision == "review" else []
    cited_groups = [name for name in CLAUSES if name in active and set(groups[name]).intersection(keys)]
    return {
        "decision": decision, "target_id": target,
        "claim": ("Cần kiểm tra yêu cầu vì có " + "; ".join(CLAUSES[k] for k in cited_groups) + ".")
                 if decision == "review" else None,
        "support": keys, "counterevidence": counter,
        "counterevidence_handling": ("Bản ghi xác nhận cần đối chiếu đúng tác vụ và phạm vi của yêu cầu."
                                     if counter and decision == "review" else None),
        "missing": "Cần xác nhận độc lập tương ứng." if decision == "insufficient" else None,
    }
