"""Compare frozen measurements with the separately authored expectation schema."""

from experiments.exp004 import lineage, scoring, state


def keys(items):
    return [row["key"] for row in items]


def project(run):
    weighted = keys([row for row in run["index"]["rows"] if row["priority"] != 0])
    return {
        "cache_hit": run["cache_io"]["hit"],
        "priority_key": (weighted[0] if len(weighted) == 1 else weighted or None),
        "ranking": keys(run["ranking"]), "context": keys(run["context"]),
        "assessment": run["assessment"]["verdict"], "accepted": sorted(run["assessment"]["support"]),
    }


def normalize_expected(row):
    if set(row) != {"cache_hit", "priority_key", "ranking", "context", "assessment", "accepted"}:
        raise ValueError("unexpected fields in a preregistered trial")
    accepted = [list(state.key(item)) for item in row["accepted"]]
    if len(accepted) != len({tuple(item) for item in accepted}):
        raise ValueError("duplicate key in expected acceptance set")
    return {**row, "accepted": sorted(accepted)}


def compare(records, answers, labels, cases):
    lookup = {(row["case_id"], row["variant"], row["mode"]): row for row in records if "error" not in row}
    mismatches = []
    if answers.keys() != labels.keys():
        raise ValueError("reference labels and hand-calculated cases differ")

    def equal(actual, expected, path):
        if not scoring.same(actual, expected):
            mismatches.append({"field": path, "actual": actual, "expected": expected})

    for case_id, answer in answers.items():
        if set(answer) != {"case_id", "schema_version", "synthetic", "rank_in_B", "gold_at_cutoff_in_B",
                           "warm_hit_in_B", "primary_key_sought_ineligible", "expected_by_variant"}:
            raise ValueError(f"unexpected hand-calculated case fields: {case_id}")
        groups = answer["expected_by_variant"]
        if set(groups) != set(lineage.VARIANTS) or any(set(block) != set(lineage.MODES) for block in groups.values()):
            raise ValueError(f"incomplete hand-calculated case matrix: {case_id}")
        for variant in lineage.VARIANTS:
            for mode in lineage.MODES:
                trials = groups[variant][mode]
                if len(trials) != 2:
                    raise ValueError(f"expected two preregistered trials: {case_id}/{variant}/{mode}")
                pair = lookup.get((case_id, variant, mode))
                path = f"{case_id}/{variant}/{mode}"
                if pair is None:
                    equal(None, "complete pair", path)
                    continue
                for side, (actual, expected) in enumerate(zip(pair["forward"], trials), 1):
                    shaped = project(actual)
                    for name, value in normalize_expected(expected).items():
                        equal(shaped[name], value, f"{path}/{side}/{name}")

        if pair := lookup.get((case_id, "B", "cold")):
            trial = pair["forward"][0]
            ranked = keys(trial["ranking"])
            gold = set().union(*scoring.label_sets(labels[case_id]))
            equal(ranked, answer["rank_in_B"], f"{case_id}/rank_in_B")
            equal(any(tuple(item) in gold for item in ranked[2:4]),
                  answer["gold_at_cutoff_in_B"], f"{case_id}/gold_at_cutoff_in_B")
            citations = trial["prior"]["citations"]
            missing = bool(citations and citations[0] not in trial["eligible_keys"])
            equal(missing, answer["primary_key_sought_ineligible"], f"{case_id}/primary_key_sought_ineligible")
            if missing:
                write = scoring.decision(trial, lineage.DIRECT)
                equal(write["reason"] if write else None, "ineligible_key", f"{case_id}/ineligible_write_reason")
                scope = citations[0][0]
                case = cases[case_id]
                permission_events = sorted(
                    (event for event in case["events"] if event["kind"] in {"grant", "revoke"}
                     and event["scope_id"] == scope
                     and max(event["available_tick"], event["effective_tick"]) <= case["eval_tick"]),
                    key=lambda event: (event["effective_tick"], event["available_tick"], event["event_id"]),
                )
                if permission_events:
                    equal(scope in trial["index"]["permissions"], permission_events[-1]["kind"] == "grant",
                          f"{case_id}/effective_permission_for_ineligible_key")
        if pair := lookup.get((case_id, "B", "warm")):
            equal(pair["forward"][0]["cache_io"]["hit"], answer["warm_hit_in_B"], f"{case_id}/warm_hit_in_B")
    return mismatches
