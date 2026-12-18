"""V2.1 candidate contracts: System 2 also sees selected original images.

    python3 -m unittest -v simulator.lab.test_v21

A stub replaces the llama-server transport, so these tests check wiring, permission and version
gating, view contract and error reporting only. They say nothing about model capability.
All content is fictional. The running Lab and model server are never contacted.
"""

import base64
from contextlib import nullcontext
import json
import os
import struct
import time
import unittest
import zlib
from unittest.mock import patch
from threading import Event

from simulator.lab import test_dot3 as lab
from simulator.lab import v2_agent, v2_graph, v2_model
from simulator.lab.session import Refused
from simulator.lab.v2_model import MAX_DIRECT_IMAGES, ModelError, V2Model

PNG = lab.sample("hoa-don-hu-cau.png")
READING = {"description": "Hóa đơn hư cấu.", "text": "TONG 12.000.000"}
ANSWER = {"status": "uncertain", "observation": "Có hóa đơn và yêu cầu chuyển tiền.", "risk": "Có thể sai đích nhận.",
          "unknown": "Chỉ xét các nguồn đã cho.", "evidence": [], "query": ""}


def envelope(value):
    return {"choices": [{"finish_reason": "stop", "message": {"content": json.dumps(value, ensure_ascii=False)}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5}}


class Stub:
    """Fake transport: answers reads and assessments, records only what passed the dispatch guard."""

    def __init__(self, answers=None):
        self.reads, self.assessments = [], []
        self.answers = list(answers or [])
        self.before_assess = None
        self.readings = {}  # data URL -> reading, READING otherwise

    def __call__(self, port, path, payload=None, timeout=None, guard=nullcontext):
        if payload is None:
            return {"status": "ok"}
        schema = payload["response_format"]["schema"]["properties"]
        if "description" in schema:
            with guard():
                self.reads.append(payload)
            return envelope(self.readings.get(images_of(payload)[0], READING))
        if self.before_assess:
            self.before_assess()
        with guard():
            self.assessments.append(payload)
        answer = dict(self.answers.pop(0) if self.answers else ANSWER)
        answer["evidence"] = [i for i in answer["evidence"] if i in schema["evidence"]["items"]["enum"]]
        return envelope(answer)


def png(seed):
    """A distinct valid 1x1 PNG, so readings can differ per image."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    pixel = b"\x00" + bytes([seed * 40 % 256, 255 - seed, 7])
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(pixel)) + chunk(b"IEND", b""))


def url(data):
    return "data:image/png;base64," + base64.b64encode(data).decode()


def images_of(payload):
    content = payload["messages"][1]["content"]
    return [part["image_url"]["url"] for part in content if part["type"] == "image_url"]


class ModelContract(unittest.TestCase):
    sources = [{"id": "m1.v1.f1", "sender": "B", "text": "[Bản đọc ảnh] x"}, {"id": "m2.v1.c1", "sender": "A", "text": "y"}]

    def run_assess(self, images):
        stub = Stub()
        with patch.object(v2_model, "_api", stub):
            V2Model(1).assess(self.sources, False, images)
        return stub.assessments[0]

    def test_without_images_payload_equals_v2(self):
        self.assertEqual(self.run_assess(None), self.run_assess([]))
        content = self.run_assess(None)["messages"][1]["content"]
        self.assertEqual(len(content), 1)
        self.assertNotIn("ảnh gốc", content[0]["text"])

    def test_images_follow_labels_after_sources(self):
        content = self.run_assess([{"id": "m1.v1.f1", "data": PNG, "mime": "image/png"}])["messages"][1]["content"]
        self.assertIn("ảnh gốc", content[0]["text"])
        self.assertEqual(content[1]["text"], 'Ảnh gốc của nguồn id="m1.v1.f1":')
        self.assertEqual(content[2]["image_url"]["url"], "data:image/png;base64," + base64.b64encode(PNG).decode())

    def test_invalid_images_raise(self):
        image = {"id": "m1.v1.f1", "data": PNG, "mime": "image/png"}
        for images in ([dict(image, id="m9")], [image, image], [dict(image, mime="image/gif")],
                       [dict(image, data=b"x")], [{"id": "m1.v1.f1", "data": PNG}], {"m1.v1.f1": PNG},
                       [dict(image, id=f"s{i}") for i in range(MAX_DIRECT_IMAGES + 1)]):
            with self.subTest(images=str(images)[:50]), self.assertRaises(ModelError):
                self.run_assess(images)


class Components(unittest.TestCase):
    """A message edit renames every component; only content changes count as changed."""

    def row(self, ban, part, kind="text", text="", asset=None, message="m1"):
        return dict(id=f"{message}.v{ban}.{part}", message=message, part=part, kind=kind, text=text, asset=asset)

    def test_rename_is_not_change_and_replacement_is(self):
        before = [self.row(1, "c1", text="Phiếu"), self.row(1, "f1", "image", asset="a"),
                  self.row(1, "f2", "image", asset="b")]
        after = [self.row(2, "c1", text="Phiếu"), self.row(2, "f1", "image", asset="a"),
                 self.row(2, "f2", "image", asset="z"), self.row(1, "c1", text="mới", message="m2")]
        self.assertEqual(v2_agent.changed_components(before, after), {("m1", "f2"), ("m2", "c1")})
        self.assertEqual(v2_agent.changed_components(after, after), set())


class Flow(unittest.TestCase):
    """Inspector HTTP flow on a temporary Lab with the V2.1 switch read from the process environment."""

    variant = "1"
    raw, call = lab.Http.raw, lab.Http.call

    def setUp(self):
        with patch.dict(os.environ, {"LAB_V21": self.variant}):
            lab.Http.setUp(self)
        self.stub = Stub()
        patcher = patch.object(v2_model, "_api", self.stub)
        patcher.start()
        self.addCleanup(patcher.stop)
        status, created = self.call("/api/phien", {"nguoi": lab.PEOPLE, "dinh_dang": lab.FORMAT3})
        self.assertEqual(status, 201)
        self.sid = created["id"]
        self.chat = "/api" + created["cua_so"]["B"]
        self.lab.tick_now(self.sid)

    def tearDown(self):
        lab.Http.tearDown(self)

    def send(self, request, **body):
        self.assertEqual(self.call(self.chat + "/gui", dict(ma_yeu_cau=request, **body))[0], 200)

    def image(self, request, data=PNG):
        self.send(request, tep=[dict(ten="hoa-don-hu-cau.png", base64=base64.b64encode(data).decode())])

    def view(self):
        status, result = self.call(f"/api/inspect/{self.sid}/v2")
        self.assertEqual(status, 200)
        return result["conversations"]

    def settled(self):
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            first = self.view()[0]
            if first["state"] not in ("pending", "dirty"):
                self.lab.agent.jobs.join()
                return self.view()[0]
            time.sleep(.05)
        self.fail("timeout")

    def direct_log(self):
        with self.lab.lock:
            return [row for row in self.lab.session(self.sid).access_log() if row["nguon"] == "v2.1"]


class Baseline(Flow):
    variant = "0"

    def test_default_v2_unchanged(self):
        self.image("a")
        self.send("b", noi_dung=lab.REQUEST_NEW)
        view = self.settled()
        self.assertEqual(view["state"], "ready")
        self.assertFalse({"variant", "direct_images", "direct_omitted"} & view.keys())
        self.assertTrue(all(c.keys().isdisjoint({"variant", "direct_images"}) for c in self.view()))
        self.assertEqual([images_of(p) for p in self.stub.assessments], [[]])
        self.assertEqual(self.direct_log(), [])


class Candidate(Flow):
    def test_final_inference_sees_original_and_view_has_no_bytes(self):
        self.assertTrue(all(c["variant"] == "v2.1" and c["direct_images"] == [] for c in self.view()))
        self.image("a")
        self.send("b", noi_dung=lab.REQUEST_NEW)
        view = self.settled()
        self.assertEqual(view["state"], "ready", view)
        self.assertEqual(view["variant"], "v2.1")
        self.assertEqual(view["direct_images"], ["m1.v1.f1"])
        self.assertEqual(view["direct_omitted"], [])
        self.assertEqual(images_of(self.stub.assessments[-1]), ["data:image/png;base64," + base64.b64encode(PNG).decode()])
        encoded = json.dumps(self.view())
        self.assertNotIn(base64.b64encode(PNG).decode()[:200], encoded)
        self.assertEqual([(r["tin"], r["phan"], r["ket_qua"]) for r in self.direct_log()], [("m1", "f1", "cho_phep")])
        self.assertEqual(self.view()[1], dict(self.view()[1], variant="v2.1", direct_images=[]))

    def test_text_only_conversation_reports_empty_list(self):
        self.send("a", noi_dung=lab.ACCOUNT_OLD)
        view = self.settled()
        self.assertEqual((view["state"], view["direct_images"]), ("ready", []))
        self.assertEqual(images_of(self.stub.assessments[-1]), [])

    def test_extra_retrieval_sends_newly_found_original(self):
        self.image("a")
        self.send("b", noi_dung=lab.ACCOUNT_OLD)
        self.send("c", noi_dung=lab.REQUEST_NEW)
        for n in range(MAX_DIRECT_IMAGES):
            self.image(f"later{n}")
        real = v2_graph.select

        def select(rows, query="", *, focus=None):
            result = real(rows, query, focus=focus)
            keep = [i for i in result["selected"] if query or not i.startswith("m1.")]
            return dict(result, selected=keep)

        self.stub.answers = [dict(ANSWER, query="hóa đơn"), ANSWER]
        with patch.object(v2_graph, "select", select):
            view = self.settled()
        self.assertEqual(view["state"], "ready", view)
        self.assertEqual(view["extra"], ["m1.v1.f1"])
        self.assertEqual([len(images_of(p)) for p in self.stub.assessments], [MAX_DIRECT_IMAGES] * 2)
        self.assertIn("m1.v1.f1", view["direct_images"])
        self.assertEqual(view["direct_omitted"], ["m4.v1.f1"])

    def test_reply_target_in_final_context(self):
        self.send("a", noi_dung="Phiếu A")
        self.send("b", noi_dung="Phiếu B")
        self.send("c", noi_dung="Hủy phiếu này", tra_loi={"tin": "m2"})
        self.assertEqual(self.settled()["state"], "ready")
        self.assertIn("[Trả lời: m2.v1.c1]", json.dumps(self.stub.assessments, ensure_ascii=False))

    def test_query_promotes_omitted_original_without_new_source(self):
        for n in range(4):
            self.image(f"i{n}")
        self.send("t", noi_dung=lab.REQUEST_NEW)
        self.assertEqual(self.call(self.chat + "/sua", dict(ma_yeu_cau="s", tin="m1", noi_dung="Mã ABC123"))[0], 200)
        self.stub.answers = [dict(ANSWER, query="ABC123"), ANSWER]
        view = self.settled()
        self.assertEqual(view["extra"], [])
        self.assertEqual(len(self.stub.assessments), 2, view)
        self.assertIn("m1.v2.f1", view["direct_images"])
        self.assertEqual(self.call(self.chat + "/sua", dict(ma_yeu_cau="s2", tin="m1", noi_dung="Đã sửa"))[0], 200)
        self.assertIn("m1.v3.f1", self.settled()["direct_images"])

    def query_match(self, layout):
        """#8029: the same four images, sent as four messages or as one, must pick the matching original."""
        codes = ["ABC123", "DEF456", "GHI789", "JKL012"]
        images = [png(n) for n in range(len(codes))]
        files = [dict(ten=f"phieu-{n}.png", base64=base64.b64encode(d).decode()) for n, d in enumerate(images)]
        self.stub.readings = {url(d): {"description": "Phiếu hư cấu.", "text": f"Mã phiếu {c}"}
                              for d, c in zip(images, codes)}
        self.stub.answers = [dict(ANSWER, query="ABC123"), ANSWER]
        if layout == "separate":
            for n, f in enumerate(files):
                self.send(f"i{n}", tep=[f])
        else:
            self.send("i", tep=files)
        self.send("t", noi_dung="Chuyển theo mã trên phiếu nhé.")
        view = self.settled()
        self.assertEqual((view["state"], view["query"]), ("ready", "ABC123"), view)
        self.assertEqual(len(self.stub.assessments), 2)
        self.assertIn(url(images[0]), images_of(self.stub.assessments[-1]))
        self.assertIn("m1.v1.f1", view["direct_images"])
        self.assertNotIn("m1.v1.f1", view["direct_omitted"])
        self.assertEqual(len(view["direct_images"]), MAX_DIRECT_IMAGES)

    def test_query_match_in_separate_messages(self):
        self.query_match("separate")

    def test_query_match_inside_one_message_selects_that_image(self):
        self.query_match("one_message")

    def test_components_restored_together_are_both_promoted(self):
        """Changed components, not the first renamed ID of a message, mark new evidence."""
        files = [dict(ten=f"p{n}.png", base64=base64.b64encode(png(n)).decode()) for n in range(4)]
        self.send("i", tep=files)
        self.send("t", noi_dung=lab.REQUEST_NEW)
        for code, allowed in (("f1", False), ("f2", False)):
            self.assertEqual(self.call(self.chat + "/quyen", dict(ma_yeu_cau=code + str(allowed), tin="m1",
                                                                  phan=code, doc_duoc=allowed))[0], 200)
        self.assertEqual(self.settled()["direct_images"], ["m1.v1.f3", "m1.v1.f4"])
        for code in ("f1", "f2"):
            self.assertEqual(self.call(self.chat + "/quyen", dict(ma_yeu_cau=code + "on", tin="m1",
                                                                  phan=code, doc_duoc=True))[0], 200)
        # Both restorations arrive before the next assessment (no Inspector poll in between).
        view = self.settled()
        self.assertEqual(view["state"], "ready", view)
        self.assertEqual(view["direct_images"][:2], ["m1.v1.f1", "m1.v1.f2"])
        self.assertEqual(len(view["direct_images"]), MAX_DIRECT_IMAGES)

    def test_limit_is_reported_not_silent(self):
        for n in range(MAX_DIRECT_IMAGES + 1):
            self.image(f"i{n}")
        self.send("t", noi_dung=lab.REQUEST_NEW)
        view = self.settled()
        self.assertEqual(view["state"], "ready", view)
        self.assertEqual(view["direct_images"], [f"m{n}.v1.f1" for n in range(2, MAX_DIRECT_IMAGES + 2)])
        self.assertEqual(view["direct_omitted"], ["m1.v1.f1"])
        self.assertEqual(len(images_of(self.stub.assessments[-1])), MAX_DIRECT_IMAGES)

    def test_refused_original_is_an_explicit_error(self):
        self.image("a")
        session = self.lab.session(self.sid)
        real = session.fetch

        def fetch(role, who, tin, code, source):
            if source == "v2.1":
                raise Refused("tep_hong", 409)
            return real(role, who, tin, code, source)

        with patch.object(session, "fetch", fetch):
            view = self.settled()
        self.assertEqual(view["state"], "error")
        self.assertIn("m1.v1.f1", view["error"])
        self.assertIn("tep_hong", view["error"])
        self.assertEqual((view["assessment"], view["direct_images"]), (None, []))
        self.assertEqual(self.stub.assessments, [])

    def test_revocation_after_fetch_blocks_dispatch_and_drops_result(self):
        self.image("a")
        self.send("b", noi_dung=lab.REQUEST_NEW)
        waiting, resume = Event(), Event()

        def pause():
            waiting.set()
            resume.wait(5)

        self.stub.before_assess = pause
        self.view()
        try:
            self.assertTrue(waiting.wait(5))
            self.assertEqual(self.direct_log()[-1]["ket_qua"], "cho_phep")
            body = dict(ma_yeu_cau="r", tin="m1", phan="f1", doc_duoc=False)
            self.assertEqual(self.call(self.chat + "/quyen", body)[0], 200)
        finally:
            self.stub.before_assess = None
            resume.set()
        self.lab.agent.jobs.join()
        self.assertEqual(self.stub.assessments, [])
        view = self.settled()
        self.assertNotIn("m1.", json.dumps(view))
        self.assertEqual([len(images_of(p)) for p in self.stub.assessments], [0])
        self.assertEqual(view["direct_images"], [])

    def test_edit_invalidates_and_new_version_is_refetched(self):
        self.image("a")
        self.send("b", noi_dung=lab.REQUEST_NEW)
        self.settled()
        self.assertEqual(self.call(self.chat + "/sua", dict(ma_yeu_cau="s", tin="m2", noi_dung="Hủy yêu cầu."))[0], 200)
        view = self.settled()
        self.assertEqual(view["state"], "ready")
        self.assertIn("m2.v2.c1", view["reviewed"])
        self.assertEqual(view["direct_images"], ["m1.v1.f1"])
        self.assertEqual(len(self.direct_log()), 2)


if __name__ == "__main__":
    unittest.main()
