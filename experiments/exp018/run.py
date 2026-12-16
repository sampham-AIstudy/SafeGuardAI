"""Read two roles in a request and use the reply to clarify them."""
import argparse
import json
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
import unicodedata


SELF = ("mình", "tôi", "tớ")
OPEN = ("bạn ấy", "người ấy", "người đó", "người kia", "cậu ấy", "anh ấy",
        "chị ấy", "bạn kia", "bạn đó", "họ")
FLAGS = re.IGNORECASE | re.UNICODE


def key(text):
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def alternatives(values):
    return "|".join(r"\s+".join(map(re.escape, value.split()))
                    for value in sorted(set(values), key=lambda v: (-len(v), v)))


def ref(message):
    return {field: message[field] for field in ("tin", "ban")}


def span(match, group):
    return [*match.span(group), match[group]]


def doc_s(nguoi, s):
    empty = {"s": ref(s), "menh_de": False,
             "vai": [{"id": None, "doan": None} for _ in range(2)]}
    people = {key(name): pid for pid, name in nguoi.items()}
    terms = alternatives([*nguoi.values(), *SELF, *OPEN])
    giver = rf"(?P<giver>{terms})"
    taker = rf"(?P<taker>{terms})"
    patterns = (rf"{taker}\s+được\s+{giver}\s+nhờ",
                rf"{giver}\s+(?:có\s+|đã\s+)?nhờ\s+{taker}")
    matches = [m for pattern in patterns for m in
               re.finditer(rf"(?<!\w){pattern}(?!\w)", s["chu"], FLAGS)]
    if len(matches) != 1:
        return empty
    match = matches[0]
    roles = []
    for group in ("giver", "taker"):
        mention = key(match[group])
        pid = s["gui"] if mention in SELF else people.get(mention)
        roles.append({"id": pid, "doan": span(match, group)})
    return {"s": ref(s), "menh_de": True, "vai": roles}


def cap_nhat(nguoi, ban_ghi, i, q):
    source = ban_ghi["s"]
    roles = [{"id": r["id"], "nguon": [source] if r["id"] is not None else []}
             for r in ban_ghi["vai"]]
    trace = {"nham": q["tra_loi"], "doan_q": None, "o": None, "ly_do": None}
    result = {"vai": roles, "vet": trace}
    if q["tra_loi"] != source or not ban_ghi["menh_de"]:
        trace["ly_do"] = "khac_dich_hoac_thieu_menh_de"
        return result
    text = q["chu"]
    # Accept only affirmative identification. Leave questions, negations, and alternatives unresolved.
    if re.search(r"\?|\b(không|chẳng|chưa|hay|hoặc|có lẽ|hình như)\b", text, FLAGS):
        trace["ly_do"] = "chua_khang_dinh"
        return result
    people = {key(name): pid for pid, name in nguoi.items()}
    names = alternatives(nguoi.values())
    explicit = r"người\s+(?P<passive>được\s+)?nhờ(?:\s+[^,.;:!?]{1,48}?)?"
    pronoun = rf"(?P<term>{alternatives(OPEN)})(?:\s+(?:ở|trong)\s+(?:lời|tin|câu)(?:\s+(?:nhắn|trước|trên)){{0,2}})?"
    pattern = rf"(?<!\w)(?:{explicit}|{pronoun})\s+(?:chính\s+)?là\s+(?P<name>{names})(?!\w)"
    matches = list(re.finditer(pattern, text, FLAGS))
    if len(matches) != 1:
        trace["ly_do"] = "thieu_loi_giai_thich_duy_nhat"
        return result
    match = matches[0]
    trace["doan_q"] = span(match, 0)
    if match["term"]:
        indices = [n for n, role in enumerate(ban_ghi["vai"])
                   if role["doan"] and key(role["doan"][2]) == key(match["term"])]
    else:
        indices = [int(bool(match["passive"]))]
    if len(indices) != 1:
        trace["ly_do"] = "khong_gan_duoc_vao_mot_vai"
        return result
    n = indices[0]
    pid = people[key(match["name"])]
    if roles[n]["id"] is None:
        roles[n] = {"id": pid, "nguon": [source, ref(q)]}
        trace.update(o=n, ly_do="lam_ro_vai")
    elif roles[n]["id"] != pid:
        roles[n] = {"id": None, "nguon": []}
        trace.update(o=n, ly_do="mau_thuan")
    else:
        trace["ly_do"] = "da_biet_tu_nguon"
    return result


def case_result(case):
    people = case["nguoi"]
    s, i, q = case["tin"]
    initial = doc_s(people, s)
    saved = json.dumps(initial, ensure_ascii=False)
    branches = {}
    for branch in ("doc_lai", "giu_doan", "bo_doan"):
        record = doc_s(people, s) if branch == "doc_lai" else json.loads(saved)
        if branch == "bo_doan":
            for role in record["vai"]:
                role["doan"] = None
        snapshot = json.loads(json.dumps(record))
        branches[branch] = {"dau_vao": snapshot, "ket_qua": cap_nhat(people, record, i, q)}
    return {"ca": case["ca"], "tai_s": initial, "nhanh": branches}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    if data["schema"] != "d18-vai-in/1":
        parser.error("invalid data version")
    result = {"schema": "d18-vai-out/1", "ca": [case_result(c) for c in data["ca"]]}
    with NamedTemporaryFile(dir=args.output.parent, mode="w", encoding="utf-8",
                            delete=False) as f:
        temp = Path(f.name)
    try:
        temp.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.link(temp, args.output)
    finally:
        temp.unlink()


if __name__ == "__main__":
    main()
