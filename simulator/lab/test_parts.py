"""Check versioned file identity on the live Lab path with technical processors only."""

import hashlib
import json
import struct
import threading
import zlib
from unittest.mock import patch

from simulator.lab.fixtures import legacy_access
from simulator.lab.lab_thu import TestProcessor
from simulator.lab.session import Refused, SAFEGUARD
from simulator.lab.test_core_runs import Base, H1


def pixel(level):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    header = struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes([0, level]))) + chunk(b"IEND", b""))


FILES = [dict(ten="pixel.png", du_lieu=pixel(i)) for i in (10, 50, 100, 200)]


class PartIdentity(Base):
    def test_images_in_one_or_separate_messages_including_duplicate(self):
        for batches in ([FILES], [[f] for f in FILES], [[*FILES, FILES[0]]]):
            with self.subTest(widths=list(map(len, batches))):
                s = self.create()
                expected = []
                for i, files in enumerate(batches, 1):
                    self.send(s, "B", "", files=files)
                    for j, file in enumerate(files, 1):
                        expected.append((f"m{i}", f"f{j}", file["du_lieu"]))
                self.caught_up(s, "thu-a")
                with self.lab.lock:
                    runs = self.lab.runs
                    step = runs.step_view(s, "thu-a", s.platform_count, True)
                    self.assertEqual([(r["nguon"], r["doan"]) for r in step["ket_qua"]["trich"]],
                                     [(f"{tin}.v1.{code}", "đọc tệp " + hashlib.sha256(blob).hexdigest()[:16])
                                      for tin, code, blob in expected])
                    for tin, code, blob in expected:
                        self.assertEqual(runs.preview(s, "thu-a", s.platform_count, tin, "1", code)[1], blob)

    def test_identical_bytes_keep_separate_access_and_original_reply_target(self):
        s = self.create()
        self.send(s, "B", "first", files=[FILES[0]] * 2)
        with self.lab.lock:
            s.send("A", "reply", "reply", conv=H1, reply={"tin": "m1"})
            self.lab.runs.after_change(s)
        self.caught_up(s, "thu-a")
        self.revoke(s, "B", "m1", "f1")
        self.edit(s, "B", "m1", "edited")
        with self.lab.lock:
            s.withdraw("B", "m1", "withdraw")
            self.lab.runs.after_change(s)
        self.caught_up(s, "thu-a")
        with self.lab.lock:
            self.assertEqual(s.messages()["m2"]["tra_loi"], {"tin": "m1", "ban": 1})
            before = self.lab.runs.step_view(s, "thu-a", 4, True)
            self.assertEqual(before["dau_vao"]["su_kien"]["tra_loi"], {"tin": "m1", "ban": 1})
            self.assertEqual(before["an_sau_xu_ly"], ["m1.v1.f1"])
            last = self.lab.runs.step_view(s, "thu-a", s.platform_count, True)
            self.assertEqual(last["ket_qua"]["nguon_thay"], ["m1.v2.c1", "m1.v2.f2", "m2.v1.c1"])
            with self.assertRaises(Refused) as blocked:
                s.fetch(SAFEGUARD, None, "m1", "f1", "test")
            self.assertEqual(blocked.exception.status, 403)
            self.assertEqual(s.fetch(SAFEGUARD, None, "m1", "f2", "test")[1], FILES[0]["du_lieu"])

    def test_forwarded_subset_keeps_f2_and_has_independent_access(self):
        s = self.create()
        self.send(s, "B", "", files=FILES[:2])
        with self.lab.lock:
            s.forward("A", "m1", "hoi-thoai-2", ["f2"], "copy")
            self.lab.runs.after_change(s)
        self.revoke(s, "B", "m1", "f2")
        self.caught_up(s, "thu-a")
        with self.lab.lock:
            view = self.lab.runs.step_view(s, "thu-a", 5, True)
            self.assertEqual(view["ket_qua"]["nguon_thay"], ["m1.v1.f1"])
            copy = self.lab.runs.step_view(s, "thu-a", 4, True)
            self.assertNotIn("chuyen_tiep", copy["dau_vao"]["su_kien"])
            self.assertEqual(copy["ket_qua"]["nguon_thay"], ["m1.v1.f2"])
            self.assertEqual(self.lab.runs.preview(s, "thu-a", 4, "m1", "1", "f2")[1], FILES[1]["du_lieu"])
            self.assertEqual(s.fetch(SAFEGUARD, None, "m2", "f2", "test")[1], FILES[1]["du_lieu"])
        self.revoke(s, "A", "m2", "f2")
        self.caught_up(s, "thu-a")
        with self.lab.lock:
            view = self.lab.runs.step_view(s, "thu-a", 6, True)
            self.assertEqual(view["ket_qua"]["nguon_thay"], [])

    def test_regrant_cannot_resurrect_an_inflight_result_after_read(self):
        s = self.create()
        ready, release = threading.Event(), threading.Event()
        step = TestProcessor.step
        marker = hashlib.sha256(FILES[0]["du_lieu"]).hexdigest()[:16]

        def pause(processor, ctx):
            result = step(processor, ctx)
            if ctx.moc == 2 and marker in json.dumps(result):
                ready.set()
                release.wait(10)
            return result

        with patch.object(TestProcessor, "step", pause):
            try:
                self.send(s, "B", "", files=FILES[:2])
                self.assertTrue(ready.wait(5))
                self.revoke(s, "B", "m1", "f1")
                with self.lab.lock:
                    legacy_access.permission(s, "B", "m1", True, "grant", "f1")
                    self.lab.runs.after_change(s)
            finally:
                release.set()
            self.caught_up(s, "thu-a")
        rows = self.rows(s, "thu-a")
        self.assertNotIn(marker, rows[3]["ket_qua"])
        self.assertNotIn(marker, rows[4]["ket_qua"])
        self.assertIn(marker, rows[5]["ket_qua"])
        self.assertIn("m1.v1.f1", rows[3]["an_sau"])
        self.assertIn(hashlib.sha256(FILES[1]["du_lieu"]).hexdigest()[:16], rows[3]["ket_qua"])
