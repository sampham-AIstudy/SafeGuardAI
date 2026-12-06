"""Project available observations and generate shared Choice candidates."""

from collections import defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import zip_longest
import re
import unicodedata

from experiments.exp005 import data

NONE = "không có"
UNKNOWN = "chưa rõ"
ABSTAIN = (NONE, UNKNOWN)
MAX_OPTIONS = 255
DEFAULT_LIMIT = 64
CODE = re.compile(
    r"(?<!\w)[A-Za-z]{1,8}(?:\s*[-‐‑‒–—/]\s*)?"
    r"\d+(?:\s*[-‐‑‒–—/]\s*[A-Za-z0-9]+)*(?!\w)"
)
DIGITS = re.compile(r"\d+(?:[.,\u00a0]\d+)*")
NUMBERS = dict(zip(
    "không một hai ba bốn năm sáu bảy tám chín".split(), range(10),
)) | {"mốt": 1, "tư": 4, "lăm": 5}
SCALES = {"nghìn": 1000, "ngàn": 1000, "triệu": 10**6, "tỉ": 10**9, "tỷ": 10**9}
NUMBER_WORDS = NUMBERS.keys() | SCALES.keys() | {"mười", "mươi", "trăm", "lẻ", "linh"}
UNIT_SCALE = {
    "mm": ("mm", 1), "milimét": ("mm", 1), "cm": ("mm", 10),
    "xentimét": ("mm", 10), "phân": ("mm", 10), "m": ("mm", 1000), "mét": ("mm", 1000),
    "g": ("g", 1), "gam": ("g", 1), "kg": ("g", 1000), "kilôgam": ("g", 1000),
    "đồng": ("đồng", 1), "vnd": ("đồng", 1), "đ": ("đồng", 1),
    "giờ": ("phút", 60), "phút": ("phút", 1),
    "chiếc": ("cái", 1), "cái": ("cái", 1),
}
QUOTED = re.compile(r'“([^”\n]+)”|«([^»\n]+)»|"([^"\n]+)"')
WORD = re.compile(r"[^\W\d_]+", re.UNICODE)
TARGET_CUE = re.compile(
    r"\b(?:mang tên|có tên|ghi tên|tên là|gọi là|ký hiệu|mã là|địa chỉ là|"
    r"đích là|giao (?:cho|tại)|chuyển (?:tới|đến|vào)|thuộc về|giá trị là)\s+([^,.!?;:\n]+)",
    re.IGNORECASE,
)


def tidy(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def number_phrase(words):
    """Read an unambiguous Vietnamese cardinal up to billions."""
    total = group = 0
    part = "start"
    last_scale = float("inf")
    for word in words:
        if word in NUMBERS and part in {"start", "hundred", "ten", "zero"}:
            group += NUMBERS[word]
            part = "digit"
        elif word == "mười" and part in {"start", "hundred"}:
            group += 10
            part = "ten"
        elif word in {"trăm", "mươi"} and part == "digit" and 0 < group % 10 < 10:
            base = 100 if word == "trăm" else 10
            group += (group % 10) * (base - 1)
            part = "hundred" if word == "trăm" else "ten"
        elif word in {"linh", "lẻ"} and part == "hundred":
            part = "zero"
        elif word in SCALES and group and SCALES[word] < last_scale and part != "zero":
            last_scale = SCALES[word]
            total += group * last_scale
            group, part = 0, "start"
        else:
            return None
    return total + group if words and part != "zero" else None


def decimal_number(token):
    normalized = token.replace("\u00a0", "")
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", normalized):
        normalized = normalized.replace(".", "").replace(",", "")
    elif normalized.count(",") + normalized.count(".") == 1:
        normalized = normalized.replace(",", ".")
    elif not normalized.isdecimal():
        return None
    return Decimal(normalized)


def value_key(label):
    """Normalize surface equivalence, while keeping accents in ordinary names."""
    label = tidy(label).strip("“”\"«»")
    if CODE.fullmatch(label):
        code = re.sub(r"[‐‑‒–—]", "-", label.upper()).replace(" ", "")
        return "code:" + re.sub(r"^([A-Z]+)[-/]", r"\1", code)
    text = label.casefold()
    words = text.split()
    if not words:
        return "text:"
    unit = UNIT_SCALE.get(words[-1])
    number = " ".join(words[:-1] if unit else words)
    if not unit and number.isdecimal() and len(number) > 1 and number.startswith("0"):
        return "digit-string:" + number
    if DIGITS.fullmatch(number):
        parsed = decimal_number(number)
    else:
        parsed = number_phrase(number.split())
    if parsed is not None:
        parsed = Decimal(parsed)
        if unit:
            return f"quantity:{(parsed * unit[1]).normalize():f}:{unit[0]}"
        return f"quantity:{parsed.normalize():f}:"
    return "text:" + text


@dataclass(frozen=True)
class Observation:
    id: str
    target: str
    actor: str
    origin: str
    kind: str
    text: str
    available_tick: int


@dataclass(frozen=True)
class Prefix:
    target: str
    tick: int
    observations: tuple[Observation, ...]
    synthetic: bool = False

    @classmethod
    def from_snapshot(cls, snapshot, *, synthetic=False):
        """Use only projected fields. Ignore labels and prior outputs."""
        tick = snapshot["tick"]
        arrived = [e for e in snapshot["events"] if e["available_tick"] <= tick]
        superseded = {e.get("supersedes") for e in arrived} - {None}
        excluded = superseded | {data.ref(e) for e in arrived if e["readable"] is not True}
        visible = [e for e in arrived if data.ref(e) not in excluded]
        visible.sort(key=lambda e: (e["available_tick"], e["source_tick"], data.ref(e)))
        events = tuple(Observation(data.ref(e), e["target_id"], e["actor_id"], e["origin_id"],
                                   e["kind"], e["text"], e["available_tick"]) for e in visible)
        if len({e.id for e in events}) != len(events) or any(e.id in ABSTAIN for e in events):
            raise ValueError("observation IDs must be unique and distinct from abstentions")
        return cls(snapshot["target_id"], tick, events, synthetic)


@dataclass(frozen=True)
class Candidate:
    label: str
    key: str
    sources: tuple[str, ...]
    kind: str


def quantity_spans(text):
    for match in DIGITS.finditer(text):
        if match.start() and text[match.start() - 1].isalpha():
            continue
        unit = WORD.match(text, match.end() + len(text[match.end():]) - len(text[match.end():].lstrip()))
        yield text[match.start():unit.end()] if unit and unit[0].casefold() in UNIT_SCALE else match[0]

    words = list(WORD.finditer(text))
    start = 0
    while start < len(words):
        end = start
        while (end < len(words) and words[end][0].casefold() in NUMBER_WORDS
               and (end == start or text[words[end - 1].end():words[end].start()].isspace())):
            end += 1
        if end == start:
            start += 1
            continue
        if number_phrase([w[0].casefold() for w in words[start:end]]) is not None:
            unit = end < len(words) and words[end][0].casefold() in UNIT_SCALE and (
                text[words[end - 1].end():words[end].start()].isspace())
            yield text[words[start].start():words[end if unit else end - 1].end()]
        start = end


def mentions(text):
    text = tidy(text)
    codes = list(CODE.finditer(text))
    for match in codes:
        yield match[0], "code"
    # Mask codes so their numeric suffixes do not become quantity options.
    plain = CODE.sub(lambda m: " " * len(m[0]), text)
    for label in quantity_spans(plain):
        yield label, "quantity"
    for match in QUOTED.finditer(text):
        yield next(fragment for fragment in match.groups() if fragment is not None), "name"
    for match in TARGET_CUE.finditer(text):
        yield match[1].strip(), "phrase"

    # Proper-name spans and their individual titlecased parts preserve common variants.
    words = list(WORD.finditer(plain))
    name_parts = []
    previous_end = 0
    for word in words:
        token = word[0]
        if name_parts and not plain[previous_end:word.start()].isspace():
            yield " ".join(name_parts), "name"
            name_parts = []
        previous_end = word.end()
        if not token[:1].isupper():
            if name_parts:
                yield " ".join(name_parts), "name"
            name_parts = []
            continue
        if len(name_parts) == 4:
            yield " ".join(name_parts), "name"
            name_parts = []
        name_parts.append(token)
        yield token, "name"
    if len(name_parts) > 1:
        yield " ".join(name_parts), "name"


@dataclass(frozen=True)
class Candidates:
    ids: tuple[str, ...]
    values: tuple[Candidate, ...]
    omitted_ids: int
    omitted_values: int

    def options(self, pool):
        if pool == "id":
            return (*self.ids, *ABSTAIN)
        if pool == "value":
            return (*(c.label for c in self.values), *ABSTAIN)
        raise ValueError(f"unknown candidate pool {pool!r}")

    def for_source(self, observation_id):
        return tuple(c for c in self.values if observation_id in c.sources)

    def with_gold_values(self, gold):
        """Optional oracle-only diagnostic, with cells (value, visible source ID)."""
        values = {c.key: c for c in self.values}
        oracle_keys = set()
        for label, source in gold:
            if source not in self.ids or label in ABSTAIN or not tidy(label):
                raise ValueError("oracle values require a usable label and an offered visible source")
            key = value_key(label)
            oracle_keys.add(key)
            candidate = values.get(key, Candidate(label, key, (), "oracle"))
            sources = tuple(dict.fromkeys((*candidate.sources, source)))
            values[key] = replace(candidate, sources=sources)
        if len(oracle_keys) > MAX_OPTIONS - len(ABSTAIN):
            raise ValueError("oracle gold exceeds Jev Choice capacity")
        # Keep all oracle choices even when a diagnostic extends a full set.
        prioritized = sorted(values.values(), key=lambda value: value.key not in oracle_keys)
        kept = tuple(prioritized[:MAX_OPTIONS - len(ABSTAIN)])
        return replace(self, values=kept, omitted_values=self.omitted_values + len(values) - len(kept))


def generate(prefix, *, limit=DEFAULT_LIMIT):
    """Deterministic label-free options. Record truncation for coverage reports."""
    if type(limit) is not int or not len(ABSTAIN) < limit <= MAX_OPTIONS:
        raise ValueError("invalid Choice limit")
    capacity = limit - len(ABSTAIN)
    ids = tuple(e.id for e in prefix.observations)
    rows = [[(label, kind, event.id) for label, kind in mentions(event.text)
             if label not in ABSTAIN and 0 < len(label) <= 100] for event in prefix.observations]
    identified = {}
    sources = defaultdict(list)
    for round_ in zip_longest(*rows):
        for item in filter(None, round_):
            label, kind, source = item
            key = value_key(label)
            identified.setdefault(key, (label, kind))
            if source not in sources[key]:
                sources[key].append(source)
    values = tuple(Candidate(label, key, tuple(sources[key]), kind)
                   for key, (label, kind) in identified.items())
    return Candidates(ids[:capacity], values[:capacity], max(0, len(ids) - capacity),
                      max(0, len(values) - capacity))
