"""S13: the smaller faults left in session storage.

    python3 -m unittest simulator.lab.test_s13_nho -v
"""

import contextlib
from concurrent.futures import ThreadPoolExecutor
import io
import sqlite3
import tempfile
import threading
import time
import unittest
from pathlib import Path

from simulator.lab.core_runs import NORMAL, TEST
from simulator.lab.server import serve
from simulator.lab.test_core_runs import PEOPLE3, HttpBase
from simulator.lab.test_s2_ghi_hong import Base, add_session


class BusyStore(HttpBase):
    """Another program holds the store's write lock. The Lab's clock runs, as it does when used."""
    mode = NORMAL

    def start_server(self):
        self.lab, self.httpd = serve(str(Path(self.tmp.name) / "lab.sqlite3"), port=0, mode=self.mode,
                                     operator_key=self.key)
        threading.Thread(target=self.httpd.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"

    def timed(self, *args):
        began = time.monotonic()
        code, answer = self.call(*args)
        return code, answer, time.monotonic() - began

    def test_four_windows_share_one_wait_budget(self):
        people = [self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[1] for _ in range(4)]
        body = {"noi_dung": "text", "hoi_thoai": "hoi-thoai-1", "ma_yeu_cau": "1"}
        paths = [p["vai"]["A"]["api"] + "/gui" for p in people]
        barrier = threading.Barrier(4)

        def send(path):
            barrier.wait(5)
            return self.timed("POST", path, body)

        with contextlib.closing(sqlite3.connect(Path(self.tmp.name) / "lab.sqlite3")) as other:
            other.execute("BEGIN IMMEDIATE")
            with ThreadPoolExecutor(max_workers=4) as pool:
                results = list(pool.map(send, paths))
            self.assertEqual([(code, answer["loi"]) for code, answer, _ in results], [(500, "khong_luu_duoc")] * 4)
            self.assertLess(max(r[2] for r in results), 3, results)
        for path in paths:
            self.assertEqual(self.call("POST", path, body)[0], 200)

    def test_invalid_unicode_can_be_repaired_and_resent(self):
        made = self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[1]
        path = made["vai"]["A"]["api"] + "/gui"
        body = {"noi_dung": "bad\ud83d", "hoi_thoai": "hoi-thoai-1", "ma_yeu_cau": "1"}
        self.assertEqual(self.call("POST", path, body), (400, {"loi": "ky_tu_hong"}))
        body["noi_dung"] = "ok😀"
        self.assertEqual(self.call("POST", path, body)[0], 200)

    def test_nobody_waits_long_and_everything_resumes(self):
        made = self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[1]
        send = made["vai"]["A"]["api"] + "/gui"
        body = {"noi_dung": "một", "hoi_thoai": "hoi-thoai-1", "ma_yeu_cau": "1"}
        other = sqlite3.connect(Path(self.tmp.name) / "lab.sqlite3", isolation_level=None)
        self.addCleanup(other.close)
        other.execute("BEGIN IMMEDIATE")
        time.sleep(0.7)                      # A tick is due meanwhile and cannot be saved.
        for _ in range(2):
            code, answer, took = self.timed("POST", send, body)
            self.assertEqual((code, answer["loi"]), (500, "khong_luu_duoc"))
            self.assertLess(took, 4)         # Was 15 to 19 seconds.
            code, _, took = self.timed("GET", "/api/phien")
            self.assertEqual(code, 200)
            self.assertLess(took, 2)         # Was 5 seconds: the clock held the Lab lock while it waited.
        other.execute("ROLLBACK")
        self.assertEqual(self.call("POST", send, body)[0], 200)

class StoredDamage(HttpBase):
    """Two sessions with messages. The stored data of the first is then damaged while the Lab is down."""

    def setUp(self):
        super().setUp()
        self.quiet = contextlib.redirect_stderr(io.StringIO())     # The server logs what the page is not given.
        self.quiet.__enter__()
        self.addCleanup(self.quiet.__exit__, None, None, None)
        self.x, self.y = self.made("x"), self.made("y")

    def made(self, name):
        made = self.call("POST", "/api/phien", {"nguoi": PEOPLE3, "ten": name})[1]
        self.assertEqual(self.say(made, "1", "một")[0], 200)
        self.settle(made["id"])
        return made

    def say(self, made, code, text):
        body = {"noi_dung": text, "hoi_thoai": "hoi-thoai-1", "ma_yeu_cau": code}
        return self.call("POST", made["vai"]["A"]["api"] + "/gui", body)

    def settle(self, sid):
        with self.lab.lock:     # The Core's thread uses the same connection.
            self.lab.tick_now(sid, 3)
        end = time.monotonic() + 10
        while self.lab.runs.busy(sid):
            self.assertLess(time.monotonic(), end, "the version did not finish")
            time.sleep(0.01)

    def damage(self, sql, *args):
        self.stop_server()
        with contextlib.closing(sqlite3.connect(Path(self.tmp.name) / "lab.sqlite3")) as db, db:
            db.execute(sql, args)
        self.start_server()

    def listed(self):
        code, rows = self.call("GET", "/api/phien")
        self.assertEqual(code, 200)
        return {row["ten"]: row for row in rows}

    def assert_the_other_session_works(self):
        self.assertEqual(self.say(self.y, "2", "hai")[0], 200)
        self.assertEqual(self.call("GET", self.y["vai"]["A"]["api"] + "/trang_thai")[0], 200)
        self.assertEqual(self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[0], 201)

    def test_an_unreadable_session_is_named_and_takes_nothing_else_down(self):
        for column, value in (("cau_hinh", "{hỏng"), ("nguoi", "[1]"), ("cua_so", "7"), ("tao_luc", "x")):
            with self.subTest(column=column):
                sid = self.x["id"]
                good = self.lab.store.db.execute(f"SELECT {column} FROM phien WHERE id=?", (sid,)).fetchone()[0]
                self.damage(f"UPDATE phien SET {column}=? WHERE id=?", value, sid)
                rows = self.listed()
                self.assertEqual(rows["x"]["su_co"], {"doc": "hong"})
                self.assertEqual(self.call("GET", f"/api/lab/{sid}"), (500, {"loi": "phien_hong"}))
                self.assertNotIn("su_co", rows["y"])
                self.assert_the_other_session_works()
                self.damage(f"UPDATE phien SET {column}=? WHERE id=?", good, sid)

    def test_no_raw_error_reaches_the_page(self):
        self.damage("UPDATE thao_tac SET du_lieu='{hỏng' WHERE phien=?", self.x["id"])
        for path in (f"/api/lab/{self.x['id']}", self.x["vai"]["A"]["api"] + "/trang_thai"):
            self.assertEqual(self.call("GET", path), (500, {"loi": "phien_hong"}), path)
        for path in (f"/lab/{self.x['id']}", self.x["vai"]["A"]["chat"]):     # The page opens and says why.
            code, page = self.call("GET", path)
            self.assertEqual(code, 200, path)
            self.assertIn(b"<html", page)
        self.assertEqual(self.listed()["x"]["su_co"], {"doc": "hong"})
        self.assert_the_other_session_works()

    def test_a_message_is_still_sent_when_a_step_record_cannot_be_read(self):
        self.damage("UPDATE core_buoc SET doc_tep='{hỏng' WHERE phien=?", self.x["id"])
        self.assertEqual(self.say(self.x, "2", "hai")[0], 200)
        self.assertEqual(self.listed()["x"]["su_co"], {"core": "loi"})

    def test_a_damaged_decision_number_does_not_stop_the_start(self):
        self.damage("UPDATE nen_tang_quyet_dinh SET so=NULL WHERE phien=?", self.x["id"])
        self.assert_the_other_session_works()

    def test_the_list_reports_a_changed_session_before_it_is_opened(self):
        sid = self.x["id"]
        self.damage("UPDATE vet SET du_lieu=replace(du_lieu, '\"e3\"', '\"e9\"') WHERE phien=?", sid)
        stored = "SELECT (SELECT next_tick FROM phien WHERE id=?), (SELECT COUNT(*) FROM vet WHERE phien=?)"
        before = self.lab.store.db.execute(stored, (sid, sid)).fetchone()
        with self.lab.lock:     # Forget what resuming the Core opened at the start.
            self.lab.sessions.clear()
            self.lab.runs.diverged.clear()
        rows = self.listed()
        self.assertEqual(rows["x"]["su_co"], {"lech": "vet"})
        self.assertNotIn("su_co", rows["y"])
        self.assertEqual(self.lab.sessions, {})
        self.assertEqual(self.lab.store.db.execute(stored, (sid, sid)).fetchone(), before)

    def test_a_changed_session_is_not_saved_to_a_file(self):
        sid = self.x["id"]
        self.damage("UPDATE vet SET du_lieu=replace(du_lieu, '\"e3\"', '\"e9\"') WHERE phien=?", sid)
        for method, body in (("GET", None), ("POST", {"gio": []})):
            code, answer = self.call(method, f"/api/kich_ban/{sid}/luu", body)
            self.assertEqual(code, 400, method)
            self.assertIn("đã lệch so với lúc ghi", answer["loi"])
        self.assertEqual(self.call("GET", f"/api/kich_ban/{self.y['id']}/luu")[0], 200)

class RefusedWrite(Base):
    """Two gaps in the S2 tests: each passed with the line it is about removed."""

    def test_a_refused_message_raises_the_warning_at_once(self):
        session = add_session(self.lab)
        with self.lab.lock:
            self.lab.store.db.execute("CREATE TRIGGER hong BEFORE INSERT ON thao_tac "
                                      "BEGIN SELECT RAISE(ABORT, 'database or disk is full'); END")
            with self.assertRaises(sqlite3.Error):
                session.send("A", "Chào", "g1")
            self.assertEqual(self.lab.runs.faults(session), {"su_co": {"luu": "o_day"}})     # No tick has passed.

    def test_a_failed_inner_write_undoes_only_itself(self):
        with self.lab.lock:
            with self.lab.store.write() as db:
                db.execute("INSERT INTO tep_cho VALUES ('ngoài')")
                with self.assertRaises(RuntimeError):
                    with self.lab.store.write():
                        db.execute("INSERT INTO tep_cho VALUES ('trong')")
                        raise RuntimeError("lỗi giữa bước ghi con")
            self.assertEqual(db.execute("SELECT sha256 FROM tep_cho").fetchall(), [("ngoài",)])


if __name__ == "__main__":
    unittest.main()
