"""Observe the trust boundary when a technical scorer changes without a new ID."""

from unittest.mock import patch

from .. import compare, report
from ..contract import ContractError
from .test_runner import FlowCase, prediction


def probe():
    flow = FlowCase()
    flow.setUp()
    try:
        a, b, c = (flow.prepare() for _ in range(3))
        for run in (a, b, c):
            row = prediction(run.jsonl("tasks.jsonl")[0]["task_key"])
            row["output"]["word"] += " "
            flow.ingest(run, [row])
        exact = flow.b.score

        def trim(ctx, cid, records):
            adjusted = [dict(r, output={"word": r["output"]["word"].strip()}) for r in records]
            return exact(ctx, cid, adjusted)

        flow.score(a)
        flow.score(c)
        compare.compare(a, c)
        try:
            wrong = compare.compare(a, c, "undeclared_metric")
        except ContractError:
            print("undeclared_metric: rejected")
        else:
            print("undeclared_metric: accepted, unscored =", wrong["paired"]["unscored"])
        try:
            with patch.object(flow.b, "score", trim):
                flow.score(b)
            result = compare.compare(a, b)
            print("same_id_changed_rule: accepted", result["value"])
        except ContractError:
            print("same_id_changed_rule: rejected")
            return
        mode, _ = report.render_comparison(a, b, result, flow.root / "pages")
        print("rendered:", mode)
    finally:
        flow.doCleanups()


if __name__ == "__main__":
    probe()
