"""Offline component-identity checks for V2.1 (#8029).

The four pixels stand for distinct files. Only the model transport is
scripted. Codes are controlled readings, not an OCR or reasoning benchmark.
"""

import base64
import json
import struct
import threading
import unittest
import zlib
from unittest.mock import patch

from simulator.lab import v2_agent, v2_model
from simulator.lab.session import FORMAT3, Refused, SAFEGUARD, Session, Store


def pixel(level):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    header = struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes([0, level]))) + chunk(b"IEND", b""))


FILES = [dict(ten="pixel.png", du_lieu=pixel(i)) for i in (10, 50, 100, 200)]
CODES = dict(zip((f["du_lieu"] for f in FILES), ("ABC123", "BOX789", "CAT246", "DEF135")))


def original(block):
    return base64.b64decode(block["image_url"]["url"].split(",", 1)[1], validate=True)


class ComponentIdentity(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.addCleanup(self.store.close)
        self.session = Session.create(self.store, dinh_dang=FORMAT3,
                                      people=[dict(ten=t, bao_ve=True) for t in "ABC"])
        self.session.tick()
        self.agent = v2_agent.Agent(self.store.lock, threading.Event(), v21=True)
        self.rounds = []
        self.query = ""

    def transport(self, port, path, payload, timeout, guard):
        with guard():
            blocks = payload["messages"][-1]["content"]
            if blocks[0]["type"] == "image_url":
                answer = dict(description="Pixel", text=CODES[original(blocks[0])])
            else:
                # Pair each serialized label with the actual bytes following it.
                pairs = [(json.loads(label["text"].split("id=")[1].removesuffix(":")), original(image))
                         for label, image in zip(blocks[1::2], blocks[2::2], strict=True)]
                self.rounds.append(pairs)
                answer = dict(status="uncertain", observation="Pixel", unknown="", risk="",
                              evidence=[], query=self.query)
                self.query = ""
            return {"choices": [{"finish_reason": "stop", "message": {"content": json.dumps(answer)}}],
                    "usage": {}}

    def run_agent(self):
        # Process a fresh revision synchronously, without a server or worker thread.
        self.rounds.clear()
        with self.store.lock:
            view = self.agent._refresh(self.session, False)[0]
        key = self.session.id, view["id"]
        with patch.object(v2_model, "_api", self.transport):
            self.agent._process(self.session, key, view["revision"])
        result = self.agent.views[key]
        self.assertEqual(result["state"], "ready")
        self.assertEqual(result["direct_images"], [sid for sid, data in self.rounds[-1]])
        return result

    def check_layout(self, widths, target):
        expected = {}
        for mid, width in enumerate(widths, 1):
            batch = FILES[len(expected):len(expected) + width]
            self.session.send("B", "", f"send-{mid}", files=batch)
            for index, file in enumerate(batch, 1):
                expected[f"m{mid}.v1.f{index}"] = file["du_lieu"]
        self.query = target
        view = self.run_agent()
        self.assertEqual(view["query"], target)
        self.assertEqual(view["extra"], [])
        self.assertEqual(set(view["reviewed"]), set(expected))
        self.assertNotIn(target, [CODES[data] for _, data in self.rounds[0]])
        self.assertEqual(len(self.rounds), 2)
        for pairs in self.rounds:
            self.assertEqual(len(pairs), 3)
            self.assertEqual(len(dict(pairs)), 3)
            for sid, data in pairs:
                self.assertEqual(data, expected[sid])
        self.assertIn(target, [CODES[data] for _, data in self.rounds[-1]])
        self.assertCountEqual(view["direct_omitted"], expected.keys() - set(view["direct_images"]))

    def test_four_messages(self):
        self.check_layout([1, 1, 1, 1], "ABC123")

    def test_one_message(self):
        self.check_layout([4], "ABC123")

    def test_match_is_neither_the_first_nor_the_latest_attachment(self):
        self.session.send("B", "", "batch", files=[*FILES, FILES[0]])
        self.query = "BOX789"
        self.run_agent()
        self.assertNotIn("m1.v1.f2", dict(self.rounds[0]))
        self.assertEqual(dict(self.rounds[-1]).get("m1.v1.f2"), FILES[1]["du_lieu"])

    def test_regrant_does_not_authorize_an_inflight_answer(self):
        s = self.session
        s.send("B", "", "send", files=FILES[:2])
        with self.store.lock:
            initial = self.agent._refresh(s, False)[0]
        key = s.id, initial["id"]

        def reply_after_regrant(*args, **kwargs):
            response = self.transport(*args, **kwargs)
            if self.rounds:
                with self.store.lock:
                    for allowed in (False, True):
                        s.permission("B", "m1", allowed, str(allowed), "f1")
                        self.agent.invalidate(s)
            return response

        with patch.object(v2_model, "_api", reply_after_regrant):
            self.agent._process(s, key, initial["revision"])
        current = self.agent.views[key]
        self.assertEqual(len(self.rounds), 1)
        self.assertEqual(current["sources"], initial["sources"])
        self.assertNotEqual(current["revision"], initial["revision"])
        self.assertIsNone(current["assessment"])
        self.assertEqual(self.run_agent()["direct_images"], ["m1.v1.f1", "m1.v1.f2"])

    def test_forwarded_subset_has_independent_identity_and_access(self):
        s = self.session
        s.send("B", "", "send", files=FILES[:2])
        s.forward("A", "m1", "hoi-thoai-2", ["f2"], "copy")
        s.permission("B", "m1", False, "hide-original", "f2")
        groups = v2_agent.project(s)
        self.assertEqual([r["id"] for r in groups["hoi-thoai-1"]], ["m1.v1.f1"])
        self.assertEqual([r["id"] for r in groups["hoi-thoai-2"]], ["m2.v1.f2"])
        self.assertEqual(s.fetch(SAFEGUARD, None, "m2", "f2", "test")[1], FILES[1]["du_lieu"])
        s.permission("A", "m2", False, "hide-copy", "f2")
        self.assertEqual(v2_agent.project(s)["hoi-thoai-2"], [])

    def test_identical_bytes_do_not_share_permission_or_reply_version(self):
        s = self.session
        s.send("B", "first", "send", files=[FILES[0]] * 2)
        s.send("A", "reply", "reply", conv="hoi-thoai-1", reply={"tin": "m1"})
        self.assertEqual(self.run_agent()["direct_images"], ["m1.v1.f1", "m1.v1.f2"])
        s.permission("B", "m1", False, "block", "f1")
        with self.assertRaises(Refused) as blocked:
            s.fetch(SAFEGUARD, None, "m1", "f1", "test")
        self.assertEqual(blocked.exception.code, "khong_co_quyen")
        current = self.run_agent()
        self.assertEqual(current["direct_images"], ["m1.v1.f2"])
        self.assertEqual(current["sources"][-1]["reply"], "m1")
        self.assertNotIn("m1.v1.f1", json.dumps(current))
        s.edit("B", "m1", "edited", "edit")
        edited = self.run_agent()
        self.assertEqual(edited["direct_images"], ["m1.v2.f2"])
        self.assertFalse(edited["sources"][-1]["reply"])
        self.assertNotIn("m1.v1.", json.dumps(edited))
        s.withdraw("B", "m1", "withdraw")
        self.assertEqual(self.run_agent()["reviewed"], ["m2.v1.c1"])
