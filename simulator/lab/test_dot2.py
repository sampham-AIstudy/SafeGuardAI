"""Test D38 phase 2 media, voice messages, replies and receipts in lab-messaging/2.

    python3 -m unittest -v simulator.lab.test_dot2
"""

import base64
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from simulator import feed
from simulator.lab.fixtures.retired import check_platform
from simulator.lab.server import Handler, Lab, chat_state, inspect_state
from simulator.lab.session import FORMAT2, NEW_FORMAT, Refused, Session, Store
from simulator.messaging import protocol
from simulator.messaging.replay import run

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SAMPLES = ROOT / "simulator" / "messaging" / "mau"
NODE = shutil.which("node")
PEOPLE = [{"ten": "Bút", "bao_ve": True}, {"ten": "Mây", "bao_ve": True}]


def sample(name: str) -> bytes:
    return (SAMPLES / name).read_bytes()


ORDER = ["hoa-don-hu-cau.png", "hoa-don-hu-cau.pdf", "tin-thoai-hu-cau.wav", "clip-hu-cau.webm", "goi-tai-lieu.zip",
         "bien-ban-hu-cau.docx", "am-thanh-adpcm-hu-cau.wav", "clip-hu-cau.avi"]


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

    def new(self, fmt=FORMAT2):
        session = Session.create(self.store, people=PEOPLE, display_delay=1, dinh_dang=fmt)
        session.tick()
        return session

    def ticks(self, session, count):
        for _ in range(count):
            session.tick()

    def refused(self, code, fn, *args, **kwargs):
        with self.assertRaises(Refused) as caught:
            fn(*args, **kwargs)
        self.assertEqual(caught.exception.code, code)


class MultiFile(Base):
    def test_files_keep_order_shapes_and_v1_gets_caption_only(self):
        session = self.new()
        files = [{"ten": name, "du_lieu": sample(name)} for name in ORDER]
        sent = session.send("B", "Gửi Bút đủ tệp nhé", "1", files=files)
        self.assertNotIn("phan", sent)
        self.assertEqual([p["ma"] for p in session.platform.current("m1")["phan"]], ["c1"] + [f"f{i}" for i in range(1, 9)])
        self.ticks(session, 3)
        parts = session.platform.current("m1")["phan"]
        self.assertEqual([p["ten"] for p in parts[1:]], ORDER)
        self.assertEqual([p["dang"] for p in parts[1:]],
                         ["anh", "pdf", "am_thanh", "video", "tep", "tep", "am_thanh", "tep"])
        v1 = session.engine.stream()
        self.assertEqual([e["noi_dung"] for e in v1["su_kien"] if e["loai"] == "tin"], ["Gửi Bút đủ tệp nhé"])
        dumped = json.dumps(v1, ensure_ascii=False)
        for name in ORDER:
            self.assertNotIn(name, dumped)
        state = chat_state(session, "A", "tok")
        self.assertEqual([p.get("dang") for p in state["tin"][0]["phan"]][1:4], ["anh", "pdf", "am_thanh"])
        self.assertEqual(state["gioi_han"]["tep_moi_tin"], 10)
        self.assertTrue(state["tinh_nang"]["ghi_am"])
        self.assertTrue(self.reopen(session.id).restore["khop"])

    def test_limits_per_message_and_v1_session_unchanged(self):
        session = self.new()
        png = {"ten": "a.png", "du_lieu": sample("hoa-don-hu-cau.png")}
        self.refused("qua_nhieu_tep", session.send, "A", "x", "1", files=[png] * 11)
        big = {"ten": "lon.bin", "du_lieu": b"\1" * (9 * 1024 * 1024)}
        self.refused("tep_tong_qua_lon", session.send, "A", "", "2", files=[big] * 3)
        self.refused("ghi_am_khong_phai_am_thanh", session.send, "A", "", "3", files=[dict(png, nguon="ghi_am")])
        self.refused("nguon_tep_khong_ho_tro", session.send, "A", "", "4", files=[dict(png, nguon="micro")])
        self.assertEqual(session.messages(), {})
        old = self.new(NEW_FORMAT)
        self.refused("qua_nhieu_tep", old.send, "A", "x", "1", files=[png] * 2)
        wav = {"ten": "t.wav", "du_lieu": sample("tin-thoai-hu-cau.wav")}
        self.refused("nguon_tep_khong_ho_tro", old.send, "A", "", "2", files=[dict(wav, nguon="ghi_am")])
        old.send("A", "", "3", files=[wav])
        self.assertEqual(old.platform.current("m1")["phan"][0]["dang"], "tep")   # Treat audio as a regular file under /1.
        self.refused("phien_khong_ho_tro_tra_loi", old.send, "B", "ừ", "4", reply={"tin": "m1", "ban": 1})
        self.refused("phien_khong_ho_tro_bien_nhan", old.receipts, "B", [{"tin": "m1", "ban": 1, "muc": "nhan"}],
                     "tab-1", True)
        self.assertNotIn("tinh_nang", {k for k in chat_state(old, "A", "t")["tin"][0]})
        self.assertFalse(chat_state(old, "A", "t")["tinh_nang"]["tra_loi"])
        self.assertEqual(old.limits()["tep_moi_tin"], 1)

    def test_voice_note_without_text(self):
        session = self.new()
        session.send("A", "", "1", files=[{"ten": "tin-thoai.webm", "du_lieu": sample("tin-thoai-hu-cau.wav"),
                                           "nguon": "ghi_am"}])
        self.ticks(session, 3)
        part = session.platform.current("m1")["phan"][0]
        self.assertEqual((part["dang"], part["nguon"], part["kieu"]), ("am_thanh", "ghi_am", "audio/wav"))
        self.assertEqual([e for e in session.engine.stream()["su_kien"] if e["loai"] != "mo_hoi_thoai"], [])
        layers = inspect_state(session, 0)["bon_lop"]["m1"]["phan"][0]
        self.assertEqual((layers["nguon"], layers["xu_ly"]["kha_nang"]), ("ghi_am", "chua_ho_tro"))


class Replies(Base):
    def test_reply_keeps_version_and_source_states(self):
        session = self.new()
        session.send("B", "Lịch vẽ đổi sang thứ Bảy", "1")
        session.send("A", "Thứ Bảy mấy giờ em?", "2", reply={"tin": "m1", "ban": 1})
        session.edit("B", "m1", "Lịch vẽ đổi sang Chủ nhật", "3")
        quote = chat_state(session, "A", "t")["tin"][1]["tra_loi"]
        self.assertEqual((quote["ban"], quote["trang_thai"], quote["noi_dung"]),
                         (1, "da_sua", "Lịch vẽ đổi sang thứ Bảy"))
        self.assertNotIn("safeguard_doc_duoc", quote)
        session.send("A", "Chủ nhật được", "5", reply={"tin": "m1"})       # Default to current version.
        self.assertEqual(session.platform.messages["m3"]["tra_loi"], {"tin": "m1", "ban": 2})
        self.refused("ban_goc_khong_ton_tai", session.send, "A", "x", "6", reply={"tin": "m1", "ban": 3})
        self.refused("tin_goc_khong_ton_tai", session.send, "A", "x", "7", reply={"tin": "m9", "ban": 1})
        session.withdraw("B", "m1", "8")
        self.refused("tin_goc_da_thu_hoi", session.send, "A", "x", "9", reply={"tin": "m1", "ban": 2})
        state = chat_state(session, "A", "t")
        quote = state["tin"][1]["tra_loi"]
        self.assertEqual(quote, {"tin": "m1", "ban": 1, "nguoi_gui": "B", "trang_thai": "thu_hoi"})
        self.assertNotIn("Lịch vẽ", json.dumps(state["tin"][1:], ensure_ascii=False))
        self.ticks(session, 4)
        v1 = [e for e in session.engine.stream()["su_kien"] if e["loai"] == "tin"]
        self.assertEqual([e["noi_dung"] for e in v1], ["Lịch vẽ đổi sang thứ Bảy", "Thứ Bảy mấy giờ em?", "Chủ nhật được"])
        self.assertNotIn("tra_loi", json.dumps(session.engine.stream()))
        extras = inspect_state(session, 0)["bon_lop"]["m2"]["khac"]
        self.assertEqual([(x["loai"], x["ton_tai"]["nguon"], x["thuc_nhan"]["ma"]) for x in extras],
                         [("tra_loi", "thu_hoi", "khong_giao")])
        reopened = self.reopen(session.id)
        self.assertTrue(reopened.restore["khop"] and reopened.restore["chieu_khop"])
        self.assertEqual(reopened.platform.messages["m2"]["tra_loi"], {"tin": "m1", "ban": 1})
        self.assertEqual([r["tu_choi"] for r in (op["ket_qua"] for op in reopened.rejections)],
                         ["tin_goc_khong_ton_tai", "tin_goc_da_thu_hoi"])


class Receipts(Base):
    def test_receipt_levels_dedupe_tabs_and_versions(self):
        session = self.new()
        session.send("A", "Mai họp lúc 7 giờ", "1")
        # Hidden tabs can report delivery only. Reject read events.
        out = session.receipts("B", [{"tin": "m1", "ban": 1, "muc": "nhan"}, {"tin": "m1", "ban": 1, "muc": "doc"}],
                               "tab-may-1", False)
        self.assertEqual([m["ket_qua"] for m in out["muc"]], ["ghi", "doc_can_tab_dang_hien"])
        view = chat_state(session, "A", "t")["tin"][0]["bien_nhan"]
        self.assertEqual((view["ban"], view["nhan"]["hien_thi"], "doc" in view), (1, "hidden", False))
        self.assertIsNotNone(view["luu"])
        # Reject self-receipts and deduplicate.
        out = session.receipts("A", [{"tin": "m1", "ban": 1, "muc": "doc"}], "tab-but", True)
        self.assertEqual((out["ghi"], out["muc"][0]["ket_qua"]), (0, "nguoi_gui_khong_bao_nhan"))
        out = session.receipts("B", [{"tin": "m1", "ban": 1, "muc": "nhan"}], "tab-may-2", True)
        self.assertEqual((out["ghi"], out["muc"][0]["ket_qua"]), (0, "da_co"))
        # Visible tab read.
        session.receipts("B", [{"tin": "m1", "ban": 1, "muc": "doc"}], "tab-may-2", True, True)
        self.assertEqual(chat_state(session, "B", "t")["tin"][0]["da_bao"], ["nhan", "doc"])
        session.edit("A", "m1", "Mai họp lúc 8 giờ", "2")
        view = chat_state(session, "A", "t")["tin"][0]["bien_nhan"]
        self.assertEqual((view["ban"], "nhan" in view, view["ban_cu"]), (2, False, {"ban": 1, "muc": "doc"}))
        self.assertEqual(chat_state(session, "B", "t")["tin"][0]["da_bao"], [])
        # Reading version 2 implies delivery of that version.
        out = session.receipts("B", [{"tin": "m1", "ban": 2, "muc": "doc"}], "tab-may-2", True)
        self.assertEqual([(m["muc"], m["ket_qua"]) for m in out["muc"]], [("nhan", "ghi"), ("doc", "ghi")])
        self.assertEqual(session.receipts("B", [{"tin": "m1", "ban": 3, "muc": "nhan"}], "t", True)["muc"][0]["ket_qua"],
                         "ban_khong_ton_tai")
        session.withdraw("A", "m1", "3")
        self.assertEqual(session.receipts("B", [{"tin": "m1", "ban": 2, "muc": "nhan"}], "t", True)["muc"][0]["ket_qua"],
                         "tin_da_thu_hoi")
        self.refused("tab_khong_hop_le", session.receipts, "B", [{"tin": "m1", "ban": 1, "muc": "nhan"}], "", True)
        self.ticks(session, 4)
        # Keep receipts outside V1 and compare separately in replay group D.
        stream = session.engine.stream()
        self.assertNotIn("bien_nhan", json.dumps(stream))
        self.assertEqual(len([e for e in stream["su_kien"] if e["loai"] != "mo_hoi_thoai"]), 3)
        self.assertTrue(check_platform(self, session)[0]["bien_nhan"])
        exported = session.export_platform()
        self.assertEqual((exported["schema"], protocol.validate(exported)), (FORMAT2, []))
        self.assertEqual(sum(e["loai"] == "bien_nhan" for e in exported["su_kien"]), 4)
        reopened = self.reopen(session.id)
        self.assertTrue(reopened.restore["khop"] and reopened.restore["chieu_khop"])
        self.assertEqual(len(reopened.platform.messages["m1"]["bien_nhan"]), 4)


class ExportReplay(Base):
    def test_v2_export_replays_from_cli_with_bytes(self):
        session = self.new()
        session.send("B", "Clip và ghi âm, xem vcb-xacthuc.com nhé", "1",
                     files=[{"ten": "clip.webm", "du_lieu": sample("clip-hu-cau.webm")},
                            {"ten": "chuong.ogg", "du_lieu": sample("chuong-hu-cau.ogg")}])
        session.send("A", "", "2", files=[{"ten": "tin-thoai.wav", "du_lieu": sample("tin-thoai-hu-cau.wav"),
                                           "nguon": "ghi_am"}], reply={"tin": "m1", "ban": 1})
        session.receipts("A", [{"tin": "m1", "ban": 1, "muc": "doc"}], "tab-but", True)
        self.ticks(session, 4)
        checks, detail = check_platform(self, session)
        self.assertEqual(checks, {"luong_hop_le": True, "chieu_v1": True, "su_that_nen_tang": True,
                                  "byte_tep": True, "quan_he_tra_loi": True, "bien_nhan": True})
        self.assertEqual({k: detail[k] for k in ("quan_he_tra_loi", "bien_nhan")},
                         {"quan_he_tra_loi": {"khop": True, "so_phien": 1, "so_simulator": 1},
                          "bien_nhan": {"khop": True, "so_phien": 2, "so_simulator": 2}})
        exported = session.export_platform()
        with self.assertRaisesRegex(ValueError, "core_cu_da_tat"):
            run(exported, "v1")
        result = run(exported)
        self.assertEqual(result["loi"], [])
        self.assertEqual(result["luong_v1"], session.engine.stream(exported["ket_thuc"]))
        path = os.path.join(self.dir.name, "nen-tang.json")
        Path(path).write_text(json.dumps(exported, ensure_ascii=False), encoding="utf-8")
        out = os.path.join(self.dir.name, "out")
        done = subprocess.run(["python3", "-m", "simulator.messaging.replay", path, "--out", out], cwd=ROOT,
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        summary = json.loads(Path(out, "tom_tat.json").read_text(encoding="utf-8"))
        self.assertEqual((summary["loi"], summary["tep"]["thieu"]), ([], []))
        self.assertEqual(summary["nen_tang"]["tin"]["m2"]["tra_loi"], {"tin": "m1", "ban": 1})
        extras = inspect_state(session, 0)["bon_lop"]["m1"]["khac"]
        link = next(x for x in extras if x["loai"] == "lien_ket")
        self.assertEqual(link["ton_tai"]["muc"], [{"url": "vcb-xacthuc.com", "mien": "vcb-xacthuc.com"}])
        self.assertEqual((link["thuc_nhan"]["ma"], link["xu_ly"]["kha_nang"]), ("nhan_nguyen_van", "chi_nhu_chu"))
        receipts = next(x for x in extras if x["loai"] == "bien_nhan")
        self.assertEqual(receipts["ton_tai"]["so"], 2)

    def test_phase1_export_still_validates_after_phase2_code(self):
        session = self.new(NEW_FORMAT)
        session.send("A", "Gửi ghi âm", "1", files=[{"ten": "t.wav", "du_lieu": sample("tin-thoai-hu-cau.wav")}])
        self.ticks(session, 3)
        exported = session.export_platform()
        self.assertEqual((exported["schema"], protocol.validate(exported), protocol.decode_assets(exported)[1]),
                         (NEW_FORMAT, [], []))
        self.assertNotIn("quan_he_tra_loi", check_platform(self, session)[0])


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

    def test_v2_session_over_http(self):
        self.assertEqual(self.call("/api/phien", {"nguoi": PEOPLE, "he": "v1"}),
                         (410, {"loi": "core_cu_da_tat"}))
        status, created = self.call("/api/phien", {"nguoi": PEOPLE, "tick_ms": 100, "tre_hien_thi": 1,
                                                   "dinh_dang": FORMAT2})
        self.assertEqual(status, 201)
        sid, but, may = created["id"], "/api" + created["cua_so"]["A"], "/api" + created["cua_so"]["B"]
        files = [{"ten": n, "base64": base64.b64encode(sample(n)).decode()} for n in ORDER]
        status, sent = self.call(f"{may}/gui", {"ma_yeu_cau": "1", "noi_dung": "Đủ tệp, xem www.clb-ve-phoxanh.vn",
                                                 "tep": files})
        self.assertEqual((status, sent["tin"]), (200, "m1"))
        voice = {"ten": "tin-thoai.wav", "base64": base64.b64encode(sample("tin-thoai-hu-cau.wav")).decode(),
                 "nguon": "ghi_am"}
        status, sent = self.call(f"{but}/gui", {"ma_yeu_cau": "2", "tep": [voice], "tra_loi": {"tin": "m1", "ban": 1}})
        self.assertEqual((status, sent["tra_loi"]), (200, {"tin": "m1", "ban": 1}))
        status, out = self.call(f"{but}/bien_nhan", {"muc": [{"tin": "m1", "ban": 1, "muc": "doc"}], "tab": "tab-but-1",
                                                      "hien_thi": "visible", "tieu_diem": True})
        self.assertEqual((status, out["ghi"]), (200, 2))
        self.lab.tick_now(sid, 3)
        status, state = self.call(f"{but}/trang_thai")
        first = state["tin"][0]
        self.assertEqual(first["lien_ket"][0]["mien"], "www.clb-ve-phoxanh.vn")
        self.assertEqual(first["da_bao"], ["nhan", "doc"])
        audio, video, adpcm, avi = first["phan"][3], first["phan"][4], first["phan"][7], first["phan"][8]
        self.assertEqual((audio["dang"], video["dang"], adpcm["dang"], avi["dang"]), ("am_thanh", "video", "am_thanh", "tep"))
        clip = sample("clip-hu-cau.webm")
        status, headers, body = self.raw(video["url"])
        self.assertEqual((status, headers["Content-Type"], headers["Accept-Ranges"], body), (200, "video/webm", "bytes", clip))
        self.assertTrue(headers["Content-Disposition"].startswith("inline;"))
        status, headers, body = self.raw(video["url"], headers={"Range": "bytes=100-199"})
        self.assertEqual((status, headers["Content-Range"], body), (206, f"bytes 100-199/{len(clip)}", clip[100:200]))
        status, headers, body = self.raw(video["url"], headers={"Range": "bytes=-10"})
        self.assertEqual((status, body), (206, clip[-10:]))
        status, headers, _ = self.raw(video["url"], headers={"Range": f"bytes={len(clip)}-"})
        self.assertEqual((status, headers["Content-Range"]), (416, f"bytes */{len(clip)}"))
        status, headers, _ = self.raw(avi["url"])
        self.assertEqual((headers["Content-Type"], headers["Content-Disposition"][:10]),
                         ("application/octet-stream", "attachment"))
        self.assertTrue(self.raw(audio["url"] + "&tai=1")[1]["Content-Disposition"].startswith("attachment;"))
        page = self.raw(created["cua_so"]["A"])[1]
        self.assertIn("media-src 'self' blob:", page["Content-Security-Policy"])
        self.assertIn("media-src 'self'", headers["Content-Security-Policy"])
        status, mine = self.call(f"{may}/trang_thai")
        self.assertEqual(mine["tin"][0]["bien_nhan"]["doc"]["hien_thi"], "visible")
        self.assertEqual(mine["tin"][1]["tra_loi"]["trang_thai"], "con")
        self.assertEqual(mine["tin"][1]["phan"][0]["nguon"], "ghi_am")
        # Use a static local link page without external addresses.
        status, headers, body = self.raw("/lien-ket?u=https%3A%2F%2Fvcb-xacthuc.com")
        self.assertEqual(status, 200)
        self.assertNotIn(b"vcb-xacthuc", body)
        self.assertIn("default-src 'self'", headers["Content-Security-Policy"])
        # Test /2 upload and message limits.
        many = files[:1] * 11
        self.assertEqual(self.call(f"{but}/gui", {"ma_yeu_cau": "3", "tep": many})[1]["loi"], "qua_nhieu_tep")
        status, _, raw = self.raw(f"{but}/gui", b"{" + b" " * 36_000_001 + b"}")
        self.assertEqual((status, json.loads(raw)["loi"]), (413, "qua_lon"))
        status, inspect = self.call(f"/api/inspect/{sid}/trang_thai")
        self.assertEqual(inspect["dinh_dang"], FORMAT2)
        self.assertEqual([x["loai"] for x in inspect["bon_lop"]["m1"]["khac"]], ["bien_nhan", "lien_ket"])
        self.assertEqual(inspect["bon_lop"]["m2"]["khac"][0]["loai"], "tra_loi")
        status, exported = self.call(f"/api/inspect/{sid}/nen_tang")
        self.assertEqual((exported["schema"], protocol.validate(exported), protocol.decode_assets(exported)[1]),
                         (FORMAT2, [], []))
        status, stream = self.call(f"/api/inspect/{sid}/luong")
        self.assertEqual(feed.validate(stream), [])
        status, replay = self.call(f"/api/inspect/{sid}/phat_lai", {"he": "v1"})
        self.assertEqual((status, replay), (410, {"loi": "core_cu_da_tat"}))
        self.assertEqual(self.call("/api/phien")[1][0]["dinh_dang"], FORMAT2)

    def test_default_create_uses_phase2_and_explicit_phase1_still_works(self):
        status, default = self.call("/api/phien", {"nguoi": PEOPLE})
        self.assertEqual(self.call(f"/api{default['cua_so']['A']}/trang_thai")[1]["dinh_dang"], FORMAT2)
        status, created = self.call("/api/phien", {"nguoi": PEOPLE, "dinh_dang": NEW_FORMAT})
        self.assertEqual(self.call(f"/api{created['cua_so']['A']}/trang_thai")[1]["dinh_dang"], NEW_FORMAT)
        self.assertEqual(self.call("/api/phien", {"nguoi": PEOPLE, "dinh_dang": "lab-messaging/9"})[1]["loi"],
                         "dinh_dang_khong_ho_tro")


@unittest.skipIf(NODE is None, "không có node để chạy static/chat-core.js")
class ChatCore(unittest.TestCase):
    def test_chat_core_pure_functions(self):
        done = subprocess.run([NODE, str(HERE / "chat_core_run.js")], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("chat-core: OK", done.stdout)

    def test_static_scripts_parse(self):
        for name in ("chat.js", "chat-core.js", "inspect.js", "inspect-core.js", "home.js", "common.js", "lien-ket.js"):
            with self.subTest(tep=name):
                done = subprocess.run([NODE, "--check", str(HERE / "static" / name)], capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
