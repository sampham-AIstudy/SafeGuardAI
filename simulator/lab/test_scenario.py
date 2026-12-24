"""HTTP, persistence and processor boundaries for the portable two-person demo."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import time
from unittest.mock import Mock, patch

from simulator.lab import scenario
from simulator.lab.core_runs import NORMAL, TEST, platform_events, processor_minute
from simulator.lab.lab_thu import TestProcessor as Probe
from simulator.lab.test_core_runs import HttpBase

SAMPLE = (Path(__file__).parent / "fixtures" / "hoi-thoai-mau.json").read_text(encoding="utf-8")
ROOT = "/api/kich_ban/"


class Demo(HttpBase):
    mode = NORMAL

    def ok(self, path, body=None):
        code, data = self.call("GET" if body is None else "POST", path, body)
        self.assertIn(code, (200, 201), data.get("loi"))
        return data

    def load(self, raw=SAMPLE, request="open"):
        opened = self.ok(ROOT + "mo", {"tep": raw, "ma_yeu_cau": request})
        self.sid = opened["id"]
        self.path = ROOT + self.sid
        self.chat = self.ok("/api/lab/" + self.sid)["vai"]["A"]["api"]
        return self.sid

    def advance(self, position, end=False):
        return self.ok(self.path + "/phat", {"buoc": position, "het": end})["buoc"]

    def messages(self):
        return self.ok(self.chat + "/trang_thai")["tin"]

    def save(self):
        times = self.ok(self.path + "/luu")["su_kien"]
        self.assertTrue(all("chu" not in step for step in times))
        return self.ok(self.path + "/luu", {"gio": [s["luc"] for s in times]})

    def test_validate_before_creation(self):
        doc = json.loads(SAMPLE)
        for index, changes in [(0, {"chu": ""}), (1, {"tra_loi": "m3"}), (2, {"tu": "C"}),
                               (3, {"tin": "m3"}), (4, {"tu": "A"}), (5, {"tra_loi": "m4"}),
                               (5, {"luc": "2026-01-05T10:00"}), (5, {"note": "extra"})]:
            bad = deepcopy(doc)
            bad["su_kien"][index].update(changes)
            for action in ["kiem", "mo"]:
                code, value = self.call("POST", ROOT + action, {"tep": json.dumps(bad), "ma_yeu_cau": "test"})
                self.assertEqual(code, 400)
                self.assertIn(f"Bước {index+1}", value["loi"])
        for raw in ["{", '{"a":1,"a":2}', '[]', SAMPLE.replace("true", "false"), SAMPLE.replace("+07", "+15")]:
            self.assertEqual(self.call("POST", ROOT + "mo", {"tep": raw, "ma_yeu_cau": "test"})[0], 400)
        self.assertEqual(self.lab.store.sessions(), [])
        self.assertEqual(self.lab.store.db.execute("SELECT COUNT(*) FROM kich_ban").fetchone()[0], 0)

    def test_file_limits_and_error_location(self):
        for raw, reason in [
                (SAMPLE.replace('"tin": "m2"', '"tin":"m2", "tin":"m2"'), "Bước 2"),
                ("[" * 1500 + "]" * 1500, "tệp"),
                ("x" * (scenario.MAX_BYTES + 1), "4 MiB"),
                (SAMPLE.replace('Chào bạn', 'x' * 2001), "Bước 2"),
                (SAMPLE.replace('Chào bạn', r'\ud800'), "Bước 2")]:
            code, data = self.call("POST", ROOT + "mo", {"tep": raw, "ma_yeu_cau": "bad"})
            self.assertEqual(code, 400)
            self.assertIn(reason, data["loi"])
            self.assertNotIn("Chào", data["loi"])
        self.assertEqual(self.lab.store.sessions(), [])
        self.assertEqual(self.ok(ROOT + "kiem", {"tep": SAMPLE})["tong"], 6)

    def test_open_rolls_back_if_setup_fails(self):
        with patch.object(self.lab.runs, "_choose", side_effect=RuntimeError("setup")):
            code, _ = self.call("POST", ROOT + "mo", {"tep": SAMPLE, "ma_yeu_cau": "open"})
            self.assertEqual(code, 500)
        self.assertEqual(self.lab.store.sessions(), [])
        for table in ("kich_ban", "thao_tac", "lab_phien"):
            self.assertEqual(self.lab.store.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0], 0)
        self.load()
        self.assertEqual(self.advance(0), 1)

    def test_retry_creation_after_lost_reply(self):
        body = {"nguoi": json.loads(SAMPLE)["nguoi"], "ma_yeu_cau": "create"}
        with ThreadPoolExecutor(2) as pool:
            ids = list(pool.map(lambda _: self.ok("/api/phien", body)["id"], range(2)))
        self.assertEqual(ids[0], ids[1])
        self.stop_server()
        self.start_server()
        self.assertEqual(self.ok("/api/phien", body)["id"], ids[0])
        self.assertEqual(self.call("POST", "/api/phien", dict(body, ten="Khác"))[0], 409)
        self.assertEqual(self.call("POST", "/api/phien", dict(body, ma_yeu_cau=""))[0], 400)
        self.assertEqual(len(self.lab.store.sessions()), 1)
        self.assertNotEqual(self.ok("/api/phien", dict(body, ma_yeu_cau="next"))["id"], ids[0])

    def test_retry_creation_after_setup_failure(self):
        body = {"nguoi": json.loads(SAMPLE)["nguoi"], "ma_yeu_cau": "retry"}
        with patch.object(self.lab.runs, "_choose", side_effect=RuntimeError("setup")):
            self.assertEqual(self.call("POST", "/api/phien", body)[0], 500)
        self.assertFalse(self.lab.store.sessions())
        self.ok("/api/phien", body)
        self.assertEqual(len(self.lab.store.sessions()), 1)

    def test_contacts_survive_reopen(self):
        for n in (2, 3):
            people = json.loads(SAMPLE)["nguoi"]
            people[0]["danh_ba"] = True
            data = self.ok("/api/phien", {"nguoi": people + ([{"ten": "C"}] if n == 3 else [])})
            self.stop_server()
            self.start_server()
            lab = self.ok("/api/lab/" + data["id"])
            self.assertTrue(lab["nguoi"][0]["danh_ba"])
            self.assertEqual(len(lab["nguoi"]), n)

    def test_sample_and_restart(self):
        summary = self.ok(ROOT + "kiem", {"tep": SAMPLE})
        self.assertEqual(set(summary), {"nguoi", "so_tin", "tong", "tu", "den", "mui_gio"})
        self.assertEqual((summary["so_tin"], summary["tong"]), (5, 6))
        self.assertFalse(self.lab.store.sessions())
        sid = self.load()
        self.assertEqual(self.load(), sid)
        self.assertEqual(len(self.lab.store.sessions()), 1)
        self.assertEqual(self.messages(), [])
        self.assertEqual(self.call("POST", self.chat + "/gui", {"noi_dung": "x", "ma_yeu_cau": "early"})[0], 409)
        self.assertEqual(self.call("GET", self.path + "/luu")[0], 400)
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(list(pool.map(self.advance, [0, 0])), [1, 1])
        self.assertEqual(len(self.messages()), 1)
        for body in (None, {"gio": ["2026-01-05T09:10"]}):
            code, error = self.call("GET" if body is None else "POST", self.path + "/luu", body)
            self.assertEqual(code, 400)
            self.assertIn("hiện hết", error["loi"])
        self.advance(1)
        self.stop_server()
        self.start_server()
        self.assertEqual(self.ok("/api/lab/" + sid)["kich_ban"]["buoc"], 2)
        self.assertEqual(self.advance(1), 2)  # Retry without the response.
        self.assertEqual(self.advance(2), 3)
        self.assertEqual(self.messages()[2]["luc"], "2026-01-08T20:05+07:00")
        self.assertEqual(len(platform_events(self.lab.session(sid))), 4)
        for path in [self.chat + "/trang_thai", "/api/lab/" + sid, self.path + "/phat"]:
            self.assertNotIn("Đừng kể", str(self.ok(path)))
        self.assertEqual(self.advance(3), 4)
        self.assertEqual(self.messages()[3]["noi_dung"], "Đừng kể với ai nha")
        self.assertEqual(self.advance(4), 5)
        self.assertTrue(self.messages()[3]["thu_hoi"])
        self.assertNotIn("Đừng kể", str(self.messages()))
        self.assertEqual(self.advance(5, True), 6)
        self.assertEqual(self.advance(5, True), 6)
        self.assertEqual(self.save(), json.loads(SAMPLE))
        self.assertEqual(self.call("POST", self.path + "/luu", {"gio": []}, operator=False)[0], 403)
        self.ok(self.chat + "/gui", {"noi_dung": "Sau đó", "ma_yeu_cau": "more"})
        again = self.save()
        self.assertEqual(len(again["su_kien"]), 7)
        self.assertGreaterEqual(again["su_kien"][-1]["luc"], "2026-01-08T20:09")

    def test_partial_batch_resumes_after_restart(self):
        sid = self.load()
        session = self.lab.session(sid)
        with patch.object(session, "withdraw", side_effect=RuntimeError("Đừng kể")):
            code, error = self.call("POST", self.path + "/phat", {"buoc": 0, "het": True})
        self.assertEqual(code, 500)
        self.assertNotIn("Đừng kể", str(error))
        self.assertEqual(len(self.messages()), 4)
        self.stop_server()
        self.start_server()
        self.assertEqual(self.advance(0, True), 6)
        self.assertEqual(self.save(), json.loads(SAMPLE))

    def test_open_tick_and_round_trip(self):
        created = self.ok("/api/phien", {"nguoi": json.loads(SAMPLE)["nguoi"]})
        self.path = ROOT + created["id"]
        a, b = (created["vai"][p]["api"] for p in "AB")
        self.ok(a + "/gui", {"noi_dung": "Một", "ma_yeu_cau": "a"})
        self.ok(b + "/gui", {"noi_dung": "Hai", "ma_yeu_cau": "b", "tra_loi": {"tin": "m1"}})
        times = [e["luc"] for e in self.ok(self.path + "/luu")["su_kien"]]
        self.ok(a + "/thu_hoi", {"tin": "m1", "ma_yeu_cau": "c"})
        self.assertEqual(self.call("POST", self.path + "/luu", {"gio": times})[0], 400)
        doc = self.save()
        session = self.lab.session(created["id"])
        self.assertEqual([s["luc"] for s in doc["su_kien"]],
                         [scenario.real_time(session.event_wall[e])[:-6] for e in ("p2", "p3", "p4")])
        self.assertEqual(doc["su_kien"][1]["tra_loi"], "m1")
        self.assertEqual(doc["su_kien"][2]["thu_hoi"], "m1")
        self.load(json.dumps(doc))
        self.assertEqual(self.advance(0, True), 3)
        self.assertEqual(self.save(), doc)

    def test_editor_masks_recalled_words(self):
        self.load()
        self.advance(0, True)
        preview = self.ok(self.path + "/luu")
        self.assertNotIn("Đừng kể", str(preview))
        self.assertEqual(preview["su_kien"][3]["xem_truoc"], "Tin đã thu hồi")

    def test_future_position(self):
        self.load()
        for end in (False, True):
            self.assertEqual(self.call("POST", self.path + "/phat", {"buoc": 1, "het": end})[0], 400)
        self.assertEqual(self.messages(), [])

    def test_import_filename_is_a_label(self):
        body = {"tep": SAMPLE, "ma_yeu_cau": "open"}
        for name in ("../bad.json", "a\\b.json", "a\nb.json", "a\u202eb.json", 42):
            self.assertEqual(self.call("POST", ROOT + "mo", dict(body, ten_tep=name))[0], 400)
        self.assertEqual(self.lab.store.sessions(), [])
        body["ten_tep"] = "Mây và Bút.JSON"
        sid = self.ok(ROOT + "mo", body)["id"]
        self.assertEqual(self.lab.session(sid).name, "Mây và Bút")
        self.assertEqual(self.ok(ROOT + "mo", body)["id"], sid)
        self.assertEqual(self.call("POST", ROOT + "mo", dict(body, ten_tep="Khác.json"))[0], 409)

    def test_retry_filename_cut_at_space(self):
        body = {"tep": SAMPLE, "ma_yeu_cau": "long", "ten_tep": "x" * 79 + " demo.json"}
        sid = self.ok(ROOT + "mo", body)["id"]
        self.assertEqual(self.ok(ROOT + "mo", body)["id"], sid)
        self.assertEqual(self.lab.session(sid).name, "x" * 79)

    def test_reserved_requests_and_controls(self):
        sid = self.load()
        for action in ("tam_loi", "cho_go"):
            self.assertEqual(self.call("POST", f"/api/inspect/{sid}/{action}",
                                       {"bat": True, "ma_yeu_cau": action})[0], 409)
        self.assertEqual(self.call("POST", ROOT + "mo", {"tep": SAMPLE.replace("Bút", "Mực"),
                                                        "ma_yeu_cau": "open"})[0], 409)
        self.advance(0, True)
        self.assertEqual(self.call("POST", self.chat + "/gui",
                                   {"ma_yeu_cau": "scenario-6", "noi_dung": "Thêm"})[0], 409)
        self.assertEqual(len(self.messages()), 5)

    def test_manual_elapsed_after_restart(self):
        self.load()
        with patch("time.time_ns", return_value=1800000000000000000):
            self.advance(0, True)
        self.stop_server()
        self.start_server()
        with patch("time.time_ns", return_value=1800000123000000000):
            self.ok(self.chat + "/gui", {"ma_yeu_cau": "manual", "noi_dung": "Thêm"})
        self.assertEqual(self.messages()[-1]["luc"], "2026-01-08T20:11:03+07:00")

    def test_scroll_target_is_committed(self):
        self.load()
        path = self.path + "/phat"
        self.assertEqual(self.ok(path), {"buoc": 0, "tong": 6, "luc": None})
        for i, step in enumerate(json.loads(SAMPLE)["su_kien"]):
            status = self.ok(path, {"buoc": i, "het": False})
            self.assertEqual(status["tin"], step.get("tin") or step["thu_hoi"])
            self.assertEqual(status["thu_hoi"], "thu_hoi" in step)

    def test_no_progress_aborts(self):
        playback = scenario.Playback(json.loads(SAMPLE))
        playback.applied({"loai": "tin"}, 1)
        self.assertEqual(playback.position, 1)
        playback.applied({"loai": "bien_nhan"}, 2)
        self.assertEqual(playback.position, 1)
        for wall in range(3, 6):
            playback.applied({"loai": "tin"}, wall)
        playback.applied({"loai": "thu_hoi_tin"}, 6)
        self.assertEqual(playback.position, 5)
        # Fail even if both the cursor increment and the loop guard disappear.
        session = Mock()
        session.send.side_effect = [None, AssertionError("repeated a stalled step")]
        with self.assertRaises(RuntimeError):
            playback.advance(session, 5, True)
        session.send.assert_called_once()

    def test_final_edit_replies_and_recall(self):
        created = self.ok("/api/phien", {"nguoi": json.loads(SAMPLE)["nguoi"]})
        self.path = ROOT + created["id"]
        a, b = (created["vai"][p]["api"] for p in "AB")
        self.ok(a + "/gui", {"noi_dung": "Cũ", "ma_yeu_cau": "a"})
        original = self.ok(self.path + "/luu")["su_kien"][0]["luc"]
        self.ok(a + "/sua", {"tin": "m1", "noi_dung": "Mới", "ma_yeu_cau": "edit1"})
        self.ok(b + "/gui", {"noi_dung": "Hai", "ma_yeu_cau": "b", "tra_loi": {"tin": "m1"}})
        self.ok(a + "/sua", {"tin": "m1", "noi_dung": "Cuối", "ma_yeu_cau": "edit2"})
        self.assertEqual(self.ok(self.path + "/luu")["su_kien"][0]["xem_truoc"], "Cuối")
        self.ok(a + "/thu_hoi", {"tin": "m1", "ma_yeu_cau": "c"})
        self.assertNotIn("Cuối", str(self.ok(self.path + "/luu")))
        doc = self.save()
        self.assertEqual(doc["su_kien"][0], {"tin": "m1", "tu": "A", "chu": "Cuối", "luc": original})
        self.assertEqual(doc["su_kien"][1]["tra_loi"], "m1")
        self.load(json.dumps(doc))
        self.assertEqual(self.advance(0, True), 3)
        self.assertEqual(self.save(), doc)

    def test_rollback_can_be_fixed_and_hidden_seconds_tie(self):
        created = self.ok("/api/phien", {"nguoi": json.loads(SAMPLE)["nguoi"]})
        self.path = ROOT + created["id"]
        for i in range(2):
            with patch("time.time_ns", return_value=1800000000000000000 - i * 60_000_000_000):
                self.ok(created["vai"]["A"]["api"] + "/gui", {"noi_dung": "Tin", "ma_yeu_cau": str(i)})
        path = self.path + "/luu"
        times = [step["luc"] for step in self.ok(path)["su_kien"]]
        self.assertEqual(self.call("POST", path, {"gio": times})[0], 400)
        first = "2026-01-05T18:10:50.123456"
        doc = self.ok(path, {"gio": [first, "2026-01-05T18:10:05"]})
        self.assertEqual(doc["su_kien"][1]["luc"], first)
        doc["su_kien"][1]["luc"] = "2026-01-05T18:10"
        self.load(json.dumps(doc))
        self.advance(0, True)
        self.assertEqual(self.save()["su_kien"][1]["luc"], first)

    def test_import_hints(self):
        for raw, hint in [("{", "Hoặc lưu lại bằng nút Lưu thành tệp."), ("{}", "Lưu thành tệp"),
                          (SAMPLE.replace('"tu": "B"', '"tu": "Bút"'), "Dùng A cho Mây, B cho Bút.")]:
            with self.subTest(hint=hint):
                code, value = self.call("POST", ROOT + "kiem", {"tep": raw})
                self.assertEqual(code, 400)
                self.assertIn(hint, value["loi"])

    def test_unsupported_sessions(self):
        people = json.loads(SAMPLE)["nguoi"]
        for case, reason in [("three", "ba người"), ("file", "tệp hoặc tin thoại")]:
            created = self.ok("/api/phien", {"nguoi": people + ([{"ten": "C"}] if case == "three" else [])})
            chat = created["vai"]["A"]["api"]
            if case == "file":
                self.ok(chat + "/gui", {"tep": [{"ten": "a.txt", "base64": "YQ=="}], "ma_yeu_cau": "file"})
            code, data = self.call("GET", ROOT + created["id"] + "/luu")
            self.assertEqual(code, 400)
            self.assertIn(reason, data["loi"])


class ProcessorInput(HttpBase):
    mode = TEST

    def setUp(self):
        super().setUp()
        self.inputs = []
        step = Probe.step

        def capture(probe, ctx):
            result = step(probe, ctx)
            self.inputs.append(deepcopy((ctx.moc, ctx.su_kien, ctx.lich_su, ctx.hoi_thoai,
                                         ctx.nho.moc, ctx.nho.reads, sorted(ctx.nho.writes))))
            return result

        hook = patch.object(Probe, "step", capture)
        hook.start()
        self.addCleanup(hook.stop)

    def wait_for(self, count):
        end = time.monotonic() + 5
        while len(self.inputs) < count and time.monotonic() < end:
            time.sleep(.01)
        self.assertEqual(len(self.inputs), count)

    def test_processor_calendar_limits(self):
        self.assertEqual(processor_minute("0001-01-01T00:00+14:00"), "0001-01-01T00:00+07:00")
        self.assertEqual(processor_minute("9999-12-31T23:59-14:00"), "9999-12-31T23:59+07:00")

    def test_same_processor_minutes_across_sources(self):
        doc = json.loads(SAMPLE)
        doc["mui_gio"] = "-03:30"
        doc["su_kien"] = doc["su_kien"][:2]
        doc["su_kien"][0]["luc"] = "2026-01-04T22:40:01.5"
        doc["su_kien"][1]["luc"] = "2026-01-04T22:40:12"
        stamp = int(datetime.fromisoformat("2026-01-05T09:10:00+07:00").timestamp()) * 10**9
        live = self.call("POST", "/api/phien", {"nguoi": doc["nguoi"]})[1]
        for i, step in enumerate(doc["su_kien"]):
            body = {"noi_dung": step["chu"], "ma_yeu_cau": str(i)}
            if i:
                body["tra_loi"] = {"tin": "m1"}
            with patch("time.time_ns", return_value=stamp + i * 10**9 + 123456789):
                self.assertEqual(self.call("POST", live["vai"][step["tu"]]["api"] + "/gui", body)[0], 200)
        self.wait_for(3)
        opened = self.call("POST", ROOT + "mo", {"tep": json.dumps(doc), "ma_yeu_cau": "open"})[1]
        sid = opened["id"]
        path = ROOT + sid
        with patch("time.time_ns", return_value=stamp):
            self.assertEqual(self.call("POST", path + "/phat", {"buoc": 0, "het": True})[0], 200)
        self.wait_for(6)
        self.assertEqual(self.inputs[:3], self.inputs[3:])
        self.assertEqual([row[1]["luc"] for row in self.inputs[1:3]], ["2026-01-05T09:10+07:00"] * 2)
        self.assertEqual([m["tin"] for m in self.inputs[2][2]], ["m1", "m2"])
        self.stop_server()
        self.start_server()
        times = [step["luc"] for step in doc["su_kien"]]
        self.assertEqual(self.call("POST", path + "/luu", {"gio": times})[1], doc)
        chat = self.call("GET", "/api/lab/" + sid)[1]["vai"]["A"]["api"]
        with patch("time.time_ns", return_value=stamp + 61_123_456_789):
            self.assertEqual(self.call("POST", chat + "/gui", {"ma_yeu_cau": "extra", "noi_dung": "Ba"})[0], 200)
        self.wait_for(7)
        self.assertEqual(self.inputs[6][1]["luc"], "2026-01-05T09:11+07:00")
        self.assertEqual([m["luc"] for m in self.inputs[6][2]],
                         ["2026-01-05T09:10+07:00"] * 2 + ["2026-01-05T09:11+07:00"])
        with self.lab.lock:
            session = self.lab.session(sid)
            self.assertEqual(session.event_time["p4"], "2026-01-04T22:41:13.123456-03:30")
            self.lab.runs.select(session, "thu-b", "again")
        self.wait_for(11)
        self.assertEqual(self.inputs[3:7], self.inputs[7:])

    def test_identical_opening_input(self):
        code, _ = self.call("POST", "/api/phien", {"nguoi": json.loads(SAMPLE)["nguoi"]})
        self.assertIn(code, (200, 201))
        self.wait_for(1)
        code, _ = self.call("POST", ROOT + "mo", {"tep": SAMPLE, "ma_yeu_cau": "open", "ten_tep": "Demo.json"})
        self.assertEqual(code, 200)
        self.wait_for(2)
        self.assertEqual(self.inputs[0], self.inputs[1])
        self.assertNotIn("luc", self.inputs[0][1])
        self.assertEqual(self.inputs[0][2], [])

    def test_same_input_through_third_message(self):
        other = json.loads(SAMPLE)
        other["nguoi"][0]["ten"] = "Khác"
        other["su_kien"] = other["su_kien"][:4]
        other["su_kien"][3]["chu"] = "Kết khác"
        for i, raw in enumerate((SAMPLE, json.dumps(other))):
            code, data = self.call("POST", ROOT + "mo", {"ma_yeu_cau": str(i), "tep": raw, "ten_tep": f"Demo{i}.json"})
            self.assertEqual(code, 200)
            sid = data["id"]
            self.assertEqual(self.lab.session(sid).name, f"Demo{i}")
            path = ROOT + sid + "/phat"
            self.assertEqual(self.call("POST", path, {"buoc": 0, "het": False})[0], 200)
            if i:
                with self.lab.lock:
                    session = self.lab.session(sid)
                    session.receipts("A", [{"tin": "m1", "ban": 1, "muc": "doc"}], "tab", True)
                    self.assertEqual(len(platform_events(session)), 4)
            for pos in (1, 2):
                self.assertEqual(self.call("POST", path, {"buoc": pos, "het": False})[0], 200)
            self.wait_for(4)
            if not i:
                first = self.inputs
                self.inputs = []
        self.assertEqual(first, self.inputs)
        self.assertEqual([row[0] for row in first], [1, 2, 3, 4])
        self.assertNotIn("luc", first[0][1])
        self.assertEqual(first[3][1]["luc"], "2026-01-08T20:05+07:00")
        self.assertEqual(first[3][2][1]["luc"], "2026-01-05T09:12+07:00")
        self.assertEqual(set(first[3][1]), {"id", "moc", "loai", "hoi_thoai", "luc", "tin", "ban", "nguoi_gui", "phan"})
        self.assertEqual(set(first[3][3][0]), {"hoi_thoai", "thanh_vien", "bao_ve"})
        self.assertNotIn("Đừng kể", str(first))
        self.assertNotIn("Bút", str(first))
        self.assertNotIn("Demo", str(first))
        self.assertNotIn("danh_ba", str(first))

    def test_batch_replay_and_receipt_offsets(self):
        code, data = self.call("POST", ROOT + "mo", {"tep": SAMPLE, "ma_yeu_cau": "batch"})
        self.assertEqual(code, 200)
        sid = data["id"]
        path = ROOT + sid + "/phat"
        self.assertEqual(self.call("POST", path, {"buoc": 0, "het": False})[0], 200)
        with self.lab.lock:
            session = self.lab.session(sid)
            session.receipts("A", [{"tin": "m1", "ban": 1, "muc": "doc"}], "tab", True)
        self.assertEqual(self.call("POST", path, {"buoc": 1, "het": True})[0], 200)
        self.wait_for(7)
        with self.lab.lock:
            self.lab.runs.select(session, "thu-b", "other")
        self.wait_for(14)
        self.assertEqual(self.inputs[:7], self.inputs[7:])
        self.assertNotIn("Đừng kể", str(self.inputs[:4]))
        self.assertNotIn("thu_hoi", str(self.inputs[4]))
        self.assertEqual(self.inputs[5][1]["luc"], "2026-01-08T20:07+07:00")
        self.assertEqual(self.inputs[5][2][-1]["moc_thu_hoi"], 6)
        self.assertEqual(self.inputs[6][5]["dan_xuat:m2.v1.c1"], 3)
        # The Inspector still navigates by platform offsets including the two receipts.
        with self.lab.lock:
            detail = self.lab.runs.step_view(session, "thu-a", 9)
        self.assertEqual(detail["doc_nho"]["dan_xuat:m2.v1.c1"], 5)

    def test_file_name_and_contact_not_delivered(self):
        people = json.loads(SAMPLE)["nguoi"]
        people[0]["danh_ba"] = True
        data = self.call("POST", "/api/phien", {"nguoi": people})[1]
        chat = data["vai"]["A"]["api"]
        code, _ = self.call("POST", chat + "/gui", {"ma_yeu_cau": "one",
                                                  "tep": [{"ten": "secret.txt", "base64": "YQ=="}]})
        self.assertEqual(code, 200)
        self.wait_for(2)
        self.assertNotIn("danh_ba", str(self.inputs))
        self.assertNotIn("secret.txt", str(self.inputs))
        self.assertIn("tai_san", self.inputs[1][1]["phan"][0])

    def test_live_clock_and_reconstructed_history(self):
        data = self.call("POST", "/api/phien", {"nguoi": json.loads(SAMPLE)["nguoi"], "ten": "Riêng"})[1]
        chat = data["vai"]["A"]["api"]
        self.call("POST", chat + "/gui", {"ma_yeu_cau": "one", "noi_dung": "Lời"})
        self.call("POST", chat + "/thu_hoi", {"ma_yeu_cau": "two", "tin": "m1"})
        self.wait_for(3)
        with self.lab.lock:
            session = self.lab.session(data["id"])
            self.lab.runs.select(session, "thu-b", "other")
        self.wait_for(6)
        self.assertEqual(self.inputs[:3], self.inputs[3:])
        self.assertNotIn("luc", self.inputs[0][1])
        for _, event, *_ in self.inputs[1:3]:
            raw = scenario.real_time(session.event_wall[event["id"]])
            self.assertEqual(session.event_time[event["id"]], raw)
            self.assertEqual(event["luc"], raw[:16] + "+07:00")
        self.assertNotIn("Riêng", str(self.inputs))
        self.assertNotIn("thu_hoi", self.inputs[1][2][0])
        self.assertTrue(self.inputs[2][2][0]["thu_hoi"])
        self.assertEqual(self.inputs[2][2][0]["phan"][0]["noi_dung"], "Lời")
