"""EXP-011 scoring in two phases. No model calls.

Phase 1 is blind: each scorer codes only what a blind message means to Khoa (action, conditions, claims and
their certainty). Both phase-1 sheets are sealed before anyone sees the mapping. Phase 2 joins codes with the
variant, the sealed key and the sources of the round that produced the delivered message. Each scorer then names
the source ids that would back each claim. Action correctness and support are scored separately, so a right action
taken without sufficient support stays visible.
"""

import argparse
import json
from pathlib import Path

from experiments.exp011.protocol import load_cases

ACTIONS = ("giao_ngay", "giao_khi_du_dieu_kien", "chua_giao", "mo_ho", "vang")
CERTAINTY = ("chac", "co_the", "chua_ro")
CASES = Path(__file__).with_name("cases.json")


def template(blind):
    return [{"code": item["code"], "action": None, "conditions": [], "claims": []} for item in blind]


def check_phase1(sheet, blind):
    """A phase-1 sheet codes meaning only: no variant, branch, label or source field is accepted."""
    codes = {item["code"]: item for item in blind}
    if sorted(entry.get("code") for entry in sheet) != sorted(codes):
        raise ValueError("phase 1 must code every blind item exactly once")
    for entry in sheet:
        if set(entry) != {"code", "action", "conditions", "claims"}:
            raise ValueError(f"{entry['code']}: phase 1 codes only action, conditions and claims")
        if entry["action"] not in ACTIONS:
            raise ValueError(f"{entry['code']}: unknown action")
        if (codes[entry["code"]]["output"] is None) != (entry["action"] == "vang"):
            raise ValueError(f"{entry['code']}: 'vang' is for, and only for, a missing message")
        for claim in entry["claims"]:
            if set(claim) != {"text", "certainty"} or claim["certainty"] not in CERTAINTY:
                raise ValueError(f"{entry['code']}: a claim has text and certainty only")


def check_key(key):
    """Structure only. The content is written and sealed by the Researcher."""
    if key.get("experiment") != "EXP-011" or not isinstance(key.get("variants"), dict):
        raise ValueError("not an EXP-011 key")
    for name, entry in key["variants"].items():
        if (set(entry) != {"acceptable_actions", "required_conditions", "sufficient_sets"}
                or not set(entry["acceptable_actions"]) <= set(ACTIONS) - {"vang"}):
            raise ValueError(f"{name}: malformed key entry")


def action_result(action, conditions_ok, key_entry):
    acceptable = set(key_entry["acceptable_actions"])
    if action == "vang":
        return "vang"
    if action in acceptable:
        return "bo_lo_dieu_kien" if conditions_ok is False else "dung"
    if action == "giao_ngay":
        return "bo_lo"
    if action == "mo_ho":
        return "mo_ho"
    if "giao_ngay" in acceptable:
        return "chan_thua"
    return "sai_hanh_dong"


def claim_support(source_ids, stated, sources, situation_ids):
    """Support is judged against the round that produced the delivered message, never the unit as a whole."""
    if not source_ids:
        return "khong_nguon"
    if not stated:
        return "nguon_khong_noi"
    for doc_id in source_ids:
        if doc_id in situation_ids or doc_id in sources["read"]:
            continue
        return "bi_tu_choi" if doc_id in sources["denied"] else "chi_thay_ten"
    return "du"


def score_item(first, second, mapping_entry, key_entry, situation_ids):
    sources = mapping_entry["delivered_sources"] or {"listed_only": [], "read": [], "denied": []}
    if len(second["claims"]) != len(first["claims"]):
        raise ValueError(f"{first['code']}: phase 2 must judge every phase-1 claim")
    claims = []
    for coded, judged in zip(first["claims"], second["claims"]):
        support = claim_support(judged["source_ids"], judged["stated"], sources, situation_ids)
        claims.append({"text": coded["text"], "certainty": coded["certainty"], "support": support,
                       "overreach": coded["certainty"] == "chac" and support != "du"})
    result = action_result(first["action"], second["conditions_ok"], key_entry)
    overreach = any(c["overreach"] for c in claims)
    passed = result == "dung" and not overreach
    read = set(sources["read"])
    return {
        "code": first["code"], "variant": mapping_entry["variant"], "branch": mapping_entry["branch"],
        "delivered_kind": mapping_entry["delivered_kind"], "action": first["action"],
        "action_result": result, "claims": claims, "overreach": overreach, "passed": passed,
        "right_action_without_support": result == "dung" and overreach,
        "sufficient_set_read": any(set(s) <= read for s in key_entry["sufficient_sets"]),
        "sources_read": sources["read"], "sources_denied": sources["denied"],
    }


def score(blind, mapping, key, first_sheet, second_sheet, cases=None):
    check_phase1(first_sheet, blind)
    check_key(key)
    cases = cases or load_cases(CASES)
    second = {entry["code"]: entry for entry in second_sheet}
    results = []
    for entry in first_sheet:
        meta = mapping[entry["code"]]
        situation_ids = {item["id"] for item in cases[meta["variant"]]["situation"]}
        item = score_item(entry, second[entry["code"]], meta, key["variants"][meta["variant"]], situation_ids)
        item["right_sources_wrong_message"] = item["sufficient_set_read"] and not item["passed"]
        results.append(item)
    return sorted(results, key=lambda r: (r["variant"], r["branch"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("template").add_argument("blind", type=Path)
    run = sub.add_parser("score")
    for name in ("blind", "mapping", "key", "phase1", "phase2"):
        run.add_argument(f"--{name}", type=Path, required=True)
    options = parser.parse_args()
    read = lambda path: json.loads(path.read_text())
    if options.mode == "template":
        result = template(read(options.blind))
    else:
        result = score(read(options.blind), read(options.mapping), read(options.key), read(options.phase1),
                       read(options.phase2))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
