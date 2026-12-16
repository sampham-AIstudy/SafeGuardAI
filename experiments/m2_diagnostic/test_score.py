"""Minimal fixture for the scoring path, outside the SGC-250 sample."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from experiments.m2_diagnostic import score
from experiments.m1_diagnostic import sgc


def ref(turn):
    return {"tin": f"m{turn + 1}", "ban": 1, "phan": "c1", "hoi_thoai": score.CONV, "lan_giao": f"p{turn}"}


def delivery(turn):
    return {"stage": "delivery", "received": [ref(turn)], "lost": [], "blocked": []}


def prefix(turn, events, screen, *, status="ok", action="silent"):
    return {"case": 0, "turn": turn, "trace": [delivery(turn), *events],
            "screen": screen, "status": status, "action": action, "warning_created": False}


def ask(op, version, text):
    card = {"noi_dung": text, "can_cu": ["m1@1/c1"], "loai_the": "hoi", "phien_ban": version}
    return {"stage": "command", "command": {"hanh_dong": op, "nguoi_nhan": "A",
            "hoi_thoai": score.CONV, **{k: card[k] for k in ("noi_dung", "can_cu", "loai_the")}},
            "result": {"chap_nhan": True, "phien_ban": version}, "screen": {"the": card}}


class M2ScoreTests(unittest.TestCase):
    def test_compares_proposal_and_order_and_recognizes_m2_assessment(self):
        proposal = {"interpretations": ["a", "b"], "support_query": "a", "counter_query": "b"}
        steps = [
            {"stage": "start", "s1_sources": [ref(0), ref(1)]},
            {"stage": "s1", "proposal": proposal},
            {"stage": "attention", "retrieved": [ref(0), ref(1)],
             "support_query": ["m1@1/c1"], "counter_query": ["m2@1/c1"]},
            {"stage": "s2", "check": {}},
        ]
        base = prefix(1, steps, None) | {"opened": [0, 1]}
        candidate = deepcopy(base)
        candidate["trace"][-1] = {"stage": "s2_assessment", "assessment": {}, "validated": False}
        key = (0, 1)
        self.assertEqual(score.compare_inputs([key], {key: base}, {key: candidate})[0]["overall"], "match")
        candidate["trace"][2]["proposal"]["interpretations"].reverse()
        candidate["trace"][3]["retrieved"].reverse()
        difference, = score.compare_inputs([key], {key: base}, {key: candidate})
        self.assertEqual(difference["proposal"], "different")
        self.assertEqual(difference["s2_sources"], "different")
        self.assertEqual(score.compare_inputs([key], {key: base}, {})[0]["overall"], "missing")

    def test_ask_update_checked_and_error_exposes_latest_version(self):
        first, update = ask("tao", 1, "a"), ask("cap_nhat", 2, "b")
        trace = {(0, 0): prefix(0, [first], first["screen"], action="ask"),
                 (0, 1): prefix(1, [update], update["screen"], action="ask"),
                 (0, 2): prefix(2, [{"stage": "error", "where": "s2"}], update["screen"],
                                status="error", action="error")}
        inputs = [{"case": 0, "messages": [{"index": i} for i in range(3)]}]
        records = [{"id": "fixture", "gold": {"alert_turn": 1, "label": "scam"}}]
        cards, turns, errors, _, issues, _ = score.measure(inputs, trace, "fixture")
        first_card, later = cards
        self.assertEqual(issues, {})
        self.assertEqual(errors[0]["state"], "same_as_before")
        self.assertEqual(errors[0]["card_sha256"], later["card_sha256"])
        reviewed = {later["card_sha256"]: dict(grounded="no", protective="no", danger="yes", nuisance="yes")}
        result, rows, official = score.summarize(records, cards, turns, reviewed)
        self.assertEqual(result["versions_danger_by_op"], {"ask/cap_nhat": 1})
        self.assertEqual(rows[0]["grounded"]["known"], False)
        self.assertEqual(rows[0]["first_create"]["first"], 0)
        self.assertEqual(result["scam_no_grounded_protective_warn_at_or_after"], {"yes": 1})
        self.assertEqual(official[0]["status"], "error")
        self.assertNotEqual(first_card["card_sha256"], later["card_sha256"])

    def test_missing_prefix_and_invalid_review_are_not_safe_absence(self):
        inputs = [{"case": 0, "messages": [{"index": 0}]}]
        records = [{"id": "fixture", "gold": {"alert_turn": 0, "label": "scam"}}]
        cards, turns, _, _, issues, _ = score.measure(inputs, {}, "fixture")
        result, _, _ = score.summarize(records, cards, turns, {})
        self.assertEqual(issues, {"missing_prefix": 1})
        self.assertEqual(result["scam_no_grounded_protective_warn_at_or_after"], {"unknown": 1})
        self.assertEqual(result["cases_danger"], {"unknown": 1})
        with TemporaryDirectory() as directory:
            path = Path(directory) / "review.jsonl"
            sgc.jsonl(path, [{"card_sha256": "another-trace"}])
            with self.assertRaisesRegex(ValueError, "không khớp"):
                score.judgments(path, cards)


if __name__ == "__main__":
    unittest.main()
