"""Phase 3 forwarding, legacy withdrawals and receipt regressions.

    python3 -m unittest -v simulator.lab.test_d18_dot3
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

from simulator.lab.fixtures import legacy_access
from simulator.lab.layers import four_layers
from simulator.lab.server import Handler, Lab
from simulator.lab.session import Session, Store

HERE = Path(__file__).resolve().parent
SAMPLES = HERE.parents[1] / "simulator" / "messaging" / "mau"
NODE = shutil.which("node")
PEOPLE = [{"ten": "Mây", "bao_ve": True}, {"ten": "Sỏi"}, {"ten": "Bút", "bao_ve": True}]
H1, H2 = "hoi-thoai-1", "hoi-thoai-2"
TEXT = "Biên bản hội sách hư cấu tại https://lich.invalid/d18"


def b64(name):
    return {"ten": name, "base64": base64.b64encode((SAMPLES / name).read_bytes()).decode()}


def window(steps, first=None):
    """Run chat steps through chat-core.js and return each result."""
    done = subprocess.run([NODE, str(HERE / "d18_dot3_run.js")], input=json.dumps({"buoc": steps, "hoi_thoai_dau": first}),
                          capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise AssertionError(done.stderr)
    return json.loads(done.stdout)


@unittest.skipIf(NODE is None, "không có node để chạy static/chat-core.js")
class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "lab.sqlite3")
        self.start()
        status, created = self.call("/api/phien", {"nguoi": PEOPLE, "dinh_dang": "lab-messaging/3"})
        self.assertEqual(status, 201)
        self.sid = created["id"]
        self.a, self.b, self.c = ("/api" + created["cua_so"][k] for k in "ABC")
        self.insp = f"/api/inspect/{self.sid}"

    def start(self):
        self.lab = Lab(self.path, run_clock=False)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), type("H", (Handler,), {"lab": self.lab}))
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def stop(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.lab.close()

    def tearDown(self):
        if self.httpd is not None:
            self.stop()
        self.dir.cleanup()

    def call(self, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.base + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request) as response:
                raw = response.read()
                status = response.status
        except urllib.error.HTTPError as error:
            with error:
                raw, status = error.read(), error.code
        try:
            return status, json.loads(raw)
        except ValueError:
            return status, raw

    def ok(self, path, body=None):
        status, result = self.call(path, body)
        self.assertEqual(status, 200, result)
        return result

    def tick(self, count=3):
        self.lab.tick_now(self.sid, count)

    def state(self, who, conv=None):
        return self.ok(f"{who}/trang_thai" + (f"?hoi_thoai={conv}" if conv else ""))

    def safeguard(self, tin, part):
        return self.call(f"{self.insp}/safeguard/tep?tin={tin}&phan={part}")[0]

    def source(self):
        sent = self.ok(f"{self.b}/gui", {"ma_yeu_cau": "g1", "hoi_thoai": H1, "noi_dung": TEXT,
                                         "tep": [b64("bien-ban-hu-cau.docx"), b64("hoa-don-hu-cau.png")]})
        self.tick()
        return sent["tin"]


class ReadOptionsRemoved(Base):
    def test_old_commands_do_not_commit_any_events(self):
        tin = self.source()
        session = self.lab.session(self.sid)
        before = session.platform_count
        for key in ("quyen", "doc_duoc", "quyen_phan", "quyen_chon", "safeguard_doc_duoc"):
            for action in ("gui", "sua", "chuyen_tiep"):
                body = {"ma_yeu_cau": "old", "noi_dung": TEXT, "hoi_thoai": H1, "tin": tin, "den": H2,
                        "phan": ["f1"], key: False}
                self.assertEqual(self.call(f"{self.a}/{action}", body), (400, {"loi": "quyen_doc_da_bo"}))
        for value in ({"quyen": {"c1": True}}, {"tep": [{"doc_duoc": False}]}):
            self.assertEqual(self.call(f"{self.b}/gui", {"ma_yeu_cau": "old", **value}), (400, {"loi": "quyen_doc_da_bo"}))
        self.assertEqual(self.call(f"{self.a}/quyen", {"ma_yeu_cau": "old", "tin": tin, "doc_duoc": False}),
                         (410, {"loi": "quyen_doc_da_bo"}))
        self.assertEqual(session.platform_count, before)
        self.assertEqual(self.safeguard(tin, "f1"), 200)

    def test_forward_is_complete_and_idempotent(self):
        tin = self.source()
        body = {"ma_yeu_cau": "copy", "tin": tin, "den": H2, "phan": ["c1", "f1", "f2"], "ban": 1}
        sent = self.ok(f"{self.a}/chuyen_tiep", body)
        self.assertFalse({"phan", "quyen_chon"} & sent.keys())
        self.assertEqual(self.ok(f"{self.a}/chuyen_tiep", body), dict(sent, trung_yeu_cau=True))
        for part in ("f1", "f2"):
            self.assertEqual(self.safeguard(sent["tin"], part), 200)
        self.assertEqual(self.state(self.c)["tin"][0]["noi_dung"], TEXT)


class InspectorAfterWithdraw(Base):
    def test_forward_row_shows_current_permission_and_history(self):
        tin = self.source()
        with self.lab.lock:
            session = self.lab.session(self.sid)
            with legacy_access.blocked_parts(session, ["c1"]):
                copy_tin = session.forward("A", tin, H2, ["c1", "f1"], "ct1", seen_version=1)["tin"]
        self.tick()
        self.assertEqual(self.safeguard(copy_tin, "f1"), 200)
        self.assertEqual(self.call(f"{self.c}/tep?tin={copy_tin}&phan=f1")[0], 200)
        before = self.ok(f"{self.insp}/trang_thai")["bon_lop"][copy_tin]
        row = next(r for r in before["khac"] if r["loai"] == "chuyen_tiep")
        self.assertEqual((row["duoc_phep"]["ma"], row["duoc_phep"]["hien_hanh"]), ("quyen_rieng_o_dich", {"c1": "bi_che", "f1": "duoc"}))
        self.ok(f"{self.a}/thu_hoi", {"ma_yeu_cau": "t1", "tin": copy_tin})
        self.tick()
        self.assertEqual(self.safeguard(copy_tin, "f1"), 410)
        self.assertEqual(self.call(f"{self.c}/tep?tin={copy_tin}&phan=f1")[0], 410)
        expected_reads = [("f1", "cho_phep"), ("f1", "tin_da_thu_hoi")]
        for label in ("đang chạy", "sau khi mở lại"):
            with self.subTest(luc=label):
                if label == "đang chạy":
                    layers = self.ok(f"{self.insp}/trang_thai")["bon_lop"][copy_tin]
                else:
                    self.stop()
                    self.httpd = None
                    store = Store(self.path)
                    try:
                        layers = json.loads(json.dumps(four_layers(Session(store, self.sid))))[copy_tin]
                    finally:
                        store.close()
                row = next(r for r in layers["khac"] if r["loai"] == "chuyen_tiep")
                allowed = row["duoc_phep"]
                self.assertEqual(allowed["ma"], "tin_da_thu_hoi")
                self.assertEqual(allowed["hien_hanh"], {"c1": "tin_da_thu_hoi", "f1": "tin_da_thu_hoi"})
                self.assertNotIn("ban_sao", allowed)                                # e056c09 incorrectly indicated f1 was allowed.
                self.assertEqual(allowed["co_quyen_luu_truoc_thu_hoi"], {"c1": False, "f1": True})
                self.assertEqual([q["doc_duoc"] for q in allowed["lich_su"]["c1"]], [False])
                # Part and relationship rows agree.
                self.assertEqual({p["ma"]: p["duoc_phep"]["ma"] for p in layers["phan"]}, allowed["hien_hanh"])
                self.assertEqual(row["ton_tai"]["ban_sao_thu_hoi"], True)
                turns = row["thuc_nhan"]["theo_luot"]
                self.assertEqual([(t["phan"], t["nhan"], t["xu_ly"]) for t in turns], [("c1", "ban_che", "xu_ly_ban_che")])
                self.assertEqual(row["xu_ly"]["theo_luot"], [{"luot": turns[0]["luot"], "phan": "c1", "xu_ly": "xu_ly_ban_che"}])
                reads = [(a["phan"], a["ket_qua"]) for a in row["thuc_nhan"]["doc_tep_vai_safeguard"]]
                self.assertEqual(reads, expected_reads)


class ReceiptAfterLoad(Base):
    def test_no_delivered_receipt_from_conversation_list(self):
        self.tick(1)
        m6 = self.ok(f"{self.b}/gui", {"ma_yeu_cau": "g6", "hoi_thoai": H1, "noi_dung": "Số tài khoản của anh là 9988 7766 55"})["tin"]
        m7 = self.ok(f"{self.b}/gui", {"ma_yeu_cau": "g7", "hoi_thoai": H1,
                                       "noi_dung": "Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 1234 5678 90 giúp anh gấp nhé"})["tin"]
        self.tick()
        # Opening the chat with Bút yields only IDs and versions for the other chat.
        open_h2 = self.state(self.a, H2)
        item = next(c for c in open_h2["cac_hoi_thoai"] if c["id"] == H1)
        self.assertEqual(item["can_bao_nhan"], [{"tin": m6, "ban": 1}, {"tin": m7, "ban": 1}])
        self.assertNotIn("Số tài khoản của anh", json.dumps(open_h2, ensure_ascii=False))
        plan = window([{"op": "bien_nhan", "trang_thai": open_h2, "tab_hien": True}])[0]
        self.assertEqual((plan["can_tai"], plan["muc"]), ([H1], []))            # e056c09 acknowledged m6@1 and m7@1 prematurely.
        # Acknowledge the edited m6 version 2 actually loaded.
        self.ok(f"{self.b}/sua", {"ma_yeu_cau": "s6", "tin": m6, "noi_dung": "Số tài khoản của anh là 9988 7766 56"})
        loaded = self.state(self.a, H1)                                           # loadOthers
        self.assertIn("9988 7766 56", json.dumps(loaded["tin"], ensure_ascii=False))
        plan = window([{"op": "bien_nhan", "trang_thai": open_h2, "tab_hien": True, "da_tai": {H1: loaded["tin"]}}])[0]
        self.assertEqual(plan["muc"], [{"tin": m6, "ban": 2, "muc": "nhan"}, {"tin": m7, "ban": 1, "muc": "nhan"}])
        self.ok(f"{self.a}/bien_nhan", {"muc": plan["muc"], "tab": "tab-d18", "hien_thi": "visible", "tieu_diem": True})
        self.tick(1)
        views = {m["tin"]: m["bien_nhan"] for m in self.state(self.b)["tin"]}
        self.assertTrue(views[m7].get("nhan"))
        self.assertIsNone(views[m7].get("doc"))                                   # Chat 1 remains unopened.
        self.assertIsNone(views[m6].get("doc"))
        # Mark read only after switching to Sỏi and showing the bubble.
        now_h1 = self.state(self.a, H1)
        plan = window([{"op": "bien_nhan", "trang_thai": now_h1, "tab_hien": True, "dang_thay": [f"{m6}@2", f"{m7}@1"]}])[0]
        self.assertEqual(plan["muc"], [{"tin": m6, "ban": 2, "muc": "doc"}, {"tin": m7, "ban": 1, "muc": "doc"}])
        # Hidden tabs and offscreen bubbles never imply a read.
        hidden = window([{"op": "bien_nhan", "trang_thai": now_h1, "tab_hien": False, "dang_thay": [f"{m6}@2"]}])[0]
        self.assertEqual(hidden["muc"], [])

    def test_chat_js_loads_conversation_before_receipt(self):
        chat = (HERE / "static" / "chat.js").read_text(encoding="utf-8")
        self.assertIn("ChatCore.windowReceipts(state, seen, document.visibilityState === \"visible\", pending, otherViews)", chat)
        self.assertIn("api(`${BASE}/trang_thai?hoi_thoai=${encodeURIComponent(id)}`", chat)
        self.assertNotIn("otherReceipts", chat)


if __name__ == "__main__":
    unittest.main()
