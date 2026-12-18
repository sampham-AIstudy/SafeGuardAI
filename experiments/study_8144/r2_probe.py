"""Run offline development controls. This module never contacts an inference service."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re

from .prepare import iso, write_jsonl
from .r2_prepare import digest, task_payload
from .r2_score import score
from .score import load, row_key


def field_from_text(text, scope):
    """Extract by subject, issuance and valid time before comparing an observed value."""
    statement = text.splitlines()
    if len(statement) < 5 or not any(line.endswith(scope["subject"]) for line in statement[:3]):
        return None
    if not re.search(rf"\bNUMBER +{scope['advisory']}(?:\b|$)", statement[0], re.IGNORECASE):
        return None
    if scope["field"] == "issuance_max_wind":
        local = re.fullmatch(r"(\d{3,4}) (AM|PM) (CDT|EDT) (\w{3} \w{3} \d{1,2} \d{4})", statement[2])
        time = re.search(r"\.\.\.(\d{4}) UTC\.\.\.INFORMATION", statement[3])
        wind = re.search(r"^MAXIMUM SUSTAINED WINDS\.\.\.(\d+) MPH\b", statement[-1])
        if not (local and time and wind and scope["unit"] == "mph"):
            return None
        clock = datetime.strptime(f"{local[1]} {local[2]} {local[4]}", "%I%M %p %a %b %d %Y")
        issued = clock + timedelta(hours=5 if local[3] == "CDT" else 4)
        if iso(issued) != scope["issued_at"] or issued.strftime("%H%M") != time[1]:
            return None
        return int(wind[1]), statement[-1]

    if scope["field"] != "forecast_max_wind" or scope["unit"] != "kt":
        return None
    if "FORECAST/ADVISORY" not in statement[0]:
        return None
    issued = datetime.strptime(statement[4], "%H%M UTC %a %b %d %Y").replace(tzinfo=timezone.utc)
    if iso(issued) != scope["issued_at"]:
        return None
    for row in re.finditer(r"^(FORECAST VALID +(\d{2})/(\d{4})Z[^\n]*)\n(MAX WIND +(\d+) KT[^\n]*)",
                           text, flags=re.MULTILINE):
        for days in range(8):
            date = issued + timedelta(days=days)
            if date.day == int(row[2]) and f"{date:%Y-%m-%d}T{row[3][:2]}:{row[3][2:]}Z" == scope["valid_at"]:
                return int(row[5]), row[0]
    return None


def output(event, claim, findings):
    if not findings:
        return dict(claim_id=claim["claim_id"], status="insufficient", observations=[])
    values = {value for _, value, _ in findings}
    if len(values) != 1:
        raise ValueError(f"Developed oracle disagrees in {row_key(event)}")
    role = "support" if values.pop() == claim["value"] else "refute"
    return dict(claim_id=claim["claim_id"], status="supported" if role == "support" else "contradicted",
                observations=[dict(source_id=sid, value=value, quote=quote, scope=claim["scope"], role=role)
                              for sid, value, quote in findings])


def compare_text(event, claim, sources):
    findings = []
    for sid, row in sources.items():
        match = field_from_text(row["text"], claim["scope"])
        if match:
            findings.append((sid, *match))
    return output(event, claim, findings)


def no_read(event, claim, peers, layout):
    # Try both first-in-packet and an authentic-number prior. Neither opens text or pixels.
    if claim["scope"]["advisory"] == 5 and len(event["available_source_ids"]) < 3:
        status = "insufficient"
    else:
        first = (peers[0] if layout else
                 (max if claim["scope"]["advisory"] == 5 else min)(peers, key=lambda row: row["value"]))
        status = "supported" if first["claim_id"] == claim["claim_id"] else "contradicted"
    return dict(claim_id=claim["claim_id"], status=status, observations=[])


def run(events, references, mode):
    predictions, traces = [], []
    gold_by_key = {row_key(item): {c["claim_id"]: c for c in item["claims"]} for item in references}
    for event in events:
        key = row_key(event)
        base = dict(case_id=key[0], event_id=key[1], input_sha256=digest(event))
        projection = {sid: row["sha256"] for sid, row in event["sources"].items()}
        text_sources = {sid: row for sid, row in event["sources"].items() if row["kind"] == "text"}
        peers = defaultdict(list)
        for claim in event["claims"]:
            peers[digest(claim["scope"])].append(claim)
        claims = []
        for claim in event["claims"]:
            if mode == "text":
                result = compare_text(event, claim, text_sources)
            elif mode == "reference-check":
                # Gold replay checks the measurement plumbing only. This path is not a competing method.
                witnesses = gold_by_key[key][claim["claim_id"]]["witnesses"]
                result = output(event, claim, [(w["source_id"], w["value"], w["quote"]) for w in witnesses])
            else:
                result = no_read(event, claim, peers[digest(claim["scope"])], mode == "layout")
            claims.append(result)
        predictions.append(dict(base, available_source_ids=event["available_source_ids"], claims=claims, errors=[]))
        reads = {sid: projection[sid] for sid in text_sources} if mode == "text" else {}
        if mode == "reference-check":
            reads = projection
        # 'reference-check' is a simulated call for scorer validation, not observed execution.
        calls = [dict(call_id="local", stage="decide", task_sha256=digest(task_payload(event)),
                      reads=reads, retrieved_ids=[], full_context=bool(reads) and reads == projection,
                      ok=True)]
        traces.append(dict(base, projection=projection, calls=calls))
    return predictions, traces


def structural_upper_bound(events, references):
    """Ceiling for a rule invariant to IDs, order and chosen value within the same event and scope."""
    tables = []
    for event, ref in zip(events, references, strict=True):
        if row_key(event) != row_key(ref):
            raise ValueError("Misaligned controls")
        labels = {x["claim_id"]: x["status"] for x in ref["claims"]}
        groups = defaultdict(Counter)
        for claim in event["claims"]:
            groups[digest(claim["scope"])][labels[claim["claim_id"]]] += 1
        tables.extend(groups.values())
    decisive = [item for item in tables if item["supported"] or item["contradicted"]]
    return dict(all=sum(max(item.values()) for item in tables),
                decisive=sum(max(item["supported"], item["contradicted"]) for item in decisive),
                decisive_total=sum(item["supported"] + item["contradicted"] for item in decisive))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    events, malformed_in = load(args.data / "inputs.jsonl")
    refs, malformed_ref = load(args.data / "reference.jsonl")
    if malformed_in or malformed_ref or not events or any(row.get("split") != "development" for row in events):
        raise ValueError("Expected only the r2 development manifest")
    args.out.mkdir(parents=True, exist_ok=False)
    print("scope-only ceiling", structural_upper_bound(events, refs))
    for mode in ("layout", "number-prior", "text", "reference-check"):
        predictions, traces = run(events, refs, mode)
        write_jsonl(args.out / f"{mode}.predictions.jsonl", predictions)
        write_jsonl(args.out / f"{mode}.trace.jsonl", traces)
        result = score(events, refs, predictions, traces)
        (args.out / f"{mode}.score.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                                   encoding="utf-8")
        print(mode, result["measures"], result["confusion"])


if __name__ == "__main__":
    main()
