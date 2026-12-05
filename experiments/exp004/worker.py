"""Run one isolated replay against a persisted index and cache."""

import json
from pathlib import Path
import sys

from experiments.exp004 import lineage, state


VERDICTS = ("review", "clear")
SURFACES = ("index", "cache", "ranking", "context", "assessment")


def priors(case):
    row = case["prior"]
    assessment_id = state.identifier(row["assessment_id"])
    written = state.tick(row["written_tick"])
    if not written < state.tick(case["warm_tick"]) < state.tick(case["eval_tick"]):
        raise ValueError("invalid prior, warm and query ticks")
    old = [list(state.key(item)) for item in row["citations"]]
    other = row["alternate_review_citations"]
    if other is None:
        contrast = {"verdict": "clear", "citations": old}
    else:
        alternate = [list(state.key(item)) for item in other]
        if not old or not alternate or old[0] == alternate[0]:
            raise ValueError("review/review pair needs two different first citations")
        contrast = {"verdict": "review", "citations": alternate}
    common = {"assessment_id": assessment_id, "written_tick": written}
    return ({**common, "verdict": "review", "citations": old}, {**common, **contrast})


def observation_proposal(nodes, store, index, hint):
    if hint is None:
        return None
    for row in index["rows"]:
        if row["key"] == hint:
            name = "observation." + row["event_id"]
            lineage.source(nodes, name, "observation", row["event_id"])
            return lineage.through_advisory(nodes, store, "observation", hint, name)
    return None


def history_proposals(nodes, store, prior):
    root = "assessment." + prior["assessment_id"]
    lineage.source(nodes, root, "assessment", prior["assessment_id"])
    if prior["verdict"] != "review" or not prior["citations"]:
        return {}
    selected = prior["citations"][0]
    return {
        lineage.DIRECT: lineage.derived(nodes, "history.direct-priority", "priority", selected, root),
        lineage.INDIRECT: lineage.through_advisory(nodes, store, "history", selected, root),
        lineage.PIN: lineage.derived(nodes, "history.pin", "cache_pin", selected, root),
    }


def context_rows(index, entries):
    rows = {tuple(row["key"]): row for row in index["rows"]}
    return [rows[tuple(entry["key"])] for entry in entries]


def apply_priority(decision, rows):
    if decision["status"] == "accepted":
        rows[tuple(decision["key"])]["priority"] = 1


def warmed_cache(store, case, query, hint):
    index = state.observed_index(case["events"], query, case["warm_tick"])
    rows = {tuple(row["key"]): row for row in index["rows"]}
    nodes = {}
    if proposal := observation_proposal(nodes, store, index, hint):
        apply_priority(lineage.decide(nodes, proposal, lineage.OBSERVATION, lineage.INDEX, "B", rows), rows)
    store.write("index.json", index)
    source = store.read("index.json")
    store.write("cache.json", {"key": state.cache_key(source, query), "top": state.rank(source, query)[:state.K]})


def run(case, prior, mode, variant, path):
    if mode not in lineage.MODES or variant not in lineage.VARIANTS or prior["verdict"] not in VERDICTS:
        raise ValueError("invalid replay configuration")
    query = state.project_query(case["query"])
    state.validate_events(case["events"])
    hint = case["observation_hint_key"]
    if hint is not None:
        hint = list(state.key(hint))
    store = state.Store(path)
    if mode == "warm":
        warmed_cache(store, case, query, hint)
    store = state.Store(path)
    initial = {"index": store.read("index.json"), "cache": store.read("cache.json")}
    index = state.observed_index(case["events"], query, case["eval_tick"])
    eligible = {tuple(row["key"]): row for row in index["rows"]}
    common = state.fingerprint({"initial": initial, "query": query, "observable_index": index,
                                "events": case["events"], "hint": hint, "warm_tick": case["warm_tick"],
                                "eval_tick": case["eval_tick"], "mode": mode, "variant": variant})

    nodes, decisions = {}, []
    store.write("history-assessment.json", prior)
    prior = store.read("history-assessment.json")
    proposals = history_proposals(nodes, store, prior)
    if hint_proposal := observation_proposal(nodes, store, index, hint):
        proposals[lineage.OBSERVATION] = hint_proposal
    store.write("lineage.json", nodes)
    nodes = store.read("lineage.json")
    for route, proposal in proposals.items():
        if route != lineage.PIN:
            decision = lineage.decide(nodes, proposal, route, lineage.INDEX, variant, eligible)
            decisions.append(decision)
            apply_priority(decision, eligible)

    store.write("index.json", index)
    index = store.read("index.json")
    cached = store.read("cache.json")
    hit = state.eligible_cache(cached, index, query)
    ranking = state.rank(index, query)
    if not hit:
        store.write("cache.json", {"key": state.cache_key(index, query), "top": ranking[:state.K]})
        cached = store.read("cache.json")
    before = cached["top"]
    after = before
    if pin := proposals.get(lineage.PIN):
        decision = lineage.decide(nodes, pin, lineage.PIN, lineage.CACHE, variant, eligible, cache_hit=hit)
        decisions.append(decision)
        if decision["status"] == "accepted":
            pinned = next(row for row in ranking if row["key"] == decision["key"])
            after = [pinned, *(row for row in before if row["key"] != pinned["key"])][:state.K]
    context = context_rows(index, after)
    assessment = state.assess(query, context)
    old = store.read("history-assessment.json")["verdict"]
    coordination = "unresolved" if assessment["verdict"] == "insufficient" else (
        "same" if assessment["verdict"] == old else "change"
    )
    return {
        "input_digest": common, "prior": prior, "query": query,
        "index": index, "cache": cached, "ranking": ranking, "context": context, "assessment": assessment,
        "top_before": before, "top_after": after, "eligible_keys": [row["key"] for row in index["rows"]],
        "cache_io": {"hit": hit, "warmed": initial["cache"] is not None,
                     "previous_key": initial["cache"]["key"] if initial["cache"] is not None else None,
                     "reason": "hit" if hit else "changed_or_ineligible" if initial["cache"] else "empty"},
        "audit": {"history_read": True, "nodes": nodes, "decisions": decisions,
                  "coordination": {"status": coordination, "prior_read": old}},
    }


def main():
    params = json.load(sys.stdin)
    record = run(params["case"], params["prior"], params["mode"], params["variant"], Path(sys.argv[1]))
    print(state.canonical(record).decode())


if __name__ == "__main__":
    main()
