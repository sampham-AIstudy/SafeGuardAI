"""S1, T5: attachment bytes that were changed in the store are never handed to a Core.

    python3 -m unittest simulator.lab.test_s1_tep -v
"""

import hashlib
import json
import time
import unittest
from unittest import mock

from simulator.lab.lab_thu import TestProcessor
from simulator.lab.test_core_runs import H1, PNG, Base

PHOTO = [{"ten": "a.png", "du_lieu": PNG, "nguon": None}]
CHANGED = PNG[:-1] + b"X"


class AttachmentBase(Base):
    def rows(self, sql, *args):
        with self.lab.lock:
            return self.lab.store.db.execute(sql, args).fetchall()

    def idle(self, s):
        end = time.monotonic() + 10
        while self.lab.runs.busy(s.id):
            self.assertLess(time.monotonic(), end, "the version did not finish")
            time.sleep(0.01)

    def start(self):
        s = self.create()
        self.idle(s)
        return s

    def change(self):
        with self.lab.lock:
            self.lab.store.db.execute("UPDATE tep SET du_lieu=? WHERE sha256=?",
                                      (CHANGED, hashlib.sha256(PNG).hexdigest()))

    def summaries(self, s):
        """What the test processor saw of each file it opened."""
        return [json.loads(value)["tom"] for (value,) in
                self.rows("SELECT gia_tri FROM core_nho WHERE phien=? AND khoa LIKE '%.f%'", s.id)]

    def reads(self, s):
        return [(moc, item["ket_qua"]) for moc, files in
                self.rows("SELECT moc, doc_tep FROM core_buoc WHERE phien=? ORDER BY moc", s.id)
                for item in json.loads(files)]

    def block(self, s):
        with self.lab.lock:
            return self.lab.runs.core_block(s)

    def faults(self, s):
        with self.lab.lock:
            return self.lab.runs.faults(s)

    def send_and_change_before_the_read(self, s):
        self.holds.hold("thu-a", 3)
        self.send(s, "A", "ảnh", files=PHOTO)
        self.assertTrue(self.holds.reached[("thu-a", 3)].wait(5))
        self.change()
        self.holds.release("thu-a", 3)
        self.idle(s)


class ChangedAttachment(AttachmentBase):
    def handed(self):
        """Every answer doc_tep gave to a processor: the hash of the bytes, or None. The stored step records are
        not enough: a step that finds changed bytes is left unfinished, so they look the same either way."""
        answers, step = [], TestProcessor.step

        def watch(processor, ctx):
            read = ctx.doc_tep

            def doc_tep(*part):
                data = read(*part)
                answers.append(None if data is None else hashlib.sha256(data).hexdigest())
                return data

            ctx.doc_tep = doc_tep
            return step(processor, ctx)

        patch = mock.patch.object(TestProcessor, "step", watch)
        patch.start()
        self.addCleanup(patch.stop)
        return answers

    def test_a_processor_never_receives_changed_bytes(self):
        handed = self.handed()
        s = self.start()
        self.send_and_change_before_the_read(s)
        self.assertEqual(handed, [None])

    def test_a_version_chosen_after_an_unnoticed_change_never_receives_changed_bytes(self):
        handed, original = self.handed(), hashlib.sha256(PNG).hexdigest()
        s = self.start()
        self.send(s, "A", "ảnh", files=PHOTO)
        self.idle(s)
        self.assertEqual(handed, [original])
        self.change()                          # Nothing has read the file since, so nothing knows.
        self.assertEqual(self.faults(s), {})
        self.select(s, "thu-b")                # Reads the whole history again, the file included.
        self.idle(s)
        self.assertEqual(handed, [original, None])
        self.assertEqual(self.faults(s), {"su_co": {"lech": "tep"}})

    def test_changed_while_running_the_version_gets_nothing_and_stops(self):
        s = self.start()
        self.send_and_change_before_the_read(s)
        self.assertEqual(self.faults(s), {"su_co": {"lech": "tep"}})
        self.assertEqual(self.block(s)["ds"][0]["trang_thai"], "lech")
        self.assertEqual(self.reads(s), [(3, "sai_bam")])
        self.assertEqual(self.summaries(s), [])
        self.assertEqual(self.rows("SELECT trang_thai FROM core_buoc WHERE phien=? AND moc=3", s.id), [("bo_do",)])
        self.assertEqual(self.rows("SELECT COUNT(*) FROM nen_tang_quyet_dinh WHERE phien=? AND moc=3", s.id), [(0,)])
        self.send(s, "A", "tin sau")          # Stored, not analysed.
        self.idle(s)
        self.assertEqual(self.rows("SELECT COUNT(*) FROM core_buoc WHERE phien=? AND moc>3", s.id), [(0,)])

    def test_changed_while_stopped_nothing_is_analysed_after_opening(self):
        s = self.start()
        self.holds.hold("thu-a", 3)
        self.send(s, "A", "ảnh", files=PHOTO)
        self.assertTrue(self.holds.reached[("thu-a", 3)].wait(5))
        self.lab.stop.set()                   # The Lab closes before the version reads the file.
        self.holds.release("thu-a", 3)
        self.idle(s)
        self.change()
        self.lab.close()
        self.lab = self.open_lab()
        with self.lab.lock:
            again = self.lab.session(s.id)
            self.lab.runs.select(again, "thu-b", "doi-ban")
        self.idle(again)
        self.assertEqual(self.faults(again), {"su_co": {"lech": "tep"}})
        self.assertEqual(self.reads(again), [])
        self.assertEqual(self.summaries(again), [])

    def test_sending_the_file_again_repairs_it_and_the_version_reads_the_original(self):
        s = self.start()
        self.send_and_change_before_the_read(s)
        self.send(s, "A", "gửi lại", files=PHOTO)
        self.idle(s)
        self.assertEqual(self.faults(s), {})
        original = "đọc tệp " + hashlib.sha256(PNG).hexdigest()[:16]
        self.assertEqual(self.summaries(s), [original, original])
        self.assertEqual(self.reads(s), [(3, "ok"), (4, "ok")])

    def test_sessions_with_intact_or_missing_bytes_are_not_marked(self):
        large = bytes(range(256)) * (40 * 1024)          # 10 MiB, the largest file a message takes.
        first, second = self.start(), self.start()
        self.send(first, "A", "ảnh", files=PHOTO)
        self.send(second, "A", "ảnh và tệp lớn", files=PHOTO + [{"ten": "b.bin", "du_lieu": large, "nguon": None}])
        self.idle(first)
        self.idle(second)
        for s in (first, second):
            self.assertEqual(self.faults(s), {})
            self.assertEqual({result for _, result in self.reads(s)}, {"ok"})
        self.assertIn("đọc tệp " + hashlib.sha256(large).hexdigest()[:16], self.summaries(second))
        self.lab.close()
        self.lab = self.open_lab()
        with self.lab.lock:
            for s in (first, second):
                self.assertEqual(self.lab.runs.faults(self.lab.session(s.id)), {})
            self.lab.store.db.execute("DELETE FROM tep WHERE sha256=?", (hashlib.sha256(large).hexdigest(),))
        self.lab.close()
        self.lab = self.open_lab()                        # Bytes that are gone cannot mislead anyone.
        with self.lab.lock:
            self.assertEqual(self.lab.runs.faults(self.lab.session(second.id)), {})


if __name__ == "__main__":
    unittest.main()
