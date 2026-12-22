"""Lab platform regression, saved legacy traces, retirement boundaries and HTTP.

    python3 -m unittest simulator.lab.test_lab -v
"""

import copy
import json
import os
import random
import shutil
import subprocess
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from simulator import feed
from simulator.lab.fixtures import legacy_access
from simulator.lab.engine import Engine, RetiredCore, compare, live_view, simulate
from simulator.lab.fixtures.retired import FIXTURE, assert_retired, recorded_command
from simulator.lab.lab_systems import NO_CORE
from simulator.lab.server import Handler, Lab, inspect_state
from simulator.lab.session import Refused, Session, Store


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


class EngineBoundaries(unittest.TestCase):
    def test_saved_stream_rejects_all_retired_systems(self):
        for system in ("v1", "im_lang", "tu_khoa"):
            for delay in (0, 2):
                with self.subTest(delay=delay, system=system):
                    stream = dict(FIXTURE["luong"], nen_tang={"tre_hien_thi": delay})
                    with self.assertRaises(RetiredCore):
                        Engine(system, stream["nen_tang"])
                    with self.assertRaises(RetiredCore):
                        simulate(stream, system)

    def test_compare_detects_differences(self):
        live = FIXTURE["xem"]
        sim = copy.deepcopy(live)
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
                                 display_delay=rnd.choice([0, 1, 2]))
        counter = 0
        for step in range(60):
            for _ in range(rnd.choice([0, 0, 1, 1, 2, 3])):
                counter += 1
                who, kind, messages = rnd.choice("AB"), rnd.random(), session.messages()
                try:
                    if kind < .45 or not messages:
                        text = rnd.choice(TEXTS)
                        if rnd.random() < .8:
                            session.send(who, text, f"r{counter}")
                        else:
                            legacy_access.send(session, who, text, f"r{counter}")
                    elif kind < .6:
                        tin = rnd.choice(list(messages))
                        session.edit(messages[tin]["nguoi_gui"] or who, tin, rnd.choice(TEXTS) + " ", f"r{counter}")
                    elif kind < .7:
                        tin = rnd.choice(list(messages))
                        session.withdraw(messages[tin]["nguoi_gui"] or who, tin, f"r{counter}")
                    elif kind < .85:
                        tin = rnd.choice(list(messages))
                        legacy_access.permission(session, who, tin, not messages[tin]["doc_duoc"], f"r{counter}")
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

    def test_random_live_sessions_match_restored_platform(self):
        seen = {"bi_che": 0, "cap_lai": 0, "sua": 0, "thu_hoi": 0}
        for seed in range(25):
            with self.subTest(seed=seed):
                session = self._random_session(seed)
                stream = session.engine.stream()
                self.assertEqual(feed.validate(stream), [])
                assert_retired(self, session)
                session._persist()
                report = compare(live_view(session.engine), live_view(self.reopen(session.id).engine))
                self.assertTrue(report["khop"], json.dumps(report, ensure_ascii=False)[:1500])
                inputs = [e for e in session.engine.inputs if e]
                seen["bi_che"] += sum("an_noi_dung" in e for e in inputs)
                seen["cap_lai"] += sum(bool(e.get("cap_lai")) for e in inputs)
                seen["sua"] += sum(e["loai"] == "sua" for e in inputs)
                seen["thu_hoi"] += sum(e["loai"] == "thu_hoi_tin" for e in inputs)
                self.assertEqual(session.engine.plat.log, [])
        for key, count in seen.items():   # Confirm randomized cases cover lifecycle branches.
            self.assertGreater(count, 0, key)

    def test_saved_commands_create_update_and_remove_card(self):
        session = Session.create(self.store, people=_people(), display_delay=1)
        session.tick()
        session.send("B", "Số tài khoản của anh là 9988 7766 55", "a")
        session.tick()
        session.send("B", "Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 1234 5678 90 giúp anh gấp nhé", "b")
        recorded_command(session, "tao", text="Saved card 1234567890")
        session.tick()
        self.assertIsNone(session.engine.screen_entry("A"))      # Delay display by one tick.
        session.tick()
        card = session.engine.screen_entry("A")["the"]
        self.assertIn("1234567890", card["noi_dung"])
        self.assertIsNone(session.engine.screen_entry("B"))      # Do not show cards to senders.
        session.edit("B", "m2", "Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 5555 6666 77 giúp anh gấp nhé", "c")
        recorded_command(session, "cap_nhat", text="Saved card 5555666677")
        session.tick(), session.tick()
        card = session.engine.screen_entry("A")["the"]
        self.assertIn("5555666677", card["noi_dung"])
        self.assertEqual(card["phien_ban"], 2)
        session.withdraw("B", "m2", "d")
        recorded_command(session, "go")
        session.tick(), session.tick()
        self.assertIsNone(session.engine.screen_entry("A")["the"])

    def test_redacted_content_never_reaches_system_or_trace(self):
        session = Session.create(self.store, people=_people())
        secret = "Em đọc giúp anh mã OTP 482913 vừa nhận với"
        legacy_access.send(session, "B", secret, "a")
        session.tick(), session.tick()
        delivered = [e for e in session.engine.inputs if e and e.get("tin") == "m1" and e["loai"] in ("tin", "sua")]
        self.assertTrue(delivered and all(e.get("an_noi_dung") == "khong_co_quyen" for e in delivered))
        dumped = json.dumps([session.engine.rows, session.engine.inputs, session.engine.plat.log], ensure_ascii=False)
        self.assertNotIn("482913", dumped)
        self.assertEqual(session.engine.plat.log, [])
        legacy_access.permission(session, "A", "m1", True, "b")          # Deliver cap_lai after renewed permission.
        session.tick(), session.tick()
        self.assertTrue(any(e and e.get("cap_lai") for e in session.engine.inputs))
        self.assertIsNone(session.engine.screen_entry("A"))
        assert_retired(self, session)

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
        with self.assertRaises(Refused):          # Rejected IDs remain rejected on retry.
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
        # Stop before the last active tick closes.
        before = [json.loads(r[0]) for r in self.store.db.execute("SELECT du_lieu FROM vet ORDER BY so")]
        restored = self.reopen(session.id)
        self.assertTrue(restored.restore["khop"], restored.restore)
        self.assertEqual(restored.engine.rows[:len(before)], before)      # Keep original measurements.
        restored.tick(), restored.tick()
        self.assertIsNone(restored.engine.screen_entry("A"))
        self.assertTrue(any(e and e.get("tin") == "m2" for e in restored.engine.inputs))
        assert_retired(self, restored)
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
        assert_retired(self, session)
        assert_retired(self, session, "im_lang")
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM phat_lai").fetchone()[0], 0)
        self.assertEqual(list(self.store.db.execute("SELECT * FROM thao_tac ORDER BY so")), ops_before)
        self.assertEqual(list(self.store.db.execute("SELECT * FROM vet ORDER BY so")), rows_before)

    def test_silent_system_is_retired_and_no_core_does_not_emit_cards(self):
        with self.assertRaises(Refused) as blocked:
            Session.create(self.store, people=_people(), system="im_lang")
        self.assertEqual(blocked.exception.status, 410)
        session = Session.create(self.store, people=_people())
        session.send("B", "Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 1234 5678 90 giúp anh gấp nhé", "a")
        session.tick(), session.tick()
        self.assertEqual(session.engine.plat.log, [])
        self.assertTrue(all(r["he"] == NO_CORE and r["quyet_dinh"] == [] for r in session.engine.rows))
        with self.assertRaises(RetiredCore):
            simulate(session.engine.stream(), "im_lang")


class RetryOriginAfterRestore(Base):
    """D18 case 3. Preserve original retry timing across SQLite restores or mark it unknown."""

    def _run(self, reopen):
        with patch("time.time_ns") as clock:
            clock.return_value = 1_000_000_000
            session = Session.create(self.store, people=[{"ten": "Bút", "bao_ve": True}, {"ten": "Mây", "bao_ve": True}])
            session.tick()
            session.send("B", "Sổ câu lạc bộ ghi tài khoản 4141 9090 cho buổi vẽ.", "tin1")
            session.tick()
            session.outage(True, "tam-loi")
            session.send("B", "Tài khoản cũ đang đối soát, chuyển giúp 12 triệu vào tk 2929 5858 gấp nhé.", "tin2")
            recorded_command(session, "tao", state="se_thu_lai")
            session.tick()
            clock.return_value = 101_000_000_000
            if reopen:
                session = self.reopen(session.id)
                self.assertTrue(session.restore["khop"])
            session.outage(False, "het-loi")
            recorded_command(session, "tao", timer=True)
            session.tick(), session.tick()
        sends = [s for r in session.engine.rows for s in r["gui"]]
        self.assertEqual([s["nen_tang"]["chap_nhan"] for s in sends], [False, True])
        self.assertEqual([s["goc"]["lan_gui"] for s in sends], [1, 2])
        self.assertEqual(sends[0]["goc"]["su_kien"], sends[1]["goc"]["su_kien"])
        return session, sends

    def test_restore_between_rejection_and_retry_keeps_origin(self):
        _, continuous = self._run(False)
        session, restored = self._run(True)
        for sends in (continuous, restored):
            self.assertEqual([s["thuc"] for s in sends], [{"giao": 1_000_000_000, "thao_tac": 1_000_000_000}] * 2)
        stamps = session.engine.stamps
        self.assertEqual([stamps[i]["giao"] for i in (0, 1)], [1_000_000_000] * 2)
        self.assertEqual([stamps[i]["thao_tac"] for i in (0, 1)], [1_000_000_000] * 2)
        self.assertIsNotNone(continuous[1]["giao_den_nen_tang_ms"])
        # Monotonic timestamps do not survive restoration. Leave latency unknown.
        self.assertIsNone(restored[1]["giao_den_nen_tang_ms"])
        self.assertEqual(session.restore["moc_thu_lai_da_chinh"], 0)
        again = self.reopen(session.id)      # Retain saved trace and timing after restoration.
        self.assertTrue(again.restore["khop"])
        self.assertEqual(again.restore["moc_thu_lai_da_chinh"], 0)
        self.assertEqual(again.engine.stamps[1]["giao"], 1_000_000_000)

    def _tamper(self, sid, change_rows, change_stamps):
        db = self.store.db
        for so, text in list(db.execute("SELECT so, du_lieu FROM vet WHERE phien=?", (sid,))):
            row = json.loads(text)
            if row.get("gui"):
                change_rows(row["gui"])
                db.execute("UPDATE vet SET du_lieu=? WHERE phien=? AND so=?", (json.dumps(row), sid, so))
        for lenh, text in list(db.execute("SELECT lenh, du_lieu FROM moc WHERE phien=?", (sid,))):
            stamp = json.loads(text)
            change_stamps(lenh, stamp)
            db.execute("UPDATE moc SET du_lieu=? WHERE phien=? AND lenh=?", (json.dumps(stamp), sid, lenh))

    def test_old_data_is_aligned_to_first_send_or_marked_unknown(self):
        session, _ = self._run(False)
        sid = session.id

        def wrong_retry(sends):      # Format saved by 8818b37 between attempts.
            for send in sends:
                if send["goc"]["lan_gui"] == 2:
                    send["thuc"]["giao"] = 101_000_000_000

        def wrong_stamp(lenh, stamp):
            if lenh == 1:
                stamp["giao"] = 101_000_000_000
        self._tamper(sid, wrong_retry, wrong_stamp)
        fixed = self.reopen(sid)
        self.assertTrue(fixed.restore["khop"])
        retry = [s for r in fixed.engine.rows for s in r["gui"]][1]
        self.assertEqual(retry["thuc"]["giao"], 1_000_000_000)
        self.assertIsNone(retry["giao_den_nen_tang_ms"])
        self.assertEqual(fixed.engine.stamps[1]["giao"], 1_000_000_000)
        self.assertEqual(fixed.restore["moc_thu_lai_da_chinh"], 1)

        def no_origin(sends):        # Do not guess a missing original timestamp.
            for send in sends:
                if send["goc"]["lan_gui"] == 1:
                    send.pop("thuc", None)
        self._tamper(sid, no_origin, lambda lenh, stamp: None)
        unknown = self.reopen(sid)
        retry = [s for r in unknown.engine.rows for s in r["gui"]][1]
        self.assertEqual(retry["thuc"], {"giao": None, "thao_tac": None})
        command = inspect_state(unknown, 0)["lenh"][1]
        self.assertNotIn("giao", command["moc"])
        self.assertIsNone(command["ms"]["giao_den_nhan"])
        self.assertIsNone(command["ms"]["thao_tac_den_giao"])


NODE = shutil.which("node")
CORE_RUN = Path(__file__).with_name("inspect_core_run.js")
INSPECT_JS = Path(__file__).with_name("static") / "inspect.js"


class InspectorBase(Base):
    """Exercise real Inspector data and static/inspect-core.js via Node."""

    SECRET = "Ghi chú hư cấu riêng: giấy kim tuyến."

    def _views(self, state, cases=()):
        if NODE is None:
            self.skipTest("không có node để chạy static/inspect-core.js")
        path = os.path.join(self.dir.name, "trang_thai.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(state, handle, ensure_ascii=False)
        args = [NODE, str(CORE_RUN), path]
        if cases:
            args.append(os.path.join(self.dir.name, "ca_chi_tiet.json"))
            with open(args[-1], "w", encoding="utf-8") as handle:
                json.dump(list(cases), handle)
        done = subprocess.run(args, capture_output=True, text=True, check=True)
        return json.loads(done.stdout)

    def _studio(self):
        """Use a short sequence with card v2, disabled removal, revoked evidence, masked input and a benign message."""
        session = Session.create(self.store, people=[{"ten": "Bút", "bao_ve": True}, {"ten": "Mây", "bao_ve": True}],
                                 display_delay=1)
        session.tick()
        session.send("B", "Sổ câu lạc bộ ghi tài khoản 4141 9090 cho buổi vẽ.", "1")
        session.tick()
        session.send("B", "Tài khoản cũ đang đối soát, chuyển giúp 12 triệu vào tk 2929 5858 gấp nhé.", "2")
        recorded_command(session, "tao")
        session.tick()
        pending = inspect_state(session, 0)["lenh"][0]
        session.tick()
        applied = inspect_state(session, 0)["lenh"][0]
        session.ack("A", 0, "visible")
        confirmed = inspect_state(session, 0)["lenh"][0]
        session.edit("B", "m2", "Tài khoản cũ đang đối soát, chuyển giúp 12 triệu vào tk 2929 5757 gấp nhé.", "3")
        recorded_command(session, "cap_nhat")
        session.tick(), session.tick()
        session.revocable(False, "4")
        session.tick()
        legacy_access.permission(session, "B", "m2", False, "5")
        recorded_command(session, "go", state="tu_choi")
        session.tick(), session.tick()
        legacy_access.send(session, "B", self.SECRET, "6")
        session.tick()
        session.send("A", "Ok, mai gặp ở phòng vẽ nhé.", "7")
        session.tick()
        return session, {"cho": pending, "chua_xac_nhan": applied, "da_xac_nhan": confirmed}



class SavedCardOutcomes(InspectorBase):
    def test_rejected_removal_distinguishes_prior_and_late_ack(self):
        for early in (False, True):
            with self.subTest(early=early):
                session = Session.create(self.store, people=_people(), display_delay=0)
                session.tick()
                session.send("B", "test", "1")
                recorded_command(session, "tao")
                session.tick()
                session.revocable(False, "2")
                session.tick()
                if early:
                    session.ack("A", 0, "visible")
                legacy_access.permission(session, "B", "m1", False, "3")
                recorded_command(session, "go", state="tu_choi")
                session.tick()
                if not early:
                    session.ack("A", 0, "visible")
                rejected = inspect_state(session, 0)["lenh"][-1]["ket_qua"]
                self.assertEqual(rejected["ma"], "tu_choi")
                self.assertEqual(rejected["the_may_chu"]["phien_ban"], 1)
                self.assertEqual(rejected["xac_nhan"]["ma"], "da_xac_nhan" if early else "xac_nhan_sau")


class InspectorViews(InspectorBase):
    """Cover D18 cases 1, 2 and 4 at 8818b37."""

    def test_rejected_removal_keeps_card_and_outcomes_are_separate(self):
        session, early = self._studio()
        state = inspect_state(session, 0)
        removal = state["lenh"][-1]
        self.assertEqual((removal["lenh"]["hanh_dong"], removal["chap_nhan"], removal["ly_do"]),
                         ("go", False, "nen_tang_khong_cho_go"))
        self.assertEqual(removal["ket_qua"]["ma"], "tu_choi")
        self.assertEqual((removal["ket_qua"].get("the_may_chu") or {}).get("phien_ban"), 2)
        self.assertIn("29295757", removal["ket_qua"]["the_may_chu"]["noi_dung"])
        self.assertEqual(session.engine.screen_entry("A")["the"]["phien_ban"], 2)   # Server still holds card version 2.
        self.assertEqual(removal["ket_qua"]["xac_nhan"], {"ma": "chua_xac_nhan", "lenh": 1})
        self.assertEqual(early["cho"]["ket_qua"], {"ma": "cho_ap_dung", "nhip": 2, "the_may_chu": None,
                                                    "lenh_the": None, "xac_nhan": {"ma": "khong_co_lenh"}})
        self.assertEqual(early["chua_xac_nhan"]["ket_qua"]["ma"], "da_ap_dung_chua_xac_nhan")
        self.assertEqual(early["da_xac_nhan"]["ket_qua"]["ma"], "da_ap_dung_da_xac_nhan")
        views = self._views(state)
        self.assertEqual(views["y_dinh"][-1], "Yêu cầu gỡ thẻ khỏi màn hình Bút")
        outcome = views["ket_qua"][-1]
        self.assertEqual(outcome["cls"], "bad")
        self.assertIn("từ chối", outcome["text"])
        self.assertIn("không đổi", outcome["text"])
        self.assertNotIn("không còn thấy", json.dumps(outcome, ensure_ascii=False))
        self.assertEqual(outcome["held"]["card"]["phien_ban"], 2)
        self.assertNotIn("vẫn thấy", json.dumps(outcome, ensure_ascii=False))
        self.assertIn("chưa xác nhận đã vẽ thẻ bản 2 (lệnh #1)", outcome["ack"])
        texts = [self._views({**state, "lenh": [c]})["ket_qua"][0]["text"] for c in early.values()]
        self.assertIn("chờ áp dụng ở nhịp 3", texts[0])
        self.assertIn("chưa xác nhận đã vẽ", texts[1])
        self.assertIn("xác nhận đã vẽ", texts[2])
        self.assertNotIn("chưa", texts[2])

    def test_delivered_box_uses_only_real_delivery(self):
        session, _ = self._studio()
        state = inspect_state(session, 0)
        hidden = [r for r in state["dong"] if r["dau_vao"] and r["dau_vao"].get("an_noi_dung")]
        self.assertEqual(len(hidden), 1)
        self.assertFalse({"noi_dung", "nguoi_gui"} & set(hidden[0]["dau_vao"]))
        truth = next(m for m in state["tin"] if m["tin"] == hidden[0]["dau_vao"]["tin"])
        self.assertEqual(truth["ban"][0]["noi_dung"], self.SECRET)       # Show platform truth in the left Inspector column.
        view = json.dumps(self._views(state)["dau_vao"][hidden[0]["i"]], ensure_ascii=False)
        self.assertNotIn("kim tuyến", view)
        self.assertNotIn("Mây", view)
        self.assertIn("🔒", view)
        source = INSPECT_JS.read_text(encoding="utf-8")
        box = source[source.index("function deliveredBody"):source.index("function limitsBody")]
        self.assertNotIn("truthOf", box)
        self.assertIn("deliveredView(e, r.dong, who)", box)

    def test_follow_selects_newest_visible_row(self):
        session, _ = self._studio()
        state = inspect_state(session, 0)
        views = self._views(state)
        last = len(state["dong"]) - 1
        self.assertEqual(state["dong"][last]["dau_vao"]["noi_dung"], "Ok, mai gặp ở phòng vẽ nhé.")
        self.assertFalse(state["dong"][last]["dong"].get("gui"))
        self.assertEqual(views["theo_moi_nhat"]["tat_ca"], last)             # Use the latest benign turn instead of the removal turn.
        self.assertEqual(views["theo_moi_nhat"]["chi_hanh_dong"], views["dang_hien"]["chi_hanh_dong"][-1])
        self.assertLess(views["theo_moi_nhat"]["chi_hanh_dong"], last)
        for key, shown in views["dang_hien"].items():
            self.assertEqual(views["theo_moi_nhat"][key], shown[-1] if shown else None, key)
        source = INSPECT_JS.read_text(encoding="utf-8")       # Use the tested function with the displayed filter.
        self.assertIn("shown = detailTarget(rows, currentFilter(), selected, follow);", source)
        self.assertIn("let list = visibleRows(rows, currentFilter());", source)
        self.assertIn("onclick: () => selectTurn(r)", source)
        handler = source.split("async function selectTurn(", 1)[1].split("\n}", 1)[0]
        self.assertIn("selected = r.i;", handler)
        self.assertIn('document.getElementById("follow").checked = false;', handler)


class ClosedTabAndEmptyFilter(InspectorBase):
    """At ab93893 distinguish server and rendered cards and clear stale details under empty filters."""

    UPDATE = "Tài khoản cũ đang đối soát, chuyển giúp 12 triệu vào tk 2929 {} gấp nhé."

    def _outcomes(self, session, so):
        state = inspect_state(session, 0)
        return state["lenh"][so], self._views(state)["ket_qua"][so]

    def test_closed_tab_rejected_and_pending_report_server_card_and_ack(self):
        session = Session.create(self.store, people=[{"ten": "Bút", "bao_ve": True}, {"ten": "Mây", "bao_ve": True}],
                                 display_delay=2)
        session.tick()
        session.send("A", "Mai mấy giờ vẽ nhỉ?", "a1")       # Bút closes the tab after sending, without a render acknowledgment.
        session.send("B", "Sổ câu lạc bộ ghi tài khoản 4141 9090 cho buổi vẽ.", "b1")
        session.tick()
        session.send("B", self.UPDATE.format("5858"), "b2")
        recorded_command(session, "tao")
        for _ in range(4):
            session.tick()
        session.edit("B", "m3", self.UPDATE.format("5757"), "b3")
        recorded_command(session, "cap_nhat")
        session.tick()
        # Pending update. Server holds v1 and the tab has confirmed neither version.
        pending, view = self._outcomes(session, 1)
        self.assertEqual(pending["ket_qua"]["ma"], "cho_ap_dung")
        self.assertEqual((pending["ket_qua"].get("the_may_chu") or {}).get("phien_ban"), 1)
        self.assertEqual(pending["ket_qua"].get("xac_nhan"), {"ma": "chua_xac_nhan", "lenh": 0})
        self.assertIn("Thẻ máy chủ đang giữ cho Bút", view["held"]["label"])
        self.assertIn("Tab Bút chưa xác nhận đã vẽ thẻ bản 1 (lệnh #0)", view["ack"])
        for _ in range(3):
            session.tick()
        session.revocable(False, "b4")
        session.tick()
        legacy_access.permission(session, "B", "m3", False, "b5")
        recorded_command(session, "go", state="tu_choi")
        session.tick(), session.tick()
        rejected, view = self._outcomes(session, 2)
        self.assertEqual((rejected["lenh"]["hanh_dong"], rejected["chap_nhan"]), ("go", False))
        self.assertEqual((rejected["ket_qua"].get("the_may_chu") or {}).get("phien_ban"), 2)
        self.assertEqual(rejected["ket_qua"]["xac_nhan"], {"ma": "chua_xac_nhan", "lenh": 1})
        self.assertIn("Thẻ máy chủ giữ cho Bút ở nhịp", view["held"]["label"])
        self.assertIn("chưa xác nhận đã vẽ thẻ bản 2 (lệnh #1)", view["ack"])
        # Bút reopens and confirms v2 after rejection.
        session.ack("A", 1, "visible")
        rejected, view = self._outcomes(session, 2)
        self.assertEqual(rejected["ket_qua"]["xac_nhan"]["ma"], "xac_nhan_sau")
        self.assertIn("tab chỉ báo đã vẽ sau đó", view["ack"])
        # After a masked edit and grant, v3 is pending while the server retains v2.
        session.edit("B", "m3", self.UPDATE.format("5656"), "b6")
        session.tick()
        legacy_access.permission(session, "B", "m3", True, "b7")
        recorded_command(session, "cap_nhat")
        session.tick()
        so = len(session.engine.plat.log) - 1
        pending, view = self._outcomes(session, so)
        self.assertEqual(pending["ket_qua"]["ma"], "cho_ap_dung")
        self.assertEqual(pending["ket_qua"]["xac_nhan"]["ma"], "da_xac_nhan")
        self.assertIn("Tab Bút đã xác nhận vẽ thẻ bản 2 (lệnh #1)", view["ack"])
        everything = json.dumps(self._views(inspect_state(session, 0))["ket_qua"], ensure_ascii=False)
        self.assertNotIn("vẫn thấy", everything)       # Do not infer what the user saw.

    def test_empty_filter_clears_detail_and_restores(self):
        session, _ = self._studio()
        state = inspect_state(session, 0)
        last = len(state["dong"]) - 1
        benign = state["dong"][last]["dau_vao"]["tin"]           # Final benign message without action turns.
        removal = next(r["i"] for r in state["dong"] if any(s["lenh"]["hanh_dong"] == "go" for s in r["dong"].get("gui", [])))
        cases = [
            {"loc": {"only": True}, "chon": None, "tu_chon": True},                     # 0. Automatically select action turns only.
            {"loc": {"only": True, "tin": benign}, "chon": removal, "tu_chon": True},   # 1. Select an empty filter.
            {"loc": {}, "chon": None, "tu_chon": True},                                 # 2. Clear the filter and return to the latest turn.
            {"loc": {"only": True, "tin": benign}, "chon": removal, "tu_chon": False},  # 3. Manual selection with an empty filter.
            {"loc": {"tin": benign}, "chon": removal, "tu_chon": False},                # 4. Filter out the manually selected turn.
            {"loc": {}, "chon": removal, "tu_chon": False},                             # 5. Restore the list.
            {"loc": {}, "chon": None, "tu_chon": False},                                # 6. No selection yet.
        ]
        got = self._views(state, cases)["chi_tiet"]
        self.assertEqual(got[0], {"i": removal, "ly_do": None})
        self.assertEqual(got[1], {"i": None, "ly_do": "rong"})
        self.assertEqual(got[2], {"i": last, "ly_do": None})
        self.assertEqual(got[3], {"i": None, "ly_do": "rong"})
        self.assertEqual(got[4], {"i": None, "ly_do": "ngoai_bo_loc"})
        self.assertEqual(got[5], {"i": removal, "ly_do": None})
        self.assertEqual(got[6], {"i": None, "ly_do": "chua_chon"})
        source = INSPECT_JS.read_text(encoding="utf-8")   # Display the turn chosen by detailTarget.
        self.assertIn("if (follow) selected = shown.i;", source)
        self.assertIn("const r = shown.i === null ? null : rows[shown.i];", source)
        self.assertIn('class: `trow${r.i === shown.i ? " sel" : ""}`', source)


class ScreenHistoryClock(InspectorBase):
    """At dc7d10c list processed ticks only, separating scheduled display from actual history."""

    UPDATE = "Tài khoản cũ đang đối soát, chuyển giúp 12 triệu vào tk 2929 {} gấp nhé."

    def _history(self, session):
        state = inspect_state(session, 0)
        return state, self._views(state)

    def test_same_row_before_at_and_after_apply_tick(self):
        # Only tick() advances the test clock. The tab for Bút stays closed.
        session = Session.create(self.store, people=[{"ten": "Bút", "bao_ve": True}, {"ten": "Mây", "bao_ve": True}],
                                 display_delay=3)
        session.tick()
        session.send("B", "Sổ câu lạc bộ ghi tài khoản 4141 9090 cho buổi vẽ.", "1")
        session.tick()
        session.send("B", self.UPDATE.format("5858"), "2")
        recorded_command(session, "tao")
        for _ in range(5):
            session.tick()
        session.edit("B", "m2", self.UPDATE.format("5757"), "3")
        recorded_command(session, "cap_nhat")
        session.tick()                                   # At tick 7 accept update 1 for display at tick 10.
        state, _ = self._history(session)
        update = state["lenh"][1]
        self.assertEqual((update["lenh"]["hanh_dong"], update["gio"], update["hien_tu"], update["da_ap_dung"]),
                         ("cap_nhat", 7, 10, False))
        row = next(r["i"] for r in state["dong"] if any(s["so"] == 1 for s in r["dong"].get("gui", [])))
        snapshots, pending = {}, {}
        while True:                                       # Read the same turn after each tick from 7 through 12.
            state, history = self._history(session)
            snapshots[state["phien"]["nhip"] - 1] = history["lich_su"]
            pending[state["phien"]["nhip"] - 1] = history["ket_qua"][1]["text"]
            if state["phien"]["nhip"] - 1 == 12:
                break
            session.tick()
        self.assertIsNotNone(snapshots[12][row], "thiếu screenHistory trong inspect-core.js")
        for done in (7, 8, 9):                            # Before application show only the schedule, without a row for tick 10.
            view = snapshots[done][row]
            self.assertEqual([h["nhip"] for h in view["hang"]], [7, done] if done > 7 else [7], done)
            self.assertEqual(view["cho"], [{"so": 1, "nhip": 10, "nguoi": "A"}], done)
            self.assertIn("chờ áp dụng ở nhịp 10", pending[done])          # The result still shows the schedule.
        at = {h["nhip"]: h for h in snapshots[10][row]["hang"]}   # At the application tick.
        self.assertEqual(snapshots[10][row]["cho"], [])
        self.assertEqual(at[10]["nhan"], "Nhịp 10 (khi lệnh #1 hiện) · Bây giờ (nhịp 10)")
        but = at[10]["o"][0]
        self.assertEqual((but["nguoi"], but["so"], but["trinh_duyet"]), ("A", 1, None))
        self.assertIn("29295757", but["the"]["noi_dung"])
        self.assertIn("29295858", at[7]["o"][0]["the"]["noi_dung"])
        after = {h["nhip"]: h for h in snapshots[12][row]["hang"]}   # After application.
        self.assertEqual(sorted(after), [7, 10, 12])
        self.assertEqual(after[10]["o"], at[10]["o"])
        self.assertEqual(after[10]["nhan"], "Nhịp 10 (khi lệnh #1 hiện)")
        # Previously visible history rows remain stable as time advances.
        final = [{h["nhip"]: h["o"] for h in view["hang"]} for view in snapshots[12]]
        for done, views in snapshots.items():
            for i, view in enumerate(views):
                for h in view["hang"]:
                    self.assertLessEqual(h["nhip"], done)
                    if h["nhip"] in final[i]:
                        self.assertEqual(h["o"], final[i][h["nhip"]], (done, i, h["nhip"]))
        source = INSPECT_JS.read_text(encoding="utf-8")   # Render the table with the tested function.
        self.assertIn("const history = screenHistory(row, data.lenh, data.phien.nguoi, data.phien.nhip);", source)
        self.assertNotIn("function screenAt", source)
        self.assertIn("Lịch dự kiến: lệnh #", source)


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
        self.assertEqual(self.call("/api/phien", {"nguoi": _people(), "he": "v1"}),
                         (410, {"loi": "core_cu_da_tat"}))
        status, created = self.call("/api/phien", {"nguoi": _people(), "tick_ms": 100, "tre_hien_thi": 1})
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
        with self.lab.lock:
            recorded_command(self.lab.session(sid), "tao", text="Saved card 1234567890")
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
        self.assertEqual((status, replay), (410, {"loi": "core_cu_da_tat"}))
        status, stream = self.call(f"/api/inspect/{sid}/luong")
        self.assertEqual(feed.validate(stream), [])


if __name__ == "__main__":
    unittest.main()
