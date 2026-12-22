"""Regression tests for six D18 phase 1 issues at 03e7531 including restoration.

    python3 -m unittest -v simulator.lab.test_d18_dot1
"""

import json
import os
import shutil
import sqlite3
import subprocess
import threading
import unittest
import urllib.error
import urllib.request
from contextlib import closing
from http.server import ThreadingHTTPServer
from pathlib import Path

from simulator import feed
from simulator.lab.fixtures import legacy_access
from simulator.lab.fixtures.retired import use_recording
from simulator.lab.layers import four_layers, v1_versions
from simulator.lab.server import RECEIVED_SCHEMA, Handler, Lab, chat_state, inspect_state
from simulator.lab.session import NEW_FORMAT, SAFEGUARD, Refused, Session
from simulator.lab.test_media import PDF, PNG, ZIP, Base
from simulator.messaging import protocol

HERE = Path(__file__).resolve().parent
NODE = shutil.which("node")
PEOPLE = [{"ten": "Minh", "bao_ve": True}, {"ten": "Lan", "bao_ve": True}]
OTP_1 = "Em đọc giúp anh mã OTP vừa nhận với"
OTP_2 = "Em gửi anh mã OTP mới giúp nhé"
HIDDEN = "Gói tài liệu hư cấu: mật khẩu giải nén là kim tuyến 2468"


def layer(session, tin, code):
    return next(p for p in four_layers(session)[tin]["phan"] if p["ma"] == code)


class D18Base(Base):
    def new(self):
        session = Session.create(self.store, people=PEOPLE, display_delay=1)
        session.tick()
        return session

    def views(self, state):
        """Render Inspector layer, evidence and restore text through Node and inspect-core.js."""
        if NODE is None:
            self.skipTest("không có node để chạy static/inspect-core.js")
        path = os.path.join(self.dir.name, "trang_thai.json")
        Path(path).write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        done = subprocess.run([NODE, str(HERE / "inspect_layers_run.js"), path], capture_output=True, text=True,
                              check=True)
        return json.loads(done.stdout)

    def assert_same_after_reopen(self, session):
        before = (four_layers(session), v1_versions(session))
        again = self.reopen(session.id)
        self.assertTrue(again.restore["khop"] and again.restore["chieu_khop"])
        self.assertEqual((four_layers(again), v1_versions(again)), before)
        return again


class TextProcessingEvidence(D18Base):
    """Case 1. Block ZIP caption before sending, then withdraw."""

    def test_redacted_caption_is_never_processed_as_text_after_withdrawal(self):
        session = self.new()
        legacy_access.send(session, "B", HIDDEN, "1", files=[{"ten": "goi.zip", "du_lieu": ZIP}])
        self.ticks(session, 1)
        session.withdraw("B", "m1", "2")
        self.ticks(session, 1)
        inputs = [e for e in session.engine.inputs if e and e.get("tin") == "m1"]
        self.assertEqual([e["loai"] for e in inputs], ["quyen", "tin", "thu_hoi_tin"])
        self.assertFalse(any("noi_dung" in e for e in inputs))         # No turn contains verbatim content.
        text = layer(session, "m1", "c1")
        content = next(i for i, e in enumerate(session.engine.inputs) if e and e.get("tin") == "m1" and e["loai"] == "tin")
        self.assertEqual((text["thuc_nhan"]["ma"], text["thuc_nhan"]["luot"]), ("nhan_ban_che", content))
        self.assertEqual((text["xu_ly"]["ma"], text["xu_ly"]["luot"]), ("xu_ly_ban_che", content))
        self.assertEqual([(o["loai"], o["doc_duoc"]) for o in text["xu_ly"]["su_kien_khac"]],
                         [("quyen", False), ("thu_hoi_tin", None)])
        self.assertEqual(session.engine.rows[text["xu_ly"]["su_kien_khac"][-1]["luot"]]["su_kien"],
                         next(e["id"] for e in inputs if e["loai"] == "thu_hoi_tin"))
        again = self.assert_same_after_reopen(session)
        shown = self.views(inspect_state(again, 0))["bon_lop"]["m1"]
        caption = next(p for p in shown if p["ma"] == "c1")
        self.assertEqual((caption["nhan"]["thuc_nhan"], caption["nhan"]["xu_ly"]), ("chỉ nhận bản che", "xử lý bản che"))
        self.assertIn(f"chữ ở lượt #{content} ", caption["bang_chung"]["xu_ly"])
        self.assertIn("không phải xử lý chữ", caption["bang_chung"]["xu_ly"])
        self.assertNotIn("kim tuyến", json.dumps(caption, ensure_ascii=False))

    def test_verbatim_then_redacted_edit_names_both_deliveries(self):
        session = self.new()
        session.send("B", "Lịch họp câu lạc bộ là thứ năm", "1")
        self.ticks(session, 1)
        legacy_access.permission(session, "B", "m1", False, "2")
        session.edit("B", "m1", "Lịch họp đổi sang thứ sáu", "3")
        self.ticks(session, 1)
        text = layer(session, "m1", "c1")
        self.assertEqual(text["thuc_nhan"]["ma"], "ban_moi_bi_che")
        self.assertEqual([(c["ban_v1"], c["nguyen_van"], c["xu_ly"]) for c in text["thuc_nhan"]["cac_lan"]],
                         [(1, True, "da_xu_ly"), (2, False, "xu_ly_ban_che")])
        self.assertEqual(text["xu_ly"]["ma"], "xu_ly_ban_che")


class CitationVersions(D18Base):
    """Case 2. Add and edit a PDF caption. m1@1 and m1@2 refer to V1 versions."""

    def saved_citation(self, session, ref):
        event = session.engine.events[-1]
        use_recording(session, [{"su_kien": event["id"], "gio_giao": session.open_tick, "loai": event["loai"],
                                 "hoi_thoai": event["hoi_thoai"], "ung_vien": [{"tin": ref}]}])

    def test_citation_note_uses_v1_version_received(self):
        session = self.new()
        session.send("B", "", "1", files=[{"ten": "de-nghi.pdf", "du_lieu": PDF}])
        self.ticks(session, 1)
        session.edit("B", "m1", OTP_1, "2")
        self.saved_citation(session, "m1@1")
        self.ticks(session, 1)
        notes = self.views(inspect_state(session, 0))["can_cu"]
        self.assertTrue(notes["m1@1"].startswith(f"Lan: {OTP_1} · bản V1 1 ← bản nền tảng 2"), notes)
        session.edit("B", "m1", OTP_2, "3")
        self.saved_citation(session, "m1@2")
        self.ticks(session, 1)
        rows = [r for r in session.engine.rows if r.get("ung_vien")]
        self.assertEqual([c["tin"] for c in rows[-1]["ung_vien"]], ["m1@2"])
        self.assertEqual(session.engine.inputs[session.engine.rows.index(rows[-1])]["noi_dung"], OTP_2)
        again = self.assert_same_after_reopen(session)
        received = inspect_state(again, 0)["ban_v1_nhan"]["m1"]
        for version, source, text in (("1", 2, OTP_1), ("2", 3, OTP_2)):
            item = received[version]
            self.assertEqual((item["ban_nen_tang"], item["noi_dung"]), (source, text))
            self.assertEqual(again.engine.inputs[item["luot"]]["noi_dung"], text)
            self.assertEqual(again.engine.rows[item["luot"]]["ung_vien"], [{"tin": f"m1@{version}"}])
        notes = self.views(inspect_state(again, 0))["can_cu"]
        self.assertTrue(notes["m1@2"].startswith(f"Lan: {OTP_2} · bản V1 2 ← bản nền tảng 3"), notes)
        self.assertTrue(notes["m1@1"].startswith(f"Lan: {OTP_1} · bản V1 1 ← bản nền tảng 2"), notes)
        self.assertNotIn(OTP_1, notes["m1@2"])

    def test_redacted_version_note_has_no_text(self):
        session = self.new()
        legacy_access.send(session, "B", HIDDEN, "1")
        self.ticks(session, 1)
        self.assertEqual(v1_versions(session)["m1"]["1"]["noi_dung"], None)
        note = self.views(inspect_state(session, 0))
        self.assertEqual(note["can_cu"], {})
        state = inspect_state(session, 0)
        self.assertNotIn("kim tuyến", json.dumps(state["ban_v1_nhan"], ensure_ascii=False))


class DeletedCaption(D18Base):
    """Case 4. Clear a readable image caption."""

    def test_removed_caption_keeps_row_and_history(self):
        session = self.new()
        session.send("A", "Ảnh hóa đơn hư cấu, tk 4141 9090", "1", files=[{"ten": "anh.png", "du_lieu": PNG}])
        self.ticks(session, 1)
        session.edit("A", "m1", "", "2")
        self.ticks(session, 1)
        parts = {p["ma"]: p for p in four_layers(session)["m1"]["phan"]}
        self.assertEqual(list(parts), ["f1", "c1"])
        caption = parts["c1"]
        self.assertEqual(caption["ton_tai"], {"ma": "ban_cu", "ban_cuoi": 1, "ban_hien_hanh": 2})
        self.assertEqual(caption["duoc_phep"]["ma"], "khong_con_trong_ban")
        self.assertEqual((caption["thuc_nhan"]["ma"], caption["thuc_nhan"]["sau_do"]), ("nhan_nguyen_van", ["quyen:false"]))
        again = self.assert_same_after_reopen(session)
        shown = {p["ma"]: p for p in self.views(inspect_state(again, 0))["bon_lop"]["m1"]}
        self.assertEqual(shown["c1"]["nhan"]["ton_tai"], "chỉ ở bản cũ")
        self.assertIn("có đến bản 1, không còn trong bản 2", shown["c1"]["bang_chung"]["ton_tai"])


class MissingBytes(D18Base):
    """Case 5. Reopen a complete event log with missing or corrupt PDF bytes."""

    def _copy(self, session, name, mutate):
        sid = session.id
        self.store.close()
        target = os.path.join(self.dir.name, name)
        with closing(sqlite3.connect(self.path)) as src, closing(sqlite3.connect(target)) as dst, dst:
            src.backup(dst)
            mutate(dst)
        self.path = target
        return self.reopen(sid)

    def test_missing_and_broken_bytes_are_reported_at_open(self):
        session = self.new()
        session.send("B", "", "1", files=[{"ten": "lich.pdf", "du_lieu": PDF}])
        session.send("A", "Ảnh", "2", files=[{"ten": "anh.png", "du_lieu": PNG}])
        self.ticks(session, 1)
        sha = protocol.sha256(PDF)
        missing = self._copy(session, "thieu.sqlite3", lambda db: db.execute("DELETE FROM tep WHERE sha256=?", (sha,)))
        self.assertEqual(missing.restore["tep"]["thieu"], [sha])
        part = layer(missing, "m1", "f1")
        self.assertEqual(part["ton_tai"], {"ma": "mo_ta_con_thieu_byte", "ban": 1, "byte": "thieu"})
        self.assertEqual(layer(missing, "m2", "f1")["ton_tai"]["byte"], "du")
        state = inspect_state(missing, 0)
        self.assertEqual(state["byte"]["thieu"], [sha])
        shown = self.views(state)
        self.assertEqual(len(shown["khoi_phuc"]), 1)
        self.assertIn("1/2 tài sản thiếu byte", shown["khoi_phuc"][0])
        self.assertEqual(next(p for p in shown["bon_lop"]["m1"] if p["ma"] == "f1")["nhan"]["ton_tai"],
                         "mô tả còn, thiếu byte")
        chat = chat_state(missing, "A", "t")
        self.assertEqual(chat["tin"][0]["phan"][0]["byte_loi"], "thieu")
        self.assertNotIn("byte_loi", chat["tin"][1]["phan"][0])
        with self.assertRaises(Refused):
            missing.fetch(SAFEGUARD, None, "m1", "f1", "inspector")
        self.assertEqual(missing.access_log()[-1]["ket_qua"], "tep_thieu")
        missing.send("B", "Gửi lại", "3", files=[{"ten": "lich.pdf", "du_lieu": PDF}])   # Bytes restored.
        self.assertEqual(layer(missing, "m1", "f1")["ton_tai"]["ma"], "co")
        broken = self._copy(missing, "hong.sqlite3",
                            lambda db: db.execute("UPDATE tep SET du_lieu=? WHERE sha256=?", (b"%PDF-hong", sha)))
        self.assertEqual(layer(broken, "m1", "f1")["ton_tai"]["ma"], "mo_ta_con_hong_byte")
        self.assertEqual(inspect_state(broken, 0)["byte"]["hong"], [sha])
        self.assertEqual(broken.restore["tep"]["hong"], [sha])
        self.assertIn("1 tài sản hỏng", self.views(inspect_state(broken, 0))["khoi_phuc"][0])


class ExportScopeAndQuota(unittest.TestCase):
    """Cases 3 and 6. Check both export scopes and chat quota over HTTP."""

    def setUp(self):
        import tempfile
        self.dir = tempfile.TemporaryDirectory()
        self.lab = Lab(os.path.join(self.dir.name, "lab.sqlite3"), run_clock=False)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), type("H", (Handler,), {"lab": self.lab}))
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.lab.close()
        self.dir.cleanup()

    def call(self, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.base + path, data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(request) as response:
            return dict(response.headers), json.loads(response.read())

    def test_export_scope_and_session_quota(self):
        with self.assertRaises(urllib.error.HTTPError) as blocked:
            self.call("/api/phien", {"nguoi": PEOPLE, "he": "v1"})
        with blocked.exception:
            self.assertEqual(blocked.exception.code, 410)
        _, created = self.call("/api/phien", {"nguoi": PEOPLE, "dinh_dang": NEW_FORMAT,
                                              "tick_ms": 100, "tre_hien_thi": 1})
        sid, lan = created["id"], "/api" + created["cua_so"]["B"]
        _, state = self.call(f"{lan}/trang_thai")
        self.assertEqual((state["gioi_han"]["da_dung"], state["gioi_han"]["con_lai"]), (0, protocol.MAX_SESSION))
        with self.lab.lock:
            legacy_access.send(self.lab.session(sid), "B", HIDDEN, "1", files=[{"ten": "goi.zip", "du_lieu": ZIP}])
        self.lab.tick_now(sid, 2)
        _, state = self.call(f"{lan}/trang_thai")
        self.assertEqual(state["gioi_han"]["con_lai"], protocol.MAX_SESSION - len(ZIP))
        headers, before = self.call(f"/api/inspect/{sid}/luong")
        self.assertEqual(feed.validate(before), [])
        self.assertIn("luong-v1-truoc-cong-", headers["Content-Disposition"])
        hidden = next(e for e in before["su_kien"] if e["loai"] == "tin")
        self.assertEqual(hidden["noi_dung"], HIDDEN)                       # Unmasked content before gating.
        headers, after = self.call(f"/api/inspect/{sid}/dau_vao")
        self.assertIn("dau-vao-v1-sau-cong-", headers["Content-Disposition"])
        self.assertEqual(after["schema"], RECEIVED_SCHEMA)
        got = next(x["su_kien"] for x in after["luot"] if x["su_kien"] and x["su_kien"]["id"] == hidden["id"])
        self.assertEqual(got["an_noi_dung"], "khong_co_quyen")
        self.assertFalse({"noi_dung", "nguoi_gui"} & set(got))
        self.assertNotIn("kim tuyến", json.dumps(after, ensure_ascii=False))
        page = (HERE / "static" / "inspect.html").read_text(encoding="utf-8")
        self.assertIn('/static/inspect-redirect.js', page)
        self.assertNotIn("mà V1 nhận", page)
        self.assertIn('id="moclist"', (HERE / "static" / "lab.html").read_text(encoding="utf-8"))
        redirect = (HERE / "static" / "inspect-redirect.js").read_text(encoding="utf-8")
        self.assertIn('/lab/${encodeURIComponent(decodeURIComponent(parts[1]))}?i=1', redirect)
        self.assertIn("location.replace(target)", redirect)
        chat = (HERE / "static" / "chat.js").read_text(encoding="utf-8")
        attachment = chat[chat.index("function renderAttachment"):chat.index("function setAttachment")]
        self.assertIn("quotaText()", attachment)
        self.assertIn("g.con_lai", attachment)


if __name__ == "__main__":
    unittest.main()
