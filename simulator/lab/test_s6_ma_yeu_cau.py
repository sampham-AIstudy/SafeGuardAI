"""S6: a request code that was already used answers a retry of that same action only. Anything else is refused,
never reported as done.

    python3 -m unittest simulator.lab.test_s6_ma_yeu_cau -v
"""

import base64
import unittest

from simulator.lab.core_runs import NORMAL
from simulator.lab.test_core_runs import PEOPLE3, PNG, HttpBase

H1, H2 = "hoi-thoai-1", "hoi-thoai-2"
PHOTO = [{"ten": "a.png", "base64": base64.b64encode(PNG).decode()}]
OTHER = [{"ten": "a.png", "base64": base64.b64encode(PNG[:-1] + b"X").decode()}]
USED = (409, "ma_yeu_cau_da_dung")


class RequestCodes(HttpBase):
    mode = NORMAL

    def setUp(self):
        super().setUp()
        made = self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[1]
        self.sid = made["id"]
        self.a, self.b = (made["vai"][role]["api"] for role in "AB")

    def post(self, path, body):
        code, answer = self.call("POST", path, body)
        return code, answer.get("loi", answer)

    def ok(self, path, body):
        code, answer = self.call("POST", path, body)
        self.assertEqual(code, 200, answer)
        return answer

    def send(self, code, text, conv=H1, **extra):
        return {"noi_dung": text, "hoi_thoai": conv, "ma_yeu_cau": code, **extra}

    def shown(self):
        state = self.call("GET", f"{self.a}/trang_thai?hoi_thoai={H1}")[1]
        return [(m["tin"], m["noi_dung"], m["thu_hoi"]) for m in state["tin"]]

    def test_a_recall_with_the_code_of_the_send_is_not_reported_as_done(self):
        self.ok(f"{self.a}/gui", self.send("mot", "vẫn còn đây"))
        self.assertEqual(self.post(f"{self.a}/thu_hoi", {"tin": "m1", "ma_yeu_cau": "mot"}), USED)
        self.assertEqual(self.shown(), [("m1", "vẫn còn đây", False)])

    def test_a_code_used_for_something_else_is_refused_and_changes_nothing(self):
        self.ok(f"{self.a}/gui", self.send("gui-1", "một"))
        self.ok(f"{self.a}/gui", self.send("gui-2", "hai"))
        self.ok(f"{self.a}/gui", self.send("anh", "", tep=PHOTO))
        self.ok(f"{self.a}/sua", {"tin": "m1", "noi_dung": "một sửa", "ma_yeu_cau": "sua-1"})
        self.ok(f"{self.a}/thu_hoi", {"tin": "m2", "ma_yeu_cau": "thu-2"})
        self.ok(f"{self.a}/chuyen_tiep", {"tin": "m1", "den": H2, "phan": ["c1"], "ma_yeu_cau": "chuyen"})
        operator = f"/api/inspect/{self.sid}"
        self.ok(f"{operator}/tam_loi", {"bat": True, "ma_yeu_cau": "loi"})
        self.ok(f"{operator}/cho_go", {"cho_go": False, "ma_yeu_cau": "go"})
        before = self.call("GET", f"{operator}/trang_thai")[1]["thao_tac"]
        for what, path, body in [
                ("another action", f"{self.a}/sua", {"tin": "m1", "noi_dung": "khác", "ma_yeu_cau": "gui-1"}),
                ("another person", f"{self.b}/gui", self.send("gui-1", "một")),
                ("other words", f"{self.a}/gui", self.send("gui-1", "khác")),
                ("another conversation", f"{self.a}/gui", self.send("gui-1", "một", H2)),
                ("other file bytes", f"{self.a}/gui", self.send("anh", "", tep=OTHER)),
                ("the file left out", f"{self.a}/gui", self.send("anh", "")),
                ("another message edited", f"{self.a}/sua", {"tin": "m3", "noi_dung": "một sửa", "ma_yeu_cau": "sua-1"}),
                ("another edit", f"{self.a}/sua", {"tin": "m1", "noi_dung": "sửa nữa", "ma_yeu_cau": "sua-1"}),
                ("another recall", f"{self.a}/thu_hoi", {"tin": "m1", "ma_yeu_cau": "thu-2"}),
                ("another forward", f"{self.a}/chuyen_tiep",
                 {"tin": "m3", "den": H2, "phan": ["f1"], "ma_yeu_cau": "chuyen"}),
                ("the opposite outage", f"{operator}/tam_loi", {"bat": False, "ma_yeu_cau": "loi"}),
                ("the opposite ability", f"{operator}/cho_go", {"cho_go": True, "ma_yeu_cau": "go"}),
                ("the code of the session's opening", f"{self.a}/gui", self.send("mo-phien", "chào"))]:
            with self.subTest(what):
                self.assertEqual(self.post(path, body), USED)
        self.assertEqual(self.call("GET", f"{operator}/trang_thai")[1]["thao_tac"], before)

    def test_the_same_action_again_still_gets_the_first_answer(self):
        self.ok(f"{self.a}/gui", self.send("goc", "gốc"))
        requests = [(f"{self.a}/gui", self.send("gui", "  một  ", tep=PHOTO, tra_loi={"tin": "m1", "ban": 1})),
                    (f"{self.a}/sua", {"tin": "m2", "noi_dung": "hai", "ma_yeu_cau": "sua"}),
                    (f"{self.a}/chuyen_tiep", {"tin": "m2", "den": H2, "phan": ["f1", "c1"], "ma_yeu_cau": "ct"}),
                    (f"{self.a}/thu_hoi", {"tin": "m2", "ma_yeu_cau": "thu"}),
                    (f"/api/inspect/{self.sid}/tam_loi", {"bat": True, "ma_yeu_cau": "loi"}),
                    (f"/api/inspect/{self.sid}/cho_go", {"cho_go": False, "ma_yeu_cau": "go"})]
        for path, body in requests:
            first = self.ok(path, body)
            with self.subTest(path=path):
                again = self.ok(path, body)
                self.assertTrue(again.pop("trung_yeu_cau"))
                again.pop("da_thu_hoi", None)
                self.assertEqual(again, first)
        # A voice message keeps its code while the reply target changes; it is still not sent twice.
        path, body = requests[0]
        self.assertTrue(self.ok(path, {k: v for k, v in body.items() if k != "tra_loi"})["trung_yeu_cau"])

    def test_a_refused_send_gives_its_refusal_again_and_nothing_to_another_action(self):
        self.ok(f"{self.a}/gui", self.send("goc", "gốc"))
        self.ok(f"{self.a}/thu_hoi", {"tin": "m1", "ma_yeu_cau": "thu"})
        reply = self.send("tra-loi", "trả lời", tra_loi={"tin": "m1", "ban": 1})
        for _ in range(2):
            self.assertEqual(self.post(f"{self.a}/gui", reply), (409, "tin_goc_da_thu_hoi"))
        self.assertEqual(self.post(f"{self.a}/thu_hoi", {"tin": "m1", "ma_yeu_cau": "tra-loi"}), USED)


if __name__ == "__main__":
    unittest.main()
