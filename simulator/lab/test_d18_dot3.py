"""Hồi quy bốn lỗi chặn của D18 đợt 3 tại `e056c09` (evaluation/messaging/d18-e056c09/README.md).

Mỗi ca đi qua luồng sử dụng bình thường: máy chủ HTTP thật trên kho tạm, cửa sổ nhắn tin được thay bằng đúng các hàm
thuần `static/chat-core.js` mà `chat.js` gọi (chạy bằng Node qua `d18_dot3_run.js`), trên chính phản hồi máy chủ trả.

1. Chuyển tiếp: ô quyền giữ mặc định lấy quyền nguồn tại giao dịch ghi bản sao, kể cả khi nguồn đổi lúc hộp đang mở;
   ô người dùng đã chỉnh giữ đúng lựa chọn chủ động.
2. Quyền Safeguard của tin sắp gửi đi theo bản nháp từng hội thoại: đổi ở hội thoại này không đổi bản nháp kia.
3. Inspector: hàng chuyển tiếp ghi quyền hiện hành (bản sao đã thu hồi thì không phần nào được giao), lịch sử quyền và
   lịch sử thực nhận/xử lý theo lượt riêng; giữ nguyên sau khi mở lại SQLite.
4. Biên nhận: danh sách hội thoại (chỉ mã và bản) không sinh "đã nhận"; chỉ khi đã tải hội thoại đó mới báo, đúng bản
   đã tải; "đã xem" chỉ từ bong bóng đang hiện trong hội thoại đang mở.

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
    """Chạy các bước của cửa sổ nhắn tin bằng chat-core.js thật; trả kết quả từng bước."""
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
        """Sỏi gửi chữ + DOCX + PNG ở hội thoại 1 (chặn riêng DOCX), như biên bản D18."""
        sent = self.ok(f"{self.b}/gui", {"ma_yeu_cau": "g1", "hoi_thoai": H1, "noi_dung": TEXT,
                                         "tep": [b64("bien-ban-hu-cau.docx"), b64("hoa-don-hu-cau.png")],
                                         "quyen": {"c1": True, "f1": False, "f2": True}})
        self.tick()
        return sent["tin"]


class ForwardDefaultAtSend(Base):
    def test_kept_default_follows_source_revoked_while_dialog_open(self):
        tin = self.source()
        opened = self.state(self.a, H1)
        steps = window([{"op": "mo_hop", "trang_thai": opened, "tin": tin}, {"op": "chon_phan", "phan": ["f2"]},
                        {"op": "gui_hop", "den": H2}])
        self.assertEqual(steps[1][2], {"ma": "f2", "chon": True, "doc": True, "chu_dong": False})   # hộp hiện "được"
        body = steps[2]
        self.assertNotIn("quyen", body)                     # mặc định không gửi như ghi đè
        self.assertEqual(self.safeguard(tin, "f2"), 200)
        self.ok(f"{self.b}/quyen", {"ma_yeu_cau": "q1", "tin": tin, "doc_duoc": False, "phan": "f2"})   # Sỏi thu quyền ảnh
        self.assertEqual(self.safeguard(tin, "f2"), 403)
        made = self.ok(f"{self.a}/chuyen_tiep", {"ma_yeu_cau": "ct1", **body})   # Mây bấm gửi, không chỉnh ô quyền
        self.assertEqual((made["phan"], made["quyen_chon"]), ({"f2": False}, {"f2": "theo_nguon"}))
        self.assertEqual(self.safeguard(made["tin"], "f2"), 403)   # e056c09: 200 qua bản sao
        self.assertEqual(self.safeguard(tin, "f2"), 403)
        # gửi lặp cùng mã yêu cầu sau khi nguồn cấp lại quyền: đúng kết quả cũ, không tính lại
        self.ok(f"{self.b}/quyen", {"ma_yeu_cau": "q2", "tin": tin, "doc_duoc": True, "phan": "f2"})
        again = self.ok(f"{self.a}/chuyen_tiep", {"ma_yeu_cau": "ct1", **body})
        self.assertEqual((again["tin"], again["phan"]), (made["tin"], {"f2": False}))

    def test_dialog_shows_new_default_and_keeps_active_choice(self):
        tin = self.source()
        opened = self.state(self.a, H1)
        first = window([{"op": "mo_hop", "trang_thai": opened, "tin": tin}, {"op": "bam_quyen", "ma": "f1"}])
        self.assertEqual([(c["ma"], c["doc"], c["chu_dong"]) for c in first[1]],
                         [("c1", True, False), ("f1", True, True), ("f2", True, False)])   # chủ động cho đọc DOCX
        self.ok(f"{self.b}/quyen", {"ma_yeu_cau": "q1", "tin": tin, "doc_duoc": False, "phan": "f2"})
        self.ok(f"{self.b}/quyen", {"ma_yeu_cau": "q2", "tin": tin, "doc_duoc": False, "phan": "c1"})
        later = self.state(self.a, H1)
        steps = window([{"op": "mo_hop", "trang_thai": opened, "tin": tin}, {"op": "bam_quyen", "ma": "f1"},
                        {"op": "lam_moi_hop", "trang_thai": later}, {"op": "gui_hop", "den": H2}])
        self.assertTrue(steps[2]["doi"])
        self.assertEqual([(c["ma"], c["doc"], c["chu_dong"]) for c in steps[2]["o"]],
                         [("c1", False, False), ("f1", True, True), ("f2", False, False)])
        self.assertEqual(steps[3]["quyen"], {"f1": True})
        made = self.ok(f"{self.a}/chuyen_tiep", {"ma_yeu_cau": "ct1", **steps[3]})
        self.assertEqual(made["phan"], {"c1": False, "f1": True, "f2": False})
        self.assertEqual(made["quyen_chon"], {"c1": "theo_nguon", "f1": "chu_dong", "f2": "theo_nguon"})
        self.assertEqual((self.safeguard(made["tin"], "f1"), self.safeguard(tin, "f1")), (200, 403))
        self.assertEqual(self.safeguard(made["tin"], "f2"), 403)
        # lựa chọn chủ động bằng đúng giá trị nguồn vẫn được giữ khi nguồn đổi sau đó (không bị thay bằng mặc định)
        explicit = self.ok(f"{self.a}/chuyen_tiep", {"ma_yeu_cau": "ct2", "tin": tin, "den": H2, "phan": ["c1"],
                                                      "quyen": {"c1": False}, "ban": 1})
        self.assertEqual(explicit["quyen_chon"], {"c1": "chu_dong"})
        status, refused = self.call(f"{self.a}/chuyen_tiep", {"ma_yeu_cau": "ct3", "tin": tin, "den": H2, "phan": ["c1"],
                                                              "quyen": {"c1": "có"}, "ban": 1})
        self.assertEqual((status, refused["loi"]), (400, "quyen_khong_hop_le"))


class DraftPermissionPerConversation(Base):
    def test_text_permission_stays_with_its_draft(self):
        self.tick(1)
        steps = window([
            {"op": "doi_hoi_thoai", "den": H2, "chu_dang_soan": ""},
            {"op": "dat_quyen_chu", "gia_tri": False},                               # bản nháp gửi Bút: 🔒 chữ
            {"op": "doi_hoi_thoai", "den": H1, "chu_dang_soan": "Bản nháp riêng Mây và Bút"},
            {"op": "dat_quyen_chu", "gia_tri": True},                                # ở Sỏi: cho đọc chữ
            {"op": "gui_tin"},
            {"op": "doi_hoi_thoai", "den": H2, "chu_dang_soan": ""},
            {"op": "gui_tin"},
        ], first=H1)
        # quay lại Bút: chữ và quyền của chính bản nháp đó (e056c09: nút thành "🛡 Safeguard đọc")
        self.assertEqual(steps[5], {"chu": "Bản nháp riêng Mây và Bút", "share": {"chu": False, "tep": True}})
        self.assertEqual(steps[4], {"quyen": {"c1": True}, "hoi_thoai": H1})
        self.assertEqual(steps[6], {"quyen": {"c1": False}, "hoi_thoai": H2})
        sent = self.ok(f"{self.a}/gui", {"ma_yeu_cau": "g1", "noi_dung": "Bản nháp riêng Mây và Bút", **steps[6]})
        self.tick()
        delivered = [t["su_kien"] for t in self.ok(f"{self.insp}/dau_vao")["luot"]
                     if t["su_kien"] and t["su_kien"].get("tin") == sent["tin"] and t["su_kien"]["loai"] == "tin"]
        self.assertTrue(delivered)
        self.assertTrue(all("an_noi_dung" in e and "Bản nháp" not in json.dumps(e, ensure_ascii=False) for e in delivered))
        # chiều ngược lại: chặn ở Sỏi không làm bản nháp Bút đang cho đọc bị chặn
        back = window([{"op": "doi_hoi_thoai", "den": H1}, {"op": "dat_quyen_chu", "gia_tri": False},
                       {"op": "doi_hoi_thoai", "den": H2}, {"op": "gui_tin"}], first=H2)
        self.assertEqual(back[3], {"quyen": {"c1": True}, "hoi_thoai": H2})

    def test_chat_js_uses_the_per_conversation_draft(self):
        chat = (HERE / "static" / "chat.js").read_text(encoding="utf-8")
        self.assertIn("ChatCore.switchDraft(drafts, conv || state.hoi_thoai, id, { text: text.value, replyTo, tray, share })", chat)
        self.assertIn("Object.assign(share, next.share)", chat)


class InspectorAfterWithdraw(Base):
    def test_forward_row_shows_current_permission_and_history(self):
        tin = self.source()
        made = self.ok(f"{self.a}/chuyen_tiep", {"ma_yeu_cau": "ct1", "tin": tin, "den": H2, "phan": ["c1", "f1"],
                                                  "quyen": {"c1": False, "f1": True}, "ban": 1})
        copy_tin = made["tin"]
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
                self.assertNotIn("ban_sao", allowed)                                # e056c09: "f1 được"
                self.assertEqual(allowed["co_quyen_luu_truoc_thu_hoi"], {"c1": False, "f1": True})
                self.assertEqual([q["doc_duoc"] for q in allowed["lich_su"]["c1"]], [False])
                # hàng phần và hàng quan hệ cùng nói một điều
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
        # Mây mở thẳng hội thoại với Bút: phản hồi chỉ có mã/bản của m6, m7 trong danh sách
        open_h2 = self.state(self.a, H2)
        item = next(c for c in open_h2["cac_hoi_thoai"] if c["id"] == H1)
        self.assertEqual(item["can_bao_nhan"], [{"tin": m6, "ban": 1}, {"tin": m7, "ban": 1}])
        self.assertNotIn("Số tài khoản của anh", json.dumps(open_h2, ensure_ascii=False))
        plan = window([{"op": "bien_nhan", "trang_thai": open_h2, "tab_hien": True}])[0]
        self.assertEqual((plan["can_tai"], plan["muc"]), ([H1], []))            # e056c09: báo "nhan" m6@1, m7@1
        # Sỏi sửa m6 trước khi cửa sổ Mây tải hội thoại 1: báo đúng bản đã tải (2), không báo bản 1 trong danh sách cũ
        self.ok(f"{self.b}/sua", {"ma_yeu_cau": "s6", "tin": m6, "noi_dung": "Số tài khoản của anh là 9988 7766 56"})
        loaded = self.state(self.a, H1)                                           # loadOthers
        self.assertIn("9988 7766 56", json.dumps(loaded["tin"], ensure_ascii=False))
        plan = window([{"op": "bien_nhan", "trang_thai": open_h2, "tab_hien": True, "da_tai": {H1: loaded["tin"]}}])[0]
        self.assertEqual(plan["muc"], [{"tin": m6, "ban": 2, "muc": "nhan"}, {"tin": m7, "ban": 1, "muc": "nhan"}])
        self.ok(f"{self.a}/bien_nhan", {"muc": plan["muc"], "tab": "tab-d18", "hien_thi": "visible", "tieu_diem": True})
        self.tick(1)
        views = {m["tin"]: m["bien_nhan"] for m in self.state(self.b)["tin"]}
        self.assertTrue(views[m7].get("nhan"))
        self.assertIsNone(views[m7].get("doc"))                                   # chưa xem: chưa mở hội thoại 1
        self.assertIsNone(views[m6].get("doc"))
        # chuyển về Sỏi, bong bóng hiện: lúc đó mới "đã xem"
        now_h1 = self.state(self.a, H1)
        plan = window([{"op": "bien_nhan", "trang_thai": now_h1, "tab_hien": True, "dang_thay": [f"{m6}@2", f"{m7}@1"]}])[0]
        self.assertEqual(plan["muc"], [{"tin": m6, "ban": 2, "muc": "doc"}, {"tin": m7, "ban": 1, "muc": "doc"}])
        # tab ẩn hay bong bóng chưa vào vùng nhìn thì không có "đã xem"
        hidden = window([{"op": "bien_nhan", "trang_thai": now_h1, "tab_hien": False, "dang_thay": [f"{m6}@2"]}])[0]
        self.assertEqual(hidden["muc"], [])

    def test_chat_js_loads_conversation_before_receipt(self):
        chat = (HERE / "static" / "chat.js").read_text(encoding="utf-8")
        self.assertIn("ChatCore.windowReceipts(state, seen, document.visibilityState === \"visible\", pending, otherViews)", chat)
        self.assertIn("api(`${BASE}/trang_thai?hoi_thoai=${encodeURIComponent(id)}`", chat)
        self.assertNotIn("otherReceipts", chat)


if __name__ == "__main__":
    unittest.main()
