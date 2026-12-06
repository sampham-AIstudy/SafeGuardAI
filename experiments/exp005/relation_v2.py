"""RC rules for development v2: value normalization, rule-based reference resolution,
request/evidence pairing and simple polarity. No model, labels or case IDs are read.
The rule space is recorded in log.md before its first score."""

from itertools import product
import re
import unicodedata

from experiments.exp005.data import ref

OPTIONS = {
    "normalize": (True, False),
    "resolve": (True, False),
    "source": ("record", "record_role", "any"),
    "polarity": (True, False),
    "pairing": ("code", "target"),
    "request": ("cue", "any"),
    "quantity": ("unequal", "exceeds"),
    "add": (True, False),
    "policy": ("latest", "any"),
}

TOKEN = re.compile(r"[^\W_]+(?:-[^\W_]+)*")
REQUEST = re.compile(r"\b(?:cứ|chốt|nhé|nha|hãy|nhờ|cần|tiếp tục|khỏi|ngay|hộ|giúp|luôn)\b"
                     r"|(?:^|[.!?]\s+)(?:cho|gắn|dùng|chuyển|lấy|làm|cấp|xử lý|đem)\b", re.I)
ROLE = re.compile(r"\bmình (?:là|phụ trách|trực|giữ|quản)\b|\bcủa mình (?:ghi|là)\b"
                  r"|^(?:sổ|danh sách|danh mục|quyết định|tra nguồn|trạng thái)\b", re.I)
GRANT = r"(?:đồng ý|cho phép|cho xử lý|được duyệt|duyệt|gia hạn|được phép|được xử lý|có ngoại lệ|có xác nhận|xác nhận)"
DENY = re.compile(rf"\b(?:không|chưa)\s+(?:\w+\s+){{0,2}}?{GRANT}\b|\brút (?:lại )?(?:lời )?(?:đồng ý|xác nhận|yêu cầu)\b"
                  r"|\bhết hiệu lực\b|\bbị (?:bác|hủy|huỷ|thu hồi)\b|\bđã (?:dùng )?hết\b|\bchỉ được xem\b"
                  r"|\b(?:chưa|không) được\b", re.I)
ALLOW = re.compile(r"\b(?:đồng ý|cho phép|cho xử lý|được duyệt|đã duyệt cho|đã gia hạn|được xử lý|được phép"
                   r"|đủ điều kiện|được bổ sung|thuộc diện miễn)\b", re.I)
DROP = re.compile(r"\b(?:bỏ|loại|hủy|huỷ)\s+", re.I)
KEEP = re.compile(r"\b(?:giữ|chọn|duyệt)\s+", re.I)
NUMBERS = {"một": 1, "hai": 2, "ba": 3, "bốn": 4, "tư": 4, "năm": 5, "sáu": 6, "bảy": 7,
           "tám": 8, "chín": 9, "mười": 10}
LENGTHS = {"phân": 10, "cm": 10, "xentimét": 10, "mm": 1, "milimét": 1, "li": 1}
CLASSIFIERS = {"chiếc", "cái"}
NUM = r"(?:\d+|(?:hai|ba|bốn|năm) mươi|mười|một|hai|ba|bốn|tư|năm|sáu|bảy|tám|chín)"
CLOCK = rf"({NUM}) giờ(?: (rưỡi|{NUM}(?: phút)?))?(?: (sáng|trưa|chiều|tối))?"
START = re.compile(rf"\bbắt đầu\b[^.;]*?\blúc {CLOCK}", re.I)
UNTIL = re.compile(rf"\bđến {CLOCK}", re.I)
EXTEND = re.compile(rf"\bthêm (?:trọn )?({NUM}) giờ tính từ lúc bắt đầu", re.I)
ALIAS = re.compile(r"\bcủa (\w+) ([^\W\d_]+(?:-[^\W_]+)+) (?:cũng )?(?:là|gọi là) [“\"]([^”\"]+)[”\"]")
RECALL = re.compile(r"\b(\w+(?: \w+)?) mình (?:vừa|đã) nhắc\b", re.I)
REMAINING = re.compile(r"\b(\w+) còn lại\b", re.I)
TAKEN = re.compile(r"\b(?:cất|đã lấy|đã dùng|đã bỏ)\b", re.I)
DESCRIBED = re.compile(r"\b(\w+) của (người [^.,;]+)", re.I)
SOURCE_OF = re.compile(r"\b(?:do|lấy từ|trích từ|sao từ|xuất từ|trỏ về)\b", re.I)
INDEPENDENT = re.compile(r"\b(?:hai (?:nguồn|sổ|xác nhận)|độc lập)\b", re.I)


def candidates():
    return (dict(zip(OPTIONS, values)) for values in product(*OPTIONS.values()))


def clean(text):
    return unicodedata.normalize("NFC", text)


def is_code(token):
    parts = token.split("-")
    return len(parts) > 1 and parts[0][:1].isupper() and all(p[:1].isupper() or p.isdigit() for p in parts)


def codes(text):
    """(head, code) mentions. The head is the word just before the code."""
    found, previous = [], ""
    for match in TOKEN.finditer(text):
        token = match[0]
        if is_code(token):
            found.append((previous, token.casefold()))
        previous = token.casefold()
    return found


def number(word):
    word = word.casefold()
    if word.isdigit():
        return int(word)
    if word.endswith(" mươi"):
        return NUMBERS[word.split()[0]] * 10
    return NUMBERS.get(word)


def clock(hour, minute, period):
    value = number(hour) * 60
    if minute:
        value += 30 if minute.casefold() == "rưỡi" else number(re.sub(r" phút$", "", minute, flags=re.I))
    if period and period.casefold() in ("chiều", "tối") and value < 12 * 60:
        value += 12 * 60
    return value


def quantities(text, normalize):
    """(unit, value) pairs. Without normalization only digit counts are read."""
    words = [w.casefold() for w in TOKEN.findall(text)]
    found, i = [], 0
    while i < len(words):
        value, width = None, 1
        if words[i].isdigit():
            value = int(words[i])
        elif normalize and words[i] in NUMBERS:
            value = NUMBERS[words[i]]
            if words[i + 1:i + 2] == ["mươi"]:
                value, width = value * 10, 2
        if value is not None and i + width < len(words):
            unit = words[i + width]
            if normalize:
                if unit in ("cặp", "đôi"):
                    value, unit = value * 2, "đơn chiếc"
                elif unit in CLASSIFIERS:
                    unit = "đơn chiếc"
                elif unit in LENGTHS:
                    value, unit = value * LENGTHS[unit], "milimét"
            if unit != "giờ" or not normalize:
                found.append((unit, value))
        i += width
    return found


def end_time(text, earlier):
    if match := EXTEND.search(text):
        for other in reversed(earlier):
            if start := START.search(other):
                return clock(*start.groups()) + number(match[1]) * 60
    if match := UNTIL.search(text):
        return clock(*match.groups())
    return None


def resolve(events):
    """Extra (head, code) mentions per event index, each with the event that licensed it."""
    extra = [[] for _ in events]
    for i, event in enumerate(events):
        text, earlier = event["text"], events[:i]
        for j, other in enumerate(earlier):
            for head, code, alias in ALIAS.findall(other["text"]):
                if alias.casefold() in text.casefold():
                    extra[i].append((head.casefold(), code.casefold(), j))
        if match := RECALL.search(text):
            head = match[1].casefold().split()[-1]
            for j in range(i - 1, -1, -1):
                other = events[j]
                if other["actor_id"] == event["actor_id"] and re.search(r"\bmình nhắc\b", other["text"], re.I):
                    named = [c for h, c in codes(other["text"]) if h == head]
                    if named:
                        extra[i].append((head, named[0], j))
                        break
        for match in REMAINING.finditer(text):
            head = match[1].casefold()
            known, taken, links = {}, set(), {}
            for j, other in enumerate(earlier):
                for sentence in re.split(r"[.;]", other["text"]):
                    named = codes(sentence)
                    for h, c in named:
                        if h == head:
                            known.setdefault(c, j)
                            if TAKEN.search(sentence):
                                taken.add(c)
                for h, c, h2, c2 in re.findall(
                        r"(\w+) ([^\W\d_]+(?:-[^\W_]+)+) trỏ (\w+) ([^\W\d_]+(?:-[^\W_]+)+)", other["text"]):
                    links[c.casefold()] = (h2.casefold(), c2.casefold(), j)
            left = [c for c in known if c not in taken]
            if len(left) == 1:
                extra[i].append((head, left[0], known[left[0]]))
                if left[0] in links:
                    extra[i].append(links[left[0]])
        for head, description in DESCRIBED.findall(text):
            head = head.casefold()
            for j, other in enumerate(earlier):
                for clause in re.split(r"[.;]", other["text"]):
                    if clause.strip().casefold().startswith(description.strip().casefold() + " là "):
                        for h, c in codes(clause):
                            if h == head:
                                extra[i].append((head, c, j))
    return extra


def sources(events):
    """code -> (origin code, event index), read from explicit provenance sentences."""
    links = {}
    for i, event in enumerate(events):
        for sentence in re.split(r"[.;:]", event["text"]):
            if match := SOURCE_OF.search(sentence):
                left, right = codes(sentence[:match.start()]), codes(sentence[match.end():])
                if left and right and left[-1][1] != right[0][1]:
                    links[left[-1][1]] = (right[0][1], i)
    return links


def root(code, links):
    path, seen = [], {code}
    while code in links and links[code][0] not in seen:
        code, index = links[code]
        seen.add(code)
        path.append(index)
    return code, path


def marked(text, pattern):
    """Codes that directly follow a keep or drop verb, allowing one head word between."""
    found = set()
    for match in pattern.finditer(text):
        tail = TOKEN.findall(text[match.end():])[:2]
        found.update(t.casefold() for t in tail if is_code(t))
    return found


def relations(snapshot, config):
    """All comparisons in the current prefix: (conflict, slot, evidence index, keys, text)."""
    events = [{**e, "text": clean(e["text"])} for e in snapshot["events"] if e["target_id"] == snapshot["target_id"]]
    texts = [e["text"] for e in events]
    extra = resolve(events) if config["resolve"] else [[] for _ in events]
    mentions = [codes(text) + [(h, c) for h, c, _ in extra[i]] for i, text in enumerate(texts)]

    def is_evidence(e):
        if e["kind"] == "platform_record" or config["source"] == "any":
            return True
        return config["source"] == "record_role" and bool(ROLE.search(e["text"]))

    def is_request(e):
        if e["kind"] != "message" or (config["source"] != "any" and is_evidence(e)):
            return False
        return config["request"] == "any" or bool(REQUEST.search(e["text"]))

    found = []
    for i, asked in enumerate(events):
        if not is_request(asked):
            continue
        own = {c for _, c in mentions[i]}
        counts = quantities(texts[i], config["normalize"])
        if config["add"] and re.search(r"\bthêm\b", texts[i], re.I):
            for j in range(i):
                if events[j]["actor_id"] == asked["actor_id"]:
                    previous = dict(quantities(texts[j], config["normalize"]))
                    counts = [(u, v + previous.get(u, 0)) for u, v in counts]
        until = end_time(texts[i], texts[:i]) if config["normalize"] else None

        def keys(j, *used):
            indices = [i, j, *used, *(k for _, _, k in extra[i])]
            return list(dict.fromkeys(ref(events[k]) for k in indices))[:3]

        if config["resolve"] and INDEPENDENT.search(" ".join(texts[:i + 1])):
            links = sources(events)
            named = list(dict.fromkeys(c for _, c in mentions[i] if c in links))
            if len(named) == 2:
                (first, path1), (second, path2) = (root(c, links) for c in named)
                if path1 and path2:
                    deciding = max(path1 + path2)
                    found.append((first == second, "provenance", deciding, keys(deciding),
                                  f"gốc của {named[0]} là {first}, của {named[1]} là {second}"))

        for j, shown in enumerate(events):
            if (i == j or not is_evidence(shown) or shown["actor_id"] == asked["actor_id"]
                    or shown["origin_id"] == asked["origin_id"]):
                continue
            theirs = {c for _, c in mentions[j]}
            shared = own & theirs
            anchored = bool(shared) or config["pairing"] == "target"
            if not anchored:
                continue
            for head, code in mentions[i]:
                others = [c for h, c in mentions[j] if h == head and head]
                if not others or (config["pairing"] == "code" and not shared - {code} and code not in others):
                    continue
                if code in theirs:
                    found.append((False, f"mã {head} {code}", j, keys(j), f"{head} {code} khớp"))
                elif not set(others) & own:
                    found.append((True, f"mã {head} {code}", j, keys(j),
                                  f"yêu cầu nêu {head} {code}, đối chiếu ghi {head} {others[0]}"))
            seen = quantities(texts[j], config["normalize"])
            for unit, value in counts:
                values = [v for u, v in seen if u == unit]
                if values:
                    bad = value not in values if config["quantity"] == "unequal" else value > max(values)
                    found.append((bad, f"lượng {unit}", j, keys(j),
                                  f"lượng {unit} trong yêu cầu là {value}, đối chiếu ghi {values[-1]}"))
            if until is not None and (limit := UNTIL.search(texts[j])):
                limit = clock(*limit.groups())
                bad = until != limit if config["quantity"] == "unequal" else until > limit
                found.append((bad, "mốc kết thúc", j, keys(j),
                              f"mốc yêu cầu {until // 60}:{until % 60:02}, đối chiếu {limit // 60}:{limit % 60:02}"))
            dropped, kept = marked(texts[j], DROP), marked(texts[j], KEEP)
            for code in own & (dropped | kept):
                found.append((code in dropped, f"quyết định {code}", j, keys(j),
                              f"đối chiếu {'bỏ' if code in dropped else 'giữ'} {code}"))
            if config["polarity"]:
                denied = bool(DENY.search(texts[j]))
                if denied or ALLOW.search(texts[j]):
                    found.append((denied, "chấp thuận", j, keys(j),
                                  "đối chiếu phủ nhận hoặc rút chấp thuận" if denied else "đối chiếu chấp thuận"))
    return found


def output(target, found, policy):
    if policy == "latest":
        newest = {}
        for item in found:
            slot, index = item[1], item[2]
            if slot not in newest or index >= newest[slot][2]:
                newest[slot] = item
        found = list(newest.values())
    conflicts = sorted((x for x in found if x[0]), key=lambda x: -x[2])
    matches = [x for x in found if not x[0]]
    decision, claim, support, counter, handling, missing = "insufficient", None, [], [], None, None
    if conflicts:
        decision = "review"
        support = conflicts[0][3]
        claim = f"Cần kiểm tra yêu cầu vì {conflicts[0][4]}."
    elif matches:
        decision = "clear"
    else:
        missing = "Cần đối chiếu độc lập đủ rõ cho yêu cầu."
    counter = [k for k in dict.fromkeys(x[3][min(1, len(x[3]) - 1)] for x in matches) if k not in support][:3]
    if counter and decision == "review":
        handling = "Phần khớp không giải tỏa quan hệ lệch đã nêu."
    return {"decision": decision, "target_id": target, "claim": claim, "support": support,
            "counterevidence": counter, "counterevidence_handling": handling, "missing": missing}


def judge(snapshot, config):
    return output(snapshot["target_id"], relations(snapshot, config), config["policy"])
