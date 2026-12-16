"""Freeze S1 nominations and source-part lists from the M1 trace by case and turn."""

from dataclasses import dataclass
from hashlib import sha256
import json

from experiments.m1.pipeline import PROPOSAL, source_id


def source_key(ref):
    """Check both the version and delivery turn because the Lab replay session has its own IDs."""
    return source_id(ref), ref["hoi_thoai"], ref["lan_giao"]


@dataclass(frozen=True)
class FrozenTurn:
    s1_sources: tuple
    proposal: dict | None
    s2_sources: tuple | None
    hits: dict

    @classmethod
    def from_row(cls, row):
        stages = {}
        for step in row["trace"]:
            stage = step["stage"]
            if stage in ("start", "s1", "attention"):
                if stage in stages:
                    raise ValueError(f"Vết M1 lặp tầng {stage} ở cùng tiền tố.")
                stages[stage] = step
        start = stages["start"]
        proposal = {key: stages["s1"]["proposal"][key] for key in PROPOSAL} if "s1" in stages else None
        attention = stages.get("attention")
        if attention is None:
            return cls(tuple(map(source_key, start["s1_sources"])), proposal, None, {})
        refs = tuple(map(source_key, attention["retrieved"]))
        if not refs or len(set(refs)) != len(refs) or proposal is None:
            raise ValueError("Vết M1 thiếu đề cử hoặc danh sách nguồn S2 hợp lệ.")
        hits = {field: attention[field] for field in ("support_query", "counter_query")}
        return cls(tuple(map(source_key, start["s1_sources"])), proposal, refs, hits)


def load_frozen(inputs, trace, model, revision):
    input_bytes = inputs.read_bytes()
    manifest_bytes = trace.with_name("manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    if (manifest["input_sha256"] != sha256(input_bytes).hexdigest()
            or manifest["model"] != model or manifest["revision"] != revision):
        raise ValueError("Đầu vào hoặc phiên bản mô hình M1 không khớp manifest.")

    records = [json.loads(line) for line in input_bytes.splitlines()]
    counts = {item["case"]: len(item["messages"]) for item in records}
    if len(counts) != len(records) or not counts or any(count == 0 for count in counts.values()):
        raise ValueError("Danh sách ca đầu vào rỗng hoặc có ca trùng.")
    expected = {(case, turn) for case, count in counts.items() for turn in range(count)}
    trace_bytes = trace.read_bytes()
    frozen = {case: {} for case in counts}
    for line in trace_bytes.splitlines():
        row = json.loads(line)
        key = row["case"], row["turn"]
        if key not in expected:
            raise ValueError(f"Vết M1 có tiền tố trùng hoặc ngoài đầu vào: {key}.")
        expected.remove(key)
        frozen[key[0]][key[1]] = FrozenTurn.from_row(row)
    if expected:
        raise ValueError(f"Vết M1 thiếu {len(expected)} tiền tố đầu vào.")
    return frozen, {"trace_sha256": sha256(trace_bytes).hexdigest(),
                    "manifest_sha256": sha256(manifest_bytes).hexdigest(),
                    "git_head": manifest["git_head"]}
