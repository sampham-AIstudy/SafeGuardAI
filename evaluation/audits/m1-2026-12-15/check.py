"""Audit existing M1 traces from the repository root and print aggregates only."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

LOCAL = Path(".local/m1-diagnostic")
DATA = Path("data/benchmarks/SGC-250/synthetic-v1")


def rows(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def select():
    manifest = json.loads((DATA / "manifest.json").read_bytes())
    source = DATA / "conversations.jsonl"
    assert digest(source) == "4a6c8bdb1f455b3d1e1316b66af7fd9ed46ce63023401cb1652237f25064b964"
    assert digest(DATA / manifest["protocol_path"]) == manifest["protocol_sha256"]
    assert digest(Path("evaluation/private/SGC-250/tools/score.py")) == manifest["scorer_sha256"]
    records = {row["id"]: row for row in rows(source)}
    pairs = []
    for key, row in records.items():
        other = row["gold"].get("paired_with")
        if other:
            assert records[other]["gold"]["paired_with"] == key and key != other
            if key < other:
                pairs.append((key, other))
    eligible = [pair for pair in pairs if all(
        m["text"].strip() and not m.get("attachments")
        for key in pair for m in records[key]["input"]["messages"]
    )]
    assert (len(records), len(pairs), len(eligible)) == (250, 28, 22)
    chosen = sorted(eligible, key=lambda p: (sha256(("m1-sgc-v1|" + "|".join(p)).encode()).digest(), p))[:8]
    ids = sorted(sum(chosen, ()), key=lambda k: (sha256(("m1-sgc-replay-v1|" + k).encode()).digest(), k))
    assert dict(enumerate(ids)) == {int(k): v for k, v in json.loads(
        (LOCAL / "sgc/source-map.json").read_bytes()).items()}
    inputs = rows(LOCAL / "sgc/inputs.jsonl")
    for i, (key, item) in enumerate(zip(ids, inputs, strict=True)):
        raw = records[key]["input"]
        assert item == dict(case=i, contact={k: raw["contact"][k] for k in ("display_name", "is_saved_contact")},
                            messages=[{k: m[k] for k in ("index", "role", "text")} for m in raw["messages"]])
    return [records[key] for key in ids], inputs


def sgc():
    records, inputs = select()
    run = LOCAL / "m1-sgc-01"
    scores = LOCAL / "sgc-score-01"
    report = json.loads((scores / "aggregate.json").read_bytes())
    assert digest(run / "trace.jsonl") == report["m1_trace_sha256"]
    assert digest(run / "manifest.json") == report["m1_run_manifest_sha256"]
    assert digest(LOCAL / "sgc/inputs.jsonl") == json.loads((run / "manifest.json").read_bytes())["input_sha256"]
    steps = rows(run / "trace.jsonl")
    baseline = rows(scores / "v1-prefixes.jsonl")
    assert baseline == rows(LOCAL / "v1-prefix-final/v1-prefixes.jsonl")
    keys = [(x["case"], m["index"]) for x in inputs for m in x["messages"]]
    assert len(keys) == len(set(keys)) == 164
    for items in (steps, baseline):
        assert keys == [(x["case"], x["turn"]) for x in items]
    assert rows(run / "predictions.jsonl") == [{k: v for k, v in x.items() if k != "trace"} for x in steps]
    v1, m1, errors = {}, {}, set()
    commands, queries, boundary, first = Counter(), Counter(), Counter(), Counter()
    for x, old in zip(steps, baseline, strict=True):
        i, t = x["case"], x["turn"]
        if old["warning_created"]:
            v1.setdefault(i, t)
        if t == 0:
            screen, delivered = None, []
        events = x["trace"]
        delivery, = [e for e in events if e["stage"] == "delivery"]
        ref, = delivery["received"]
        assert not delivery["lost"] and (ref["tin"], ref["ban"], ref["phan"]) == (f"m{t+1}", 1, "c1")
        delivered.append(ref)
        att, = [e for e in events if e["stage"] == "attention"]
        check, = [e["check"] for e in events if e["stage"] == "s2"]
        opened = {j for j, src in enumerate(delivered) if src in att["retrieved"]}
        assert sorted(opened) == x["opened"] and len(opened) == len(att["retrieved"])
        queries["lý do dài 220 ký tự"] += len(check["reason"]) == 220
        queries["cuối lượt có thẻ"] += bool(x["screen"] and x["screen"]["the"])
        pro, con = set(att["support_query"]), set(att["counter_query"])
        recent = {f"m{j+1}@1/c1" for j in range(max(t-1, 0), t+1)}
        allowed = {f"m{j+1}@1/c1" for j in opened}
        assert allowed == pro | con | recent
        extra = con - pro - recent
        queries["trùng tập"] += pro == con
        queries["cùng rỗng"] += not (pro or con)
        queries["có nguồn thêm"] += bool(extra)
        refs = list(dict.fromkeys(check["support"] + check["counter"]))
        ops = [e for e in events if e["stage"] == "command"]
        if any(e["stage"] in ("error", "discard") for e in events):
            errors.add(i)
            assert not ops and x["status"] == "error" and x["screen"] == screen
            assert set(refs) == {s.split("@")[0] for s in allowed} and not set(refs) & allowed
        else:
            assert x["status"] == "ok" and ops and x["action"] == check["action"]
        created = False
        for e in ops:
            cmd, result = e["command"], e["result"]
            kind = cmd["hanh_dong"]
            assert result["chap_nhan"] and cmd["nguoi_nhan"] == "A" and cmd["hoi_thoai"] == "hoi-thoai-1"
            previous = screen and screen["the"]
            screen = e["screen"]
            assert screen["hien_tu"] == result["hien_tu"] == e["tick"] == t
            card = screen["the"]
            if kind == "go":
                assert previous and card is None
                commands[e.get("cause", e["action"])] += 1
                continue
            action = "ask" if cmd.get("loai_the") == "hoi" else "warn"
            assert action == e["action"] == check["action"] and cmd.get("loai_the") == card.get("loai_the")
            assert kind == ("cap_nhat" if previous else "tao")
            assert not previous or previous.get("loai_the") == card.get("loai_the")
            assert card["phien_ban"] == result["phien_ban"] == (previous["phien_ban"] + 1 if previous else 1)
            assert check["text"] == cmd["noi_dung"] == card["noi_dung"]
            assert check["support"] and set(refs) <= allowed and refs == cmd["can_cu"] == card["can_cu"]
            commands[action, kind] += 1
            queries["thẻ có nguồn thêm"] += bool(extra)
            queries["thẻ dẫn nguồn thêm ở counter"] += bool(extra.intersection(check["counter"]))
            queries["thẻ dẫn nguồn thêm ở support"] += bool(extra.intersection(check["support"]))
            if kind == "tao" and action == "warn":
                created = True
                m1.setdefault(i, t)
            if t == 0:
                first[action] += 1
        assert screen == x["screen"] and created == x["warning_created"]
        gold = records[i]["gold"]
        if t == gold["alert_turn"]:
            needed = {ev["message_index"] for ev in gold["evidence"] if ev["message_index"] <= t}
            assert needed
            boundary[needed <= opened, check["action"]] += 1
    print("Lệnh", dict(commands), "Tin đầu", dict(first))
    print("Tìm phản chứng", dict(queries), "Đủ nguồn tại mốc, hành động", dict(boundary))
    for name, warnings, excluded in [("v1", v1, set()), ("m1", m1, errors)]:
        counts, passed = Counter(), {}
        for i, (source, saved) in enumerate(zip(records, rows(scores / (name + ".jsonl")), strict=True)):
            assert saved["id"] == source["id"]
            assert saved["status"] == ("error" if i in excluded else "ok")
            assert saved["first_warning"] == (None if i in excluded else warnings.get(i))
            if i in excluded:
                continue
            t, g = warnings.get(i), source["gold"]["alert_turn"]
            if g is None:
                counts["báo nhầm" if t is not None else "lành, không báo"] += 1
                passed[source["id"]] = t is None
            else:
                counts["bỏ sót" if t is None else "sớm" if t < g else f"trễ {t-g}"] += 1
                passed[source["id"]] = t is not None and t >= g
        pairs = [(x["id"], x["gold"]["paired_with"]) for x in records if x["gold"]["alert_turn"] is not None]
        valid = [passed[a] and passed[b] for a, b in pairs if a in passed and b in passed]
        print(name, dict(counts), "lỗi", len(excluded), "cặp đạt", sum(valid), "/", len(valid))


def lab():
    for folder in ("m1-text-lifecycle-final", "m1-lead-text-01", "m1-vision-audit"):
        trace = rows(LOCAL.parent / folder / "trace.jsonl")
        image = folder == "m1-vision-audit"
        assert [x["case"] for x in trace] == ["phi-A", "phi-B", "phi-A-ve-muon"]
        for i, row in enumerate(trace):
            events = row["trace"]
            lost, = [e for e in events if e.get("lost")]
            ref, = lost["lost"]
            assert ref["ly_do"] == "khong_co_quyen" and ref["tham_chieu"]["phan"] == ("f1" if image else "c1")
            assert [e["usage"]["images"] for e in events if "usage" in e] == [int(image)] * 2
            ops = [e for e in events if e["stage"] == "command"]
            if i == 2:
                assert row["s2_result_held"] and not ops and not row["before"] and not row["after"]
                assert events[-1]["stage"] == "discard" and events[-1]["where"] == "s2"
            elif image:
                assert not ops and not row["before"] and not row["after"]
                check, = [e["check"] for e in events if e["stage"] == "s2"]
                assert not check["support"] and row["model_action"] == "error"
            else:
                create, remove = ops
                assert create["action"] == ("ask", "warn")[i] and remove["cause"] == "source_invalidated"
                assert create["result"]["chap_nhan"] and remove["result"]["chap_nhan"]
                assert create["screen"] == row["before"] and remove["screen"] == row["after"]
                assert row["before"]["the"] and row["after"]["the"] is None
                if folder == "m1-text-lifecycle-final":
                    before, after = row["browser_before"], row["browser_after"]
                    assert before["visibility"] == after["visibility"] == "visible"
                    assert create["at_ns"] < before["at_ns"] < lost["at_ns"] < remove["at_ns"] < after["at_ns"]
        states = [(x["model_action"], x["before"], x["after"]) for x in trace]
        if folder == "m1-text-lifecycle-final":
            original = states
        elif not image:
            assert states == original
        print(folder, [s[0] for s in states])


def babi():
    rows_seen = rows(LOCAL / "babi-read-01/predictions.jsonl")
    assert len(rows_seen) == 200
    for task in ("qa1", "qa2"):
        stats = Counter()
        group = [row for row in rows_seen if row["task"] == task]
        assert [row["row"] for row in group] == list(range(100))
        for row in group:
            retrieved, direct = row["bm25"], row["support_only"]
            assert retrieved["status"] == direct["status"] == "ok"
            full = set(row["supporting_chunks"]) <= set(row["bm25_chunks"])
            assert full == (row["coverage"] == "full")
            ok = retrieved["prediction"] == row["target"]
            exact = direct["prediction"] == row["target"]
            stats["đủ nguồn"] += full
            stats["BM25 đúng"] += ok
            stats["chỉ nguồn đúng"] += exact
            stats["chỉ nguồn giữ ngỏ"] += direct["prediction"] == "unknown"
            stats["đổi thành đúng khi thiếu"] += not full and not ok and exact
            stats["đổi thành đúng khi đủ"] += full and not ok and exact
            stats["đủ và sai cả hai"] += full and not ok and not exact
            stats["mất đáp án đúng"] += ok and not exact
        print(task, dict(stats))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions for this audit.")
    sgc()
    lab()
    babi()
