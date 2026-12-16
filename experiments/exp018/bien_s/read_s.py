"""Diagnose the boundaries of person-reference spans in one message version."""
import re

from experiments.exp018.run import OPEN, SELF, FLAGS, alternatives, doc_s, key, ref

HEADS = {term.split()[0] for term in (*OPEN, *SELF)}
HEAD_PATTERN = alternatives(HEADS)


def action_starts(texts):
    pronouns = alternatives([*OPEN, *SELF, *HEADS])
    pattern = rf"\bnhờ\s+(?:{pronouns})\s+(\w+)"
    return sorted({key(m[1]) for text in texts for m in re.finditer(pattern, text, FLAGS)})


def region(text, begin, end):
    part = text[begin:end]
    trimmed = part.strip()
    if trimmed:
        start = begin + len(part) - len(part.lstrip())
        return [start, start + len(trimmed), trimmed]


def narrow(area, side, starts):
    if not area or not re.match(rf"(?:{HEAD_PATTERN})\b", area[2], FLAGS):
        return None
    if side == 0:
        return area
    cuts = [m.start() for m in re.finditer(r"\b\w+\b", area[2])
            if key(m[0]) in starts]
    if len(cuts) == 1 and cuts[0] > 0:
        prefix = area[2][:cuts[0]].rstrip()
        return [area[0], area[0] + len(prefix), prefix]


def read(people, message, starts):
    old = doc_s(people, message)
    text = message["chu"]
    roles = [dict(id=r["id"], vung=r["doan"], trong=r["doan"],
                  tho=r["doan"], hep=r["doan"]) for r in old["vai"]]
    result = {"s": ref(message), "vai": roles}
    frames = list(re.finditer(r"\b(?:(?:có|đã)\s+)?nhờ\b", text, FLAGS))
    if old["menh_de"] or len(frames) != 1:
        return result
    frame = frames[0]
    before = text[:frame.start()]
    left = re.search(r"[^.,]*$", before)[0]
    if re.search(r"\bđược\b", left, FLAGS):
        return result
    right = re.match(r"[^.,]*", text[frame.end():])[0]
    areas = [region(text, len(before)-len(left), len(before)),
             region(text, frame.end(), frame.end()+len(right))]
    names = {key(name): pid for pid, name in people.items()}
    terms = alternatives([*OPEN, *SELF, *people.values()])
    for side, area in enumerate(areas):
        if not area:
            continue
        pattern = rf"\b(?:{terms})$" if side == 0 else rf"^(?:{terms})\b"
        match = re.search(pattern, area[2], FLAGS)
        known = None
        pid = None
        if match:
            known = [area[0]+match.start(), area[0]+match.end(), match[0]]
            term = key(match[0])
            pid = message.get("gui") if term in SELF else names.get(term)
        roles[side] = dict(id=pid, vung=known or area, trong=known, tho=known or area,
                           hep=known or narrow(area, side, starts))
    return result
