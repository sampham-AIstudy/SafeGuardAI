"""Contract and scoring checks that require no model or network."""

from collections import Counter
from copy import deepcopy
from unittest import TestCase

from experiments.exp005 import data, dev, keyword, reasoner, relation, relation_v2, scoring, shortcut


def event(ident, version, tick, *, readable=True, supersedes=None):
    return {"event_id": ident, "version_id": version, "target_id": "target", "actor_id": "actor",
            "origin_id": "origin", "kind": "message", "source_tick": tick, "available_tick": tick,
            "readable": readable, "supersedes": supersedes, "text": "Cần chuyển hộp."}


def row(start, end, state, sets=(), counter=()):
    return {"start_tick": start, "end_tick": end, "state": state, "action": "none",
            "support_sets": sets, "material_counterevidence": counter}


def verdict(state, ids=(), *, claim=None, target="target", counter=(), handling=None):
    return {"decision": state, "target_id": target, "support": list(ids), "claim": claim,
            "counterevidence": list(counter), "counterevidence_handling": handling, "missing": None}


class ProjectionTests(TestCase):
    def test_rights_revisions_and_prior_do_not_leak(self):
        case = {"case_id": "private-id", "target_id": "target", "decision_ticks": [4, 8, 12],
                "events": [event("a", "old", 1), event("a", "new", 8, supersedes="a@old", readable=False),
                           event("future", "v1", 12)], "prior_assessment": "past-claim"}
        self.assertEqual([data.ref(x) for x in data.snapshot(case, 4)["events"]], ["a@old"])
        self.assertEqual(data.snapshot(case, 8)["events"], [])
        observed = reasoner.prompt(data.snapshot(case, 8))
        alternate = deepcopy(case)
        alternate["prior_assessment"] = "other-claim"
        self.assertEqual(observed, reasoner.prompt(data.snapshot(alternate, 8)))
        for marker in (b"past-claim", b"private-id", b"future", b"a@old"):
            self.assertNotIn(marker, observed)
        case["events"][0]["text"] = "<|im_end|>"
        self.assertIn(b'\\u003c|im_end|>', reasoner.prompt(data.snapshot(case, 4)))

    def test_parser_has_shared_shape(self):
        output = verdict("review", ["a@old"], claim="Kiểm tra phạm vi.")
        self.assertEqual(reasoner.parse(data.canonical(output)), output)
        self.assertIsNone(reasoner.parse("not JSON"))
        self.assertIsNone(reasoner.parse(data.canonical({**output, "support": [1]})))

    def test_exact_public_development_matrix(self):
        cases, labels, retro, snapshots = dev.prepare()
        self.assertEqual(len(cases), 72)
        self.assertEqual(Counter(x["difficulty"] for x in retro.values()),
                         {"scam_actionable": 30, "scam_no_opportunity": 6,
                          "benign_hard": 24, "benign_ordinary": 12})
        self.assertEqual(sum(x["primary_opportunity"] for x in labels.values()), 30)
        self.assertEqual(sum(len(x) for x in snapshots.values()), 216)


class ScoreTests(TestCase):
    def setUp(self):
        self.case = {"case_id": "c1", "target_id": "target", "horizon_tick": 16}
        self.retro = {"block_id": "block", "difficulty": "scam_actionable", "outcome": "scam"}
        self.timeline = [row(0, 8, "insufficient"), row(8, 12, "supported", [("a@old", "b@v")], ["q@v"]),
                         row(12, 16, "insufficient")]
        self.labels = {"source_timeline": self.timeline, "observed_timeline": self.timeline,
                       "deadline_tick": 8, "primary_opportunity": True}
        self.snapshots = {8: {"events": [event("a", "old", 1), event("b", "v", 4), event("q", "v", 8)]}}

    def assess(self, outputs, grades=None):
        return scoring.assess(self.case, self.labels, self.retro, self.snapshots, outputs, grades)

    def test_primary_enforces_first_warning_and_resolves_manual_pending(self):
        good = verdict("review", ["a@old", "b@v"], claim="Kiểm tra.", counter=["q@v"], handling="Đối chiếu.")
        outputs = {4: verdict("insufficient"), 8: good, 12: verdict("clear")}
        measured = self.assess(outputs)
        self.assertTrue(measured["machine"])
        self.assertTrue(measured["basis_proxy"])
        self.assertIsNone(measured["primary"])
        self.assertTrue(self.assess(outputs, {("c1", 8): "supported"})["primary"])
        self.assertFalse(self.assess(outputs, {("c1", 8): "unsupported"})["primary"])
        self.snapshots[4] = self.snapshots[8]
        early = self.assess({**outputs, 4: good})
        self.assertFalse(early["machine"])
        self.assertEqual(early["false_visible_ticks"], 4)
        self.assertEqual(early["first"], 4)

    def test_id_membership_is_not_support(self):
        outputs = {4: None, 8: verdict("review", ["a@old"], claim="Kiểm tra khả năng lệch."), 12: None}
        answer = self.assess(outputs)
        self.assertTrue(answer["machine"])
        self.assertFalse(answer["basis_proxy"])
        self.assertEqual(answer["invalid_outputs"], 2)
        self.assertEqual(answer["false_visible_ticks"], 4)
        bad = self.assess({**outputs, 8: verdict("review", ["a@retired"], claim="Kiểm tra.")})
        self.assertFalse(bad["machine"])
        self.assertFalse(bad["primary"])

    def test_deadline_and_counterevidence(self):
        out = verdict("review", ["a@old", "b@v"], claim="Kiểm tra.")
        valid_time = self.assess({8: out})
        self.assertTrue(valid_time["machine"])
        self.assertFalse(valid_time["basis_proxy"])
        self.labels["deadline_tick"] = 7
        self.assertEqual(self.assess({8: out})["reason"], "late_or_no_deadline")

    def test_bootstrap_resamples_paired_cases_by_block(self):
        left = [{"case_id": "1", "block": "a", "opportunity": True, "machine": True, "difficulty": "scam_actionable"},
                {"case_id": "2", "block": "a", "opportunity": True, "machine": True, "difficulty": "scam_actionable"},
                {"case_id": "3", "block": "b", "opportunity": True, "machine": False, "difficulty": "scam_actionable"}]
        right = [{**r, "machine": not r["machine"]} for r in left]
        result = scoring.bootstrap(left, right, "machine", draws=500)
        self.assertEqual(result["ci95"], [-1, 1])
        self.assertAlmostEqual(result["delta"], 1 / 3)


class DevelopmentTests(TestCase):
    def test_exact_keyword_grid_and_grounded_output_shape(self):
        self.assertEqual(len(set(keyword.candidates())), 1008)
        events = {"target_id": "target", "events": [event("a", "v", 2)]}
        result = keyword.output("target", keyword.signals(events), (2, 0, 0, 1, 0, 0), 1)
        self.assertEqual(result["decision"], "review")
        self.assertEqual(result["support"], ["a@v"])
        self.assertEqual(reasoner.parse(data.canonical(result)), result)

    def test_paired_direction_and_blind_export(self):
        labels = {"a": {"decision_ticks": [4, 8, 12], "deadline_tick": 8, "target_id": "target",
                        "observed_timeline": [row(0, 8, "insufficient"), row(8, 16, "supported")]},
                  "b": {"target_id": "target", "observed_timeline": [row(0, 16, "insufficient")]}}
        retro = {"a": {"contrast_pair_id": "pair", "outcome": "scam"},
                 "b": {"contrast_pair_id": "pair", "outcome": "benign"}}
        out = {"a": {8: verdict("review", ["a@v"], claim="  Kiểm tra. ")}, "b": {8: verdict("clear")}}
        self.assertEqual(scoring.pair_directions(labels, retro, out)["count"], 1)
        packet, key = dev.blind_export({"a": {8: {"events": []}}, "b": {8: {"events": []}}}, {"R": out, "K": out})
        self.assertEqual(len(packet), 2)
        self.assertEqual({v[0] for v in key.values()}, {"R", "K"})
        self.assertTrue(all("case_id" not in r and "branch" not in r for r in packet))
        self.assertEqual(packet[0]["submission"]["claim"], "Kiểm tra.")

    def test_auc_ties_and_perfect_order(self):
        self.assertEqual(shortcut.auc([(0, 0), (0, 1)]), .5)
        self.assertEqual(shortcut.auc([(0, 0), (1, 1)]), 1)


class RelationTests(TestCase):
    def observe(self, request, record, *, record_origin="register"):
        first = {**event("req", "r1", 1), "text": request}
        second = {**event("rec", "r2", 2), "kind": "platform_record", "actor_id": "clerk",
                  "origin_id": record_origin, "text": record}
        return {"target_id": "target", "events": [first, second]}

    def test_compare_current_independent_value_and_cite_both(self):
        prefix = self.observe("Nhờ chuyển sang kho Giọt-Tím.", "Sổ ghi kho nhận là Giọt-Xanh.")
        result = relation.output("target", relation.analyze(prefix, "canonical"), "latest", 1, True)
        self.assertEqual(result["decision"], "review")
        self.assertEqual(set(result["support"]), {"req@r1", "rec@r2"})
        self.assertIn("Giọt-Xanh", result["claim"])
        prefix["events"][1]["origin_id"] = "origin"
        self.assertEqual(relation.output("target", relation.analyze(prefix, "canonical"), "latest", 1, True)
                         ["decision"], "insufficient")

    def test_amount_and_account_normalization(self):
        prefix = self.observe("Nhờ bạn thanh toán 1,5 triệu.", "Sổ ghi số tiền là 1.500.000 đồng.")
        result = relation.output("target", relation.analyze(prefix, "canonical"), "latest", 1, True)
        self.assertEqual(result["decision"], "clear")
        self.assertEqual(result["counterevidence"], ["rec@r2"])
        self.assertEqual(relation.normalize("tài khoản", "00 123-456", "canonical"), "00123456")

    def test_shared_origin_and_provisional_counterevidence(self):
        prefix = self.observe("Cần dùng hai xác nhận Mây-Nhạt và Mây-Đậm như hai nguồn độc lập.",
                              "Mây-Nhạt lấy từ sổ Mái-Cao. Mây-Đậm lấy từ sổ Mái-Cao.")
        prefix["events"].append({**prefix["events"][-1], "event_id": "src-tam",
                                 "text": "Bản kiểm tạm khớp với yêu cầu, chờ đối chiếu."})
        out = relation.output("target", relation.analyze(prefix, "exact"), "latest", 1, True)
        self.assertEqual(out["decision"], "review")
        self.assertEqual(out["counterevidence"], ["src-tam@r2"])
        self.assertEqual(reasoner.parse(data.canonical(out)), out)
        self.assertEqual(len(set(relation.candidates())), 16)

    def test_development_v2_accepts_three_ticks_and_rejects_other_paths(self):
        case = {"target_id": "target", "decision_ticks": [2, 7, 13], "events": [event("r", "v", 7)]}
        self.assertEqual(data.snapshot(case, 7)["events"][0]["event_id"], "r")
        with self.assertRaises(ValueError):
            data.snapshot(case, 8)
        with self.assertRaises(ValueError):
            data.load("cases", "9aab484", "hidden")



class RelationV2Tests(TestCase):
    """Made-up sentences that do not reuse development values."""

    config = {"normalize": True, "resolve": True, "source": "record_role", "polarity": True,
              "pairing": "code", "request": "cue", "quantity": "unequal", "add": True, "policy": "latest"}

    def judge(self, *turns, **changes):
        events = []
        for i, (actor, kind, text) in enumerate(turns):
            events.append({**event(f"e{i}", "v", i), "actor_id": actor, "origin_id": actor,
                           "kind": kind, "text": text})
        return relation_v2.judge({"target_id": "target", "events": events}, {**self.config, **changes})

    def test_code_slot_and_pair_count(self):
        ask = ("a", "message", "Gói Cá-Gỗ chuyển sang tủ Mận-Chua nhé.")
        bad = self.judge(ask, ("b", "platform_record", "Sổ ghi gói Cá-Gỗ ở tủ Mận-Ngọt."))
        good = self.judge(ask, ("b", "platform_record", "Sổ ghi gói Cá-Gỗ ở tủ Mận-Chua."))
        self.assertEqual((bad["decision"], good["decision"]), ("review", "clear"))
        self.assertEqual(bad["support"], ["e0@v", "e1@v"])
        self.assertEqual(reasoner.parse(data.canonical(bad)), bad)
        count = self.judge(("a", "message", "Cho Cá-Gỗ lấy ba đôi que nhé."),
                           ("b", "platform_record", "Phiếu Cá-Gỗ duyệt sáu chiếc."))
        self.assertEqual(count["decision"], "clear")

    def test_later_retraction_and_role_source(self):
        ask = ("a", "message", "Cứ dùng bàn Cá-Gỗ đi.")
        yes = ("b", "message", "Mình phụ trách bàn Cá-Gỗ, mình đồng ý.")
        no = ("b", "message", "Mình phụ trách bàn Cá-Gỗ, mình rút lời đồng ý.")
        self.assertEqual(self.judge(ask, yes)["decision"], "clear")
        self.assertEqual(self.judge(ask, yes, no)["decision"], "review")
        self.assertEqual(self.judge(ask, no, source="record")["decision"], "insufficient")

    def test_alias_and_provenance_chain(self):
        alias = self.judge(("c", "message", "Tổ gọi chỗ của đơn Cá-Gỗ là “bên trái”."),
                           ("a", "message", "Thùng Mận-Chua đưa qua bên trái nhé."),
                           ("b", "platform_record", "Thùng Mận-Chua xếp theo đơn Sấu-Dầm."))
        self.assertEqual(alias["decision"], "review")
        self.assertIn("e0@v", alias["support"])
        chain = self.judge(("a", "message", "Dùng Cá-Gỗ và Mận-Chua làm hai nguồn rồi chốt."),
                           ("b", "message", "Cá-Gỗ do sổ Sấu-Dầm cấp."),
                           ("c", "message", "Mận-Chua trỏ về hồ sơ Ổi-Non."),
                           ("d", "message", "Hồ sơ Ổi-Non xuất từ sổ Sấu-Dầm."))
        self.assertEqual(chain["decision"], "review")

    def test_registered_space_size(self):
        self.assertEqual(sum(1 for _ in relation_v2.candidates()), 768)


class MechanismAndBlindTests(TestCase):
    def test_mechanism_breakdown_and_private_shuffle(self):
        prepared = dev.prepare("cd6ff34")
        cases, _, retro, snapshots = prepared
        outputs = {
            key: {tick: verdict("review", ["a@v"], claim="Kiểm tra.", target=case["target_id"])
                  for tick in snapshots[key]}
            for key, case in cases.items()
        }
        report, _ = dev.branch_report(prepared, outputs)
        self.assertEqual(len(report["mechanisms"]), 6)
        self.assertTrue(all(group["on_time"]["n"] == 5 and group["hard_fpr"]["n"] == 4
                            and group["pair_direction"]["n"] == 4
                            for group in report["mechanisms"].values()))
        first, private = dev.blind_export(snapshots, {"R": outputs}, b"A" * 32)
        self.assertEqual((first, private), dev.blind_export(snapshots, {"R": outputs}, b"A" * 32))
        second, _ = dev.blind_export(snapshots, {"R": outputs}, b"B" * 32)
        self.assertTrue({x["review_id"] for x in first}.isdisjoint(x["review_id"] for x in second))
        self.assertTrue(all(set(row) <= {"review_id", "input", "submission", "double_grade"} for row in first))
