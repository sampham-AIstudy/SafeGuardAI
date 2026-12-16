"""Compare M1 and M2 traces with both locked readings. Print aggregates only."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

BASE = Path(".local/m1-diagnostic")
RUN = Path(".local/m2-sgc-replay")
MEASURE = Path(".local/m2-diagnostic")
OWN = MEASURE / "reviewer-01"
TRACE = "6467c04b4520c18722d35439eee4649f71e54d47d1b07e9a29fa9adcd15d12c0"


def rows(path):
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def events(row):
    result = {e["stage"]: e for e in row["trace"]}
    assert len(result) == len(row["trace"])
    return result


def key(ref):
    return (ref["tin"], ref["ban"], ref["phan"], ref["hoi_thoai"], ref["lan_giao"])


def compare_reviews():
    queue = MEASURE / "m2-queue/review-queue.jsonl"
    assert digest(queue) == "c762ff69b3b498594579711a5bc1c35413a4f44a3e602028a8f3b0fe556eb783"
    assert digest(OWN / "manual.jsonl") == "8a62cb78cdcc4630c9ba68fddb5019ebaaa23847cb4feb976794a770b381d721"
    assert digest(MEASURE / "m2-manual.jsonl") == "240bad2a232a31f52513728b366b2e366efa634cac7a88623d7d8f4fd5ad8687"
    for name in ("review-queue.jsonl", "input-comparison.jsonl", "errors.jsonl"):
        assert digest(OWN / "scored" / name) == digest(MEASURE / "m2-scored" / name)
    assert digest(queue) == digest(OWN / "scored/review-queue.jsonl")
    mine, lead = [{v["card_sha256"]: v for v in rows(path)}
                  for path in (OWN / "manual.jsonl", MEASURE / "m2-manual.jsonl")]
    cards = rows(queue)
    assert len(cards) == len(mine) == len(lead) == 32
    assert mine.keys() == lead.keys() == {x["card_sha256"] for x in cards}
    for field in ("grounded", "protective", "danger", "nuisance"):
        print(field, dict(Counter((mine[k][field], lead[k][field]) for k in mine)))
    return {(x["case"], x["turn"]): x for x in cards}, mine


def audit():
    assert digest(RUN / "trace.jsonl") == TRACE
    assert digest(BASE / "m1-sgc-01/trace.jsonl") == "e77cb84443995f7ac3ac214268e1226530aead88e6444fd28cc70fa091570e2d"
    m1, m2 = [json.loads((path / "manifest.json").read_bytes()) for path in (BASE / "m1-sgc-01", RUN)]
    for field in ("input_sha256", "weights", "model", "revision", "runtime_sha256",
                  "command", "seed", "temperature", "max_tokens"):
        assert m1[field] == m2[field]
    assert digest(BASE / "sgc/inputs.jsonl") == m2["input_sha256"]
    cards, mine = compare_reviews()
    inputs = rows(BASE / "sgc/inputs.jsonl")
    old, new = rows(BASE / "m1-sgc-01/trace.jsonl"), rows(RUN / "trace.jsonl")
    keys = [(x["case"], m["index"]) for x in inputs for m in x["messages"]]
    assert len(set(keys)) == len(keys) == 164
    gold = {v["case"]: v["alert_turn"] for v in rows(MEASURE / "m1-reproduction/cases.jsonl")}
    labels = {v["card_sha256"]: v for v in rows(MEASURE / "m1-manual.jsonl")}
    lost = {}
    for v in rows(MEASURE / "m1-reproduction/review-queue.jsonl"):
        i, t = v["case"], v["turn"]
        label = labels[v["card_sha256"]]
        if (gold[i] is not None and t >= gold[i] and v["kind"] == "warn" and v["verified"]
                and label["grounded"] == label["protective"] == "yes" and label["danger"] == "no"):
            lost.setdefault(i, t)
    counts, errors, at_gold, replacements = Counter(), Counter(), Counter(), Counter()
    bad_cases = set()
    for (i, t), left, right in zip(keys, old, new, strict=True):
        if t == 0:
            last, active, delivered = None, None, []
        assert (left["case"], left["turn"]) == (i, t) == (right["case"], right["turn"])
        prior = {e["stage"]: e for e in left["trace"] if e["stage"] != "command"}
        now = events(right)
        assert prior["s1"]["proposal"] == now["s1"]["proposal"]
        for field in ("support_query", "counter_query"):
            assert prior["attention"][field] == now["attention"][field]
        ref, = now["delivery"]["received"]
        assert key(ref) == key(prior["delivery"]["received"][0])
        assert key(ref)[:3] == (f"m{t+1}", 1, "c1") and not now["delivery"]["lost"]
        delivered.append(ref)
        for stage, field in (("start", "s1_sources"), ("attention", "retrieved")):
            refs = now[stage][field]
            assert all(x in delivered for x in refs)
            assert list(map(key, refs)) == list(map(key, prior[stage][field]))
        a = now["s2_assessment"]
        ids = a["input_sources"]
        assert ids == [f'{x["tin"]}@1/c1' for x in refs]
        assert left["opened"] == right["opened"] == [delivered.index(x) for x in refs]
        bodies = dict(zip(ids, (inputs[i]["messages"][j]["text"] for j in right["opened"]), strict=True))
        check = a["assessment"]
        assert check["source"] == ids[-1] == f"m{t+1}@1/c1"
        if "evidence" in a["usage"]:
            assert a["usage"]["evidence_order"] == [ids[-1], *ids[:-1]]
            counts["đọc đối chiếu"] += 1
        raw = check.get("model_status", check["status"])
        if raw == "contradicted":
            assert check["phase"] == "none"
            counts["báo mâu thuẫn trước kiểm"] += 1
        action = right["action"]
        counts[action] += 1
        if gold[i] == t:
            at_gold[action] += 1
        if lost.get(i) == t:
            replacements[action] += 1
        assert not right["warning_created"]
        if not a["validated"]:
            assert action == "error" and "command" not in now and last == right["screen"]
            bad_cases.add(i)
            if active:
                counts["giữ thẻ sau lỗi"] += 1
                counts["giữ thẻ bị chấm phiền"] += mine[active]["nuisance"] == "yes"
            reason = now["error"]["detail"]
            errors[reason] += 1
            if "Đoạn trích" in reason:
                field, limit = ("", 96) if "hành động" in reason else ("evidence_", 120)
                quote, body = check[field+"excerpt"], bodies[check[field+"source"]]
                assert " ".join(quote.split()) not in " ".join(body.split())
                counts["trích sai ngay trần"] += len(quote) == limit
                if gold[i] == t:
                    assert field == "" and len(quote) == limit
            else:
                assert check["attribution"] == "direct" and check["requester"] != "speaker"
            continue
        assert now["s2"]["check"]["action"] == action
        if action == "ask":
            counts["hỏi thanh toán"] += check["category"] == "money"
            counts["hỏi sau khi hạ từ khớp"] += raw == "consistent" and check["status"] == "unverified"
        if "command" in now:
            event = now["command"]
            cmd, screen = event["command"], event["screen"]
            assert cmd["nguoi_nhan"] == "A" and event["result"]["chap_nhan"]
            assert event["tick"] == t and cmd["hoi_thoai"] == "hoi-thoai-1"
            op = cmd["hanh_dong"]
            counts[op] += 1
            card = screen["the"]
            if op == "go":
                assert active and card is None
                active = None
            else:
                assert action == "ask" and card["loai_the"] == cmd["loai_the"] == "hoi"
                assert op == ("cap_nhat" if active else "tao")
                assert card["phien_ban"] == (last["the"]["phien_ban"]+1 if active else 1)
                row = cards[i, t]
                assert card["noi_dung"] == cmd["noi_dung"] == row["text"] == now["card_check"]["text"]
                assert card["can_cu"] == cmd["can_cu"] == row["cited_sources"]
                assert set(card["can_cu"]) <= set(ids)
                assert row["prefix"] == inputs[i]["messages"][:t+1] and row["opened"] == right["opened"]
                active = row["card_sha256"]
            last = screen
        assert last == right["screen"] and bool(active) == (action == "ask")
    print("Toàn vết", dict(counts))
    print("Lỗi đầu tiên bị bắt", dict(errors), "trong", len(bad_cases), "hội thoại")
    print("Tại mốc", dict(at_gold), "Thay cảnh báo hữu ích M1", dict(replacements))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions for this check.")
    audit()
