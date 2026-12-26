"""S2: a version whose results cannot be written says so and goes on by itself once they can.

    python3 -m unittest simulator.lab.test_s2_core -v
"""

import contextlib
import io
import sqlite3
import time
import unittest

from simulator.lab.core_runs import CORE_KINDS
from simulator.lab.server import Lab
from simulator.lab.test_core_runs import Base
from simulator.lab.test_s2_chot import fail_commit, heal
from simulator.lab.test_s2_ghi_hong import wait_until

FULL = "BEGIN SELECT RAISE(ABORT, 'database or disk is full'); END"


class Stopped(Base):
    def setUp(self):
        self.quiet = contextlib.redirect_stderr(io.StringIO())
        self.errors = self.quiet.__enter__()
        self.addCleanup(self.quiet.__exit__, None, None, None)
        super().setUp()

    def open_lab(self, hooks=True):
        hooks = {"truoc_buoc": self.holds, "loi_tai": lambda core, moc: (core, moc) in self.failing}
        return Lab(self.db, run_clock=True, mode=self.mode, hooks=hooks)

    def view(self, s):
        with self.lab.lock:
            block = self.lab.runs.core_block(s)
        return block, next(item for item in block["ds"] if item["dang_chon"])

    def caught_up(self, s):
        block, chosen = self.view(s)
        return "su_co" not in block and chosen["trang_thai"] == "theo_kip" and not self.lab.runs.busy(s.id)

    def rows(self, sql, *args):
        with self.lab.lock:
            return self.lab.store.db.execute(sql, args).fetchall()

    def assert_complete(self, s):
        """Every message has one finished step and one decision."""
        core = self.view(s)[0]["dang_chon"]
        done = self.rows("SELECT moc, trang_thai FROM core_buoc WHERE phien=? AND core=? ORDER BY moc", s.id, core)
        with self.lab.lock:
            self.assertEqual([moc for moc, _ in done], [n for n, e in enumerate(s.platform_events(10 ** 9), 1)
                                                        if e["loai"] in CORE_KINDS])
        self.assertEqual({status for _, status in done}, {"xong"})
        decided = [moc for (moc,) in self.rows("SELECT moc FROM nen_tang_quyet_dinh WHERE phien=? ORDER BY so", s.id)]
        self.assertCountEqual(decided, [moc for moc, _ in done])

    def check_recovers(self, s, break_it, mend, calls_once=True):
        with self.lab.lock:
            break_it(self.lab.store.db)
        before = len(self.holds.calls)
        self.send(s, "A", "tin khi kho không ghi được")
        self.assertTrue(wait_until(lambda: self.view(s)[0].get("su_co") == {"core": "o_day"}), self.view(s))
        block, chosen = self.view(s)
        self.assertEqual((chosen["dang_chon"], chosen["trang_thai"]), (True, "loi_ghi"))
        self.assertEqual(self.lab.runs.faults(s), {"su_co": {"core": "o_day"}})      # What the session list shows.
        time.sleep(2.2)          # Two more tries. The processor is not run again just to write its result.
        self.assertEqual(self.view(s)[0].get("su_co"), {"core": "o_day"})
        if calls_once:
            self.assertLessEqual(len(self.holds.calls) - before, 1)
        with self.lab.lock:
            mend(self.lab.store.db)
        self.assertTrue(wait_until(lambda: self.caught_up(s)), self.view(s))         # No new message was sent.
        self.assert_complete(s)

    def test_each_place_a_version_writes(self):
        for where, trigger in (("result", "BEFORE UPDATE ON core_buoc"), ("start", "BEFORE INSERT ON core_buoc"),
                               ("cursor", "BEFORE UPDATE ON core_luot")):
            with self.subTest(where):
                s = self.create()
                self.assertTrue(wait_until(lambda: self.caught_up(s)))
                self.check_recovers(s, lambda db: db.execute(f"CREATE TRIGGER hong {trigger} {FULL}"),
                                    lambda db: db.execute("DROP TRIGGER hong"))

    def test_a_refused_commit_of_a_result(self):
        s = self.create()
        self.assertTrue(wait_until(lambda: self.caught_up(s)))
        with self.lab.lock:
            fail_commit(self.lab.store.db, "core_buoc", "UPDATE")
        self.send(s, "A", "một")
        self.assertTrue(wait_until(lambda: "su_co" in self.view(s)[0]))
        with self.lab.lock:
            self.assertFalse(self.lab.store.db.in_transaction)
        self.send(s, "A", "hai")                      # Messages are still stored while the version waits.
        with self.lab.lock:
            heal(self.lab.store.db)
        self.assertTrue(wait_until(lambda: self.caught_up(s)), self.view(s))
        self.assert_complete(s)

    def test_a_refused_cleanup_does_not_fail_the_stored_change_and_is_done_later(self):
        s = self.create()
        self.assertTrue(wait_until(lambda: self.caught_up(s)))
        real, tries = self.lab.runs._scrub_store, []

        def refuse(sid, hidden):
            tries.append(sid)
            raise sqlite3.OperationalError("database or disk is full")
        with self.lab.lock:
            self.lab.runs.hidden.clear()
            self.lab.runs._scrub_store = refuse
        self.send(s, "A", "tin vẫn được lưu")          # after_change raises nothing.
        self.assertEqual(self.view(s)[0].get("su_co"), {"core": "o_day"})
        self.assertTrue(wait_until(lambda: len(tries) > 1, 3))
        with self.lab.lock:
            self.lab.runs._scrub_store = real
        self.assertTrue(wait_until(lambda: self.caught_up(s)), self.view(s))
        self.assertIn(s.id, self.lab.runs.hidden)

    def test_an_error_that_is_not_a_refused_write_is_shown_and_not_repeated(self):
        s = self.create()
        self.assertTrue(wait_until(lambda: self.caught_up(s)))
        real, tries = self.lab.runs._commit, []

        def fail(*args):
            tries.append(1)
            raise TypeError("lỗi giả lập khi ghi kết quả")
        with self.lab.lock:
            self.lab.runs._commit = fail
        self.send(s, "A", "một")
        self.assertTrue(wait_until(lambda: self.view(s)[0].get("su_co") == {"core": "loi"}))
        self.assertEqual(self.view(s)[1]["trang_thai"], "loi_chay")
        time.sleep(2.2)
        self.assertEqual(len(tries), 1)
        with self.lab.lock:
            self.lab.runs._commit = real
        self.send(s, "A", "hai")                      # The next message starts it again.
        self.assertTrue(wait_until(lambda: self.caught_up(s)), self.view(s))
        self.assert_complete(s)


if __name__ == "__main__":
    unittest.main()
