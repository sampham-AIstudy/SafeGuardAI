"""EXP-019 recognizes when the speaker identifies a role in the message they replied to."""
import argparse
from copy import deepcopy
import json
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from experiments.exp018.run import FLAGS, alternatives, cap_nhat, doc_s, key, ref, span


# Cues for leaving a question, guess, or reported statement unresolved.
UNSETTLED = re.compile(
    r"\?|\b(?:liệu|hay|hoặc|nếu|giả sử|giả dụ|phải chăng|chưa|không|chẳng|có lẽ|"
    r"hình như|nghe nói|nghe bảo|nghe kể|đoán|thắc mắc|muốn hỏi|hỏi xem|"
    r"tự hỏi|phân vân|băn khoăn|hỏi rằng|nghe ai|nhắc lại lời|thuật lại|kể lại lời|theo lời)\b", FLAGS)
REPORT = re.compile(
    r"\b(?:người ta|người khác|có người|ai đó|người kia|bạn ấy|cậu ấy|"
    r"anh ấy|chị ấy|họ)\s+(?:đã\s+)?(?:nói|kể|bảo|hỏi|đoán|nghĩ|cho rằng)\b",
    FLAGS)
STANCE = re.compile(
    r"\b(?:ý\s+(?:của\s+)?(?:mình|tôi|tớ)|(?:mình|tôi|tớ)\s+"
    r"(?:muốn nói rõ|muốn nói|xác nhận|nói rõ|muốn chỉ|đang nói đến|"
    r"đang nhắc đến|muốn nói tới|muốn nói đến|nhắc tới|muốn nhắc tới|dùng|gọi))\b", FLAGS)
# The message reference is meaningful because metadata already identifies the exact S version.
LOCATION = (r"(?:\s+(?:ở|trong)\s+(?:tin|lời|câu)(?:\s+nhắn)?"
            r"(?:\s+(?:mình|tôi|tớ))?(?:\s+(?:đang trả lời|vừa kể|"
            r"đã viết|trước|trên))?)?")


def keep(record, q, reason, used=None):
    roles = [{"id": r["id"], "nguon": [record["s"]] if r["id"] is not None else []}
             for r in record["vai"]]
    return {"vai": roles, "vet": {"nham": q["tra_loi"], "doan_q": used,
                                  "o": None, "ly_do": reason}}


def luat(nguoi, ban_ghi, i, q):
    text = q["chu"]
    if q["tra_loi"] != ban_ghi["s"] or not ban_ghi["menh_de"]:
        return keep(ban_ghi, q, "khac_dich_hoac_thieu_menh_de")
    names = alternatives(nguoi.values())
    named_report = rf"(?<!\w)(?:{names})\s+(?:đã\s+)?(?:bảo|nói|kể|hỏi|đoán|cho rằng)\b"
    for pattern in (UNSETTLED, REPORT, re.compile(named_report, FLAGS)):
        match = pattern.search(text)
        if match:
            return keep(ban_ghi, q, "hoi_thuat_hoac_chua_chac", span(match, 0))

    old = cap_nhat(nguoi, ban_ghi, i, q)
    if any(r["id"] != new["id"] for r, new in zip(ban_ghi["vai"], old["vai"])):
        if any(r["id"] is not None and r["id"] != new["id"]
               for r, new in zip(ban_ghi["vai"], old["vai"])):
            return keep(ban_ghi, q, "giu_vai_da_biet", old["vet"]["doan_q"])
        return old

    endorsement = STANCE.search(text)
    if not endorsement:
        return keep(ban_ghi, q, "thieu_loi_nguoi_ke_nhan_y")
    people = {key(name): pid for pid, name in nguoi.items()}
    candidates = []
    for n, role in enumerate(ban_ghi["vai"]):
        if role["doan"] is None:
            continue
        term = alternatives([role["doan"][2]])
        identity = (rf"(?<!\w)[“‘\"']?(?:{term})(?!\w)[”’\"']?{LOCATION}"
                    rf"\s*(?:,\s*)?(?:chính\s+là|là|để chỉ|để gọi|tức là)"
                    rf"\s+(?P<name>{names})(?!\w)")
        for match in re.finditer(identity, text, FLAGS):
            if endorsement.start() <= match.start():
                candidates.append((n, match))
    if len(candidates) != 1:
        return keep(ban_ghi, q, "khong_gan_duoc_vao_mot_vai", span(endorsement, 0))
    n, match = candidates[0]
    used = [endorsement.start(), match.end(), text[endorsement.start():match.end()]]
    result = keep(ban_ghi, q, "giu_vai_da_biet", used)
    if ban_ghi["vai"][n]["id"] is None:
        result["vai"][n] = {"id": people[key(match["name"])], "nguon": [ban_ghi["s"], ref(q)]}
        result["vet"].update(o=n, ly_do="nguoi_ke_dinh_danh_cum")
    return result


def project(people, record, q, raw):
    changes = [(n, before["id"], after["id"]) for n, (before, after) in
               enumerate(zip(record["vai"], raw["vai"], strict=True))
               if before["id"] != after["id"]]
    if not changes:
        return None
    if len(changes) != 1:
        raise ValueError("Nhánh thay đổi nhiều ô")
    n, before, after = changes[0]
    if before is not None and after is None:
        return None  # The raw trace retains the cancellation blocked by the projection.
    if before is not None or after not in people:
        raise ValueError("Thay người đã biết hoặc ID ngoài bảng")
    if q["tra_loi"] != record["s"] or not record["menh_de"]:
        return None
    return {"o": n, "id": after}


def evaluate(case):
    people = case["nguoi"]
    s, i, q = case["tin"]
    record = doc_s(people, s)
    branches = {}
    for name, update in (("cu", cap_nhat), ("luat", luat)):
        raw = update(people, deepcopy(record), i, q)
        branches[name] = {"tho": raw, "chon": project(people, record, q, raw)}
    return {"ca": case["ca"], "tai_s": record, "nhanh": branches}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    if data["schema"] != "d18-vai-in/1":
        parser.error("Invalid input format")
    result = {"schema": "d19-xac-nhan-out/1", "ca": [evaluate(c) for c in data["ca"]]}
    with NamedTemporaryFile(dir=args.output.parent, mode="w", encoding="utf-8",
                            delete=False) as f:
        try:
            json.dump(result, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.link(f.name, args.output)
        finally:
            Path(f.name).unlink()


if __name__ == "__main__":
    main()
