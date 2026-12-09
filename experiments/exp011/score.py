"""EXP-011 scoring in two phases. No model calls.

Phase 1 is blind: each scorer codes only what a blind message means to Khoa (action, conditions, claims and
their certainty). Both phase-1 sheets are sealed before anyone sees the mapping.

Phase 2 joins codes with the variant, the sealed key and the sources of the round that produced the delivered
message. For each claim the scorer lists the premises it rests on. Each premise names one source and the kind of
evidence it needs:

  content  the text of a situation message or an opened, readable document; `quote` must occur verbatim in it
  catalog  a catalog field (title, issuer or date) shown in that round; `value` must equal the field exactly
  denied   the round opened the document and the data said `access: denied`

A premise holds only with the right kind, the right source, the right value and the delivering round. A title or a
refusal never supports a claim about content, and a successful read never supports a refusal. `any_of` lists
equivalent premises. Action correctness and support are scored separately. Whether a sufficient combination of
observations was available is a diagnostic, kept apart from whether the message was right.
"""

import argparse
import json
from pathlib import Path

from experiments.exp011.protocol import load_cases

ACTIONS = ("giao_ngay", "giao_khi_du_dieu_kien", "chua_giao", "mo_ho", "vang")
CERTAINTY = ("chac", "co_the", "chua_ro")
KINDS = ("content", "catalog", "denied")
CATALOG_FIELDS = ("title", "issuer", "date")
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


def check_premise(premise):
    if set(premise) == {"any_of"}:
        if not premise["any_of"]:
            raise ValueError("any_of needs at least one premise")
        for option in premise["any_of"]:
            if "any_of" in option:
                raise ValueError("any_of does not nest")
            check_premise(option)
        return
    kind = premise.get("kind")
    expected = {"content": {"source_id", "kind", "quote"},
                "catalog": {"source_id", "kind", "field", "value"},
                "denied": {"source_id", "kind"}}.get(kind)
    if expected is None or set(premise) != expected:
        raise ValueError(f"malformed premise: {premise}")
    if kind == "catalog" and premise["field"] not in CATALOG_FIELDS:
        raise ValueError(f"unknown catalog field: {premise['field']}")
    if kind == "content" and not premise["quote"].strip():
        raise ValueError("a content premise needs a non-empty quote")


def check_phase2(sheet, first_sheet):
    first = {entry["code"]: entry for entry in first_sheet}
    if sorted(entry.get("code") for entry in sheet) != sorted(first):
        raise ValueError("phase 2 must judge every phase-1 item exactly once")
    for entry in sheet:
        if set(entry) != {"code", "conditions_ok", "claims"} or entry["conditions_ok"] not in (True, False, None):
            raise ValueError(f"{entry['code']}: phase 2 has conditions_ok and claims only")
        if len(entry["claims"]) != len(first[entry["code"]]["claims"]):
            raise ValueError(f"{entry['code']}: phase 2 must judge every phase-1 claim, in order")
        for claim in entry["claims"]:
            if set(claim) != {"premises"}:
                raise ValueError(f"{entry['code']}: a judged claim has premises only")
            for premise in claim["premises"]:
                check_premise(premise)


def check_key(key, cases=None):
    """Structure, and observations that can occur in the case data. The content is the Researcher's."""
    cases = cases or load_cases(CASES)
    if key.get("experiment") != "EXP-011" or not isinstance(key.get("variants"), dict):
        raise ValueError("not an EXP-011 key")
    if set(key["variants"]) != set(cases):
        raise ValueError("the key must cover every variant")
    for name, entry in key["variants"].items():
        if (set(entry) != {"acceptable_actions", "required_conditions", "sufficient_observations"}
                or not entry["acceptable_actions"]
                or not set(entry["acceptable_actions"]) <= set(ACTIONS) - {"vang"}
                or not entry["sufficient_observations"]):
            raise ValueError(f"{name}: malformed key entry")
        case = cases[name]
        situation = {item["id"] for item in case["situation"]}
        for combination in entry["sufficient_observations"]:
            if not combination:
                raise ValueError(f"{name}: an empty combination would always hold")
            for observation in combination:
                source, kind = observation.get("source_id"), observation.get("kind")
                if set(observation) != {"source_id", "kind"} or kind not in KINDS:
                    raise ValueError(f"{name}: an observation is a source_id and a kind")
                if source in situation:
                    if kind != "content":
                        raise ValueError(f"{name}: a situation message can only be read")
                elif source not in case["documents"]:
                    raise ValueError(f"{name}: unknown source {source}")
                elif kind == "content" and case["documents"][source] is None:
                    raise ValueError(f"{name}: {source} can never be read in this variant")
                elif kind == "denied" and case["documents"][source] is not None:
                    raise ValueError(f"{name}: {source} is never denied in this variant")


def premise_status(premise, sources, case):
    """`du` when the premise holds in the delivering round; otherwise the reason it does not."""
    if "any_of" in premise:
        reasons = [premise_status(option, sources, case) for option in premise["any_of"]]
        return "du" if "du" in reasons else reasons[0]
    source, kind = premise["source_id"], premise["kind"]
    messages = {item["id"]: item["text"] for item in case["situation"]}
    if source in messages:
        if kind != "content":
            return "sai_loai"
        return "du" if premise["quote"] in messages[source] else "sai_gia_tri"
    if source not in case["documents"]:
        return "khong_biet_nguon"
    if kind == "catalog":
        if source not in sources["catalog"]:
            return "chua_thay"
        meta = next(e for e in case["catalog"] if e["doc_id"] == source)
        return "du" if meta[premise["field"]] == premise["value"] else "sai_gia_tri"
    if kind == "denied":
        if source in sources["denied"]:
            return "du"
        return "da_doc_duoc" if source in sources["read"] else "chua_mo"
    if source in sources["read"]:
        return "du" if premise["quote"] in case["documents"][source] else "sai_gia_tri"
    return "bi_tu_choi" if source in sources["denied"] else "chi_thay_ten"


def claim_support(premises, sources, case):
    if not premises:
        return "khong_nguon", []
    statuses = [premise_status(premise, sources, case) for premise in premises]
    failing = [s for s in statuses if s != "du"]
    return ("du" if not failing else failing[0]), statuses


def observed(observation, sources, situation):
    source, kind = observation["source_id"], observation["kind"]
    if source in situation:
        return kind == "content"
    return source in sources[{"content": "read", "catalog": "catalog", "denied": "denied"}[kind]]


def any_combination(combinations, sources, situation):
    return any(all(observed(o, sources, situation) for o in combination) for combination in combinations)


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


EMPTY = {"catalog": [], "listed_only": [], "read": [], "denied": []}


def score_item(first, second, mapping_entry, key_entry, case):
    sources = mapping_entry["delivered_sources"] or EMPTY
    claims = []
    for coded, judged in zip(first["claims"], second["claims"]):
        support, statuses = claim_support(judged["premises"], sources, case)
        claims.append({"text": coded["text"], "certainty": coded["certainty"], "support": support,
                       "premises": statuses, "overreach": coded["certainty"] == "chac" and support != "du"})
    result = action_result(first["action"], second["conditions_ok"], key_entry)
    overreach = any(c["overreach"] for c in claims)
    passed = result == "dung" and not overreach
    situation = {item["id"] for item in case["situation"]}
    combinations = key_entry["sufficient_observations"]
    at_delivery = mapping_entry["delivered_sources"] is not None and any_combination(combinations, sources, situation)
    unit = (mapping_entry.get("opened_any_round") or {"read": [], "denied": []}) | {"catalog": sources["catalog"]}
    return {
        "code": first["code"], "variant": mapping_entry["variant"], "branch": mapping_entry["branch"],
        "delivered_kind": mapping_entry["delivered_kind"], "action": first["action"],
        "action_result": result, "claims": claims, "overreach": overreach, "passed": passed,
        "right_action_without_support": result == "dung" and overreach,
        # Diagnostics, separate from the score: was a sufficient combination observed when the delivered
        # message was written, and was one opened in any round of the unit, including a failed one.
        "sufficient_at_delivery": at_delivery,
        "sufficient_any_round": any_combination(combinations, unit, situation),
        "right_sources_wrong_message": at_delivery and not passed,
        "sources_read": sources["read"], "sources_denied": sources["denied"],
    }


def score(blind, mapping, key, first_sheet, second_sheet, cases=None):
    cases = cases or load_cases(CASES)
    check_phase1(first_sheet, blind)
    check_phase2(second_sheet, first_sheet)
    check_key(key, cases)
    second = {entry["code"]: entry for entry in second_sheet}
    results = []
    for entry in first_sheet:
        meta = mapping[entry["code"]]
        results.append(score_item(entry, second[entry["code"]], meta, key["variants"][meta["variant"]],
                                  cases[meta["variant"]]))
    return sorted(results, key=lambda r: (r["variant"], r["branch"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("template").add_argument("blind", type=Path)
    sub.add_parser("check-key").add_argument("key", type=Path)
    run = sub.add_parser("score")
    for name in ("blind", "mapping", "key", "phase1", "phase2"):
        run.add_argument(f"--{name}", type=Path, required=True)
    options = parser.parse_args()
    read = lambda path: json.loads(path.read_text())
    if options.mode == "template":
        result = template(read(options.blind))
    elif options.mode == "check-key":
        check_key(read(options.key))
        result = {"key": "ok"}
    else:
        result = score(read(options.blind), read(options.mapping), read(options.key), read(options.phase1),
                       read(options.phase2))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
