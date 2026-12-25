"""S2: SQLite refuses the commit itself. Nothing is reported as sent or saved, and nothing is left open.

The fault is a deferred foreign key: every statement succeeds and SQLite then refuses the COMMIT, or the RELEASE that
ends a top-level savepoint, and keeps the transaction open. A full disk fails at the same place.

    python3 -m unittest simulator.lab.test_s2_chot -v
"""

import contextlib
import io
import json
import os
import sqlite3
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

from simulator.lab import scenario
from simulator.lab.core_runs import TEST
from simulator.lab.server import Lab, serve
from simulator.lab.test_core_runs import PNG
from simulator.lab.test_s2_ghi_hong import add_session


def fail_commit(db, table: str, when: str = "INSERT") -> None:
    """From now on a transaction that writes to table cannot be committed."""
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("CREATE TEMP TABLE IF NOT EXISTS cha(id INTEGER PRIMARY KEY)")
    db.execute("CREATE TEMP TABLE IF NOT EXISTS con(x REFERENCES cha(id) DEFERRABLE INITIALLY DEFERRED)")
    db.execute(f"CREATE TEMP TRIGGER hong_chot AFTER {when} ON main.{table} BEGIN INSERT INTO con VALUES (1); END")


def heal(db) -> None:
    db.execute("DROP TRIGGER hong_chot")


def in_file(path: str, sql: str, *args):
    """What another connection reads: only committed data."""
    reader = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=1)
    try:
        return reader.execute(sql, args).fetchall()
    finally:
        reader.close()


def sent(path: str, sid: str) -> list[str]:
    return [json.loads(data)["nen_tang"][0]["phan"][0]["noi_dung"] for (data,) in
            in_file(path, "SELECT du_lieu FROM thao_tac WHERE phien=? AND loai='gui' ORDER BY so", sid)]


def texts(session) -> list[str]:
    return [m["ban"][-1]["noi_dung"] for m in session.messages().values()]


class Base(unittest.TestCase):
    mode = None

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "lab.sqlite3")
        self.quiet = contextlib.redirect_stderr(io.StringIO())
        self.quiet.__enter__()
        self.lab = Lab(self.path, run_clock=False, **({"mode": self.mode} if self.mode else {}))
        self.db = self.lab.store.db

    def tearDown(self):
        self.lab.close()
        self.quiet.__exit__(None, None, None)
        self.dir.cleanup()

    def reopen(self):
        self.lab.close()
        self.lab = Lab(self.path, run_clock=False, **({"mode": self.mode} if self.mode else {}))
        self.db = self.lab.store.db


class TheCommitFails(Base):
    def test_a_message_is_refused_and_the_next_writes_reach_the_file(self):
        first, other = add_session(self.lab), add_session(self.lab)
        with self.lab.lock:
            first.send("A", "trước", "g1")
            fail_commit(self.db, "thao_tac")
            with self.assertRaises(sqlite3.Error):
                first.send("A", "lúc hỏng", "g2")
            self.assertFalse(self.db.in_transaction)
            self.assertEqual(texts(first), ["trước"])
            self.assertEqual(sent(self.path, first.id), ["trước"])
            heal(self.db)
            other.send("A", "phiên khác", "g3")
            self.assertEqual(sent(self.path, other.id), ["phiên khác"])
            first.send("A", "lúc hỏng", "g2")          # The same request again, as the Chat window retries it.
            first.send("A", "sau", "g4")
            self.assertEqual(sent(self.path, first.id), ["trước", "lúc hỏng", "sau"])
        self.reopen()
        with self.lab.lock:
            self.assertEqual(texts(self.lab.session(first.id)), ["trước", "lúc hỏng", "sau"])
            self.assertEqual(texts(self.lab.session(other.id)), ["phiên khác"])

    def test_ticks_are_saved_once_the_commit_works_again(self):
        session = add_session(self.lab)
        with self.lab.lock:
            fail_commit(self.db, "vet")
            session.send("A", "một", "g1")
            with self.assertRaises(sqlite3.Error):
                session.tick()
            self.assertFalse(self.db.in_transaction)
            self.assertIsNotNone(session.save_error)
            self.assertEqual(in_file(self.path, "SELECT COUNT(*) FROM vet WHERE phien=?", session.id), [(0,)])
            heal(self.db)
            session.save()
            self.assertIsNone(session.save_error)
            self.assertEqual(in_file(self.path, "SELECT COUNT(*) FROM vet WHERE phien=?", session.id),
                             [(len(session.engine.rows),)])

    def test_a_transaction_left_open_is_dropped_before_the_next_write(self):
        session = add_session(self.lab)
        with self.lab.lock:
            self.db.execute("BEGIN")        # As after a failed commit whose rollback also failed.
            self.db.execute("UPDATE phien SET ten='chưa chốt' WHERE id=?", (session.id,))
            session.send("A", "một", "g1")
            self.assertEqual(sent(self.path, session.id), ["một"])
            self.db.execute("BEGIN")
            session.save()
            self.assertFalse(self.db.in_transaction)
            self.assertIsNone(session.save_error)
        self.assertNotEqual(in_file(self.path, "SELECT ten FROM phien WHERE id=?", session.id), [("chưa chốt",)])

    def test_a_new_session_leaves_nothing_behind(self):
        with self.lab.lock:
            fail_commit(self.db, "thao_tac")
        with self.assertRaises(sqlite3.Error):
            add_session(self.lab)
        with self.lab.lock:
            self.assertFalse(self.db.in_transaction)
            self.assertEqual(in_file(self.path, "SELECT COUNT(*) FROM phien"), [(0,)])
            heal(self.db)
        session = add_session(self.lab)
        self.assertEqual(in_file(self.path, "SELECT id FROM phien"), [(session.id,)])


class TheCoreTables(Base):
    mode = TEST

    def test_choosing_a_version_is_all_or_nothing(self):
        session = add_session(self.lab)
        with self.lab.lock:
            fail_commit(self.db, "core_chon")
            with self.assertRaises(sqlite3.Error):
                self.lab.runs.on_create(session)
            self.assertFalse(self.db.in_transaction)
            self.assertEqual(in_file(self.path, "SELECT COUNT(*) FROM lab_phien"), [(0,)])
            heal(self.db)
            session.send("A", "một", "g1")
            self.assertEqual(sent(self.path, session.id), ["một"])
            self.lab.runs.on_create(session)
            self.assertEqual(in_file(self.path, "SELECT COUNT(*) FROM core_chon WHERE phien=?", session.id), [(1,)])


class OverHttp(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "lab.sqlite3")
        self.quiet = contextlib.redirect_stderr(io.StringIO())
        self.quiet.__enter__()
        self.lab, self.httpd = serve(self.path, port=0, run_clock=False)
        threading.Thread(target=self.httpd.serve_forever, args=(0.05,), daemon=True).start()

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.lab.close()
        self.quiet.__exit__(None, None, None)
        self.dir.cleanup()

    def post(self, path, body):
        request = urllib.request.Request(f"http://127.0.0.1:{self.httpd.server_address[1]}{path}",
                                         json.dumps(body).encode(), {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=5) as reply:
                return reply.status, json.load(reply)
        except urllib.error.HTTPError as error:
            return error.code, json.load(error)

    def fail(self, table):
        with self.lab.lock:
            fail_commit(self.lab.store.db, table)

    def heal(self):
        with self.lab.lock:
            heal(self.lab.store.db)

    def count(self, table):
        return in_file(self.path, f"SELECT COUNT(*) FROM {table}")[0][0]

    def test_no_success_answer_while_the_commit_fails(self):
        code, made = self.post("/api/phien", {"nguoi": [{"ten": "Lan", "bao_ve": True}, {"ten": "Minh"}]})
        self.assertEqual(code, 201)
        send = made["vai"]["A"]["api"] + "/gui"
        photo = {"noi_dung": "ảnh", "tep": [{"ten": "a.png", "base64": __import__("base64").b64encode(PNG).decode()}],
                 "ma_yeu_cau": "anh"}
        self.fail("thao_tac")
        for body in ({"noi_dung": "một", "ma_yeu_cau": "m1"}, photo, {"noi_dung": "hai", "ma_yeu_cau": "m2"}):
            self.assertGreaterEqual(self.post(send, body)[0], 500)
        self.assertEqual((self.count("thao_tac"), self.count("tep")), (1, 0))       # Only the opening of the session.
        self.heal()
        self.assertEqual(self.post(send, photo)[0], 200)
        self.assertEqual((self.count("thao_tac"), self.count("tep")), (2, 1))

    def test_creating_and_opening_from_a_file_leave_nothing_when_the_commit_fails(self):
        person = {"nguoi": [{"ten": "Lan", "bao_ve": True}, {"ten": "Minh"}], "ma_yeu_cau": "tao1"}
        self.fail("tao_phien")
        self.assertGreaterEqual(self.post("/api/phien", person)[0], 500)
        self.assertEqual((self.count("phien"), self.count("thao_tac"), self.count("tao_phien")), (0, 0, 0))
        self.assertEqual(len(self.lab.sessions), 0)
        self.heal()
        self.assertEqual(self.post("/api/phien", person)[0], 201)
        source = self.lab.session(self.post("/api/phien", person)[1]["id"])      # The same request: same session.
        with self.lab.lock:
            source.send("A", "Chào", "g1")
            opening = {"tep": json.dumps(scenario.export(source), ensure_ascii=False), "ma_yeu_cau": "mo1"}
        self.fail("kich_ban")
        self.assertGreaterEqual(self.post("/api/kich_ban/mo", opening)[0], 500)
        self.assertEqual((self.count("phien"), self.count("kich_ban")), (1, 0))
        self.heal()
        self.assertEqual(self.post("/api/kich_ban/mo", opening)[0], 200)
        self.assertEqual((self.count("phien"), self.count("kich_ban")), (2, 1))


if __name__ == "__main__":
    unittest.main()
