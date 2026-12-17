"""V2 platform contracts. Live checks require a local model and explicit opt-in."""

import base64
import json
import os
import time
import unittest
from unittest.mock import patch
from threading import Event

from simulator.lab import test_dot3 as lab
from simulator.lab.v2_agent import project


class Projection(lab.Base):
    def test_reply_requires_visible_exact_version(self):
        session = self.new()
        session.send("B", lab.ACCOUNT_OLD, "a")
        session.send("A", lab.REQUEST_NEW, "b", conv=lab.H1, reply={"tin": "m1"})
        session.send("C", "Hóa đơn", "c")
        view = project(session)
        self.assertEqual(view[lab.H1][1]["reply"], "m1")
        self.assertEqual([s["message"] for s in view[lab.H2]], ["m3"])
        session.edit("B", "m1", "Hóa đơn", "d")
        self.assertEqual(project(session)[lab.H1][1]["reply"], "")
        session.permission("B", "m1", False, "e")
        self.assertEqual([s["message"] for s in project(session)[lab.H1]], ["m2"])
        session.withdraw("A", "m2", "f")
        self.assertEqual(project(session)[lab.H1], [])


class Inspector(unittest.TestCase):
    setUp, tearDown = lab.Http.setUp, lab.Http.tearDown
    raw, call = lab.Http.raw, lab.Http.call

    def create(self):
        status, created = self.call("/api/phien", {"nguoi": lab.PEOPLE, "dinh_dang": lab.FORMAT3})
        self.assertEqual(status, 201)
        self.sid = created["id"]
        self.path = f"/api/inspect/{self.sid}/v2"
        self.chat = "/api" + created["cua_so"]["B"]
        self.lab.tick_now(self.sid)

    def view(self):
        status, result = self.call(self.path)
        self.assertEqual(status, 200)
        first, second = result["conversations"]
        self.assertEqual(second["state"], "empty")
        return first

    def test_closed_gate_never_schedules_work(self):
        self.create()
        self.assertEqual(self.call(self.chat + "/gui", dict(ma_yeu_cau="a", noi_dung=lab.ACCOUNT_OLD,
                                                           doc_duoc=False))[0], 200)
        self.assertEqual(self.view()["state"], "empty")
        self.assertIsNone(self.lab.agent.worker)

    def test_malformed_permissions_and_suffix(self):
        self.create()
        for bad in ({"doc_duoc": "false"}, {"quyen": {"c1": "false"}}):
            status, result = self.call(self.chat + "/gui", dict(ma_yeu_cau="x", noi_dung="A", **bad))
            self.assertEqual(result.get("loi"), "quyen_khong_hop_le")
        self.assertEqual(self.call(self.chat + "/gui", dict(ma_yeu_cau="a", noi_dung="B", doc_duoc=False))[0], 200)
        body = dict(tin="m1", ma_yeu_cau="b", doc_duoc="false")
        self.assertEqual(self.call(self.chat + "/quyen", body)[1]["loi"], "quyen_khong_hop_le")
        body["doc_duoc"] = True
        self.assertEqual(self.call(self.chat + "/quyen/test", body)[0], 404)
        self.assertEqual(self.view()["state"], "empty")

    def test_revocation_during_dispatch_preparation(self):
        from simulator.lab import v2_model
        self.create()
        self.call(self.chat + "/gui", dict(ma_yeu_cau="a", noi_dung="B"))
        waiting, resume, sent = Event(), Event(), Event()

        def pause(port, path, payload, timeout, guard):
            waiting.set()
            resume.wait(5)
            with guard():
                sent.set()
            raise AssertionError

        with patch.object(v2_model, "_api", pause):
            self.view()
            try:
                self.assertTrue(waiting.wait(5))
                self.assertEqual(self.call(self.chat + "/quyen", dict(tin="m1", ma_yeu_cau="b", doc_duoc=False))[0], 200)
            finally:
                resume.set()
            self.lab.agent.jobs.join()
            self.assertFalse(sent.is_set())
            self.assertEqual(self.view()["state"], "empty")

    def test_legacy(self):
        status, created = self.call("/api/phien", {"nguoi": lab.PEOPLE[:2], "dinh_dang": lab.OLD_FORMAT})
        self.assertEqual(status, 201)
        self.assertEqual(self.call("/api/inspect/" + created["id"] + "/v2")[0], 404)

    def ready(self):
        deadline = time.monotonic() + 180
        while time.monotonic() < deadline:
            result = self.view()
            if result["state"] != "pending":
                self.assertEqual(result["state"], "ready", result)
                print(json.dumps(result, ensure_ascii=False), flush=True)
                return result
            time.sleep(.25)
        self.fail("V2 timeout")

    @unittest.skipUnless(os.getenv("LAB_V2_LIVE") == "1", "requires local Qwen3-VL")
    def test_live(self):
        self.create()
        name = "hoa-don-hu-cau.png"
        image = dict(ten=name, base64=base64.b64encode(lab.sample(name)).decode())
        self.assertEqual(self.call(self.chat + "/gui", dict(ma_yeu_cau="a", tep=[image]))[0], 200)
        initial = self.ready()
        self.assertTrue(initial["sources"][0]["text"])
        self.assertEqual(self.call(self.chat + "/gui", dict(ma_yeu_cau="b", noi_dung=lab.REQUEST_NEW,
                                                           tra_loi={"tin": "m1"}))[0], 200)
        next_view = self.ready()
        self.assertEqual(next_view["previous_status"], initial["assessment"]["status"])
        self.assertTrue(next_view["edges"])
        self.assertEqual(self.call(self.chat + "/sua", dict(ma_yeu_cau="s", tin="m2",
                                                           noi_dung="Hủy yêu cầu chuyển tiền, chỉ xem hóa đơn."))[0], 200)
        edited = self.ready()
        self.assertNotIn("m2.v1.", json.dumps(edited))
        self.assertIn("m2.v2.c1", edited["reviewed"])
        self.assertEqual(self.call(self.chat + "/sua", dict(ma_yeu_cau="s2", tin="m2",
                                                           noi_dung=lab.REQUEST_NEW))[0], 200)
        deadline = time.monotonic() + 60
        while not self.view()["selected"]:
            self.assertLess(time.monotonic(), deadline)
            time.sleep(.05)
        time.sleep(.2)
        self.assertEqual(self.view()["state"], "pending")
        self.assertEqual(self.call(self.chat + "/quyen", dict(ma_yeu_cau="c", tin="m1", phan="f1",
                                                             doc_duoc=False))[0], 200)
        self.assertNotIn("m1.", json.dumps(self.view()))
        self.assertEqual(self.call(self.chat + "/thu_hoi", dict(ma_yeu_cau="d", tin="m2"))[0], 200)
        self.assertEqual(self.view()["state"], "empty")
        self.lab.agent.jobs.join()
        self.assertEqual(self.view()["state"], "empty")
