"""Project available observations and generate shared Choice candidates."""

from collections import defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import zip_longest
import re
import unicodedata

NONE = "không có"
UNKNOWN = "chưa rõ"
ABSTAIN = (NONE, UNKNOWN)
MAX_OPTIONS = 255
DEFAULT_LIMIT = 128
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
    """One prefix observation. `source` is the contract's `source_id`."""

    id: str
    source: str
    kind: str
    text: str
    available_tick: int

    @property
    def actor(self):
        return self.source

    @property
    def origin(self):
        return self.source


OBSERVATION_FIELDS = ("id", "kind", "source_id", "text", "available_at")


@dataclass(frozen=True)
class Prefix:
    tick: int
    observations: tuple[Observation, ...]
    synthetic: bool = False

    @classmethod
    def from_observations(cls, observations, milestone, *, synthetic=False):
        """Read the EXP-006 `observations` layout. Only the five contract fields are read.

        Labels, block, pair, deadline and target IDs are neither required nor copied,
        so they cannot reach a model.
        """
        events = []
        for item in observations:
            if item["available_at"] <= milestone:
                events.append(Observation(item["id"], item["source_id"], item["kind"],
                                          item["text"], item["available_at"]))
        events.sort(key=lambda e: e.available_tick)  # stable: keeps source order inside a milestone
        if len({e.id for e in events}) != len(events) or any(e.id in ABSTAIN for e in events):
            raise ValueError("observation IDs must be unique and distinct from abstentions")
        return cls(milestone, tuple(events), synthetic)

    @classmethod
    def from_case(cls, case, milestone):
        if case.get("synthetic") is not True or milestone not in case["milestones"]:
            raise ValueError("a synthetic case and a declared milestone are required")
        return cls.from_observations(case["observations"], milestone, synthetic=True)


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


# General Vietnamese function words: prepositions, conjunctions, particles, aspect and
# negation markers, the copula, and light relational verbs that introduce a value or
# an object. They separate noun-like chunks. Content verbs such as "đeo" or "bọc" are
# deliberately absent, because descriptive values contain them. No entry comes from a case.
BOUNDARY = frozenset((
    "và hoặc hay nhưng mà thì là của cho để vì do nếu khi rằng ở tại từ đến tới theo với về "
    "như bởi nhé nha nhỉ nhá ạ à ơi đi hãy xin vui lòng nhờ giúp đã đang sẽ vừa mới chưa "
    "không chỉ cũng vẫn còn đều rất lại được bị phải cần nên muốn đừng chớ dùng làm áp dụng dụng "
    "thuộc nằm ghi kê gồm gọi sau trước rồi nữa luôn thôi cả này đó ấy kia đây vậy thế "
    "tôi mình ta ai gì nào những các mọi mỗi"
).split())
SEGMENT = re.compile(r"[^\W_]+(?:\s+[^\W_]+)*")
CLAUSE = re.compile(r"[^.!?;:\n…]+")
MAX_SPAN = 6


def clause_segments(text):
    """Yield (words, is_clause_initial) for runs of words not broken by punctuation."""
    for clause in CLAUSE.finditer(text):
        first = True
        for segment in SEGMENT.finditer(clause[0]):
            words = segment[0].split()
            yield words, first and not clause[0][:segment.start()].strip()
            first = False


def chunk_spans(words, initial=False):
    """Noun-like chunks between function words, with spans that touch a chunk edge.

    A chunk can start with an imperative or relational verb or end with a trailing word, so
    edge-touching sub-spans of two or more words are also offered. Short chunks give
    all of their edge spans; long chunks stop at MAX_SPAN words.
    """
    start = 0
    for end in range(len(words) + 1):
        if end < len(words) and words[end].casefold() not in BOUNDARY:
            continue
        chunk = words[start:end]
        start = end + 1
        if not chunk:
            continue
        if len(chunk) == 1:
            grammatical_capital = initial and end == 1 and chunk[0][:1].isupper()
            if not chunk[0][:1].isdigit() and not grammatical_capital:
                yield chunk[0]
            continue
        top = min(len(chunk), MAX_SPAN)
        seen = set()
        for length in range(top, 1, -1):
            for left in dict.fromkeys((0, len(chunk) - length)):
                span = " ".join(chunk[left:left + length])
                if span not in seen:
                    seen.add(span)
                    yield span
        if len(chunk) > MAX_SPAN:
            yield " ".join(chunk)


def capitalized_names(text):
    """Capitalized runs, except a lone clause-initial word, whose capital is only grammar."""
    for words, initial in clause_segments(text):
        run = []
        for position, word in enumerate(words + [""]):
            if word[:1].isupper() and not word.isupper():
                run.append((position, word))
                continue
            if run:
                parts = [w for _, w in run]
                if not (len(parts) == 1 and initial and run[0][0] == 0):
                    for length in range(min(len(parts), 4), 0, -1):
                        yield " ".join(parts[:length]), "name"
                    for part in parts[1:]:
                        yield part, "name"
            run = []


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
    broken = CODE.sub(lambda m: "|" * len(m[0]), text)
    yield from capitalized_names(broken)
    for words, initial in clause_segments(broken):
        for span in chunk_spans(words, initial):
            yield span, "span"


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
