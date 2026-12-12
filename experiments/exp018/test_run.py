import json
from pathlib import Path
import unittest

from experiments.exp018.run import case_result


class Dev(unittest.TestCase):
    def test_public_cases(self):
        data = json.loads(Path(__file__).with_name("dev.json").read_text())
        expected = [
            (["l", None], ["l", "h"], ["l", None]),
            (["l", None], ["l", None], ["l", None]),
            (["l", "h"], ["l", "h"], ["l", "h"]),
            (["l", None], ["l", None], ["l", None]),
            (["l", None], ["l", "h"], ["l", None]),
            (["l", None], ["l", "h"], ["l", "h"]),
            (["m", "l"], ["m", "l"], ["m", "l"]),
            (["l", None], ["l", None], ["l", None]),
            ([None, None], [None, None], [None, None]),
        ]
        self.assertEqual(len(data["ca"]), len(expected))
        results = []
        for case, (initial, keep, drop) in zip(data["ca"], expected):
            with self.subTest(case=case["ca"]):
                result = case_result(case)
                results.append(result)
                record = result["tai_s"]
                self.assertEqual([r["id"] for r in record["vai"]], initial)
                self.assertEqual(record["menh_de"], case["ca"] != "d9")
                for role in record["vai"]:
                    if role["doan"]:
                        start, end, text = role["doan"]
                        self.assertEqual(case["tin"][0]["chu"][start:end], text)
                branches = result["nhanh"]
                self.assertEqual(branches["doc_lai"], branches["giu_doan"])
                self.assertEqual(branches["giu_doan"]["dau_vao"], record)
                projected = {**record, "vai": [{**r, "doan": None} for r in record["vai"]]}
                self.assertEqual(branches["bo_doan"]["dau_vao"], projected)
                for branch, labels in (("giu_doan", keep), ("bo_doan", drop)):
                    roles = branches[branch]["ket_qua"]["vai"]
                    for before, role, pid in zip(initial, roles, labels):
                        self.assertEqual(role["id"], pid)
                        refs = [] if pid is None else [{"tin": "s", "ban": 1}]
                        if pid and before is None:
                            refs.append({"tin": "q", "ban": 1})
                        self.assertEqual(role["nguon"], refs)
        self.assertEqual(results[0]["tai_s"], results[1]["tai_s"])
        self.assertEqual(results[0]["tai_s"]["vai"][1]["doan"], [8, 14, "bạn ấy"])
        self.assertEqual(results[3]["nhanh"]["bo_doan"], results[4]["nhanh"]["bo_doan"])
