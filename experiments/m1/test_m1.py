"""Integration regression checks through Lab HTTP with predetermined model responses."""

from io import StringIO
import json
from threading import Thread
import unittest

from experiments.m1.pipeline import retrieve
from experiments.m1.run import fixture
from simulator.lab.server import serve


class M1Lifecycle(unittest.TestCase):
    def test_retrieval_keeps_older_support_and_counter(self):
        parts = [{"tham_chieu": {"tin": f"m{i}", "ban": 1, "phan": "c1"}, "du_lieu": {"noi_dung": text}}
                 for i, text in enumerate(("Phiếu ghi ví A", "Hủy khoản cọc", "Vâng", "Chuyển nhé"), 1)]
        selected, hits = retrieve(parts, {"support_query": "phiếu", "counter_query": "hủy"})
        self.assertEqual(selected, parts)
        self.assertEqual(hits, {"support_query": ["m1@1/c1"], "counter_query": ["m2@1/c1"]})

    def test_revoking_image_removes_card_and_discards_late_result(self):
        usage = {"images": 1}

        def model(_prompt, _schema, parts, proposal):
            images = [value for _ident, _role, value, _mime in parts if isinstance(value, bytes)]
            self.assertEqual(len(images), 1)
            self.assertTrue(images[0].startswith(b"\x89PNG\r\n\x1a\n"))
            if proposal is None:
                return {"interpretations": ["Cần đối chiếu hai khoản"],
                        "support_query": "chuyển phí", "counter_query": "bảng thu"}, usage
            return {"action": "ask", "reason": "Cần đối chiếu.", "text": "Xác nhận ví nhận phí?",
                    "support": ["m2@1/c1"], "counter": ["m1@1/f1"]}, usage

        lab, httpd = serve(":memory:", port=0, run_clock=False)
        thread = Thread(target=httpd.serve_forever)
        thread.start()
        try:
            log = StringIO()
            result = fixture(lab, httpd.server_port, model, log)
        finally:
            httpd.shutdown()
            thread.join()
            httpd.server_close()
            lab.close()

        first = result["phi-A"]
        self.assertEqual(first["before"]["the"]["loai_the"], "hoi")
        self.assertEqual(first["before"]["the"]["can_cu"], ["m2@1/c1", "m1@1/f1"])
        self.assertTrue(first["removed"])
        self.assertIsNone(first["after"]["the"])
        late = result["phi-A-ve-muon"]
        self.assertTrue(late["s2_result_held"])
        self.assertEqual(late["held_action"], "ask")
        self.assertEqual(late["model_action"], "discard")
        self.assertIsNone(late["before"])
        self.assertIsNone(late["after"])
        for line in log.getvalue().splitlines():
            record = json.loads(line)
            self.assertEqual([(item["phan"], item["ket_qua"]) for item in record["file_access"]],
                             [("f1", "cho_phep"), ("f1", "cho_phep")])
            lost = [ref for step in record["trace"] if step["stage"] == "delivery" for ref in step["lost"]]
            self.assertEqual([(item["tham_chieu"]["phan"], item["ly_do"]) for item in lost],
                             [("f1", "khong_co_quyen")])
