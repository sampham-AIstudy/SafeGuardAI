"""D18 regression at 597bdcc for resending identical files with lost or damaged bytes.

    python3 -m unittest -v simulator.lab.test_d18_gui_lai
"""

import base64
import json
import os
import sqlite3
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from contextlib import closing
from http.server import ThreadingHTTPServer

from simulator.lab.fixtures import legacy_access
from simulator.lab.fixtures.retired import check_platform
from simulator.lab.server import Handler, Lab
from simulator.lab.session import NEW_FORMAT, OLD_FORMAT, Session
from simulator.lab.test_media import PDF
from simulator.messaging import protocol

PEOPLE = [{"ten": "Minh", "bao_ve": True}, {"ten": "Lan", "bao_ve": True}]
SHA = protocol.sha256(PDF)
BROKEN = b"%PDF-error"


class FaultyDb:
    """Inject SQLite errors on fail and simulate lost writes on skip."""

    def __init__(self, db, fail: str | None = None, skip: str | None = None):
        self.db, self.fail, self.skip = db, fail, skip

    def execute(self, sql, *args):
        if self.fail and sql.startswith(self.fail):
            raise sqlite3.OperationalError("lỗi ghi giả lập")
        if self.skip and sql.startswith(self.skip):
            return self.db.execute("SELECT 1")
        return self.db.execute(sql, *args)

    def __getattr__(self, name):
        return getattr(self.db, name)


class ResendBase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "lab.sqlite3")
        self.lab = None
        self.start()

    def tearDown(self):
        self.stop()
        self.dir.cleanup()

    def start(self):
        self.lab = Lab(self.path, run_clock=False)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), type("H", (Handler,), {"lab": self.lab}))
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def stop(self):
        if self.lab is not None:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.lab.close()
            self.lab = None

    def restart(self, mutate=None):
        self.stop()
        if mutate:
            with closing(sqlite3.connect(self.path)) as db, db:
                mutate(db)
        self.start()

    def raw(self, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.base + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as err:
            with err:
                return err.code, err.read()

    def call(self, path, body=None):
        status, data = self.raw(path, body)
        return status, json.loads(data)

    def new_session(self):
        self.assertEqual(self.call("/api/phien", {"nguoi": PEOPLE, "he": "v1"}),
                         (410, {"loi": "core_cu_da_tat"}))
        status, created = self.call("/api/phien", {"nguoi": PEOPLE, "dinh_dang": NEW_FORMAT, "tick_ms": 100, "tre_hien_thi": 1})
        self.assertEqual(status, 201)
        return created["id"], {pid: "/api" + path for pid, path in created["cua_so"].items()}

    def send_pdf(self, window, request, caption="Hóa đơn hư cấu"):
        return self.call(f"{window}/gui", {"ma_yeu_cau": request, "noi_dung": caption,
                                           "tep": [{"ten": "hoa-don-hu-cau.pdf",
                                                    "base64": base64.b64encode(PDF).decode()}]})

    def writes(self):
        return getattr(self.lab.store, "blob_writes", 0)     # Older builds lack this counter.

    def tick(self, sid, count=2):
        with self.lab.lock:
            self.lab.tick_now(sid, count)

    def chat(self, window):
        return self.call(f"{window}/trang_thai")[1]

    def pdf_part(self, window, tin):
        return next(p for m in self.chat(window)["tin"] if m["tin"] == tin for p in m["phan"] if p["ma"] == "f1")

    def inspect(self, sid):
        return self.call(f"/api/inspect/{sid}/trang_thai")[1]

    def stored(self):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("SELECT kich_thuoc, du_lieu FROM tep WHERE sha256=?", (SHA,)).fetchall()

    def open_file(self, window, tin):
        status, data = self.raw(self.pdf_part(window, tin)["url"])
        return status, protocol.sha256(data) if status == 200 else json.loads(data)["loi"]

    def broken_session(self, problem):
        """Reopen a session after damaging or deleting a PDF that Lan sent with Safeguard access blocked."""
        sid, win = self.new_session()
        status, sent = self.send_pdf(win["B"], "lan-dau")
        self.assertEqual(status, 200)
        with self.lab.lock:
            legacy_access.permission(self.lab.session(sid), "B", sent["tin"], False, "legacy", "f1")
        self.tick(sid)
        if problem == "thieu":
            self.restart(lambda db: db.execute("DELETE FROM tep WHERE sha256=?", (SHA,)))
        elif problem == "hong":
            self.restart(lambda db: db.execute("UPDATE tep SET du_lieu=? WHERE sha256=?", (BROKEN, SHA)))
        else:   # Overwrite through a second connection while running and detect on first access.
            with closing(sqlite3.connect(self.path)) as db, db:
                db.execute("UPDATE tep SET du_lieu=? WHERE sha256=?", (BROKEN, SHA))
            self.assertEqual(self.open_file(win["A"], sent["tin"]), (500, "tep_hong"))
            problem = "hong"
        state = self.inspect(sid)
        self.assertEqual(state["byte"][problem], [SHA])
        self.assertEqual(self.pdf_part(win["A"], sent["tin"])["byte_loi"], problem)
        return sid, win, sent["tin"]


class ResendRepairsBytes(ResendBase):
    def test_resend_repairs_store_for_old_and_new_sessions(self):
        for problem in ("hong", "thieu", "hong_giua_phien"):
            for where in ("phien_cu", "phien_moi"):
                with self.subTest(problem=problem, where=where):
                    self.stop()
                    if os.path.exists(self.path):
                        os.remove(self.path)
                    self.start()
                    self.check_resend(problem, where)

    def check_resend(self, problem, where):
        with self.lab.lock:                                   # Keep a legacy text session in the same store.
            legacy = Session.create(self.lab.store, people=PEOPLE, dinh_dang=OLD_FORMAT)
            legacy.send("A", "Tin chữ của phiên cũ", "1")
            legacy.tick()
            legacy_id = legacy.id
        sid, win, first = self.broken_session(problem)
        if where == "phien_moi":
            target_sid, target = self.new_session()
        else:
            target_sid, target = sid, win
        used_before = self.chat(target["A"])["gioi_han"]["da_dung"]
        writes = self.writes()

        status, sent = self.send_pdf(target["A"], "gui-lai", caption="Gửi lại bản gốc")
        self.assertEqual(status, 200, sent)
        self.tick(target_sid)
        self.assertEqual(self.stored(), [(len(PDF), PDF)])     # One row with the correct bytes.

        # Refresh the old session before anyone opens the file.
        state = self.inspect(sid)
        self.assertEqual((state["byte"]["thieu"], state["byte"]["hong"]), ([], []))
        self.assertEqual(state["bon_lop"][first]["phan"][-1]["ton_tai"]["byte"], "du")
        for window in win.values():
            self.assertNotIn("byte_loi", self.pdf_part(window, first))
        new_state = self.inspect(target_sid)
        self.assertEqual(new_state["bon_lop"][sent["tin"]]["phan"][-1]["ton_tai"]["byte"], "du")
        self.assertEqual(self.writes(), writes + 1)

        # Allow peer access to both messages while blocking Safeguard.
        self.assertEqual(self.open_file(win["A"], first), (200, SHA))
        self.assertEqual(self.open_file(target["B"], sent["tin"]), (200, SHA))
        status, refused = self.call(f"/api/inspect/{sid}/safeguard/tep?tin={first}&phan=f1")
        self.assertEqual((status, refused["loi"]), (403, "khong_co_quyen"))

        # Charge each session only once per asset.
        used_after = self.chat(target["A"])["gioi_han"]["da_dung"]
        self.assertEqual(used_after, used_before if where == "phien_cu" else len(PDF))

        # Duplicate requests return prior results and intact files need no rewrite.
        count = len(self.chat(target["A"])["tin"])
        status, again = self.send_pdf(target["A"], "gui-lai", caption="Gửi lại bản gốc")
        self.assertEqual((status, again["tin"]), (200, sent["tin"]))
        self.assertEqual(len(self.chat(target["A"])["tin"]), count)
        status, third = self.send_pdf(target["B"], "gui-lan-ba", caption="Thêm lần nữa")
        self.assertEqual(status, 200)
        self.tick(target_sid)
        self.assertEqual(self.writes(), writes + 1)
        self.assertEqual(self.chat(target["A"])["gioi_han"]["da_dung"], used_after)

        # Compare replay including bytes and the legacy session in the same store.
        for each in {sid, target_sid}:
            status, replay = self.call(f"/api/inspect/{each}/phat_lai", {"ma_yeu_cau": "pl", "he": "v1"})
            self.assertEqual((status, replay), (410, {"loi": "core_cu_da_tat"}))
            with self.lab.lock:
                self.assertTrue(check_platform(self, self.lab.session(each))[0]["byte_tep"])
        status, replay = self.call(f"/api/inspect/{legacy_id}/phat_lai", {"ma_yeu_cau": "pl", "he": "v1"})
        self.assertEqual((status, replay), (410, {"loi": "core_cu_da_tat"}))

        # After restart all sessions restore and bytes are intact.
        self.restart()
        for each in {sid, target_sid}:
            restore = self.inspect(each)["phien"]["khoi_phuc"]
            self.assertTrue(restore["khop"] and restore["chieu_khop"] and restore["tep"]["khop"], restore)
        self.assertTrue(self.inspect(legacy_id)["phien"]["khoi_phuc"]["khop"])
        self.assertEqual(self.open_file(win["B"], first), (200, SHA))


class FailedResendRollsBack(ResendBase):
    def test_failed_transaction_keeps_store_and_reports_failure(self):
        sid, win, first = self.broken_session("hong")
        count = len(self.chat(win["A"])["tin"])
        writes = self.writes()
        real = self.lab.store.db
        cases = [("ghi_thao_tac_loi", FaultyDb(real, fail="INSERT INTO thao_tac"), "khong_luu_duoc"),
                 ("ghi_byte_mat", FaultyDb(real, skip="UPDATE tep"), "tep_khong_luu_duoc")]
        for name, faulty, code in cases:
            with self.subTest(name):
                self.lab.store.db = faulty
                try:
                    status, answer = self.send_pdf(win["A"], "gui-lai", caption="Gửi lại bản gốc")
                finally:
                    self.lab.store.db = real
                self.assertEqual((status, answer["loi"]), (500, code))
                self.assertNotIn("tin", answer)
                self.assertEqual(len(self.chat(win["A"])["tin"]), count)      # No new message.
                self.assertEqual(self.stored(), [(len(PDF), BROKEN)])          # Repair rolled back.
                self.assertEqual(self.writes(), writes)
                self.assertEqual(self.inspect(sid)["byte"]["hong"], [SHA])
                self.assertEqual(self.pdf_part(win["B"], first)["byte_loi"], "hong")
        status, sent = self.send_pdf(win["A"], "gui-lai", caption="Gửi lại bản gốc")   # Retry successfully with the same ID.
        self.assertEqual(status, 200, sent)
        self.tick(sid)
        self.assertEqual(len(self.chat(win["A"])["tin"]), count + 1)
        self.assertEqual(self.stored(), [(len(PDF), PDF)])
        self.assertEqual(self.open_file(win["B"], first), (200, SHA))
        status, replay = self.call(f"/api/inspect/{sid}/phat_lai", {"ma_yeu_cau": "pl", "he": "v1"})
        self.assertEqual((status, replay), (410, {"loi": "core_cu_da_tat"}))
        self.restart()
        self.assertTrue(self.inspect(sid)["phien"]["khoi_phuc"]["khop"])

    def test_upload_not_matching_its_hash_is_refused(self):
        sid, win = self.new_session()
        with self.lab.lock:
            session = self.lab.session(sid)
            with self.assertRaises(Exception) as caught:
                session._record("gui", "A", "x", [], {}, tick=session.open_tick, blobs=[(SHA, BROKEN, "application/pdf")])
        self.assertEqual(getattr(caught.exception, "code", None), "tep_tai_len_sai_bam")
        self.assertEqual(self.stored(), [])


if __name__ == "__main__":
    unittest.main()
