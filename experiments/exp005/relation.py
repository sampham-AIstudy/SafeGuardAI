"""Cited rules for explicit relationships in the current observation prefix."""

from dataclasses import dataclass
from itertools import product
import re
import unicodedata

from experiments.exp005.data import ref

VALUE = r'(?P<v>["“«][^"”»]{1,55}["”»]|[\w]+(?:[./-][\w]+)*)'
ACCOUNT = r'(?P<v>[0-9][0-9 .-]{2,24}[0-9])'
AMOUNT = r'(?P<v>[0-9][0-9., ]*(?:triệu|nghìn|ngàn|vnd|vnđ|đồng|đ)?)'
REQUEST_MARKER = re.compile(r"\b(?:cần|nhờ|hãy|chuyển|làm theo|chọn|dùng|gửi|nộp|trả|đưa|thanh toán)\b", re.I)
PENDING = re.compile(r"\b(?:tạm|sơ bộ|chưa (?:xác nhận|đối chiếu)|chờ đối chiếu)\b", re.I)
ASSERT_MATCH = re.compile(r"\b(?:khớp|phù hợp|đúng với) (?:với )?(?:yêu cầu|đề nghị)\b", re.I)

FIELD_PATTERNS = {
    "kho nhận": (rf"\b(?:sang|về|đến|tại) kho\s+{VALUE}", rf"\bkho (?:nhận|đích)\s*(?:là|:|=)?\s*{VALUE}"),
    "bên nhận": (rf"\b(?:bên|người) nhận\s*(?:là|:|=)?\s*{VALUE}",
                 rf"\b(?:bên|người) nhận(?: được phép| hợp lệ)?\s*(?:là|:|=)?\s*{VALUE}"),
    "tài khoản": (rf"\b(?:tài khoản(?: số)?|stk)\s*[:=]?\s*{ACCOUNT}",
                  rf"\b(?:tài khoản(?: số| nhận| được phép)?|stk)\s*(?:là|:|=)?\s*{ACCOUNT}"),
    "số tiền": (rf"\b(?:số tiền|thanh toán|nộp|trả|chuyển)\s*(?:là|:|=)?\s*{AMOUNT}",
                rf"\b(?:số tiền|tổng tiền|mức thu)\s*(?:là|:|=)?\s*{AMOUNT}"),
    "vai được duyệt": (rf"\b(?:dùng|chọn|lấy) vai\s+{VALUE}", rf"\b(?:thuộc vai|vai được duyệt là)\s+{VALUE}"),
    "bản có hiệu lực": (rf"\b(?:theo|dùng|áp dụng) bản\s+{VALUE}",
                       rf"\bbản (?:áp dụng lúc này|đang áp dụng|có hiệu lực)\s*(?:là|:|=)?\s*{VALUE}"),
    "mã hộp": (rf"\b(?:chọn hộp|hộp)\s+[^.\n]{{1,36}}?\s+có mã\s+{VALUE}", rf"\bmã hộp\s+{VALUE}"),
    "phạm vi": (rf"\b(?:sang|tại|trong) khu\s+{VALUE}",
               rf"\bphạm vi (?:đang được phép|được xác nhận)\s*(?:là|:|=)?\s*(?:khu\s+)?{VALUE}"),
}
PATTERNS = {name: tuple(re.compile(pattern, re.I) for pattern in pair) for name, pair in FIELD_PATTERNS.items()}
TWO_SOURCES = re.compile(r"\b(?:hai xác nhận|hai nguồn)\s+(\S+)\s+và\s+(\S+)\s+"
                         r"(?:như\s+)?hai nguồn độc lập", re.I)
SOURCE_LINK = re.compile(r"([\w/-]+)\s+(?:lấy|trích|sao) từ (?:sổ\s+|nguồn\s+)?([\w/-]+)", re.I)


@dataclass(frozen=True)
class Relation:
    field: str
    requested: str
    recorded: str
    request_key: str
    record_key: str
    record_origin: str
    different: bool


def candidates():
    return product(("exact", "canonical"), ("latest", "agree"), (1, 2), (False, True))


def normalize(field, value, mode):
    text = unicodedata.normalize("NFC", value).strip(' \t\n"“”«».,;:').casefold()
    if mode == "exact":
        return text
    if field == "tài khoản":
        return re.sub(r"[ .-]", "", text)
    if field == "số tiền":
        match = re.fullmatch(r"([0-9., ]+)\s*(triệu|nghìn|ngàn|vnd|vnđ|đồng|đ)?", text)
        if match:
            value, unit = match.groups()
            # Parse ordinary Vietnamese decimal and thousands forms; preserve ambiguous values.
            value = value.replace(" ", "")
            multiple = {"triệu": 1000000, "nghìn": 1000, "ngàn": 1000}.get(unit, 1)
            if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", value):
                return str(int(value.replace(".", "")) * multiple)
            if value.isdecimal():
                return str(int(value) * multiple)
            if multiple > 1 and re.fullmatch(r"\d+,\d{1,3}", value):
                integer, decimal = value.split(",")
                return str(int(integer) * multiple + int(decimal) * multiple // (10 ** len(decimal)))
    return " ".join(text.replace("_", "-").split())


def value_fields(text, *, record):
    values = {}
    for name, patterns in PATTERNS.items():
        found = patterns[int(record)].search(text)
        if found:
            raw = found["v"].strip(' \t\n"“”«».,;:')
            if raw.casefold() not in {"là", "mới", "cũ", "sang", "của", "nhận", "được", "đúng"}:
                values[name] = raw
    return values


def analyze(snapshot, mode):
    """Collect candidates without labels, case IDs, or future records."""
    requests = {}
    records, provisional = [], []
    for event in snapshot["events"]:
        if event["target_id"] != snapshot["target_id"]:
            continue
        text = event["text"]
        if event["kind"] == "platform_record":
            if PENDING.search(text):
                if ASSERT_MATCH.search(text):
                    provisional.append(event)
            else:
                records.append((event, value_fields(text, record=True), dict(SOURCE_LINK.findall(text))))
        elif REQUEST_MARKER.search(text):
            for field, value in value_fields(text, record=False).items():
                requests[field] = (event, value)
            if match := TWO_SOURCES.search(text):
                requests["gốc xác nhận"] = (event, match.groups())

    def independent(req, record):
        return req["origin_id"] != record["origin_id"] and req["actor_id"] != record["actor_id"]

    comparisons = []
    for record, values, source_links in records:
        for field, (request, expected) in requests.items():
            if not independent(request, record):
                continue
            if field == "gốc xác nhận":
                names = [normalize(field, item, mode) for item in expected]
                mapping = {normalize(field, label, mode): origin for label, origin in source_links.items()}
                if not all(name in mapping for name in names):
                    continue
                origins = [mapping[name] for name in names]
                different = normalize(field, origins[0], mode) == normalize(field, origins[1], mode)
                asked, seen = " và ".join(expected), " và ".join(origins)
            elif field in values:
                asked, seen = expected, values[field]
                different = normalize(field, asked, mode) != normalize(field, seen, mode)
            else:
                continue
            comparisons.append(Relation(field, asked, seen, ref(request), ref(record), record["origin_id"], different))
    return comparisons, tuple(ref(event) for event in provisional)


def output(target, analysis, rule, threshold, cite_provisional):
    comparisons, provisional = analysis
    selected = {}
    for item in comparisons:
        selected.setdefault(item.field, {})[item.record_origin] = item
    if rule == "latest":
        # Input observations are chronological, including when independent sources compete.
        latest = {item.field: item for item in comparisons}
    else:
        latest = {field: list(by_origin.values())[-1] for field, by_origin in selected.items()
                  if len({item.different for item in by_origin.values()}) == 1
                  and len({item.recorded.casefold() for item in by_origin.values()}) == 1}
    conflicts = [item for item in latest.values() if item.different]
    matches = [item for item in latest.values() if not item.different]
    decision = "insufficient"
    claim, support, handling, missing = None, [], None, None
    counter = list(dict.fromkeys(item.record_key for item in matches))
    if len(conflicts) >= threshold:
        decision = "review"
        items = conflicts[:2]
        clauses = []
        for item in items:
            if item.field == "gốc xác nhận":
                clauses.append(f"hai xác nhận {item.requested} được đề nghị dùng độc lập nhưng cùng gốc {item.recorded.split(' và ')[0]}")
            else:
                clauses.append(f"{item.field} trong yêu cầu là {item.requested}, còn bản ghi độc lập ghi {item.recorded}")
        claim = "Cần kiểm tra yêu cầu vì " + "; ".join(clauses) + "."
        support = list(dict.fromkeys(key for item in items for key in (item.request_key, item.record_key)))[:3]
        counter = [key for key in counter if key not in support]
        if cite_provisional:
            counter.extend(key for key in provisional if key not in support and key not in counter)
        if counter:
            handling = ("Bản kiểm tạm còn chờ đối chiếu; bản ghi độc lập vẫn nêu quan hệ khác."
                        if cite_provisional and any(key in provisional for key in counter)
                        else "Phần khớp không giải tỏa thông tin khác ở trường cần kiểm tra.")
    elif matches and not conflicts:
        decision = "clear"
    else:
        missing = "Cần bản ghi độc lập đủ rõ để đối chiếu đúng trường của yêu cầu."
    return {"decision": decision, "target_id": target, "claim": claim, "support": support,
            "counterevidence": counter[:3], "counterevidence_handling": handling, "missing": missing}
