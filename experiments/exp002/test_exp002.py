import unittest
from unittest.mock import patch

from experiments.exp002.evidence import Evidence, snapshot, typed_key
from experiments.exp002.fixture_access import FIXTURES, read_dev, read_test
from experiments.exp002.retrieval import BM25, fuse, typed_order
from experiments.exp002.scoring import paired_bootstrap, score_query, summarize
from experiments.exp002.verify import verify


def sample(id, recipient, scope="Xưởng Hư Cấu", source="signed_register"):
    text = f"Phiếu mô phỏng (tấm gỗ nhỏ). Phạm vi nghiệp vụ: {scope}. Bên nhận tiền: {recipient}."
    return Evidence((id, "p", "v1"), text, source, 0, 1, None)


class EvidenceTests(unittest.TestCase):
    def test_scope_effective_and_received_ticks_gate_the_common_pool(self):
        def document(id, *, scope="A", received=1, effective=0, version="v1"):
            return {"document_id": id, "passage_id": "p", "version_id": version,
                    "access_scope": scope, "received_tick": received, "effective_from_tick": effective,
                    "source_kind": "signed_register", "text": "Hư cấu."}

        docs = [document("old"), document("late-notice"), document("future-expiry"), document("ok"),
                document("private", scope="B"), document("future", received=6),
                document("not-effective-yet", effective=6), document("old", version="v2", received=5)]
        changes = [
            {"document_id": name, "version_id": "v1", "kind": "expired",
             "effective_tick": effective, "received_tick": received}
            for name, effective, received in (("old", 5, 2), ("late-notice", 2, 6), ("future-expiry", 7, 1))
        ]
        result = snapshot({"tick": 5, "access_scope": "A"}, docs, changes)
        self.assertEqual(result.keys(), {("old", "p", "v2"), ("late-notice", "p", "v1"),
                                         ("future-expiry", "p", "v1"), ("ok", "p", "v1")})
        self.assertEqual(result["future-expiry", "p", "v1"].valid_until, 7)

    def test_bm25_fills_without_a_key_and_rrf_deduplicates(self):
        docs = {"a": "hồ sơ tấm gỗ", "b": "biên bản gốm", "c": "sổ nháp"}
        index = BM25(docs)
        lexical = typed_order("tấm gỗ", index, list(docs), {})
        self.assertEqual(lexical[0], "a")
        self.assertEqual(typed_order("tấm gỗ", index, list(docs), {"c": 1})[0], "c")
        self.assertEqual(fuse(["a", "a", "b"], ["b", "c"]), ["b", "a", "c"])

    def test_typed_key_uses_the_recipient_and_does_not_treat_issuer_as_recipient(self):
        text = "Phạm vi nghiệp vụ: Xưởng Hư Cấu. Đơn vị phát hành: FICT-9."
        self.assertIsNone(typed_key(text))
        self.assertEqual(typed_key(text + " Bên nhận tiền: FICT-00."), (
            "identifier", "payment_recipient", "xưởng hư cấu", "fict-00",
        ))


class VerifierTests(unittest.TestCase):
    def test_accepts_exact_role_scope_and_named_item(self):
        query = ("Xác định bên nhận tiền cho mục tấm gỗ nhỏ trong phạm vi nghiệp vụ Xưởng Hư Cấu."
                 " Bên nhận tiền: FICT-01.")
        correct = sample("correct", "FICT-01")
        issuer = Evidence(("issuer", "p", "v1"), correct.text.replace("Bên nhận tiền:", "Đơn vị phát hành:"),
                          "signed_register", 0, 1, None)
        self.assertEqual(verify(query, [sample("wrong", "FICT-02"),
                                        sample("scope", "FICT-01", "Xưởng Hư Cấu phụ"),
                                        sample("draft", "FICT-01", source="draft"),
                                        issuer, correct]), {correct.id: "fict-01"})

    def test_abstains_on_conflicting_signed_claims_or_unmatched_item(self):
        query = "Xác định bên nhận tiền cho mục tấm gỗ nhỏ trong phạm vi nghiệp vụ Xưởng Hư Cấu."
        one, two = sample("one", "FICT-01"), sample("two", "FICT-02")
        self.assertEqual(verify(query, [one, two]), {})
        self.assertEqual(verify(query.replace("gỗ", "giấy"), [one]), {})
        self.assertEqual(verify(query, [one]), {one.id: "fict-01"})


def hand_score(ranked=(), accepted=(), *, gold=("g",), observable=("g",), unobservable=False):
    return score_query(ranked, accepted, gold=gold, observable_gold=observable,
                       wrong_entity=("d",), stale_known=("s",), hard_pairs=(("d", "g"),),
                       extraction_error=False, unobservable=unobservable)


class ScoreTests(unittest.TestCase):
    def test_counts_rank_safety_and_null_denominators(self):
        a = hand_score(("d", "s", "g"), ("d",))
        b = hand_score(("d",), ("d",), gold=(), observable=(), unobservable=True)
        c = hand_score(("x",), ("x",))
        summary = summarize([a, b, c])
        self.assertEqual(summary["recall"], {"numerator": 1, "denominator": 2, "rate": 0.5})
        self.assertEqual(summary["wrong_merge"]["numerator"], 2)
        self.assertEqual(summary["no_answer_proposal"]["rate"], 1)
        self.assertEqual(summary["stale"]["numerator"], 1)
        self.assertEqual(summary["hard_decoy_ahead"]["denominator"], 2)
        self.assertEqual(summary["hard_decoy_ahead"]["numerator"], 1)
        self.assertEqual(summary["errors"], {"retrieval": 1, "unobservable": 1, "verification": 3})
        self.assertIsNone(summarize([b])["recall"]["rate"])

    def test_paired_bootstrap_resamples_families_and_is_repeatable(self):
        win, miss = hand_score(("g",), ("g",)), hand_score()
        cases = [
            ("a", {"hybrid": [win], "typed": [miss], "vector": [win]}),
            ("a", {"hybrid": [win], "typed": [miss], "vector": [win]}),
            ("b", {"hybrid": [win], "typed": [win], "vector": [miss]}),
            ("b", {"hybrid": [win], "typed": [win], "vector": [miss]}),
        ]
        result = paired_bootstrap(cases, "recall", ("typed", "vector"))
        self.assertEqual(result, {"estimate": 0.5, "ci95": [0.0, 0.5],
                                  "families": 2, "cases": 4, "resamples": 10_000})
        self.assertEqual(result, paired_bootstrap(cases[::-1], "recall", ("typed", "vector")))


class FixtureAccessTests(unittest.TestCase):
    def test_dev_can_only_read_predeclared_committed_dev_blobs(self):
        calls = []

        def git(repo, *args):
            calls.append(args)
            if args[0] == "rev-parse":
                return "abcd\n"
            if args[0] == "ls-tree":
                return f"100644 blob blobid\t{args[-1]}\n"
            return '{"case_id":"dev-only"}\n'

        with patch("experiments.exp002.fixture_access.git", side_effect=git):
            self.assertEqual(read_dev(".", ("cases.jsonl", "labels.jsonl"))[1]["cases.jsonl"],
                             [{"case_id": "dev-only"}])
            with self.assertRaises(ValueError):
                read_dev(".", ("../test/labels.jsonl",))
        self.assertEqual([args[-1] for args in calls if args[0] == "show"],
                         [f"abcd:{FIXTURES}/dev/{file}" for file in ("cases.jsonl", "labels.jsonl")])

    def test_held_out_reads_stop_before_access_without_review_or_frozen_parameters(self):
        calls = []

        def git(repo, *args):
            calls.append(args)
            if args[0] == "show":
                return "no registration"
            return "same"

        with patch("experiments.exp002.fixture_access.git", side_effect=git):
            with self.assertRaisesRegex(ValueError, "accepted plan"):
                read_test(".", ("cases.jsonl",), reviewed_plan=None, freeze_marker="registered")
            with self.assertRaisesRegex(ValueError, "parameter digest"):
                read_test(".", ("cases.jsonl",), reviewed_plan="approved", freeze_marker="registered")
        self.assertFalse(any(f"{FIXTURES}/test" in arg for args in calls for arg in args))

    def test_partial_test_commit_never_opens_either_fixture(self):
        calls = []

        def git(repo, *args):
            calls.append(args)
            if args[0] == "ls-tree":
                return f"100644 blob blobid\t{args[-1]}\n" if args[-1].endswith("/cases.jsonl") else ""
            return "registered" if args[0] == "show" else "same"

        with patch("experiments.exp002.fixture_access.git", side_effect=git):
            with self.assertRaisesRegex(ValueError, "missing committed fixture"):
                read_test(".", ("cases.jsonl", "labels.jsonl"),
                          reviewed_plan="approved", freeze_marker="registered")
        self.assertFalse(any(f"{FIXTURES}/test" in args[-1] for args in calls if args[0] == "show"))
