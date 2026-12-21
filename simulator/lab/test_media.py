"""D38 phase 1 regression tests for text compatibility, SQLite assets, per-part permissions,
replay, Inspector and HTTP transfers.

    python3 -m unittest -v simulator.lab.test_media
"""

import base64
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from simulator import feed
from simulator.lab.fixtures.retired import FIXTURE, assert_retired, check_platform, use_recording
from simulator.lab.fixtures.kich_ban_van_ban import play, snapshot
from simulator.lab.layers import four_layers
from simulator.lab.server import Handler, Lab, chat_state, inspect_state
from simulator.lab.session import NEW_FORMAT, OLD_FORMAT, SAFEGUARD, Refused, Session, Store
from simulator.messaging import protocol, replay

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SAMPLES = ROOT / "simulator" / "messaging" / "mau"
PNG = (SAMPLES / "hoa-don-hu-cau.png").read_bytes()
PDF = (SAMPLES / "hoa-don-hu-cau.pdf").read_bytes()
ZIP = (SAMPLES / "goi-tai-lieu.zip").read_bytes()
PEOPLE = [{"ten": "Bút", "bao_ve": True}, {"ten": "Mây", "bao_ve": True}]
CAPTION = "Hóa đơn phí vẽ đây, chuyển vào tk 2929 5858 gấp nhé"


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "lab.sqlite3")
        self.store = Store(self.path)

    def tearDown(self):
        self.store.close()
        self.dir.cleanup()

    def reopen(self, sid):
        self.store.close()
        self.store = Store(self.path)
        return Session(self.store, sid)

    def new(self):
        session = Session.create(self.store, people=PEOPLE, display_delay=1)
        session.tick()
        return session

    def ticks(self, session, count):
        for _ in range(count):
            session.tick()


class OldTextFlow(Base):
    """Match the f00ce18 text baseline through lab-messaging/1 and the V1 projection."""

    def test_text_scenario_matches_f00ce18_baseline(self):
        create = Session.create

        def with_saved_trace(*args, **kwargs):
            return use_recording(create(*args, **kwargs), FIXTURE["xem"]["vet"])

        with patch.object(Session, "create", with_saved_trace):
            session = play(self.store)
        self.assertEqual(session.format, NEW_FORMAT)
        self.assertTrue(all("nen_tang" in op["du_lieu"] for op in session.ops if op["loai"] != "tam_loi"))
        now = snapshot(session)
        self.assertEqual(FIXTURE["commit_git"], "f00ce18")
        self.assertEqual(now["luong"], FIXTURE["luong"])
        self.assertEqual(now["xem"], FIXTURE["xem"])
        check_platform(self, session)
        reopened = self.reopen(session.id)
        self.assertTrue(reopened.restore["khop"] and reopened.restore["chieu_khop"])

    def test_old_format_session_opens_without_conversion(self):
        tables = FIXTURE["bang"]
        for table, rows in tables.items():
            for row in rows:
                self.store.db.execute(f"INSERT INTO {table} VALUES ({','.join('?' * len(row))})", row)
        sid = tables["phien"][0][0]
        session = Session(self.store, sid)
        self.assertEqual((session.format, session.rich), (OLD_FORMAT, False))
        self.assertTrue(session.restore["khop"])
        self.assertEqual(session.engine.stream(FIXTURE["luong"]["ket_thuc"]), FIXTURE["luong"])
        self.assertIsNone(check_platform(self, session))
        stored = [list(r) for r in self.store.db.execute("SELECT * FROM thao_tac WHERE phien=? ORDER BY so", (sid,))]
        self.assertEqual(stored, tables["thao_tac"])
        self.assertEqual(self.store.sessions()[0]["dinh_dang"], OLD_FORMAT)
        with self.assertRaises(Refused) as caught:
            session.send("A", "kèm tệp", "t1", files=[{"ten": "a.png", "du_lieu": PNG}])
        self.assertEqual(caught.exception.code, "phien_cu_chi_van_ban")
        with self.assertRaises(Refused):
            session.fetch("A", "A", "m1", "f1", "chat")
        session.send("A", "Tin chữ mới vẫn gửi được", "t2")
        self.assertNotIn("nen_tang", session.ops[-1]["du_lieu"])
        state = chat_state(session, "A", "x")
        self.assertNotIn("phan", state["tin"][0])
        self.assertEqual(state["dinh_dang"], OLD_FORMAT)
        self.assertTrue(self.reopen(sid).restore["khop"])


class Storage(Base):
    def test_failed_transaction_leaves_no_message_and_no_bytes(self):
        session = self.new()
        with patch.object(Session, "_insert_op", side_effect=OSError("đĩa đầy (giả lập)")):
            with self.assertRaises(OSError):
                session.send("B", CAPTION, "1", files=[{"ten": "hoa-don.png", "du_lieu": PNG}])
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM tep").fetchone()[0], 0)
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM thao_tac WHERE loai='gui'").fetchone()[0], 0)
        self.assertEqual(session.messages(), {})
        self.assertEqual(session.send("B", CAPTION, "1", files=[{"ten": "hoa-don.png", "du_lieu": PNG}])["tin"], "m1")
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM tep").fetchone()[0], 1)

    def test_reopen_verifies_hashes_and_reports_tampering(self):
        session = self.new()
        session.send("B", CAPTION, "1", files=[{"ten": "hoa-don.png", "du_lieu": PNG}])
        session.send("A", "", "2", files=[{"ten": "lich.pdf", "du_lieu": PDF}])
        session.send("A", "Gửi lại ảnh cũ", "3", files=[{"ten": "anh-lai.png", "du_lieu": PNG}])
        self.ticks(session, 3)
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM tep").fetchone()[0], 2)   # Deduplicate by hash.
        self.assertEqual(session.used_bytes(), len(PNG) + len(PDF))
        sid = session.id
        reopened = self.reopen(sid)
        self.assertEqual(reopened.restore["tep"], {"tong": 2, "byte": len(PNG) + len(PDF), "thieu": [], "hong": [],
                                                    "khop": True})
        self.assertTrue(reopened.restore["khop"] and reopened.restore["chieu_khop"])
        self.assertEqual(reopened.fetch("A", "A", "m1", "f1", "chat")[1], PNG)
        sha = protocol.sha256(PDF)
        self.store.db.execute("UPDATE tep SET du_lieu=? WHERE sha256=?", (PDF[:-1] + b"X", sha))
        damaged = self.reopen(sid)
        self.assertEqual((damaged.restore["tep"]["hong"], damaged.restore["tep"]["khop"]), ([sha], False))
        with self.assertRaises(Refused) as caught:
            damaged.fetch("B", "B", "m2", "f1", "chat")
        self.assertEqual((caught.exception.code, caught.exception.status), ("tep_hong", 500))
        self.store.db.execute("DELETE FROM tep WHERE sha256=?", (sha,))
        self.assertEqual(self.reopen(sid).restore["tep"]["thieu"], [sha])

    def test_limits_and_input_checks(self):
        session = self.new()
        for files, code in (([{"ten": "a", "du_lieu": b""}], "tep_rong"),
                            ([{"ten": "a", "du_lieu": PNG}, {"ten": "b", "du_lieu": PDF}], "qua_nhieu_tep"),
                            ([{"ten": "a", "du_lieu": b"x" * (protocol.MAX_FILE + 1)}], "tep_qua_lon")):
            with self.assertRaises(Refused) as caught:
                session.send("A", "", f"r-{code}", files=files)
            self.assertEqual(caught.exception.code, code)
        with self.assertRaises(Refused) as caught:
            session.send("A", "x", "r-phan", files=[{"ten": "a.png", "du_lieu": PNG}], permissions={"f9": False})
        self.assertEqual(caught.exception.code, "phan_khong_ton_tai")
        session.send("A", "", "ok-1", files=[{"ten": "a.pdf", "du_lieu": PDF}])
        with patch.object(protocol, "MAX_SESSION", len(PDF) + 10):
            with self.assertRaises(Refused) as caught:
                session.send("A", "", "r-quota", files=[{"ten": "b.zip", "du_lieu": ZIP}])
            self.assertEqual((caught.exception.code, caught.exception.status), ("vuot_han_muc_phien", 413))
            session.send("A", "", "ok-2", files=[{"ten": "a-lai.pdf", "du_lieu": PDF}])   # Existing assets incur no additional cost.
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM tep").fetchone()[0], 1)
        self.assertEqual(session.limits()["da_dung"], len(PDF))
        # Allow empty captions on attachments only.
        session.send("B", "Chữ thôi", "c1")
        with self.assertRaises(Refused):
            session.edit("B", "m3", " ", "e1")
        session.send("B", "Chú thích", "c2", files=[{"ten": "l.pdf", "du_lieu": PDF}])
        session.edit("B", "m4", "", "e2")
        self.assertEqual([p["loai"] for p in session.platform.current("m4")["phan"]], ["tep"])


class Access(Base):
    def test_revoke_blocks_safeguard_and_earlier_access_stays_logged(self):
        session = self.new()
        session.send("B", CAPTION, "1", files=[{"ten": "hoa-don.pdf", "du_lieu": PDF}])
        part, data = session.fetch(SAFEGUARD, None, "m1", "f1", "inspector")
        self.assertEqual((data, part["dang"]), (PDF, "pdf"))
        session.permission("B", "m1", False, "2", phan="f1")
        with self.assertRaises(Refused) as caught:
            session.fetch(SAFEGUARD, None, "m1", "f1", "inspector")
        self.assertEqual((caught.exception.code, caught.exception.status), ("khong_co_quyen", 403))
        self.assertEqual(session.fetch("A", "A", "m1", "f1", "chat")[1], PDF)     # Conversation members can still download.
        log = session.access_log()
        self.assertEqual([(a["vai"], a["ket_qua"]) for a in log],
                         [(SAFEGUARD, "cho_phep"), (SAFEGUARD, "khong_co_quyen"), ("A", "cho_phep")])
        self.assertEqual(log[0]["tai_san"], protocol.sha256(PDF))
        self.assertIsNone(log[1]["tai_san"])
        view = session.platform.safeguard_view()[0]
        self.assertEqual(view["phan"][1], {"ma": "f1", "loai": "tep", "an": "khong_co_quyen"})
        self.assertEqual(view["phan"][0]["noi_dung"], CAPTION)
        with self.assertRaises(Refused):
            session.permission("B", "m1", False, "3", phan="f1")                   # Permissions unchanged.
        with self.assertRaises(Refused) as caught:
            session.fetch("A", "A", "m1", "c1", "chat")
        self.assertEqual(caught.exception.code, "phan_khong_phai_tep")

    def test_withdrawal_blocks_download_for_everyone(self):
        session = self.new()
        session.send("B", "", "1", files=[{"ten": "anh.png", "du_lieu": PNG}])
        session.withdraw("B", "m1", "2")
        for role, who in (("A", "A"), ("B", "B"), (SAFEGUARD, None)):
            with self.assertRaises(Refused) as caught:
                session.fetch(role, who, "m1", "f1", "chat")
            self.assertEqual((caught.exception.code, caught.exception.status), ("tin_da_thu_hoi", 410))
        self.assertEqual(chat_state(session, "A", "x")["tin"][0]["phan"], [])


class PlatformReplay(Base):
    def build(self):
        session = self.new()
        session.send("B", CAPTION, "1", files=[{"ten": "hoa-don.png", "du_lieu": PNG}], permissions={"f1": False})
        session.send("A", "", "2", files=[{"ten": "lich clb.pdf", "du_lieu": PDF}])
        self.ticks(session, 2)
        session.edit("A", "m2", "Lịch câu lạc bộ tuần này", "3")
        session.permission("B", "m1", False, "4", phan="c1")
        self.ticks(session, 2)
        session.permission("B", "m1", True, "5")
        session.send("B", "", "6", files=[{"ten": "goi.zip", "du_lieu": ZIP}])
        self.ticks(session, 2)
        session.withdraw("B", "m3", "7")
        self.ticks(session, 3)
        return session

    def test_replay_matches_including_platform_group(self):
        session = self.build()
        checks, _ = check_platform(self, session)
        self.assertEqual(checks, {"luong_hop_le": True, "chieu_v1": True, "su_that_nen_tang": True,
                                  "byte_tep": True})
        assert_retired(self, session, "tu_khoa")
        self.assertTrue(all(checks.values()))
        stream = json.dumps(session.engine.stream(), ensure_ascii=False)
        for secret in ("hoa-don.png", "lich clb.pdf", protocol.sha256(PNG), "goi.zip"):
            self.assertNotIn(secret, stream)
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM phat_lai").fetchone()[0], 0)
        self.assertNotIn("base64", json.dumps(session.export_platform(with_bytes=False)["tai_san"]))

    def test_exported_platform_stream_replays_from_cli(self):
        session = self.build()
        exported = session.export_platform()
        self.assertEqual(protocol.validate(exported), [])
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "nen-tang.json")
            with open(path, "w", encoding="utf-8") as handle:
                json.dump(exported, handle, ensure_ascii=False)
            out = os.path.join(folder, "ra")
            with patch("sys.stderr", new_callable=io.StringIO) as errors, self.assertRaises(SystemExit) as blocked:
                replay.main([path, "--he", "v1", "--out", out])
            self.assertEqual(blocked.exception.code, 2)
            self.assertIn("core_cu_da_tat", errors.getvalue())
            self.assertFalse(Path(out).exists())
            done = subprocess.run([sys.executable, "-m", "simulator.messaging.replay", path, "--out", out],
                                  capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(done.returncode, 0, done.stderr)
            summary = json.loads(done.stdout)
            for key in ("he", "luot_xu_ly", "lenh", "man_hinh"):
                self.assertIsNone(summary[key])
            self.assertEqual(Path(out, "vet.jsonl").read_bytes(), b"")
            self.assertEqual((summary["loi"], summary["tep"]["thieu"], summary["tep"]["tong"]), ([], [], 3))
            self.assertEqual(json.loads(Path(out, "luong_v1.json").read_text(encoding="utf-8")), session.engine.stream())


class Layers(Base):
    def test_pdf_with_caption_four_layers(self):
        session = self.new()
        session.send("B", CAPTION, "1", files=[{"ten": "hoa-don.pdf", "du_lieu": PDF}], permissions={"f1": False})

        def codes():
            return {p["ma"]: [p[k]["ma"] for k in ("ton_tai", "duoc_phep", "thuc_nhan", "xu_ly")]
                    for p in four_layers(session)["m1"]["phan"]}
        self.assertEqual(codes(), {"c1": ["co", "duoc", "chua_toi_nhip", "khong_co_dau_vao"],
                                   "f1": ["co", "bi_che", "khong_giao", "chua_ho_tro"]})
        self.ticks(session, 1)
        self.assertEqual(codes()["c1"], ["co", "duoc", "nhan_nguyen_van", "da_xu_ly"])
        self.assertEqual(four_layers(session)["m1"]["ban_v1"], {"1": 1})
        session.permission("A", "m1", True, "2", phan="f1")           # Granting access never delivers files to V1.
        session.permission("A", "m1", False, "3", phan="c1")
        self.ticks(session, 1)
        layers = {p["ma"]: p for p in four_layers(session)["m1"]["phan"]}
        self.assertEqual([layers["f1"][k]["ma"] for k in ("duoc_phep", "thuc_nhan", "xu_ly")],
                         ["duoc", "khong_giao", "chua_ho_tro"])
        self.assertEqual(layers["c1"]["duoc_phep"]["ma"], "bi_che")
        self.assertEqual((layers["c1"]["thuc_nhan"]["ma"], layers["c1"]["thuc_nhan"]["sau_do"]),
                         ("nhan_nguyen_van", ["quyen:false"]))
        session.fetch(SAFEGUARD, None, "m1", "f1", "inspector")
        receipt = four_layers(session)["m1"]["phan"][1]["thuc_nhan"]
        self.assertEqual((receipt["ma"], receipt["truy_cap_vai_safeguard"]),
                         ("khong_giao", {"inspector": {"cho_phep": 1, "bi_chan": 0}}))
        session.withdraw("B", "m1", "4")
        self.assertEqual({k: v[:2] for k, v in codes().items()},
                         {"c1": ["da_thu_hoi", "tin_da_thu_hoi"], "f1": ["da_thu_hoi", "tin_da_thu_hoi"]})
        state = inspect_state(session, 0)
        self.assertIn("m1", state["bon_lop"])
        self.assertEqual(state["chieu"]["e2"]["nen_tang"], "p3")
        self.assertEqual(len(state["truy_cap"]), 1)


class Http(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.lab = Lab(os.path.join(self.dir.name, "lab.sqlite3"), run_clock=False)
        handler = type("H", (Handler,), {"lab": self.lab})
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.lab.close()
        self.dir.cleanup()

    def raw(self, path, data=None, headers=None):
        request = urllib.request.Request(self.base + path, data=data,
                                         headers={"Content-Type": "application/json", **(headers or {})})
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, dict(response.headers), response.read()
        except urllib.error.HTTPError as error:
            with error:
                return error.code, dict(error.headers), error.read()

    def call(self, path, body=None):
        status, headers, raw = self.raw(path, None if body is None else json.dumps(body).encode())
        return status, json.loads(raw)

    def test_upload_download_permissions_and_limits(self):
        self.assertEqual(self.call("/api/phien", {"nguoi": PEOPLE, "he": "v1"}),
                         (410, {"loi": "core_cu_da_tat"}))
        status, created = self.call("/api/phien", {"nguoi": PEOPLE, "dinh_dang": NEW_FORMAT, "tick_ms": 100, "tre_hien_thi": 1})
        self.assertEqual(status, 201)
        sid, but, may = created["id"], "/api" + created["cua_so"]["A"], "/api" + created["cua_so"]["B"]
        b64 = base64.b64encode(PNG).decode()
        status, sent = self.call(f"{may}/gui", {"ma_yeu_cau": "1", "noi_dung": CAPTION,
                                                 "tep": [{"ten": "hoá đơn \"tháng\".png", "base64": b64}],
                                                 "quyen": {"f1": False}})
        self.assertEqual((status, sent["phan"]), (200, {"c1": True, "f1": False}))
        self.call(f"{but}/gui", {"ma_yeu_cau": "2", "noi_dung": "", "tep": [{"ten": "lịch.pdf",
                                                                              "base64": base64.b64encode(PDF).decode()}]})
        self.lab.tick_now(sid, 2)
        status, state = self.call(f"{but}/trang_thai")
        self.assertEqual((state["dinh_dang"], state["gioi_han"]["tep_toi_da"]), (NEW_FORMAT, protocol.MAX_FILE))
        image = state["tin"][0]["phan"][1]
        self.assertEqual((image["dang"], image["ten"], state["tin"][0]["quyen_phan"]),
                         ("anh", "hoá đơn \"tháng\".png", {"c1": True, "f1": False}))
        status, headers, body = self.raw(image["url"])
        self.assertEqual((status, headers["Content-Type"], body), (200, "image/png", PNG))
        self.assertTrue(headers["Content-Disposition"].startswith("inline;"))
        self.assertIn("filename*=UTF-8''ho%C3%A1%20%C4%91%C6%A1n%20%22th%C3%A1ng%22.png", headers["Content-Disposition"])
        self.assertIn("sandbox", headers["Content-Security-Policy"])
        self.assertTrue(self.raw(image["url"] + "&tai=1")[1]["Content-Disposition"].startswith("attachment;"))
        pdf = state["tin"][1]["phan"][0]
        status, headers, body = self.raw(pdf["url"])
        self.assertEqual((status, headers["Content-Type"], body), (200, "application/pdf", PDF))
        self.assertTrue(headers["Content-Disposition"].startswith("attachment;"))
        page = self.raw(created["cua_so"]["A"])[1]
        self.assertIn("img-src 'self' blob:", page["Content-Security-Policy"])
        # Check the Safeguard gate in Inspector.
        status, view = self.call(f"/api/inspect/{sid}/safeguard/xem")
        self.assertEqual(view["xem"][0]["phan"][1], {"ma": "f1", "loai": "tep", "an": "khong_co_quyen"})
        self.assertEqual(self.raw(f"/api/inspect/{sid}/safeguard/tep?tin=m1&phan=f1")[0], 403)
        self.assertEqual(self.raw(f"/api/inspect/{sid}/safeguard/tep?tin=m2&phan=f1")[2], PDF)
        self.assertEqual(self.raw(f"/api/inspect/{sid}/safeguard/tep?tin=m9&phan=f1")[0], 404)
        # Invalid inputs and limits.
        status, error = self.call(f"{but}/gui", {"ma_yeu_cau": "3", "tep": [{"ten": "x", "base64": "@@không phải@@"}]})
        self.assertEqual((status, error["loi"]), (400, "tep_khong_hop_le"))
        big = base64.b64encode(b"\0" * (protocol.MAX_FILE + 1)).decode()
        status, error = self.call(f"{but}/gui", {"ma_yeu_cau": "4", "tep": [{"ten": "lon.bin", "base64": big}]})
        self.assertEqual((status, error["loi"]), (413, "tep_qua_lon"))
        status, _, raw = self.raw(f"{but}/gui", b"{" + b" " * 15_000_001 + b"}")
        self.assertEqual((status, json.loads(raw)["loi"]), (413, "qua_lon"))
        status, _, raw = self.raw(f"{but}/sua", json.dumps({"tin": "m2", "noi_dung": "x" * 70_000}).encode())
        self.assertEqual(status, 413)
        # Per-part access, caption edits and withdrawal in chat.
        self.assertEqual(self.call(f"{may}/quyen", {"ma_yeu_cau": "5", "tin": "m1", "phan": "f1", "doc_duoc": True})[0], 200)
        self.assertEqual(self.call(f"{may}/quyen", {"ma_yeu_cau": "6", "tin": "m1", "phan": "f7", "doc_duoc": True})[0], 404)
        self.assertEqual(self.raw(f"/api/inspect/{sid}/safeguard/tep?tin=m1&phan=f1")[2], PNG)
        self.assertEqual(self.call(f"{but}/sua", {"ma_yeu_cau": "7", "tin": "m2", "noi_dung": "Lịch tuần này"})[0], 200)
        self.assertEqual(self.call(f"{may}/thu_hoi", {"ma_yeu_cau": "8", "tin": "m1"})[0], 200)
        self.assertEqual(self.raw(image["url"])[0], 410)
        self.lab.tick_now(sid, 3)
        status, inspect = self.call(f"/api/inspect/{sid}/trang_thai")
        self.assertEqual([p["ma"] for p in inspect["bon_lop"]["m2"]["phan"]], ["c1", "f1"])
        self.assertEqual([a["ket_qua"] for a in inspect["truy_cap"] if a["vai"] == SAFEGUARD],
                         ["khong_co_quyen", "cho_phep", "tin_khong_ton_tai", "cho_phep"])
        status, exported = self.call(f"/api/inspect/{sid}/nen_tang")
        self.assertEqual(protocol.validate(exported), [])
        self.assertEqual(protocol.decode_assets(exported)[1], [])
        status, stream = self.call(f"/api/inspect/{sid}/luong")
        self.assertEqual(feed.validate(stream), [])
        status, replay = self.call(f"/api/inspect/{sid}/phat_lai", {"he": "v1"})
        self.assertEqual((status, replay), (410, {"loi": "core_cu_da_tat"}))
        with self.lab.lock:
            self.assertTrue(check_platform(self, self.lab.session(sid))[0]["byte_tep"])


if __name__ == "__main__":
    unittest.main()
