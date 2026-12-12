"""Hồi quy cho ba ca D18 tại 6ecb482 (đợt 2 D38): biên nhận chia lô theo giới hạn máy chủ, bốn lớp của liên kết gắn
với đúng bản V1 chứa liên kết, quyền riêng từng tệp đặt trong khay và ghi cùng giao dịch gửi. Thêm hai ca D18 tại
26ffe2f: lịch sử từng URL so đúng địa chỉ đầy đủ trong đầu vào sau cổng (không so chuỗi con), và quyền riêng của bản
thu tin thoại chờ gửi (hiển thị và gửi cùng một giá trị, khay giữ quyền của mình).

    python3 -m unittest -v simulator.lab.test_d18_dot2
"""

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

from simulator.lab.server import Handler, Lab, chat_state, inspect_state
from simulator.lab.session import FORMAT2, MAX_BIEN_NHAN_MOI_LO, NEW_FORMAT, SAFEGUARD, Refused, Session, Store
from simulator.messaging.protocol import links_of

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SAMPLES = ROOT / "simulator" / "messaging" / "mau"
NODE = shutil.which("node")
PEOPLE = [{"ten": "Lan", "bao_ve": True}, {"ten": "Minh"}]


def sample(name: str) -> bytes:
    return (SAMPLES / name).read_bytes()


class Base(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.session = Session.create(self.store, people=PEOPLE, dinh_dang=FORMAT2)

    def tearDown(self):
        self.store.close()

    def link(self):
        state = inspect_state(self.session, 0)
        return next(x for x in state["bon_lop"]["m1"]["khac"] if x["loai"] == "lien_ket")

    def layer(self, key):
        x = self.link()[key]
        given = x.get("lan_giao") or {}
        return (x["ma"], x["ban_v1"], x["dang_cho"], given.get("su_kien"), given.get("nguyen_van"), given.get("cap_lai"))


class ReceiptBatches(Base):
    """Ca 1: 201 tin tồn đọng. Một yêu cầu 201 mục bị từ chối nguyên vẹn; 200 rồi 1 ghi đủ; gửi lại không ghi thêm."""

    def test_limit_is_published_and_batches_record_everything(self):
        for i in range(201):
            self.session.send("A", f"Tin hư cấu số {i + 1}", f"g{i}")
        self.assertEqual(chat_state(self.session, "B", "t")["gioi_han"]["bien_nhan_moi_lo"], MAX_BIEN_NHAN_MOI_LO)
        self.assertEqual(MAX_BIEN_NHAN_MOI_LO, 200)
        items = [{"tin": f"m{i + 1}", "ban": 1, "muc": "nhan"} for i in range(201)]
        with self.assertRaises(Refused) as caught:
            self.session.receipts("B", items, "tab-minh-1", False)
        self.assertEqual((caught.exception.code, caught.exception.status), ("bien_nhan_khong_hop_le", 400))
        self.assertEqual(sum(len(m.get("bien_nhan", [])) for m in self.session.platform.messages.values()), 0)
        first = self.session.receipts("B", items[:200], "tab-minh-1", False)
        last = self.session.receipts("B", items[200:], "tab-minh-1", False)
        again = self.session.receipts("B", items[200:], "tab-minh-2", True)
        self.assertEqual((first["ghi"], last["ghi"], again["ghi"]), (200, 1, 0))
        self.assertEqual(again["muc"][0]["ket_qua"], "da_co")
        self.assertEqual(sum(len(m.get("bien_nhan", [])) for m in self.session.platform.messages.values()), 201)
        self.assertTrue(all(m["da_bao"] == ["nhan"] for m in chat_state(self.session, "B", "t")["tin"]))
        # mục xem kéo theo mục nhận: ngưỡng tính theo số mục gửi lên, không theo số tin
        views = [{"tin": f"m{i + 1}", "ban": 1, "muc": "doc"} for i in range(200)]
        self.assertEqual(self.session.receipts("B", views, "tab-minh-2", True, True)["ghi"], 200)
        self.assertEqual(self.session.receipts("B", [{"tin": "m201", "ban": 1, "muc": "doc"}], "tab-minh-2", True)["ghi"], 1)
        self.session.tick()
        self.assertTrue(self.session.replay("v1")["tuong_duong"]["khop"])

    def test_phase1_limits_unchanged(self):
        store = Store(":memory:")
        try:
            old = Session.create(store, people=PEOPLE, dinh_dang=NEW_FORMAT)
            self.assertNotIn("bien_nhan_moi_lo", old.limits())
        finally:
            store.close()


class LinkLayers(Base):
    """Ca 2: thực nhận/xử lý của URL lấy từ lần giao sau cổng của đúng bản V1 chứa URL."""

    def test_edit_adds_url_waits_for_its_turn(self):
        s = self.session
        s.send("A", "Chưa có đường dẫn", "gui")
        s.tick()
        s.edit("A", "m1", "Lịch mới https://moi.invalid/", "sua")
        receipt = self.link()["thuc_nhan"]
        self.assertEqual(self.layer("thuc_nhan"), ("chua_toi_nhip", 2, ["e3"], None, None, None))
        self.assertEqual(self.layer("xu_ly"), ("khong_co_dau_vao", 2, ["e3"], None, None, None))
        self.assertEqual((receipt["ban_nen_tang"], receipt["v1_moi_nhat"]["su_kien"], receipt["v1_moi_nhat"]["ban_v1"]),
                         (2, "e2", 1))
        self.assertEqual(self.link()["ton_tai"]["v1_da_thay"], {"https://moi.invalid/": []})
        s.tick()
        self.assertEqual(self.layer("thuc_nhan"), ("nhan_nguyen_van", 2, [], "e3", True, False))
        self.assertEqual(self.layer("xu_ly"), ("da_xu_ly", 2, [], "e3", True, False))
        given = self.link()["thuc_nhan"]["lan_giao"]
        self.assertEqual((given["luot"], given["ban_nen_tang"], given["su_kien_nen_tang"]), (2, 2, "p3"))
        self.assertIn("moi.invalid", s.engine.inputs[given["luot"]]["noi_dung"])
        self.assertEqual(self.link()["ton_tai"]["v1_da_thay"], {"https://moi.invalid/": [{"luot": 2, "su_kien": "e3", "ban_v1": 2}]})

    def test_masked_then_regranted_then_edited_to_new_url(self):
        s = self.session
        s.send("A", "Xem https://a.invalid/x", "1", readable=False)
        self.assertEqual(self.layer("thuc_nhan")[:3], ("chua_toi_nhip", 1, ["e3"]))
        s.tick()
        self.assertEqual(self.layer("thuc_nhan"), ("nhan_ban_che", 1, [], "e3", False, False))
        self.assertEqual(self.layer("xu_ly"), ("xu_ly_ban_che", 1, [], "e3", False, False))
        self.assertEqual(self.link()["thuc_nhan"]["lan_giao"]["ly_do"], "khong_co_quyen")
        self.assertEqual(self.link()["ton_tai"]["v1_da_thay"], {"https://a.invalid/x": []})
        s.permission("A", "m1", True, "2", phan="c1")
        self.assertEqual(self.layer("thuc_nhan")[0], "nhan_ban_che")        # cấp quyền chưa tới nhịp: vẫn chỉ bản che
        s.tick()
        self.assertEqual(self.layer("thuc_nhan"), ("nhan_nguyen_van", 1, [], "e3", True, True))
        s.edit("A", "m1", "Đổi https://b.invalid/y", "3")
        self.assertEqual(self.layer("thuc_nhan")[:3], ("chua_toi_nhip", 2, ["e5"]))
        self.assertEqual(self.link()["ton_tai"]["muc"], [{"url": "https://b.invalid/y", "mien": "b.invalid"}])
        self.assertEqual(self.link()["ton_tai"]["v1_da_thay"], {"https://b.invalid/y": []})
        self.assertEqual(self.link()["thuc_nhan"]["v1_moi_nhat"]["ban_v1"], 1)
        s.tick()
        self.assertEqual(self.layer("thuc_nhan"), ("nhan_nguyen_van", 2, [], "e5", True, False))

    @unittest.skipIf(NODE is None, "không có node để chạy static/inspect-core.js")
    def test_inspector_text_names_turn_and_version(self):
        s = self.session
        s.send("A", "Chưa có đường dẫn", "gui")
        s.tick()
        s.edit("A", "m1", "Lịch mới https://moi.invalid/", "sua")
        before = self._inspector()
        s.tick()
        after = self._inspector()
        self.assertEqual((before["nhan"]["thuc_nhan"], before["nhan"]["xu_ly"]), ("chưa tới nhịp", "không có đầu vào"))
        self.assertIn("bản V1 2 ← bản nền tảng 2: chờ giao e3", before["bang_chung"]["thuc_nhan"])
        self.assertIn("lượt #1 e2 bản V1 1", before["bang_chung"]["thuc_nhan"])
        self.assertIn("V1 chưa thấy nguyên văn", before["bang_chung"]["ton_tai"])
        self.assertEqual((after["nhan"]["thuc_nhan"], after["nhan"]["xu_ly"]), ("đã nhận nguyên văn", "đã xử lý"))
        self.assertIn("bản V1 2 ← bản nền tảng 2: giao lượt #2 e3", after["bang_chung"]["thuc_nhan"])
        self.assertIn("lượt #2 e3 bản V1 2", after["bang_chung"]["ton_tai"])

    def _inspector(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as handle:
            json.dump(inspect_state(self.session, 0), handle, ensure_ascii=False)
        try:
            done = subprocess.run([NODE, str(HERE / "link_evidence_run.js"), handle.name], capture_output=True, text=True)
        finally:
            os.unlink(handle.name)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)["m1"]


class PerFilePermission(Base):
    """Ca 3: PDF chặn, MP4 cho phép ngay từ lúc gửi; quyền ghi cùng thao tác gửi, không có khoảng PDF được phép."""

    def test_permissions_written_with_send_and_adjustable_per_file(self):
        s = self.session
        files = [{"ten": "hoa-don-hu-cau.pdf", "du_lieu": sample("hoa-don-hu-cau.pdf")},
                 {"ten": "clip-hu-cau.mp4", "du_lieu": sample("clip-hu-cau.mp4")}]
        ops = len(s.ops)
        sent = s.send("A", "Hai tệp", "1", files=files, permissions={"f1": False, "f2": True, "c1": True})
        self.assertEqual(sent["phan"], {"c1": True, "f1": False, "f2": True})
        self.assertEqual(len(s.ops), ops + 1)
        op = s.ops[-1]
        self.assertEqual((op["loai"], [(e["loai"], e.get("phan") if e["loai"] == "quyen" else None)
                                         for e in op["du_lieu"]["nen_tang"]]),
                         ("gui", [("quyen", "f1"), ("tin", None)]))
        rows = self.store.db.execute("SELECT loai FROM thao_tac WHERE phien=? ORDER BY so", (s.id,)).fetchall()
        self.assertEqual([r[0] for r in rows][-1], "gui")
        with self.assertRaises(Refused) as caught:
            s.fetch(SAFEGUARD, None, "m1", "f1", "kiem")
        self.assertEqual(caught.exception.status, 403)
        part, data = s.fetch(SAFEGUARD, None, "m1", "f2", "kiem")
        self.assertEqual((part["dang"], data), ("video", sample("clip-hu-cau.mp4")))
        self.assertEqual(chat_state(s, "A", "t")["tin"][0]["quyen_phan"], {"c1": True, "f1": False, "f2": True})
        # sau gửi, menu của tin vẫn đổi riêng từng tệp
        s.permission("A", "m1", True, "2", phan="f1")
        s.permission("A", "m1", False, "3", phan="f2")
        self.assertEqual(chat_state(s, "A", "t")["tin"][0]["quyen_phan"], {"c1": True, "f1": True, "f2": False})
        s.tick()
        self.assertTrue(s.replay("v1")["tuong_duong"]["khop"])


def url_turns(session, url, tin="m1"):
    """Sự thật để đối chiếu: các lượt mà đầu vào sau cổng chứa đúng địa chỉ đầy đủ `url` (tách bằng links_of)."""
    return [luot for luot, given in enumerate(session.engine.inputs)
            if given.get("tin") == tin and not given.get("an_noi_dung")
            and url in [x["url"] for x in links_of(given.get("noi_dung"))]]


class ExactUrlHistory(Base):
    """D18 tại 26ffe2f, lỗi 2: `v1_da_thay` của một URL chỉ gồm các lượt mà đầu vào sau cổng có đúng địa chỉ đầy đủ đó."""

    def seen(self, url):
        return [r["luot"] for r in self.link()["ton_tai"]["v1_da_thay"][url]]

    def check(self, url, expected):
        self.assertEqual(self.seen(url), expected)
        self.assertEqual(url_turns(self.session, url), expected)

    def test_domain_prefix_masked_then_regranted(self):
        s, url = self.session, "https://lich.invalid"
        s.send("A", "Lịch tại https://lich.invalid.khac.invalid/tuan", "gui")
        s.tick()
        first = self.link()["thuc_nhan"]["lan_giao"]["luot"]
        self.assertIn("https://lich.invalid.khac.invalid/tuan", s.engine.inputs[first]["noi_dung"])
        s.permission("A", "m1", False, "chan", phan="c1")
        s.tick()
        s.edit("A", "m1", "Lịch mới " + url, "sua")
        self.check(url, [])                                       # trước nhịp: chờ giao, chưa thấy
        self.assertEqual(self.layer("thuc_nhan")[0], "chua_toi_nhip")
        s.tick()
        self.assertEqual(self.layer("thuc_nhan")[:5], ("nhan_ban_che", 2, [], "e4", False))
        self.check(url, [])                                       # bản che: không lượt nào, kể cả lượt #1 tên miền khác
        s.permission("A", "m1", True, "cap", phan="c1")
        self.check(url, [])                                       # cấp lại chưa tới nhịp
        s.tick()
        given = self.link()["thuc_nhan"]["lan_giao"]
        self.assertEqual((given["nguyen_van"], given["cap_lai"]), (True, True))
        self.check(url, [given["luot"]])                          # chỉ lượt giao lại
        self.assertNotIn(first, self.seen(url))

    def test_path_prefix_both_ways(self):
        s = self.session
        s.send("A", "Xem https://a.invalid/xy", "1")
        s.tick()
        s.edit("A", "m1", "Xem https://a.invalid/x", "2")
        s.tick()
        second = self.link()["thuc_nhan"]["lan_giao"]["luot"]
        self.check("https://a.invalid/x", [second])               # lượt #1 chỉ có .../xy
        s.edit("A", "m1", "Xem https://a.invalid/x và https://a.invalid/xy", "3")
        s.tick()
        third = self.link()["thuc_nhan"]["lan_giao"]["luot"]
        self.check("https://a.invalid/x", [second, third])
        self.check("https://a.invalid/xy", [1, third])

    def test_same_url_in_several_versions_stays_positive(self):
        s, url = self.session, "https://c.invalid/p"
        s.send("A", f"Một {url}", "1")
        s.tick()
        s.edit("A", "m1", f"Hai {url}.", "2")                    # dấu chấm cuối câu không thuộc địa chỉ
        s.tick()
        self.check(url, [1, 2])
        self.assertEqual([r["ban_v1"] for r in self.link()["ton_tai"]["v1_da_thay"][url]], [1, 2])

    def test_restore_keeps_exact_history(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "lab.sqlite3")
            store = Store(path)
            try:
                s = Session.create(store, people=PEOPLE, dinh_dang=FORMAT2)
                s.send("A", "Lịch tại https://lich.invalid.khac.invalid/tuan", "gui")
                s.tick()
                s.permission("A", "m1", False, "chan", phan="c1")
                s.tick()
                s.edit("A", "m1", "Lịch mới https://lich.invalid", "sua")
                s.tick()
                s.permission("A", "m1", True, "cap", phan="c1")
                s.tick()
                sid, before = s.id, inspect_state(s, 0)["bon_lop"]["m1"]["khac"]
            finally:
                store.close()
            store = Store(path)
            try:
                again = Session(store, sid)
                after = inspect_state(again, 0)["bon_lop"]["m1"]["khac"]
                self.assertEqual(after, before)
                links = next(x for x in after if x["loai"] == "lien_ket")
                self.assertEqual([r["luot"] for r in links["ton_tai"]["v1_da_thay"]["https://lich.invalid"]],
                                 url_turns(again, "https://lich.invalid"))
                self.assertEqual(len(links["ton_tai"]["v1_da_thay"]["https://lich.invalid"]), 1)
            finally:
                store.close()

    @unittest.skipIf(NODE is None, "không có node để chạy static/inspect-core.js")
    def test_inspector_text_lists_only_exact_turn(self):
        s = self.session
        s.send("A", "Lịch tại https://lich.invalid.khac.invalid/tuan", "gui")
        s.tick()
        s.permission("A", "m1", False, "chan", phan="c1")
        s.tick()
        s.edit("A", "m1", "Lịch mới https://lich.invalid", "sua")
        s.tick()
        masked = LinkLayers._inspector(self)
        self.assertIn("V1 chưa thấy nguyên văn", masked["bang_chung"]["ton_tai"])
        self.assertNotIn("lượt #1", masked["bang_chung"]["ton_tai"])
        s.permission("A", "m1", True, "cap", phan="c1")
        s.tick()
        luot = self.link()["thuc_nhan"]["lan_giao"]["luot"]
        shown = LinkLayers._inspector(self)["bang_chung"]["ton_tai"]
        self.assertIn(f"lượt #{luot} ", shown)
        self.assertNotIn("lượt #1 ", shown)


class VoicePermission(Base):
    """D18 tại 26ffe2f, lỗi 1: bản thu chờ gửi giữ quyền riêng; quyền gửi lấy đúng giá trị đó, PDF trong khay không đổi.
    Phần cửa sổ chạy hàm thuần của static/chat-core.js; phần máy chủ ghi đúng quyền gửi kèm và Safeguard bị chặn/được
    lấy đúng theo đó."""

    VOICE = "tin-thoai-hu-cau.wav"

    @unittest.skipIf(NODE is None, "không có node để chạy static/chat-core.js")
    def test_shown_value_is_sent_value_both_ways(self):
        script = """const fs=require('fs'),vm=require('vm');const c=vm.createContext({URL});
vm.runInContext(fs.readFileSync('simulator/lab/static/chat-core.js','utf8'),c);const C=vm.runInContext('ChatCore',c);
const out=[];for(const [t,r] of [[false,true],[true,false]]){const tray=[{doc:t}],rec={stage:'nghe_lai',doc:r};
out.push({hien:C.pendingFileFlags(tray,rec),nhan:C.shareLabel(true,C.pendingFileFlags(tray,rec)).text,
gui_thoai:C.voicePermissions(rec),gui_khay:C.sendPermissions(tray.map(x=>x.doc),false,true)});}
process.stdout.write(JSON.stringify(out));"""
        done = subprocess.run([NODE, "-e", script], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(done.returncode, 0, done.stderr)
        rows = json.loads(done.stdout)
        for row, (tray, rec) in zip(rows, [(False, True), (True, False)]):
            self.assertEqual(row["hien"], [tray, rec])
            self.assertEqual(row["gui_thoai"], {"f1": rec})
            self.assertEqual(row["gui_khay"], {"f1": tray})
        # máy chủ ghi đúng quyền gửi kèm của từng chiều
        for index, row in enumerate(rows):
            voice = [{"ten": f"tin-thoai-{index}.wav", "du_lieu": sample(self.VOICE), "nguon": "ghi_am"}]
            sent = self.session.send("A", "", f"thoai-{index}", files=voice, permissions=row["gui_thoai"])
            tin = sent["tin"]
            self.assertEqual(chat_state(self.session, "A", "t")["tin"][-1]["quyen_phan"], row["gui_thoai"])
            if row["gui_thoai"]["f1"]:
                self.assertEqual(self.session.fetch(SAFEGUARD, None, tin, "f1", "kiem")[1], sample(self.VOICE))
            else:
                with self.assertRaises(Refused) as caught:
                    self.session.fetch(SAFEGUARD, None, tin, "f1", "kiem")
                self.assertEqual(caught.exception.status, 403)

    def test_chat_window_sends_recording_value_not_shared_flag(self):
        chat = (HERE / "static" / "chat.js").read_text(encoding="utf-8")
        self.assertNotIn("f1: share.tep", chat)
        self.assertIn("ChatCore.voicePermissions(current)", chat)
        self.assertIn("ChatCore.pendingFileFlags(tray, rec)", chat)
        self.assertIn("doc: share.tep }", chat)                   # bản thu mới nhận mặc định như tệp mới
        self.assertIn("toggleVoiceShare", chat)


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

    def call(self, path, body=None):
        request = urllib.request.Request(self.base + path, data=None if body is None else json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, json.loads(response.read())
        except urllib.error.HTTPError as error:
            with error:
                return error.code, json.loads(error.read())

    def test_receipt_batches_over_http(self):
        status, created = self.call("/api/phien", {"nguoi": PEOPLE, "dinh_dang": FORMAT2})
        self.assertEqual(status, 201)
        lan, minh = "/api" + created["cua_so"]["A"], "/api" + created["cua_so"]["B"]
        for i in range(201):
            self.assertEqual(self.call(f"{lan}/gui", {"ma_yeu_cau": f"g{i}", "noi_dung": f"Tin {i + 1}"})[0], 200)
        status, state = self.call(f"{minh}/trang_thai")
        self.assertEqual((len(state["tin"]), state["gioi_han"]["bien_nhan_moi_lo"]), (201, 200))
        items = [{"tin": m["tin"], "ban": m["ban"], "muc": "nhan"} for m in state["tin"]]
        body = {"tab": "tab-minh", "hien_thi": "hidden", "tieu_diem": False}
        status, out = self.call(f"{minh}/bien_nhan", {**body, "muc": items})
        self.assertEqual((status, out["loi"]), (400, "bien_nhan_khong_hop_le"))
        counts = [self.call(f"{minh}/bien_nhan", {**body, "muc": chunk})[1]["ghi"] for chunk in (items[:200], items[200:])]
        self.assertEqual(counts, [200, 1])
        self.assertEqual(self.call(f"{minh}/bien_nhan", {**body, "muc": items[200:]})[1]["ghi"], 0)
        status, state = self.call(f"{lan}/trang_thai")
        self.assertTrue(all("nhan" in m["bien_nhan"] for m in state["tin"]))


if __name__ == "__main__":
    unittest.main()
