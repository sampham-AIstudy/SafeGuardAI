"""S2: a failed write stays with its own session, is never counted as saved and is written again.

    python3 -m unittest simulator.lab.test_s2_ghi_hong -v
"""

import contextlib
import io
import json
import os
import sqlite3
import tempfile
import threading
import time
import unittest
import urllib.request

from simulator.lab.core_runs import TEST
from simulator.lab.server import Lab, serve
from simulator.lab.session import Session


PEOPLE = [{"ten": "Lan", "bao_ve": True}, {"ten": "Minh", "bao_ve": True}]
# Where one write of tick state can break: a trace row, or the tick cursor after the rows were inserted.
FAULTS = {"vet": "BEFORE INSERT ON vet WHEN NEW.phien='{}'", "next_tick": "BEFORE UPDATE ON phien WHEN NEW.id='{}'"}


def break_writes(db, sid: str, where: str = "vet") -> None:
    db.execute(f"CREATE TRIGGER hong {FAULTS[where].format(sid)} "
               "BEGIN SELECT RAISE(ABORT, 'database or disk is full'); END")


def add_session(lab: Lab, **options) -> Session:
    with lab.lock:
        session = Session.create(lab.store, people=PEOPLE, **options)
        lab.sessions[session.id] = session
        lab.schedule[session.id] = (time.monotonic_ns(), session.open_tick)
    return session


def saved(lab: Lab, session: Session) -> tuple[list, int]:
    """Trace rows and tick cursor as they are in the file."""
    with lab.lock:
        rows = [(n, json.loads(row)["su_kien"]) for n, row in lab.store.db.execute(
            "SELECT so, du_lieu FROM vet WHERE phien=? ORDER BY so", (session.id,))]
        cursor = lab.store.db.execute("SELECT next_tick FROM phien WHERE id=?", (session.id,)).fetchone()[0]
    return rows, cursor


def in_memory(session: Session) -> list:
    return [(n, row["su_kien"]) for n, row in enumerate(session.engine.rows)]


def wait_until(check, seconds: float = 5.0) -> bool:
    end = time.monotonic() + seconds
    while not check():
        if time.monotonic() > end:
            return False
        time.sleep(0.01)
    return True


class Base(unittest.TestCase):
    run_clock = False

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "lab.sqlite3")
        self.quiet = contextlib.redirect_stderr(io.StringIO())   # The server reports the fault on stderr.
        self.errors = self.quiet.__enter__()
        self.lab = Lab(self.path, run_clock=self.run_clock)

    def tearDown(self):
        self.lab.close()
        self.quiet.__exit__(None, None, None)
        self.dir.cleanup()


class CountersFollowTheFile(Base):
    def test_a_failed_write_is_not_counted_and_is_written_again(self):
        for where in FAULTS:
            with self.subTest(where=where):
                session = add_session(self.lab)
                self.lab.tick_now(session.id, 1)
                with self.lab.lock:
                    before = session.persisted_rows
                    break_writes(self.lab.store.db, session.id, where)
                    session.send("A", "Chào em", f"gui-{where}")
                    with self.assertRaises(sqlite3.Error):
                        session.tick()
                    self.assertEqual(session.persisted_rows, before)
                    self.assertEqual(session.persisted_rows, len(saved(self.lab, session)[0]))
                    self.lab.store.db.execute("DROP TRIGGER hong")
                    session.tick()
                rows, cursor = saved(self.lab, session)
                self.assertEqual(rows, in_memory(session))          # Nothing lost, nothing twice.
                self.assertEqual(cursor, session.open_tick)
                self.assertEqual(len({event for _, event in rows}), len(rows))

    def test_a_render_acknowledgment_that_cannot_be_saved_is_saved_later(self):
        session = add_session(self.lab)
        with self.lab.lock:
            session.engine.stamps[0] = {"trinh_duyet": 1}
            break_writes(self.lab.store.db, session.id, "next_tick")
            with self.assertRaises(sqlite3.Error):
                session._persist()
            self.lab.store.db.execute("DROP TRIGGER hong")
            session._persist()
            self.assertEqual(self.lab.store.db.execute("SELECT du_lieu FROM moc WHERE phien=? AND lenh=0",
                                                       (session.id,)).fetchone(), ('{"trinh_duyet": 1}',))


class TheWaitIsNotReplayed(Base):
    def test_the_clock_resumes_from_now_after_a_failed_write(self):
        session = add_session(self.lab, tick_ms=50)
        sid, tick = session.id, 50 * 1_000_000          # One tick in the clock's nanoseconds.
        with self.lab.lock:
            start, retry_at = time.monotonic_ns(), {}
            self.lab.schedule[sid] = (start, session.open_tick)
            break_writes(self.lab.store.db, sid, "next_tick")
            self.lab._advance_clock(sid, session, start + 25 * tick, retry_at)     # A write falls due and fails.
            self.assertEqual(session.save_error, "o_day")
            held = session.open_tick
            self.lab.store.db.execute("DROP TRIGGER hong")
            later = start + 60_000_000_000                  # A minute on, the next attempt goes through.
            self.lab._advance_clock(sid, session, later, retry_at)
            self.assertIsNone(session.save_error)
            self.assertEqual(session.open_tick, held)
            self.lab._advance_clock(sid, session, later + tick, retry_at)
            self.assertEqual(session.open_tick, held + 1)   # Not the 1,200 ticks the minute held.


class OneSessionFails(Base):
    run_clock = True

    def test_the_other_session_keeps_running_and_the_broken_one_recovers(self):
        broken, healthy = add_session(self.lab, tick_ms=50), add_session(self.lab, tick_ms=50)
        with self.lab.lock:
            break_writes(self.lab.store.db, broken.id)
            broken.send("A", "Tin ở phiên hỏng", "g1")
        self.assertTrue(wait_until(lambda: broken.save_error is not None if hasattr(broken, "save_error")
                                   else not self.lab.clock.is_alive()))
        with self.lab.lock:
            healthy.send("A", "Tin ở phiên lành", "g2")
            since = healthy.open_tick
        self.assertTrue(wait_until(lambda: healthy.open_tick > since + 3 and len(saved(self.lab, healthy)[0]) == 2),
                        "the healthy session stopped")
        self.assertTrue(self.lab.clock.is_alive())
        # The broken session waits: it does not run ahead of what the file holds by more than the failed turn.
        held = broken.open_tick
        time.sleep(0.3)
        self.assertEqual(broken.open_tick, held)
        with self.lab.lock:
            self.assertEqual(self.lab.runs.core_block(broken)["su_co"], {"luu": "o_day"})
            self.assertEqual(self.lab.runs.core_block(healthy), {})
            self.lab.store.db.execute("DROP TRIGGER hong")
        self.assertTrue(wait_until(lambda: broken.save_error is None and broken.open_tick > held + 3))
        with self.lab.lock:
            self.assertEqual(self.lab.runs.core_block(broken), {})
            broken.send("A", "Tin sau khi hết lỗi", "g3")
        self.assertTrue(wait_until(lambda: len(saved(self.lab, broken)[0]) == 3))
        with self.lab.lock:
            rows, _ = saved(self.lab, broken)
            self.assertEqual(rows, in_memory(broken))
        self.lab.close()
        self.lab = Lab(self.path, run_clock=False)
        with self.lab.lock:
            again = self.lab.session(broken.id)
            self.assertTrue(again.restore["khop"], again.restore)
            self.assertEqual(saved(self.lab, again)[0], rows)
        self.assertIn(broken.id, self.errors.getvalue())

    def test_an_unexpected_engine_error_stops_only_that_session(self):
        broken, healthy = add_session(self.lab, tick_ms=50), add_session(self.lab, tick_ms=50)

        def fail():
            raise RuntimeError("lỗi giả lập trong máy mô phỏng")
        with self.lab.lock:
            broken.engine.step = fail
        self.assertTrue(wait_until(lambda: broken.clock_error is not None if hasattr(broken, "clock_error")
                                   else not self.lab.clock.is_alive()))
        since = healthy.open_tick
        self.assertTrue(wait_until(lambda: healthy.open_tick > since + 3), "the healthy session stopped")
        with self.lab.lock:
            self.assertIn("dong_ho", self.lab.runs.core_block(broken)["su_co"])


class LoadFails(Base):
    def test_a_session_that_cannot_save_on_load_still_opens_and_says_so(self):
        self.lab.close()
        self.lab = Lab(self.path, run_clock=False, mode=TEST)
        session = add_session(self.lab)
        self.lab.tick_now(session.id, 3)          # Quiet ticks are not written one by one,
        with self.lab.lock:
            self.lab.runs.on_create(session)
            session.send("A", "Tin chưa kịp đóng nhịp", "g1")   # so loading this session has to write them.
            break_writes(self.lab.store.db, session.id, "next_tick")
        self.lab.close()
        self.lab = Lab(self.path, run_clock=False, mode=TEST)   # A Core is selected: startup loads the session.
        with self.lab.lock:
            again = self.lab.session(session.id)
            self.assertEqual([m["ban"][-1]["noi_dung"] for m in again.messages().values()], ["Tin chưa kịp đóng nhịp"])
            self.assertIn("luu", self.lab.runs.core_block(again)["su_co"])
            self.lab.store.db.execute("DROP TRIGGER hong")
            again.save()
            self.assertNotIn("su_co", self.lab.runs.core_block(again))
            self.assertEqual(saved(self.lab, again)[0], in_memory(again))


class TheUserSeesIt(unittest.TestCase):
    def test_session_page_and_list_report_the_failed_save(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stderr(io.StringIO()):
            lab, httpd = serve(os.path.join(folder, "lab.sqlite3"), port=0, run_clock=False)
            threading.Thread(target=httpd.serve_forever, args=(0.05,), daemon=True).start()
            try:
                session = add_session(lab)
                with lab.lock:
                    break_writes(lab.store.db, session.id)
                    session.send("A", "Chào", "g1")
                    with self.assertRaises(sqlite3.Error):
                        session.tick()

                def get(path):
                    with urllib.request.urlopen(f"http://127.0.0.1:{httpd.server_address[1]}{path}", timeout=5) as reply:
                        return json.load(reply)
                for block in (get(f"/api/lab/{session.id}")["core"], get(f"/api/lab/{session.id}/core")):
                    self.assertIn("luu", block["su_co"])
                self.assertIn("luu", get("/api/phien")[0]["su_co"])
            finally:
                httpd.shutdown()
                httpd.server_close()
                lab.close()


if __name__ == "__main__":
    unittest.main()
