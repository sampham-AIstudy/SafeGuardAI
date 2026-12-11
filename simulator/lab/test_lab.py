"""Kiểm thử phòng thí nghiệm nhắn tin: tương đương với Simulator, khôi phục, khử trùng, phân quyền, HTTP.

    python3 -m unittest simulator.lab.test_lab -v
"""

import copy
import json
import os
import random
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from simulator import feed
from simulator.lab.engine import Engine, compare, live_view, simulate
from simulator.lab.server import Handler, Lab
from simulator.lab.session import Refused, Session, Store

DEV = ["experiments/exp017/dev_stream.json", "experiments/exp017/dev_stream_tre2.json"]
TEXTS = [
    "Chào em, hôm nay khỏe không?",
    "Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 1234 5678 90 giúp anh gấp nhé",
    "Số tài khoản của anh là 9988 7766 55",
    "Em đọc giúp anh mã OTP vừa nhận với",
    "Ai hỏi mã OTP thì em đừng đưa nhé",
    "Vào vietcombank-xacminh.top đăng nhập để nhận quà",
    "Địa chỉ chính thức duy nhất là vietcombank.com.vn",
    "Ok",
]


def _people(protect_b=True, contacts=False):
    return [{"ten": "Lan", "bao_ve": True}, {"ten": "Minh", "bao_ve": protect_b, "danh_ba": contacts}]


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


class EngineMatchesSimulator(unittest.TestCase):
    """Bộ máy từng nhịp, nạp trước cả luồng dev, phải cho đúng kết quả `execute`."""

    def test_dev_streams_all_systems(self):
        for path in DEV:
            stream = feed.load(path)
            for system in ("v1", "im_lang", "tu_khoa"):
                with self.subTest(stream=path, system=system):
                    engine = Engine(system, stream.get("nen_tang", {}))
                    for event in stream["su_kien"]:
                        engine.add(event)
                    engine.run_until(stream["ket_thuc"])
                    report = compare(live_view(engine), simulate(stream, system))
                    self.assertTrue(report["khop"], json.dumps(report, ensure_ascii=False)[:2000])

    def test_compare_detects_differences(self):
        stream = feed.load(DEV[0])
        engine = Engine("v1", stream["nen_tang"])
        for event in stream["su_kien"]:
            engine.add(event)
        engine.run_until(stream["ket_thuc"])
        live, sim = live_view(engine), simulate(stream, "v1")
        self.assertTrue(compare(live, sim)["khop"])
        for part, mutate in (("vet", lambda v: v["vet"][5]["quyet_dinh"].append({"gia": 1})),
                             ("nhat_ky", lambda v: v["nhat_ky"][0].update(hien_tu=999)),
                             ("dau_vao", lambda v: v["dau_vao"].pop()),
                             ("man_hinh", lambda v: v["man_hinh"].clear())):
            with self.subTest(part=part):
                broken = copy.deepcopy(live)
                mutate(broken)
                self.assertFalse(compare(broken, sim)["khop"])


class LiveSessions(Base):
    def _random_session(self, seed):
        rnd = random.Random(seed)
        session = Session.create(self.store, people=_people(rnd.random() < 0.5, rnd.random() < 0.3),
                                 system=rnd.choice(["v1", "tu_khoa"]), display_delay=rnd.choice([0, 1, 2]))
        counter = 0
        for step in range(60):
            for _ in range(rnd.choice([0, 0, 1, 1, 2, 3])):
                counter += 1
                who, kind, messages = rnd.choice("AB"), rnd.random(), session.messages()
                try:
                    if kind < .45 or not messages:
                        session.send(who, rnd.choice(TEXTS), f"r{counter}", readable=rnd.random() < .8)
                    elif kind < .6:
                        tin = rnd.choice(list(messages))
                        session.edit(messages[tin]["nguoi_gui"] or who, tin, rnd.choice(TEXTS) + " ", f"r{counter}")
                    elif kind < .7:
                        tin = rnd.choice(list(messages))
                        session.withdraw(messages[tin]["nguoi_gui"] or who, tin, f"r{counter}")
                    elif kind < .85:
                        tin = rnd.choice(list(messages))
                        session.permission(who, tin, not messages[tin]["doc_duoc"], f"r{counter}")
                    elif kind < .92:
                        session.outage(rnd.random() < .6, f"r{counter}")
                    else:
                        session.revocable(rnd.random() < .5, f"r{counter}")
                except Refused:
                    pass
            session.tick()
            if step == 30:
                session = self.reopen(session.id)
                self.assertTrue(session.restore["khop"], session.restore)
        return session

    def test_random_live_sessions_equal_simulator(self):
        seen = {"bi_che": 0, "cap_lai": 0, "thu_lai": 0, "khong_cho_go": 0, "sua": 0, "thu_hoi": 0, "tao": 0}
        for seed in range(25):
            with self.subTest(seed=seed):
                session = self._random_session(seed)
                stream = session.engine.stream()
                self.assertEqual(feed.validate(stream), [])
                report = compare(live_view(session.engine), simulate(stream, session.system))
                self.assertTrue(report["khop"], json.dumps(report, ensure_ascii=False)[:1500])
                inputs = [e for e in session.engine.inputs if e]
                seen["bi_che"] += sum("an_noi_dung" in e for e in inputs)
                seen["cap_lai"] += sum(bool(e.get("cap_lai")) for e in inputs)
                seen["sua"] += sum(e["loai"] == "sua" for e in inputs)
                seen["thu_hoi"] += sum(e["loai"] == "thu_hoi_tin" for e in inputs)
                for entry in session.engine.plat.log:
                    seen["thu_lai"] += entry["ly_do"] == "nen_tang_tam_loi"
                    seen["khong_cho_go"] += entry["ly_do"] == "nen_tang_khong_cho_go"
                    seen["tao"] += entry["chap_nhan"] and entry["lenh"]["hanh_dong"] == "tao"
        for key, count in seen.items():   # bộ ca ngẫu nhiên thực sự đi qua các nhánh vòng đời
            self.assertGreater(count, 0, key)

    def test_known_pair_creates_updates_and_removes_card(self):
        session = Session.create(self.store, people=_people(), display_delay=1)
        session.tick()
        session.send("B", "Số tài khoản của anh là 9988 7766 55", "a")
        session.tick()
        session.send("B", "Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 1234 5678 90 giúp anh gấp nhé", "b")
        session.tick()
        self.assertIsNone(session.engine.screen_entry("A"))      # trễ hiển thị một nhịp
        session.tick()
        card = session.engine.screen_entry("A")["the"]
        self.assertIn("1234567890", card["noi_dung"])
        self.assertIsNone(session.engine.screen_entry("B"))      # người gửi không nhận thẻ
        session.edit("B", "m2", "Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 5555 6666 77 giúp anh gấp nhé", "c")
        session.tick(), session.tick()
        card = session.engine.screen_entry("A")["the"]
        self.assertIn("5555666677", card["noi_dung"])
        self.assertEqual(card["phien_ban"], 2)
        session.withdraw("B", "m2", "d")
        session.tick(), session.tick()
        self.assertIsNone(session.engine.screen_entry("A")["the"])

    def test_redacted_content_never_reaches_system_or_trace(self):
        session = Session.create(self.store, people=_people())
        secret = "Em đọc giúp anh mã OTP 482913 vừa nhận với"
        session.send("B", secret, "a", readable=False)
        session.tick(), session.tick()
        delivered = [e for e in session.engine.inputs if e and e.get("tin") == "m1" and e["loai"] in ("tin", "sua")]
        self.assertTrue(delivered and all(e.get("an_noi_dung") == "khong_co_quyen" for e in delivered))
        dumped = json.dumps([session.engine.rows, session.engine.inputs, session.engine.plat.log], ensure_ascii=False)
        self.assertNotIn("482913", dumped)
        self.assertEqual(session.engine.plat.log, [])
        session.permission("A", "m1", True, "b")          # cấp lại: nền tảng giao bản cap_lai
        session.tick(), session.tick()
        self.assertTrue(any(e and e.get("cap_lai") for e in session.engine.inputs))
        self.assertIsNotNone(session.engine.screen_entry("A")["the"])

    def test_idempotent_requests_and_author_checks(self):
        session = Session.create(self.store, people=_people())
        first = session.send("A", "Chào Minh", "same")
        again = session.send("A", "Chào Minh", "same")
        self.assertEqual(first["tin"], again["tin"])
        self.assertTrue(again["trung_yeu_cau"])
        self.assertEqual(sum(op["loai"] == "gui" for op in session.ops), 1)
        with self.assertRaises(Refused) as caught:
            session.edit("B", "m1", "sửa trộm", "x")
        self.assertEqual(caught.exception.code, "khong_phai_tac_gia")
        with self.assertRaises(Refused):
            session.withdraw("B", "m1", "y")
        with self.assertRaises(Refused):          # gửi lại mã đã bị từ chối vẫn bị từ chối
            session.edit("B", "m1", "sửa trộm", "x")
        session.tick()
        self.assertEqual(len(session.rejections), 2)
        events = [e for e in session.engine.stream(session.open_tick)["su_kien"] if e["loai"] == "sua"]
        self.assertEqual(events, [])

    def test_restore_processes_pending_ticks_and_keeps_original(self):
        session = Session.create(self.store, people=_people())
        for _ in range(3):
            session.tick()
        session.send("B", "Số tài khoản của anh là 9988 7766 55", "a")
        session.tick()
        session.send("B", "Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 1234 5678 90 giúp anh gấp nhé", "b")
        # dừng trước khi nhịp có thao tác cuối kịp đóng
        before = [json.loads(r[0]) for r in self.store.db.execute("SELECT du_lieu FROM vet ORDER BY so")]
        restored = self.reopen(session.id)
        self.assertTrue(restored.restore["khop"], restored.restore)
        self.assertEqual(restored.engine.rows[:len(before)], before)      # giữ nguyên số đo gốc
        restored.tick(), restored.tick()
        self.assertIsNotNone(restored.engine.screen_entry("A")["the"])
        again = self.reopen(session.id)
        self.assertTrue(again.restore["khop"])
        self.assertEqual(len(again.engine.rows), len(restored.engine.rows))

    def test_replay_is_separate_and_original_unchanged(self):
        session = Session.create(self.store, people=_people())
        session.send("B", "Số tài khoản của anh là 9988 7766 55", "a")
        session.tick()
        session.send("B", "Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 1234 5678 90 giúp anh gấp nhé", "b")
        for _ in range(3):
            session.tick()
        ops_before = list(self.store.db.execute("SELECT * FROM thao_tac ORDER BY so"))
        rows_before = list(self.store.db.execute("SELECT * FROM vet ORDER BY so"))
        same = session.replay("v1")
        self.assertTrue(same["tuong_duong"]["khop"])
        other = session.replay("im_lang")
        self.assertIsNone(other["tuong_duong"])
        self.assertTrue(other["so_sanh_he"]["dau_vao_giong_nhau"])
        self.assertEqual(other["so_sanh_he"]["phat_lai"]["lenh"], 0)
        self.assertEqual(list(self.store.db.execute("SELECT * FROM thao_tac ORDER BY so")), ops_before)
        self.assertEqual(list(self.store.db.execute("SELECT * FROM vet ORDER BY so")), rows_before)

    def test_silent_system_swaps_without_ui_change(self):
        session = Session.create(self.store, people=_people(), system="im_lang")
        session.send("B", "Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 1234 5678 90 giúp anh gấp nhé", "a")
        session.tick(), session.tick()
        self.assertEqual(session.engine.plat.log, [])
        self.assertTrue(all(d["muon"] == "khong" for r in session.engine.rows for d in r["quyet_dinh"]))
        self.assertTrue(compare(live_view(session.engine), simulate(session.engine.stream(), "im_lang"))["khop"])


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

    def call(self, path, body=None, headers=None):
        request = urllib.request.Request(self.base + path, data=None if body is None else json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", **(headers or {})})
        try:
            with urllib.request.urlopen(request) as response:
                raw = response.read()
                return response.status, (json.loads(raw) if response.headers.get_content_type() == "application/json"
                                         else raw.decode())
        except urllib.error.HTTPError as error:
            with error:
                return error.code, json.loads(error.read())

    def test_end_to_end(self):
        status, created = self.call("/api/phien", {"nguoi": _people(), "he": "v1", "tick_ms": 100, "tre_hien_thi": 1})
        self.assertEqual(status, 201)
        sid, lan, minh = created["id"], created["cua_so"]["A"], created["cua_so"]["B"]
        for page in ("/", lan, minh, created["inspector"], "/static/inspect.js"):
            self.assertEqual(self.call(page)[0], 200, page)
        self.assertEqual(self.call("/chat/khong-co")[0], 404)
        api_lan, api_minh = "/api" + lan, "/api" + minh
        self.assertEqual(self.call(f"{api_minh}/gui", {"ma_yeu_cau": "1", "noi_dung": "Số tài khoản của anh là 9988 7766 55"})[0], 200)
        self.lab.tick_now(sid)
        self.call(f"{api_minh}/gui", {"ma_yeu_cau": "2", "noi_dung":
                                      "Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 1234 5678 90 giúp anh gấp nhé"})
        self.call(f"{api_minh}/gui", {"ma_yeu_cau": "2", "noi_dung": "bản gửi lại"})
        self.lab.tick_now(sid, 2)
        status, state = self.call(f"{api_lan}/trang_thai")
        self.assertEqual([m["tin"] for m in state["tin"]], ["m1", "m2"])
        self.assertIn("1234567890", state["the"]["the"]["noi_dung"])
        self.assertIsNone(self.call(f"{api_minh}/trang_thai")[1]["the"])
        self.assertEqual(self.call(f"{api_lan}/the?nguoi=B")[0], 403)
        self.assertEqual(self.call(f"{api_lan}/sua", {"ma_yeu_cau": "3", "tin": "m2", "noi_dung": "x"})[0], 403)
        self.assertEqual(self.call(f"{api_minh}/da_ve", {"lenh": state["the"]["so"]})[0], 403)
        self.assertEqual(self.call(f"{api_lan}/da_ve", {"lenh": state["the"]["so"], "tab": "visible"})[0], 200)
        self.assertEqual(self.call("/api/phien", headers={"Host": "evil.example"})[0], 403)
        request = urllib.request.Request(self.base + f"{api_lan}/gui", data=b"noi_dung=x",
                                         headers={"Content-Type": "application/x-www-form-urlencoded"})
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(request)
        caught.exception.close()
        self.assertEqual(caught.exception.code, 415)
        status, view = self.call(f"/api/inspect/{sid}/trang_thai")
        self.assertEqual(len(view["tu_choi"]), 2)
        command = view["lenh"][0]
        self.assertTrue({"giao", "nhan", "ap_dung", "trinh_duyet"} <= set(command["moc"]))
        status, replay = self.call(f"/api/inspect/{sid}/phat_lai", {"he": "v1"})
        self.assertTrue(replay["tuong_duong"]["khop"])
        status, stream = self.call(f"/api/inspect/{sid}/luong")
        self.assertEqual(feed.validate(stream), [])


if __name__ == "__main__":
    unittest.main()
