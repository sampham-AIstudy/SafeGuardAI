"""Technical checks for Core selection, isolated per-version runs and the point-in-time gate.

Uses only the labelled test processors (thu-a newest, thu-b older) and minimal fictional messages. No Core,
retired system or model runs. Run from the repository root:

    python3 -m unittest simulator.lab.test_core_runs -v
"""

import base64
import hashlib
import json
import secrets
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
from http.client import HTTPConnection
from pathlib import Path
from unittest import mock

from simulator.lab.fixtures import legacy_access
from simulator.lab.fixtures.retired import recorded_command, use_recording
from simulator.lab.core_runs import Memory, NORMAL, TEST, platform_events, record_text
from simulator.lab.lab_thu import TestProcessor
from simulator.lab.server import Lab, chat_state, inspect_state, received_inputs, serve
from simulator.lab.session import FORMAT2, FORMAT3, SAFEGUARD, Refused, Session, Store

SAMPLES = Path(__file__).resolve().parents[1] / "messaging" / "mau"
PNG = (SAMPLES / "hoa-don-hu-cau.png").read_bytes()
H1 = "hoi-thoai-1"
PEOPLE3 = [{"ten": "Mây", "bao_ve": True}, {"ten": "Sỏi"}, {"ten": "Bút"}]


class Holds:
    """Block a processor before a chosen step until released."""

    def __init__(self):
        self.gates, self.reached = {}, {}
        self.calls = []

    def hold(self, core, moc):
        self.gates[(core, moc)] = threading.Event()
        self.reached[(core, moc)] = threading.Event()

    def release(self, core, moc):
        self.gates[(core, moc)].set()

    def __call__(self, core, moc):
        self.calls.append((core, moc))
        if (core, moc) in self.gates:
            self.reached[(core, moc)].set()
            self.gates[(core, moc)].wait(20)


class Base(unittest.TestCase):
    mode = TEST

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = str(Path(self.tmp.name) / "lab.sqlite3")
        self.holds = Holds()
        self.failing = set()
        self.lab = self.open_lab()

    def tearDown(self):
        for gate in self.holds.gates.values():
            gate.set()
        self.lab.close()
        self.tmp.cleanup()

    def open_lab(self, hooks=True):
        hooks = {"truoc_buoc": self.holds, "loi_tai": lambda core, moc: (core, moc) in self.failing} if hooks else None
        return Lab(self.db, run_clock=False, mode=self.mode, hooks=hooks)

    def create(self):
        with self.lab.lock:
            session = Session.create(self.lab.store, people=PEOPLE3, dinh_dang=FORMAT3)
            self.lab.sessions[session.id] = session
            self.lab.schedule[session.id] = (time.monotonic_ns(), session.open_tick)
            self.lab.runs.on_create(session)
        return session

    def send(self, s, who, text=None, files=None, conv=H1):
        with self.lab.lock:
            result = s.send(who, text, "rq-" + secrets.token_hex(6), files=files, conv=conv)
            self.lab.runs.after_change(s)
        return result["tin"]

    def edit(self, s, who, tin, text):
        with self.lab.lock:
            s.edit(who, tin, text, "rq-" + secrets.token_hex(6))
            self.lab.runs.after_change(s)

    def revoke(self, s, who, tin, code):
        with self.lab.lock:
            legacy_access.permission(s, who, tin, False, "rq-" + secrets.token_hex(6), phan=code)
            self.lab.runs.after_change(s)

    def select(self, s, core):
        with self.lab.lock:
            return self.lab.runs.select(s, core, "chon-" + secrets.token_hex(6))

    def wait(self, cond, timeout=15):
        end = time.time() + timeout
        while time.time() < end:
            with self.lab.lock:
                if cond():
                    return
            time.sleep(0.01)
        self.fail_now("timed out waiting")

    def fail_now(self, message):
        raise AssertionError(message)

    def caught_up(self, s, core):
        def check():
            block = self.lab.runs.core_block(s)
            item = next(i for i in block["ds"] if i["ma"] == core)
            return item["trang_thai"] == "theo_kip"
        self.wait(check)

    def rows(self, s, core):
        with self.lab.lock:
            cur = self.lab.store.db.execute(
                "SELECT moc, trang_thai, che_do_xu_ly, dau_vao, ket_qua, an_sau, doc_nho, xong_sau_bo_chon, lan "
                "FROM core_buoc WHERE phien=? AND core=?", (s.id, core))
            keys = ("moc", "trang_thai", "che_do", "dau_vao", "ket_qua", "an_sau", "doc_nho", "sau_bo_chon", "lan")
            return {r[0]: dict(zip(keys, map(record_text, r))) for r in cur.fetchall()}

    def memory(self, s, core):
        with self.lab.lock:
            return self.lab.store.db.execute("SELECT khoa, gia_tri, nguon, moc FROM core_nho WHERE phien=? AND core=?",
                                             (s.id, core)).fetchall()

    def moc_of(self, s, tin, kind="tin"):
        with self.lab.lock:
            return next(n for n, e in enumerate(platform_events(s), 1) if e.get("tin") == tin and e["loai"] == kind)

    def dau(self, s, core):
        with self.lab.lock:
            return self.lab.runs._run(s.id, core)["dau"]

    def story(self, s, upto=8):
        """Tin 2 is an invoice image, tin 6 asks for a transfer, tin 8 cancels it."""
        self.cancel = "HUY-" + secrets.token_hex(4)
        texts = {1: "Chào chị, em gửi hóa đơn", 3: "Để chị xem", 4: "Hóa đơn mười hai triệu",
                 5: "Ừ", 6: "Chị chuyển giúp em sang tài khoản mới", 7: "Để chị kiểm tra",
                 8: "Thôi chị đừng chuyển nữa, em hủy yêu cầu " + self.cancel}
        for number in range(1, upto + 1):
            who = "B" if number in (1, 2, 4, 6, 8) else "A"
            if number == 2:
                self.send(s, who, files=[{"ten": "hoa-don.png", "du_lieu": PNG}])
            else:
                self.send(s, who, texts[number])


class SelectionTest(Base):
    def test_return_only_processes_missing_steps_even_after_restart(self):
        s = self.create()
        self.send(s, "B", "original")
        self.caught_up(s, "thu-a")
        a = self.lab.runs.steps(s, "thu-a")
        original = self.lab.runs.step_view(s, "thu-a", 3, True)
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        self.assertCountEqual(self.holds.calls, [(core, k) for core in ("thu-a", "thu-b") for k in range(1, 4)])
        self.assertNotEqual(self.dau(s, "thu-a"), self.dau(s, "thu-b"))
        self.send(s, "B", "on B")
        self.caught_up(s, "thu-b")
        self.lab.close()
        self.lab = self.open_lab()
        s = self.lab.session(s.id)
        with self.lab.lock:
            for duplicate in (False, True):
                answer = self.lab.runs.select(s, "thu-a", "back")
                self.assertEqual(answer["trung_yeu_cau"], duplicate)
        self.caught_up(s, "thu-a")
        self.send(s, "A", "on A")
        self.caught_up(s, "thu-a")
        self.assertEqual(self.holds.calls[6:], [("thu-b", 4), ("thu-a", 4), ("thu-a", 5)])
        self.assertEqual(self.lab.runs.step_view(s, "thu-a", 3, True), original)
        steps = self.lab.runs.steps(s, "thu-a")
        self.assertEqual(steps["luot"], a["luot"])
        self.assertEqual(steps["buoc"][:3], a["buoc"])
        self.assertEqual([r["che_do_xu_ly"] for r in steps["buoc"]], ["truc_tiep"] * 3 + ["dung_lai", "truc_tiep"])
        self.assertEqual(self.lab.runs.step_view(s, "thu-a", 4)["doc_nho"]["dan_xuat:m1.v1.c1"], 3)
        self.assertTrue(all(r["nen_tang"]["luot"] == a["luot"] for r in steps["buoc"]))
        self.assert_isolated(s)

    def test_creation_selects_newest_and_processes_without_inspector(self):
        s = self.create()
        with self.lab.lock:
            block = self.lab.runs.core_block(s)
        self.assertEqual(block["dang_chon"], "thu-a")
        self.assertEqual(block["lan_chon"]["ly_do"], "tu_chon_moi_nhat")
        self.story(s)
        self.caught_up(s, "thu-a")
        rows = self.rows(s, "thu-a")
        core_mocs = [n for n, e in enumerate(platform_events(s), 1) if e["loai"] != "bien_nhan"]
        self.assertEqual(sorted(rows), core_mocs)
        self.assertTrue(all(r["trang_thai"] == "xong" and r["che_do"] == "truc_tiep" for r in rows.values()))
        with self.lab.lock:
            decisions = self.lab.runs.decisions(s)["quyet_dinh"]
        self.assertEqual({d["quyet_dinh"] for d in decisions}, {"khong_canh_bao"})
        self.assertEqual(s.engine.screen_entry("A", conv=H1), None)   # No card is fabricated.

    def test_switch_to_b_at_8_then_9_then_back_to_a(self):
        s = self.create()
        self.story(s)
        self.caught_up(s, "thu-a")
        a_before = {k: v["ket_qua"] for k, v in self.rows(s, "thu-a").items()}
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")       # No Inspector request was made.
        b = self.rows(s, "thu-b")
        m6, m8 = self.moc_of(s, "m6"), self.moc_of(s, "m8")
        self.assertEqual(sorted(b), sorted(a_before))
        self.assertTrue(all(r["che_do"] == "dung_lai" for r in b.values()))
        at6, at8 = json.loads(b[m6]["dau_vao"]), json.loads(b[m8]["dau_vao"])
        self.assertNotIn(self.cancel, b[m6]["dau_vao"] + b[m6]["ket_qua"])
        self.assertEqual([m["tin"] for m in at6["lich_su"]], [f"m{i}" for i in range(1, 7)])
        self.assertIn(self.cancel, b[m8]["dau_vao"])
        self.assertIn(self.cancel, b[m8]["ket_qua"])
        self.assertEqual(at8["su_kien"]["tin"], "m8")
        with self.lab.lock:
            view6 = self.lab.runs.step_view(s, "thu-b", m6)
        self.assertEqual((view6["trang_thai"], view6["che_do_xu_ly"]), ("xong", "dung_lai"))
        self.assertEqual(view6["nen_tang"]["che_do_xu_ly"], "dung_lai")
        self.assertFalse(view6["nen_tang"]["phat_vao_chat"])
        tin9 = "TUONGLAI-" + secrets.token_hex(4)
        self.send(s, "B", "Tin chín " + tin9)
        m9 = self.moc_of(s, "m9")
        self.caught_up(s, "thu-b")
        b = self.rows(s, "thu-b")
        self.assertEqual((b[m9]["trang_thai"], b[m9]["che_do"]), ("xong", "truc_tiep"))
        self.assertNotIn(m9, self.rows(s, "thu-a"))
        self.assertTrue(all(tin9 not in r["dau_vao"] + r["ket_qua"] for k, r in b.items() if k < m9))
        with self.lab.lock:
            decided = {(d["core"], d["moc"]) for d in self.lab.runs.decisions(s)["quyet_dinh"]}
        self.assertIn(("thu-b", m9), decided)
        self.assertTrue({("thu-b", k) for k in a_before} <= decided)
        self.assertEqual(s.engine.plat.log, [])
        self.select(s, "thu-a")
        self.caught_up(s, "thu-a")
        a = self.rows(s, "thu-a")
        self.assertEqual((a[m9]["trang_thai"], a[m9]["che_do"]), ("xong", "dung_lai"))
        self.assertIn(tin9, a[m9]["dau_vao"])
        self.assertEqual({k: v["ket_qua"] for k, v in a.items() if k < m9}, a_before)
        self.assertEqual(self.lab.runs.decisions(s, "thu-a")["quyet_dinh"][-1]["che_do_xu_ly"], "dung_lai")
        self.assert_isolated(s)

    def test_reconstructed_intervention_is_recorded_once_but_never_dispatched(self):
        s = self.create()
        self.story(s, upto=2)
        self.caught_up(s, "thu-a")
        before = self.lab.runs.decisions(s, "thu-a")
        with mock.patch("simulator.lab.core_runs._policy", return_value=("canh_bao", True, "test")) as policy:
            self.select(s, "thu-b")
            self.caught_up(s, "thu-b")
            self.select(s, "thu-b")
            self.wait(lambda: not self.lab.runs.busy(s.id))
        records = self.lab.runs.decisions(s, "thu-b")["quyet_dinh"]
        self.assertCountEqual([d["moc"] for d in records], [1, 2, 3, 4])
        self.assertCountEqual([call.args[1]["su_kien"] for call in policy.call_args_list], ["p1", "p1", "p2", "p3"])
        for d in records:
            self.assertEqual((d["che_do_xu_ly"], d["quyet_dinh"], d["can_thiep"], d["phat_vao_chat"]),
                             ("dung_lai", "canh_bao", True, False))
        self.assertEqual(before, self.lab.runs.decisions(s, "thu-a"))
        self.assertEqual(s.engine.plat.log, [])
        self.lab.close()
        self.lab = self.open_lab()
        with self.lab.lock:
            restored = self.lab.session(s.id)
            self.assertEqual(records, self.lab.runs.decisions(restored, "thu-b")["quyet_dinh"])
            self.assertEqual(restored.engine.plat.log, [])

    def assert_isolated(self, s):
        """No step, result or memory row of one version contains the other version's marker."""
        marks = {"thu-a": self.dau(s, "thu-a"), "thu-b": self.dau(s, "thu-b")}
        for core, other in (("thu-a", "thu-b"), ("thu-b", "thu-a")):
            for row in self.rows(s, core).values():
                text = json.dumps(row, ensure_ascii=False)
                self.assertNotIn(marks[other], text)
                for key, moc in json.loads(row["doc_nho"] or "{}").items():
                    self.assertLessEqual(moc, row["moc"])
            for key, value, sources, moc in self.memory(s, core):
                self.assertNotIn(marks[other], value)
                self.assertIn(marks[core], value)

    def test_edit_after_moc_stays_out_of_that_moc(self):
        s = self.create()
        self.story(s, upto=6)
        marker = "SUA-" + secrets.token_hex(4)
        self.edit(s, "B", "m6", "Đã sửa: em hủy " + marker)
        self.caught_up(s, "thu-a")
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        m6, edit = self.moc_of(s, "m6"), self.moc_of(s, "m6", "sua")
        b = self.rows(s, "thu-b")
        self.assertNotIn(marker, b[m6]["dau_vao"] + b[m6]["ket_qua"])
        self.assertIn(marker, b[edit]["dau_vao"])
        with self.lab.lock:
            view = self.lab.runs.step_view(s, "thu-b", m6)
        self.assertIn({"tin": "m6", "ban_tai_moc": 1, "ban_hien_hanh": 2, "ly_do": "da_sua_sau_moc"},
                      view["khac_luc_dau"])

    def test_late_result_of_deselected_version_stays_with_it(self):
        s = self.create()
        self.story(s)
        self.caught_up(s, "thu-a")
        m9 = len(platform_events(s)) + 1
        self.holds.hold("thu-a", m9)
        self.send(s, "B", "Tin chín")
        self.assertTrue(self.holds.reached[("thu-a", m9)].wait(10))
        self.select(s, "thu-b")
        self.wait(lambda: self.rows(s, "thu-b").get(m9, {}).get("trang_thai") == "xong")
        with self.lab.lock:
            self.assertEqual(self.lab.runs.step_view(s, "thu-a", m9)["trang_thai"], "dang_xu_ly")
            b9 = self.lab.runs.step_view(s, "thu-b", m9)
        self.assertNotIn(self.dau(s, "thu-a"), json.dumps(b9, ensure_ascii=False))
        self.holds.release("thu-a", m9)
        self.wait(lambda: self.rows(s, "thu-a")[m9]["trang_thai"] == "xong")
        a9 = self.rows(s, "thu-a")[m9]
        self.assertEqual((a9["sau_bo_chon"], a9["che_do"]), (1, "truc_tiep"))
        with self.lab.lock:
            self.assertEqual(self.lab.runs.selection(s.id)["core"], "thu-b")
            decided = {(d["core"], d["moc"]) for d in self.lab.runs.decisions(s)["quyet_dinh"]}
            self.assertEqual(self.lab.runs.step_view(s, "thu-a", m9)["ly_do_chua_xet"], "bo_chon_truoc_khi_xong")
        self.assertNotIn(("thu-a", m9), decided)
        self.send(s, "B", "Tin mười")
        self.caught_up(s, "thu-b")
        self.wait(lambda: not any(t.is_alive() for (sid, c, conv), t in self.lab.runs.threads.items() if c == "thu-a"))
        self.assertNotIn(m9 + 1, self.rows(s, "thu-a"))
        self.assertIn(m9 + 1, self.rows(s, "thu-b"))

    def test_failed_switch_keeps_prior_selection_memory_and_decisions(self):
        s = self.create()
        self.story(s, upto=1)
        self.caught_up(s, "thu-a")
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        runs = self.lab.runs

        def snapshot():
            return (runs.selection(s.id), runs._run(s.id, "thu-a"), self.rows(s, "thu-a"),
                    self.memory(s, "thu-a"), runs.decisions(s))

        with self.lab.lock:
            original = snapshot()
            with mock.patch.object(runs, "_choose", side_effect=RuntimeError("selection failed")):
                with self.assertRaisesRegex(RuntimeError, "selection failed"):
                    runs.select(s, "thu-a", "switch")
            self.assertEqual(snapshot(), original)

    def test_reselect_a_does_not_admit_old_a3_after_live_b4(self):
        s = self.create()
        self.caught_up(s, "thu-a")
        self.holds.hold("thu-a", 3)
        self.send(s, "A", "OLD")
        self.assertTrue(self.holds.reached["thu-a", 3].wait(5))
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        self.send(s, "A", "WHEN-B")
        self.caught_up(s, "thu-b")
        self.select(s, "thu-a")
        self.holds.release("thu-a", 3)
        self.caught_up(s, "thu-a")
        self.send(s, "A", "NEW")
        self.caught_up(s, "thu-a")
        with self.lab.lock:
            old = self.lab.runs.step_view(s, "thu-a", 3)
            self.assertTrue(old["xong_sau_bo_chon"])
            self.assertIsNone(old["nen_tang"])
            self.assertEqual(self.lab.runs.step_view(s, "thu-a", 4)["che_do_xu_ly"], "dung_lai")
            decisions = self.lab.runs.decisions(s)["quyet_dinh"]
            self.assertCountEqual([(d["core"], d["moc"]) for d in decisions if d["che_do_xu_ly"] == "truc_tiep"],
                             [("thu-a", 1), ("thu-a", 2), ("thu-b", 4), ("thu-a", 5)])
            self.assertNotIn(("thu-a", 3), [(d["core"], d["moc"]) for d in decisions])
            self.assertIn(("thu-a", 4, "dung_lai"), [(d["core"], d["moc"], d["che_do_xu_ly"]) for d in decisions])
            self.assertEqual(s.engine.plat.log, [])

    def test_error_is_shown_for_that_version_and_retried_on_reselect(self):
        s = self.create()
        self.story(s)
        self.caught_up(s, "thu-a")
        m5 = self.moc_of(s, "m5")
        self.failing.add(("thu-b", m5))
        self.select(s, "thu-b")
        self.wait(lambda: self.rows(s, "thu-b").get(m5, {}).get("trang_thai") == "loi")
        self.wait(lambda: not self.lab.runs.busy(s.id))
        with self.lab.lock:
            later = self.lab.runs.step_view(s, "thu-b", self.moc_of(s, "m6"))
            item = next(i for i in self.lab.runs.core_block(s)["ds"] if i["ma"] == "thu-b")
            steps = self.lab.runs.steps(s, "thu-b")["buoc"]
            for row in steps:
                if row["moc"] >= m5:
                    self.assertIsNone(row["nen_tang"])
                    self.assertIsNone(row["nhan_dinh"])
                    if row["moc"] > m5:
                        self.assertIsNone(row["so_thieu"])
                    else:
                        self.assertEqual(row["so_thieu"], 0)
        self.assertEqual((later["trang_thai"], later["ly_do"]), ("chua_xu_ly", "dung_do_loi"))
        self.assertNotIn("ket_qua", later)
        self.assertEqual((item["trang_thai"], item["loi"]["moc"]), ("loi", m5))
        self.failing.clear()
        with self.lab.lock:
            self.select(s, "thu-b")
            # Hold the worker until we inspect the discarded attempt before retry.
            self.assertEqual(self.rows(s, "thu-b")[m5]["trang_thai"], "bo_do")
            retry = next(r for r in self.lab.runs.steps(s, "thu-b")["buoc"] if r["moc"] == m5)
            self.assertIsNone(retry["so_thieu"])
        self.caught_up(s, "thu-b")
        self.assertEqual(self.rows(s, "thu-b")[m5]["lan"], 2)
        self.assertCountEqual([d["moc"] for d in self.lab.runs.decisions(s, "thu-b")["quyet_dinh"]],
                         list(range(1, 11)))


class PermissionTest(Base):
    def sha_marker(self):
        return "đọc tệp " + hashlib.sha256(PNG).hexdigest()[:16]

    def all_text(self, s):
        with self.lab.lock:
            db = self.lab.store.db
            records = db.execute("SELECT dau_vao, ket_qua FROM core_buoc WHERE phien=?", (s.id,)).fetchall()
            stored = json.dumps([[record_text(value) for value in row] for row in records]
                                + db.execute("SELECT gia_tri FROM core_nho WHERE phien=?", (s.id,)).fetchall(),
                                ensure_ascii=False)
            served = []
            for core in ("thu-a", "thu-b"):
                for n in range(1, len(platform_events(s)) + 1):
                    try:
                        served.append(self.lab.runs.step_view(s, core, n, with_input=True))
                    except Refused:
                        pass
        return stored + json.dumps(served, ensure_ascii=False)

    def test_withdrawal_keeps_both_runs_and_resumes_without_recomputing(self):
        s = self.create()
        self.send(s, "B", "kept-caption", files=[{"ten": "a.png", "du_lieu": PNG}])
        self.caught_up(s, "thu-a")
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        runs = self.lab.runs

        def snapshot(core):
            return (runs.steps(s, core)["luot"], runs.step_view(s, core, 3, True), self.memory(s, core))

        with self.lab.lock:
            old = {core: snapshot(core) for core in ("thu-a", "thu-b")}
            self.assertTrue(all(len(before[2]) == 2 for before in old.values()))
            s.withdraw("B", "m1", "withdraw")
            runs.after_change(s)
            self.assertTrue(s.withdraw("B", "m1", "withdraw")["trung_yeu_cau"])
        self.caught_up(s, "thu-b")
        self.select(s, "thu-a")
        self.caught_up(s, "thu-a")
        self.assertEqual(self.holds.calls[6:], [("thu-b", 4), ("thu-a", 4)])
        with self.lab.lock:
            for core, before in old.items():
                self.assertEqual(snapshot(core), before)
                step = runs.step_view(s, core, 4, True)
                self.assertEqual(step["an_sau_xu_ly"], [])
                self.assertEqual(step["thieu_nguon"], [])
                self.assertEqual(step["ket_qua"]["trich"], before[1]["ket_qua"]["trich"])
                self.assertEqual(step["doc_nho"]["dan_xuat:m1.v1.f1"], 3)
                self.assertEqual(runs.preview(s, core, 4, "m1", "1", "f1")[1], PNG)

    def test_withdrawal_during_active_read_and_reconstruction_after_restart(self):
        s = self.create()
        self.holds.hold("thu-a", 3)
        self.send(s, "B", "first", files=[{"ten": "a.png", "du_lieu": PNG}])
        self.assertTrue(self.holds.reached["thu-a", 3].wait(5))
        self.edit(s, "B", "m1", "second")
        with self.lab.lock:
            s.withdraw("B", "m1", "withdraw")
            self.lab.runs.after_change(s)
        self.holds.release("thu-a", 3)
        self.caught_up(s, "thu-a")
        self.assertIn(self.sha_marker(), json.dumps(self.lab.runs.step_view(s, "thu-a", 3), ensure_ascii=False))
        self.lab.close()
        self.lab = self.open_lab()
        s = self.lab.session(s.id)
        observed = {}
        original = TestProcessor.step

        def capture(processor, ctx):
            if ctx.moc >= 2:
                observed[ctx.moc + 1] = (ctx.su_kien, ctx.lich_su[0], ctx.doc_tep("m1", ctx.lich_su[0]["ban"], "f1"))
            return original(processor, ctx)

        with mock.patch.object(TestProcessor, "step", capture):
            self.select(s, "thu-b")
            self.caught_up(s, "thu-b")
            self.send(s, "A", "next")
            self.caught_up(s, "thu-b")
        for k in (3, 4, 5, 6):
            step = self.lab.runs.step_view(s, "thu-b", k, True)
            event, message, data = observed[k]
            self.assertEqual(step["dau_vao"]["lich_su"][0], message)
            self.assertEqual(step["dau_vao"]["su_kien"], event)
            self.assertEqual(data, PNG)
            self.assertEqual(message["phan"][0]["noi_dung"], "first" if k == 3 else "second")
            if k < 5:
                self.assertNotIn("thu_hoi", json.dumps(step))
                self.assertNotIn("giu_noi_dung", message)
            else:
                self.assertTrue(message["thu_hoi"] and message["giu_noi_dung"])
                self.assertEqual(message["moc_thu_hoi"], 4)
        self.assertEqual(observed[5][0]["moc_thu_hoi"], 4)

    def test_old_and_new_withdrawals_coexist_without_reopening_blocked_parts(self):
        s = self.create()
        image = [{"ten": "a.png", "du_lieu": PNG}]
        with self.lab.lock:
            s.send("B", "old-secret", "1", files=image)
            legacy_access.withdraw(s, "B", "m1", "2")
            legacy_access.send(s, "B", "blocked-caption", "3", files=image)
            legacy_access.send(s, "B", "allowed-caption", "4", files=image, blocked=["f1"])
            self.lab.runs.after_change(s)
        self.caught_up(s, "thu-a")
        self.lab.close()
        self.lab = self.open_lab()
        s = self.lab.session(s.id)
        with self.lab.lock:
            for tin in ("m2", "m3"):
                s.withdraw("B", tin, "withdraw-" + tin)
            self.lab.runs.after_change(s)
        self.caught_up(s, "thu-a")
        self.lab.close()
        self.lab = self.open_lab()
        s = self.lab.session(s.id)
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        self.assertEqual(s.platform_count, 10)
        for core in ("thu-a", "thu-b"):
            step = self.lab.runs.step_view(s, core, 10, True)
            self.assertEqual(step["ket_qua"]["nguon_thay"], ["m2.v1.f1", "m3.v1.c1"])
            self.assertNotIn("old-secret", json.dumps(self.rows(s, core)))
            self.assertNotIn("blocked-caption", json.dumps(self.rows(s, core)))
            old, mixed, other = step["dau_vao"]["lich_su"]
            self.assertFalse(old["giu_noi_dung"])
            self.assertNotIn("phan", old)
            self.assertEqual([m["moc_thu_hoi"] for m in (old, mixed, other)], [3, 8, 9])
            self.assertEqual(self.lab.runs.preview(s, core, 10, "m2", "1", "f1")[1], PNG)
            for tin in ("m1", "m3"):
                with self.assertRaises(Refused):
                    self.lab.runs.preview(s, core, 10, tin, "1", "f1")
        self.assertEqual([m["giu_noi_dung"] for m in s.safeguard_view()], [False, True, True])

    def test_legacy_withdrawal_scrubs_both_runs_and_never_reopens_on_return(self):
        s = self.create()
        self.send(s, "B", "withdraw-caption", files=[{"ten": "a.png", "du_lieu": PNG}])
        self.caught_up(s, "thu-a")
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        with self.lab.lock:
            self.assertIn(self.sha_marker(), self.all_text(s))
            legacy_access.withdraw(s, "B", "m1", "withdraw")
            self.lab.runs.after_change(s)
            for core in ("thu-a", "thu-b"):
                self.assertEqual(self.memory(s, core), [])
                step = self.lab.runs.step_view(s, core, 3, True)
                self.assertEqual(step["an_sau_xu_ly"], ["m1.v1.c1", "m1.v1.f1"])
                self.assertEqual(step["doc_tep"], [])
                with self.assertRaises(Refused) as caught:
                    self.lab.runs.preview(s, core, 3, "m1", "1", "f1")
                self.assertEqual((caught.exception.status, caught.exception.code), (403, "thu_hoi"))
        self.caught_up(s, "thu-b")
        self.select(s, "thu-a")
        self.caught_up(s, "thu-a")
        self.assertEqual(self.holds.calls[-2:], [("thu-b", 4), ("thu-a", 4)])
        self.assertNotIn(self.sha_marker(), self.all_text(s))
        self.assertNotIn("withdraw-caption", self.all_text(s))
        self.assertEqual(self.lab.runs.step_view(s, "thu-a", 4)["su_kien"]["loai"], "thu_hoi_tin")

    def test_revoke_scrubs_both_running_snapshots_and_pending_writes(self):
        s = self.create()
        versions = ("thu-a", "thu-b")
        key = "dan_xuat:m2.v1.f1"
        for core in versions:
            self.holds.hold(core, 8)
        self.story(s)
        self.assertTrue(self.holds.reached["thu-a", 8].wait(5))
        self.select(s, "thu-b")
        self.assertTrue(self.holds.reached["thu-b", 8].wait(5))
        observed = []
        get = Memory.get
        with self.lab.lock:
            snapshots = {self.lab.runs.active[s.id, v, H1]: v for v in versions}
            for memory in snapshots:
                self.assertIn(self.sha_marker(), get(memory, key)["tom"])
                memory.put("pending", "private", ["m1.v1.c1", "m2.v1.f1"])

        def observe(memory, name):
            value = get(memory, name)
            if memory in snapshots and name == key:
                observed.append((snapshots[memory], value))
            return value

        self.revoke(s, "B", "m2", "f1")
        for memory in snapshots:
            self.assertIsNone(memory.get("pending"))
            self.assertFalse({key, "pending"} & memory.keys())
        self.assertNotIn(self.sha_marker(), self.all_text(s))
        with mock.patch.object(Memory, "get", observe):
            for core in versions:
                self.holds.release(core, 8)
            self.wait(lambda: not self.lab.runs.busy(s.id))
        self.assertCountEqual(observed, [(v, None) for v in versions for _ in range(2)])
        for core in versions:
            stored = self.rows(s, core)[8]
            self.assertEqual(stored["trang_thai"], "xong")
            self.assertNotIn(self.sha_marker(), stored["ket_qua"])
            self.assertFalse(any(k.removeprefix(H1 + ":") in (key, "pending") for k, *_ in self.memory(s, core)))
            with self.lab.lock:
                shown = self.lab.runs.step_view(s, core, 8, with_input=True)
            self.assertTrue(shown["can_xet_lai"])
            self.assertNotIn(key, shown["doc_nho"])
            self.assertEqual(shown["doc_tep"], [])
            self.assertNotIn(self.sha_marker(), json.dumps(shown, ensure_ascii=False))
        self.assertNotIn(self.sha_marker(), self.all_text(s))

    def test_regrant_only_allows_a_fresh_step_to_read_the_image(self):
        s = self.create()
        self.story(s, upto=6)
        self.caught_up(s, "thu-a")
        self.holds.hold("thu-b", 8)
        self.select(s, "thu-b")
        self.assertTrue(self.holds.reached["thu-b", 8].wait(5))
        self.revoke(s, "B", "m2", "f1")
        with self.lab.lock:
            legacy_access.permission(s, "B", "m2", True, "grant", phan="f1")
            self.lab.runs.after_change(s)
            memory = self.lab.runs.active[s.id, "thu-b", H1]
            self.assertIsNone(memory.get("dan_xuat:m2.v1.f1"))
        self.holds.release("thu-b", 8)
        self.caught_up(s, "thu-b")
        rows = self.rows(s, "thu-b")
        for k in (8, 9):
            self.assertNotIn(self.sha_marker(), rows[k]["ket_qua"])
        self.assertIn(self.sha_marker(), rows[10]["ket_qua"])
        with self.lab.lock:
            old = self.lab.runs.step_view(s, "thu-b", 8, with_input=True)
            self.assertIn("m2.v1.f1", old["an_sau_xu_ly"])
            self.assertEqual(old["doc_tep"], [])
            self.assertNotIn("dan_xuat:m2.v1.f1", old["doc_nho"])
            self.assertNotIn(self.sha_marker(), json.dumps(old, ensure_ascii=False))

    def test_replayed_revocation_purges_memory_even_if_already_regranted(self):
        s = self.create()
        self.story(s, upto=2)
        self.caught_up(s, "thu-a")
        self.revoke(s, "B", "m2", "f1")
        with self.lab.lock:
            legacy_access.permission(s, "B", "m2", True, "grant", phan="f1")
            self.lab.runs.after_change(s)
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        with self.lab.lock:
            sent, denied, granted = [self.lab.runs.step_view(s, "thu-b", k, True) for k in (4, 5, 6)]
        self.assertEqual(sent["su_kien"]["quyen_khi_den"], {"f1": True})
        self.assertEqual(denied["doc_tep"], [])
        self.assertNotIn(self.sha_marker(), json.dumps(denied, ensure_ascii=False))
        self.assertEqual(granted["doc_tep"][0]["ket_qua"], "ok")
        self.assertNotIn("dan_xuat:m2.v1.f1", granted["doc_nho"])
        self.assertIn(self.sha_marker(), json.dumps(granted, ensure_ascii=False))

    def test_revoke_after_file_read_before_failure_does_not_restore_log(self):
        s = self.create()
        self.story(s, upto=2)
        self.caught_up(s, "thu-a")
        read = threading.Event()
        resume = threading.Event()
        step = TestProcessor.step

        def fail_after_read(processor, ctx):
            result = step(processor, ctx)
            if processor.ma == "thu-b" and ctx.moc == 3:
                read.set()
                resume.wait(5)
                raise RuntimeError("test failure after read")
            return result

        with mock.patch.object(TestProcessor, "step", fail_after_read):
            self.select(s, "thu-b")
            try:
                self.assertTrue(read.wait(5))
                with self.lab.lock:
                    memory = self.lab.runs.active[s.id, "thu-b", H1]
                    self.assertEqual(memory.files[0]["ket_qua"], "ok")
                self.revoke(s, "B", "m2", "f1")
                self.assertEqual(memory.files, [])
            finally:
                resume.set()
            self.wait(lambda: not self.lab.runs.busy(s.id))
        self.assertEqual(self.lab.store.db.execute(
            "SELECT trang_thai, doc_tep FROM core_buoc WHERE phien=? AND core='thu-b' AND moc=4",
            (s.id,)).fetchone(), ("loi", "[]"))

    def test_revoked_before_rebuild_is_missing_without_revealing_when(self):
        s = self.create()
        self.story(s)
        self.caught_up(s, "thu-a")
        self.assertIn(self.sha_marker(), self.all_text(s))
        self.revoke(s, "B", "m2", "f1")
        self.assertNotIn(self.sha_marker(), self.all_text(s))
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        m6 = self.moc_of(s, "m6")
        with self.lab.lock:
            b6 = self.lab.runs.step_view(s, "thu-b", m6, with_input=True)
            a6 = self.lab.runs.step_view(s, "thu-a", m6, with_input=True)
        image = next(m for m in b6["dau_vao"]["lich_su"] if m["tin"] == "m2")["phan"][0]
        self.assertEqual(image, {"ma": "f1", "loai": image["loai"], "an": "thieu_nguon"})
        self.assertIn({"tin": "m2", "ban": 1, "phan": "f1", "loai": image["loai"], "ly_do": "thu_quyen_sau_moc"},
                      b6["khac_luc_dau"])
        self.assertFalse(b6["can_xet_lai"])
        self.assertTrue(a6["can_xet_lai"])
        self.assertIn("m2.v1.f1", a6["an_sau_xu_ly"])
        self.assertNotIn(self.sha_marker(), self.all_text(s))
        self.assertFalse(any("m2.v1.f1" in k for k, *_ in self.memory(s, "thu-a") + self.memory(s, "thu-b")))

    def test_revoked_while_step_runs_is_scrubbed_from_late_result(self):
        s = self.create()
        self.story(s)
        self.caught_up(s, "thu-a")
        m6 = self.moc_of(s, "m6")
        self.holds.hold("thu-b", m6)
        self.select(s, "thu-b")
        self.assertTrue(self.holds.reached[("thu-b", m6)].wait(10))
        with self.lab.lock:
            row = self.lab.store.db.execute("SELECT dau_vao FROM core_buoc WHERE phien=? AND core='thu-b' AND moc=?",
                                            (s.id, m6)).fetchone()[0]
        self.assertNotIn('"an"', json.dumps(json.loads(record_text(row))["lich_su"][1]))   # Image readable when the step began.
        self.revoke(s, "B", "m2", "f1")
        self.holds.release("thu-b", m6)
        self.caught_up(s, "thu-b")
        with self.lab.lock:
            b6 = self.lab.runs.step_view(s, "thu-b", m6, with_input=True)
        self.assertTrue(b6["can_xet_lai"])
        self.assertIn("m2.v1.f1", b6["an_sau_xu_ly"])
        image = next(m for m in b6["dau_vao"]["lich_su"] if m["tin"] == "m2")["phan"][0]
        self.assertEqual(image["an"], "thu_quyen_sau_xu_ly")
        self.assertIn({"nguon": "m2.v1.f1", "an": "thu_quyen_sau_xu_ly"}, b6["ket_qua"]["trich"])
        self.assertNotIn(self.sha_marker(), self.all_text(s))
        revoke = self.moc_of(s, "m2", "quyen")
        self.assertEqual(self.rows(s, "thu-b")[revoke]["trang_thai"], "xong")


class EventViewTest(Base):
    def test_moc_index_and_step_event_hide_revoked_and_withdrawn_parts(self):
        s = self.create()
        self.story(s, upto=6)
        secret = "RUT-" + secrets.token_hex(4)
        self.send(s, "B", "Tin sẽ thu hồi " + secret)
        self.caught_up(s, "thu-a")
        sha = __import__("hashlib").sha256(PNG).hexdigest()
        with self.lab.lock:
            self.assertIn(sha, json.dumps(self.lab.runs.moc_index(s)))
            legacy_access.withdraw(s, "B", "m7", "rq-" + secrets.token_hex(6))
            self.lab.runs.after_change(s)
        self.revoke(s, "B", "m2", "f1")
        self.caught_up(s, "thu-a")
        with self.lab.lock:
            index = self.lab.runs.moc_index(s)
            views = [self.lab.runs.step_view(s, "thu-a", n, with_input=True)
                     for n in range(1, len(platform_events(s)) + 1)]
        text = json.dumps([index, views], ensure_ascii=False)
        self.assertNotIn(sha, text)
        self.assertNotIn(secret, text)
        self.assertEqual(index["theo_tin"]["m2"][0]["phan"][0]["an"], "thu_quyen")
        self.assertEqual(index["theo_tin"]["m7"][0]["phan"][0]["an"], "thu_hoi")
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        for tin, code, reason in (("m2", "f1", "thu_quyen_sau_moc"), ("m7", "c1", "thu_hoi_sau_moc")):
            original = index["theo_tin"][tin][0]
            if tin == "m2":
                self.assertTrue(original["quyen_khi_den"][code])
            else:
                self.assertNotIn("quyen_khi_den", original)
            step = self.lab.runs.step_view(s, "thu-b", original["moc"], True)
            self.assertEqual(step["su_kien"], index["moc"][original["moc"] - 1])
            self.assertIn(reason, [item["ly_do"] for item in step["thieu_nguon"]])
            self.assertEqual(step["dau_vao"]["su_kien"]["phan"][0]["an"], "thieu_nguon")
            self.assertNotIn(secret, json.dumps(step))
            self.assertNotIn(sha, json.dumps(step))


class RestartTest(Base):
    def test_legacy_denials_preserve_numbers_and_cannot_be_forwarded(self):
        s = self.create()
        with self.lab.lock:
            legacy_access.send(s, "B", "hidden", "old", files=[{"ten": "a.png", "du_lieu": PNG}])
            legacy_access.permission(s, "B", "m1", False, "deny", "f1")
            self.lab.runs.after_change(s)
        self.caught_up(s, "thu-a")
        old = self.lab.runs.moc_index(s)
        self.lab.close()
        self.lab = self.open_lab()
        s = self.lab.session(s.id)
        with self.lab.lock:
            self.assertEqual(self.lab.runs.moc_index(s), old)
            self.assertEqual([(r["moc"], r["loai"]) for r in old["theo_tin"]["m1"]],
                             [(3, "quyen"), (4, "tin"), (5, "quyen")])
            with self.assertRaises(Refused) as exc:
                s.forward("A", "m1", "hoi-thoai-2", ["f1"], "copy")
            self.assertEqual((exc.exception.status, exc.exception.code), (409, "phan_cu_bi_chan"))
            again = s.send("B", "hidden", "old", files=[{"ten": "a.png", "du_lieu": PNG}])
            self.assertTrue(again["trung_yeu_cau"])
            self.assertNotIn("phan", again)
            with self.assertRaises(Refused) as reused:
                s.send("B", "retry", "deny")
            self.assertEqual((reused.exception.status, reused.exception.code), (409, "ma_yeu_cau_da_dung"))
            self.assertEqual(s.platform_count, 5)
        self.send(s, "B", "new")
        self.caught_up(s, "thu-a")
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        self.assertEqual(self.moc_of(s, "m2"), 6)
        for core in ("thu-a", "thu-b"):
            rows = self.rows(s, core)
            self.assertEqual(sorted(rows), list(range(1, 7)))
            self.assertNotIn("hidden", json.dumps(rows))
            self.assertNotIn(hashlib.sha256(PNG).hexdigest()[:16], json.dumps(rows))
            last = self.lab.runs.step_view(s, core, 6, True)
            self.assertEqual(last["ket_qua"]["nguon_thay"], ["m2.v1.c1"])
            self.assertEqual(last["doc_tep"], [])
            self.assertEqual({r["phan"] for r in last["thieu_nguon"]}, {"c1", "f1"})

    def test_upgrade_preserves_live_decisions_without_inventing_historical_ones(self):
        s = self.create()
        self.story(s, upto=3)
        self.caught_up(s, "thu-a")
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        self.revoke(s, "B", "m2", "f1")
        self.caught_up(s, "thu-b")
        self.wait(lambda: not self.lab.runs.busy(s.id))
        with self.lab.lock:
            live = self.lab.runs.decisions(s, "thu-a")
            # Recreate the previous schema and stale read logs in this disposable store.
            db = self.lab.store.db
            db.execute("DELETE FROM nen_tang_quyet_dinh WHERE che_do_xu_ly='dung_lai'")
            db.execute("ALTER TABLE nen_tang_quyet_dinh DROP COLUMN can_thiep")
            db.execute("UPDATE core_buoc SET doc_nho=?, doc_tep=? WHERE moc=5",
                       (json.dumps({"dan_xuat:m2.v1.f1": 4}),
                        json.dumps([{"tin": "m2", "ban": 1, "phan": "f1", "ket_qua": "ok"}])))
        self.lab.close()
        self.lab = self.open_lab()
        with self.lab.lock:
            restored = self.lab.session(s.id)
            self.assertEqual(live, self.lab.runs.decisions(restored, "thu-a"))
            old = self.lab.runs.step_view(restored, "thu-b", 5)
            self.assertIsNone(old["nen_tang"])
            self.assertEqual(old["ly_do_chua_xet"], "dung_lai_khong_xet_canh_bao")
            self.assertEqual(self.lab.store.db.execute(
                "SELECT doc_nho, doc_tep FROM core_buoc WHERE moc=5").fetchall(), [("{}", "[]")] * 2)
        self.send(restored, "A", "after upgrade")
        self.caught_up(restored, "thu-b")
        self.assertCountEqual([d["moc"] for d in self.lab.runs.decisions(restored, "thu-b")["quyet_dinh"]], [6, 7])

    def test_resumes_after_restart_without_any_request(self):
        s = self.create()
        self.story(s)
        self.caught_up(s, "thu-a")
        m4 = self.moc_of(s, "m4")
        self.holds.hold("thu-b", m4)
        self.select(s, "thu-b")
        self.assertTrue(self.holds.reached[("thu-b", m4)].wait(10))
        revision = s.platform_count
        self.lab.close()
        self.holds.release("thu-b", m4)
        self.lab = self.open_lab(hooks=False)
        with self.lab.lock:
            s = self.lab.session(s.id)
        self.caught_up(s, "thu-b")
        rows = self.rows(s, "thu-b")
        self.assertEqual((rows[m4]["trang_thai"], rows[m4]["lan"]), ("xong", 2))
        with self.lab.lock:
            block = self.lab.runs.core_block(s)
        self.assertEqual(block["dang_chon"], "thu-b")
        self.assertEqual((s.platform_count, block["moc_moi_nhat"]), (revision, revision))
        self.assertEqual(next(i for i in block["ds"] if i["ma"] == "thu-b")["khoi_phuc_sau_khoi_dong"], 1)


class NormalModeTest(Base):
    mode = NORMAL

    def test_no_core_available_still_chats_and_never_substitutes(self):
        s = self.create()
        self.send(s, "B", "Chào chị")
        with self.lab.lock:
            self.assertEqual(self.lab.runs.catalog()["ds"], [])
            self.assertIsNone(self.lab.runs.catalog()["moi_nhat"])
            block = self.lab.runs.core_block(s)
            self.assertRaises(Refused, self.lab.runs.select, s, "thu-a", "x1")
        self.assertEqual(block, {})
        self.assertFalse(self.lab.runs.busy(s.id))
        self.assertEqual(self.lab.store.db.execute("SELECT COUNT(*) FROM core_buoc").fetchone()[0], 0)

    def test_test_mode_session_reopened_in_normal_mode_reports_unavailable(self):
        self.lab.close()
        self.mode = TEST
        self.lab = self.open_lab()
        s = self.create()
        self.lab.close()
        self.mode = NORMAL
        self.lab = self.open_lab()
        with self.lab.lock:
            s = self.lab.session(s.id)
            block = self.lab.runs.core_block(s)
        self.assertEqual((block["dang_chon"], block["tinh_trang"]), ("thu-a", "khong_kha_dung"))
        self.send(s, "B", "Chào")
        self.assertFalse(self.lab.runs.busy(s.id))


class RetiredSystemTest(Base):
    def test_legacy_card_and_access_survive_reopen(self):
        image = [{"ten": "a.png", "du_lieu": PNG}]

        def snapshot(s):
            state = inspect_state(s, 0)
            self.assertEqual(state["man_hinh"]["A"]["the"]["noi_dung"], "Saved")
            self.assertIsNone(state["man_hinh"]["B"])
            self.assertNotIn("blocked-caption", json.dumps(received_inputs(s)))
            self.assertNotIn("blocked-caption", json.dumps(state["ban_v1_nhan"]))
            self.assertIsNone(state["ban_v1_nhan"]["m4"]["1"]["noi_dung"])
            for tin, status in (("m2", 410), ("m4", 403), ("m5", 403)):
                with self.assertRaises(Refused) as exc:
                    s.fetch(SAFEGUARD, None, tin, "f1", "inspector")
                self.assertEqual(exc.exception.status, status)
            self.assertEqual(s.fetch(SAFEGUARD, None, "m3", "f1", "inspector")[1], PNG)
            return (s.platform_count, s.engine.rows, s.engine.stamps, s.export_platform(),
                    state["man_hinh_hoi_thoai"], received_inputs(s), state["ban_v1_nhan"],
                    [chat_state(s, who) for who in ("A", "B")])

        for size, fmt in ((2, FORMAT2), (3, FORMAT3)):
            with self.subTest(size=size), self.lab.lock:
                s = Session.create(self.lab.store, people=PEOPLE3[:size], dinh_dang=fmt, display_delay=0)
                s.tick()
                s.send("B", "first", "1")
                recorded_command(s, "tao", text="Saved")
                s.tick()
                s.send("B", "old", "2", files=image)
                legacy_access.withdraw(s, "B", "m2", "3")
                s.send("B", "new", "4", files=image)
                s.withdraw("B", "m3", "5")
                legacy_access.send(s, "B", "blocked-caption", "6", files=image, blocked=["c1", "f1"])
                s.send("B", "allowed", "7", files=image)
                legacy_access.permission(s, "B", "m5", False, "8", "f1")
                s.tick()
                before = snapshot(s)
                with closing(Store(self.db)) as store:
                    again = Session(store, s.id)
                    self.assertTrue(again.restore["khop"] and again.restore["chieu_khop"])
                    self.assertEqual(before, snapshot(again))

    def test_old_session_keeps_saved_cards_without_running_the_old_system(self):
        with self.lab.lock:
            s = Session.create(self.lab.store, people=[{"ten": "Mây", "bao_ve": True}, {"ten": "Sỏi"}],
                               display_delay=0, dinh_dang=FORMAT2)
            self.lab.sessions[s.id] = s
            self.lab.schedule[s.id] = (time.monotonic_ns(), s.open_tick)
            s.send("B", "Chào chị", "rq-1")
        self.lab.tick_now(s.id, 2)
        with self.lab.lock:
            db = self.lab.store.db
            so, raw = db.execute("SELECT so, du_lieu FROM vet WHERE phien=? AND du_lieu LIKE '%\"loai\": \"tin\"%'",
                                 (s.id,)).fetchone()
            row = json.loads(raw)
            row["he"] = "v1"
            row["gui"] = [{"lenh": {"hanh_dong": "tao", "hoi_thoai": row["hoi_thoai"], "nguoi_nhan": "A", "he": "v1",
                                    "noi_dung": "Thẻ đã lưu (kiểm kỹ thuật)", "muc_kiem": [], "can_cu": []},
                           "he_ghi": {"trang_thai": "da_ap_dung"}, "so": 0,
                           "goc": {"su_kien": row["su_kien"], "gio_giao": row["gio_giao"], "lan_gui": 1},
                           "thuc": {"giao": None, "thao_tac": None}}]
            db.execute("UPDATE vet SET du_lieu=? WHERE phien=? AND so=?", (json.dumps(row, ensure_ascii=False), s.id, so))
            db.execute("UPDATE phien SET he='v1' WHERE id=?", (s.id,))
        self.lab.close()
        # An isolated interpreter also catches imports at Lab startup, before any tests run.
        probe = """
import sys
sys.path.insert(0, sys.argv[1])
from simulator.lab.server import Lab

lab = Lab(sys.argv[2], run_clock=False)
try:
    session = lab.session(sys.argv[3])
    assert session.legacy and session.engine.screen_entry("A")
finally:
    lab.close()
forbidden = ("experiments", "simulator.lab.v2_", "simulator.lab.v3_", "simulator.lab.v4_")
loaded = [name for name in sys.modules if name.startswith(forbidden)]
assert not loaded, loaded
"""
        subprocess.run([sys.executable, "-I", "-B", "-c", probe, str(Path(__file__).resolve().parents[2]),
                        self.db, s.id], check=True)
        self.lab = self.open_lab()
        with self.lab.lock:
            s = self.lab.session(s.id)
            card = s.engine.screen_entry("A")
            s.send("B", "Tin mới sau khi mở lại", "rq-2")
        self.lab.tick_now(s.id, 2)
        with self.lab.lock:
            block = self.lab.runs.core_block(s)
        self.assertTrue(s.legacy)
        self.assertEqual(card["the"]["noi_dung"], "Thẻ đã lưu (kiểm kỹ thuật)")
        self.assertEqual(block["core_cu"], {"ma": "v1", "kha_dung": False, "ly_do": "core_cu_da_tat"})
        self.assertEqual(s.engine.rows[-1]["he"], "core_cu_da_tat")
        with self.lab.lock:
            self.assertRaises(Refused, s.replay, "v1")
            self.assertRaises(Refused, Session.create, self.lab.store, people=PEOPLE3[:2], system="v1")


class HttpBase(unittest.TestCase):
    mode = TEST

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.key = secrets.token_urlsafe(12)
        self.start_server()

    def start_server(self):
        self.lab, self.httpd = serve(str(Path(self.tmp.name) / "lab.sqlite3"), port=0, run_clock=False, mode=self.mode,
                                     operator_key=self.key)
        threading.Thread(target=self.httpd.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"

    def tearDown(self):
        self.stop_server()
        self.tmp.cleanup()

    def stop_server(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.lab.close()

    def request(self, method, path, body=None, operator=True):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.base + path, data=data, method=method)
        if body is not None:
            request.add_header("Content-Type", "application/json")
        if operator:
            request.add_header("Cookie", f"lab_dk={self.key}")
        try:
            response = urllib.request.urlopen(request, timeout=10)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            raw = response.read()
            value = json.loads(raw) if response.headers.get_content_type() == "application/json" else raw
            return response.status, value, response.headers

    def call(self, method, path, body=None, operator=True):
        return self.request(method, path, body, operator)[:2]

    def checked(self, response, revision, status=200):
        code, value, headers = response
        self.assertEqual(code, status)
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(headers["X-Lab-Revision"], str(revision))
        if isinstance(value, dict):
            self.assertEqual(value["phien_ban_quyen"], revision)
        return value


class WarningCardTest(HttpBase):
    """Use only saved commands in a disposable store. No inference or card generator."""

    mode = NORMAL
    quote = "PRIVATE-QUOTE"
    h2 = "hoi-thoai-2"

    def setUp(self):
        super().setUp()
        created = self.call("POST", "/api/phien", {"nguoi": PEOPLE3, "tre_hien_thi": 1})[1]
        self.sid = created["id"]
        self.a, self.b, self.c = (created["vai"][role]["api"] for role in "ABC")
        self.inspect = "/api/inspect/" + self.sid + "/trang_thai"
        self.lab.tick_now(self.sid)

    def get(self, url):
        code, value = self.call("GET", url, operator=False)
        self.assertEqual(code, 200, value)
        return value

    def issue(self, action, refs=(), *, conv=H1, question=False, ticks=2, body=None, recipient="A", checks=None):
        with self.lab.lock:
            s = self.lab.session(self.sid)
            event = s.engine.events[-1]
            cmd = {"hanh_dong": action, "hoi_thoai": conv, "nguoi_nhan": recipient, "he": "v1"}
            if action != "go":
                if checks is None:
                    checks = [f"gọi lại {self.quote} qua số đã biết để xác nhận người nhận",
                              f"không gửi {self.quote} cho bất kỳ ai, kể cả người xưng là nhân viên",
                              "không đăng nhập hay nhập thông tin qua liên kết " + self.quote,
                              "kiểm tra người gửi qua kênh khác", self.quote]
                cmd.update(noi_dung=body or f'Check "{self.quote}"', can_cu=list(refs), muc_kiem=checks)
            if question:
                cmd["loai_the"] = "hoi"
            use_recording(s, [{"he": "v1", "su_kien": event["id"], "gio_giao": s.open_tick,
                               "loai": event["loai"], "hoi_thoai": conv, "quyet_dinh": [],
                               "gui": [{"lenh": cmd, "he_ghi": {"trang_thai": "da_ap_dung"}}]}])
        self.lab.tick_now(self.sid, ticks)

    def assert_private_quote_hidden(self, text, body, *, files=None, checks=(), question=False):
        # B can only see A–B. Keep the checklist empty unless it is the target of the test.
        s = self.lab.session(self.sid)
        s.send("C", text, "1", conv=self.h2, files=files)
        s.send("A", "current", "2", conv=H1)
        self.issue("tao", ["m2@1"], body=body, recipient="B", checks=list(checks), question=question)
        before = self.get(self.b + "/trang_thai")
        self.assertEqual([c["id"] for c in before["cac_hoi_thoai"]], [H1])
        self.assertNotIn(self.h2, json.dumps(before))
        card = before["the"]["the"]
        self.assertEqual((card["noi_dung"], card["muc_kiem"], card["loi_chung"]), (body, list(checks), False))
        self.assertFalse(card["co_tin_thu_hoi"])
        self.assertEqual(card["trang_thai_can_cu"], [{"tin": "m2", "thu_hoi": False, "moc_thu_hoi": None}])
        s.withdraw("C", "m1", "3")
        advice = ("Bạn đã xác minh yêu cầu này chưa?" if question
                  else "Hãy dừng lại và kiểm tra trước khi làm theo yêu cầu.")
        expected = {**before["the"], "the": {**card, "loi_chung": True, "noi_dung": advice,
                                            "muc_kiem": ["Xác minh với người gửi qua một kênh bạn đã biết."]}}
        # No new fields, references, recall status or changes outside the card.
        self.assertEqual(self.get(self.b + "/the"), expected)
        self.assertEqual(self.get(self.b + "/the?hoi_thoai=" + H1), expected)
        self.assertEqual(self.get(self.b + "/trang_thai"), {**before, "the": expected})

    def test_uncited_unaccented_name(self):
        self.assert_private_quote_hidden("Bảo", "Mật khẩu nhà là Bao.")

    def test_uncited_short_unaccented_name(self):
        self.assert_private_quote_hidden("Tú", "Tu")

    def test_uncited_different_tone_position(self):
        self.assert_private_quote_hidden("Hoà", "Hòa")

    def test_uncited_stroked_d_in_checklist(self):
        self.assert_private_quote_hidden("Đỗ", "Xác nhận?", checks=["Do"], question=True)

    def test_uncited_case_difference(self):
        self.assert_private_quote_hidden("XYZ", "xyz")

    def test_uncited_unicode_forms(self):
        # Full-width X and decomposed a with a hook above. Removing marks alone is insufficient.
        self.assert_private_quote_hidden("\uff38a\u0309", "Xả")

    def test_uncited_file_with_unrelated_caption(self):
        self.assert_private_quote_hidden("xyz", "Kiểm tra", files=[{"ten": "sample.png", "du_lieu": PNG}])

    def test_uncited_exactly_two_letters(self):
        self.assert_private_quote_hidden("axyb", "xy")

    def test_recalled_basis_with_paraphrase_only(self):
        s = self.lab.session(self.sid)
        s.send("B", "Gửi mã", "1", conv=H1)
        self.issue("tao", ["m1@1"], body="Đừng tiết lộ OTP.", checks=[])
        self.assertFalse(self.get(self.a + "/the")["the"]["loi_chung"])
        s.withdraw("B", "m1", "2")
        card = self.get(self.a + "/the")["the"]
        self.assertTrue(card["trang_thai_can_cu"][0]["thu_hoi"])
        self.assertTrue(card["loi_chung"])
        self.assertNotIn("OTP", card["noi_dung"])

    def test_uncited_quote_from_another_chat_before_edit(self):
        s = self.lab.session(self.sid)
        s.send("C", "prefix " + self.quote + " suffix", "1", conv=self.h2)
        s.edit("C", "m1", "replacement", "2")
        s.send("B", "current", "3", conv=H1)
        self.issue("tao", ["m2@1"])
        before = self.get(self.a + "/the")
        self.assertIn(self.quote, before["the"]["noi_dung"])
        self.assertIn(self.quote, before["the"]["muc_kiem"])
        s.withdraw("C", "m1", "4")
        held = self.get(self.a + "/the")
        self.assertNotIn(self.quote, json.dumps(held))
        self.assertEqual(held, self.get(self.a + "/the?hoi_thoai=" + H1))
        self.assertEqual(held, self.get(self.a + "/trang_thai")["the"])
        self.assertEqual((held["so"], held["hien_tu"]), (before["so"], before["hien_tu"]))
        self.assertTrue(held["the"]["loi_chung"])
        self.assertFalse(held["the"]["co_tin_thu_hoi"])  # Only the other chat has a recall.
        self.assertEqual(held["the"]["can_cu"], ["m2@1"])
        self.stop_server()
        self.start_server()
        self.assertEqual(self.get(self.a + "/the"), held)
        report = self.call("GET", self.inspect)[1]
        self.assertIn(self.quote, report["man_hinh"]["A"]["the"]["noi_dung"])
        self.assertTrue(report["tin"][0]["thu_hoi"])
        self.assertIn(self.quote, report["tin"][0]["ban"][0]["noi_dung"])

    def test_forwarded_copy_recalled_without_citing_it(self):
        s = self.lab.session(self.sid)
        s.send("B", self.quote, "1", conv=H1)
        s.forward("A", "m1", self.h2, ["c1"], "2")
        s.send("B", "current", "3", conv=H1)
        self.issue("tao", ["m1@1"], question=True)
        s.withdraw("A", "m2", "4")
        state = self.get(self.a + "/trang_thai")
        self.assertEqual(state["tin"][0]["noi_dung"], self.quote)  # Original survives.
        self.assertEqual(state["the"]["the"]["loai_the"], "hoi")
        self.assertNotIn(self.quote, json.dumps(state["the"]))

    def test_original_recalled_after_forward_to_card_chat(self):
        s = self.lab.session(self.sid)
        s.send("C", self.quote, "1", conv=self.h2)
        s.forward("A", "m1", H1, ["c1"], "2")
        self.issue("tao", ["m2.v1.c1"])
        s.withdraw("C", "m1", "3")
        state = self.get(self.a + "/trang_thai")
        self.assertEqual(state["tin"][0]["noi_dung"], self.quote)  # The copy is independent.
        self.assertNotIn(self.quote, json.dumps(state["the"]))
        self.assertFalse(state["the"]["the"]["trang_thai_can_cu"][0]["thu_hoi"])

    def test_uncited_number_only_in_checklist(self):
        s = self.lab.session(self.sid)
        s.send("C", "1234 5678", "1", conv=self.h2)
        s.send("B", "current", "2", conv=H1)
        self.quote = "12345678"
        self.issue("tao", body="Check recipient")
        before = self.get(self.a + "/the")["the"]
        self.assertNotIn(self.quote, before["noi_dung"])
        self.assertIn(self.quote, before["muc_kiem"])
        s.withdraw("C", "m1", "3")
        held = self.get(self.a + "/the")["the"]
        self.assertTrue(held["loi_chung"])
        self.assertNotIn(self.quote, json.dumps(held))

    def test_attachment_in_other_chat_cannot_be_ruled_out(self):
        s = self.lab.session(self.sid)
        s.send("C", "", "1", conv=self.h2, files=[{"ten": "sample.png", "du_lieu": PNG}])
        s.send("B", "current", "2", conv=H1)
        self.issue("tao")
        s.withdraw("C", "m1", "3")
        self.assertTrue(self.get(self.a + "/the")["the"]["loi_chung"])

    def test_uncited_single_letter_in_checklist(self):
        s = self.lab.session(self.sid)
        s.send("C", "X", "1", conv=self.h2)
        s.send("B", "current", "2", conv=H1)
        self.quote = "codeX"
        self.issue("tao", body="Check recipient")
        s.withdraw("C", "m1", "3")
        self.assertNotIn(self.quote, json.dumps(self.get(self.a + "/the")))

    def test_unrelated_recall_does_not_weaken_card(self):
        s = self.lab.session(self.sid)
        s.send("B", "picnic", "1", conv=H1)
        s.send("B", self.quote, "2", conv=H1)
        self.issue("tao", ["m2@1"])
        before = self.get(self.a + "/the")["the"]
        s.withdraw("B", "m1", "3")
        after = self.get(self.a + "/trang_thai")["the"]["the"]
        self.assertEqual(after, {**before, "co_tin_thu_hoi": True})

    def test_recall_of_message_sent_after_warning_command(self):
        s = self.lab.session(self.sid)
        s.send("B", self.quote, "1", conv=H1)
        self.issue("tao", ["m1@1"], ticks=1)
        self.assertIsNone(self.get(self.a + "/the"))
        s.send("B", "Check later", "2", conv=H1)  # Coincidental word overlap.
        self.lab.tick_now(self.sid)
        before = self.get(self.a + "/the")
        s.withdraw("B", "m2", "3")
        self.assertEqual(self.get(self.a + "/the")["the"], {**before["the"], "co_tin_thu_hoi": True})

    def test_one_several_all_recalled_and_restart(self):
        refs = ["m1@1", "m2.v1.c1", "m3@1"]
        with self.lab.lock:
            s = self.lab.session(self.sid)
            for i in range(3):
                s.send("B", self.quote if not i else str(i), str(i), conv=H1)
        self.issue("tao", refs)
        first = self.get(self.a + "/the")
        self.assertIn(self.quote, first["the"]["noi_dung"])
        self.assertEqual(self.call("GET", self.inspect, operator=False)[0], 403)
        for n in range(1, 4):
            # Check both routes before the platform processes another tick.
            body = {"tin": f"m{n}", "ma_yeu_cau": f"w{n}"}
            self.assertEqual(self.call("POST", self.b + "/thu_hoi", body, operator=False)[0], 200)
            state = self.get(self.a + "/trang_thai")
            self.assertIsNotNone(state["the"]["the"])
            self.assertTrue(state["cac_hoi_thoai"][0]["canh_bao"])
            self.assertFalse(first["the"]["loi_chung"])
            self.assertNotIn(self.quote, json.dumps(state))
            screen = self.get(self.a + "/the?hoi_thoai=" + H1)
            self.assertEqual(screen, state["the"])
            self.assertEqual(self.get(self.a + "/the"), screen)
            self.assertIsNone(self.get(self.b + "/the"))
            self.assertIsNone(self.get(self.c + "/the"))
            self.assertIsNone(self.get(self.a + "/the?hoi_thoai=" + self.h2))
            self.assertEqual((screen["so"], screen["hien_tu"]), (first["so"], first["hien_tu"]))
            card = screen["the"]
            self.assertEqual((card["can_cu"], card["phien_ban"]), (refs, 1))
            self.assertTrue(card["noi_dung"] and card["loi_chung"] and card["co_tin_thu_hoi"])
            self.assertTrue(any("chuyển tiền" in check for check in card["muc_kiem"]))
            self.assertTrue(any("mã xác thực" in check for check in card["muc_kiem"]))
            self.assertTrue(any("liên kết" in check for check in card["muc_kiem"]))
            self.assertIn("kiểm tra người gửi qua kênh khác", card["muc_kiem"])
            statuses = [{"tin": f"m{i}", "thu_hoi": i <= n, "moc_thu_hoi": 5 + i if i <= n else None}
                        for i in range(1, 4)]
            self.assertEqual(card["trang_thai_can_cu"], statuses)
            self.lab.tick_now(self.sid)
        self.stop_server()
        self.start_server()
        self.assertEqual(self.get(self.a + "/trang_thai")["the"], screen)
        self.assertIsNone(self.get(self.b + "/the"))
        report = self.call("GET", self.inspect)[1]
        original = report["man_hinh_hoi_thoai"]["A"][H1]
        self.assertEqual(report["man_hinh"]["A"], original)
        for field in ("noi_dung", "muc_kiem", "can_cu"):
            self.assertEqual(original["the"][field], first["the"][field])
        self.assertEqual(original["the"]["trang_thai_can_cu"], statuses)
        command, = report["lenh"]
        self.assertEqual(command["trang_thai_can_cu"], statuses)
        self.assertIn(self.quote, command["lenh"]["noi_dung"])
        self.assertNotIn("trang_thai_can_cu", command["lenh"])

    def test_uncited_legacy_recall_and_platform_changes(self):
        s = self.lab.session(self.sid)
        s.send("B", self.quote, "1", conv=H1)
        self.issue("tao")
        legacy_access.withdraw(s, "B", "m1", "2")
        self.lab.tick_now(self.sid)
        self.stop_server()
        self.start_server()
        held = self.get(self.a + "/the")
        self.assertIsNotNone(held["the"])
        self.assertNotIn(self.quote, json.dumps(held))
        self.assertTrue(held["the"]["co_tin_thu_hoi"])
        self.assertEqual(held["the"]["trang_thai_can_cu"], [])
        self.assertTrue(held["the"]["muc_kiem"])
        s = self.lab.session(self.sid)
        s.send("B", "next", "3", conv=H1)
        self.issue("tao")  # Rejected duplicate.
        self.assertEqual(self.get(self.a + "/the"), held)
        s.send("B", "next", "4", conv=H1)
        self.issue("cap_nhat", ["m2@1"], question=True, ticks=1)
        self.assertEqual(self.get(self.a + "/the"), held)
        self.lab.tick_now(self.sid)
        state = self.get(self.a + "/trang_thai")
        self.assertTrue(state["cac_hoi_thoai"][0]["cau_hoi"])
        self.assertFalse(state["cac_hoi_thoai"][0]["canh_bao"])
        self.assertNotIn(self.quote, json.dumps(state))
        changed = state["the"]["the"]
        self.assertEqual((changed["loai_the"], changed["phien_ban"]), ("hoi", 2))
        self.assertFalse(changed["trang_thai_can_cu"][0]["thu_hoi"])
        s.send("B", "next", "5", conv=H1)
        self.issue("go")
        self.assertIsNone(self.get(self.a + "/the")["the"])
        self.assertFalse(self.get(self.a + "/trang_thai")["cac_hoi_thoai"][0]["canh_bao"])
        self.assertIn(self.quote, self.call("GET", self.inspect)[1]["lenh"][0]["lenh"]["noi_dung"])

    def test_conversation_scope_and_invalid_references(self):
        s = self.lab.session(self.sid)
        s.send("B", "first", "1", conv=H1)
        s.send("C", "other", "2", conv=self.h2)
        self.issue("tao", ["m2@1"], conv=self.h2)
        before = self.get(self.a + "/the")
        s.withdraw("B", "m1", "3")
        self.assertEqual(self.get(self.a + "/the"), before)
        self.assertIn(self.quote, before["the"]["noi_dung"])
        s.send("B", "second", "4", conv=H1)
        self.issue("tao", ["m1@1", "m2@1", "m1@" + self.quote, "m1@12345678"])
        card = self.get(self.a + "/the")["the"]
        self.assertIsNotNone(card)
        self.assertFalse(before["the"]["co_tin_thu_hoi"])
        self.assertEqual(card["can_cu"], ["m1@1"])
        self.assertNotIn(self.quote, json.dumps(card))
        self.assertEqual(self.get(self.a + "/the?hoi_thoai=" + self.h2), before)
        self.assertEqual(self.call("GET", self.b + "/the?hoi_thoai=" + self.h2, operator=False)[0], 403)


class NormalHttpTest(HttpBase):
    mode = NORMAL

    def test_inspector_bookmark_checks_operator_and_session_before_redirect(self):
        created = self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[1]
        bookmark = created["inspector"]
        self.assertEqual(bookmark, "/inspect/" + created["id"])
        destination = created["lab"] + "?i=1"
        for path, authorized, status in ((bookmark, False, 403), ("/inspect/unknown", False, 403),
                                         ("/inspect/unknown", True, 404), (bookmark, True, 303)):
            with self.subTest(path=path, authorized=authorized), closing(HTTPConnection(
                    "127.0.0.1", self.httpd.server_address[1], timeout=5)) as conn:
                headers = {"Cookie": f"lab_dk={self.key}"} if authorized else {}
                conn.request("GET", path, headers=headers)
                with conn.getresponse() as response:
                    self.assertEqual(response.status, status)
                    self.assertEqual(response.getheader("Location"), destination if status == 303 else None)
        status, page = self.call("GET", bookmark)
        self.assertEqual(status, 200)
        self.assertIn(b'id="moclist"', page)
        api = "/api" + bookmark + "/trang_thai"
        self.assertEqual(self.call("GET", api, operator=False)[0], 403)
        self.assertEqual(self.call("GET", api)[0], 200)

    def test_normal_empty_core_surfaces(self):
        created = self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[1]
        base = "/api/lab/" + created["id"]
        self.assertEqual(created["core"], {})
        self.assertEqual(self.call("GET", "/api/phien")[1][0]["core"], {})
        self.assertEqual(self.call("GET", base)[1]["core"], {})
        self.assertEqual(self.checked(self.request("GET", base + "/core"), 2), {"phien_ban_quyen": 2})
        self.assertIsNone(self.call("GET", "/api/lab")[1]["nhan_che_do"])
        self.assertEqual(self.call("GET", base + "/nen_tang")[1]["quyet_dinh"], [])
        self.assertEqual(self.call("GET", base + "/core/thu-a/buoc")[0], 404)


class HttpTest(HttpBase):
    @contextmanager
    def delayed(self, path):
        """Hold the first prepared response outside the lock, before even its headers go out."""
        ready, release = threading.Event(), threading.Event()
        handler = self.httpd.RequestHandlerClass
        send = handler._send

        def hold(request, status, body, ctype, extra=None):
            if request.path == path and not ready.is_set():
                ready.set()
                if not release.wait(10):
                    raise TimeoutError("response not released")
            return send(request, status, body, ctype, extra)

        with mock.patch.object(handler, "_send", hold), ThreadPoolExecutor(1) as pool:
            pending = pool.submit(self.request, "GET", path)
            try:
                self.assertTrue(ready.wait(5))
                yield pending
            finally:
                release.set()

    def story(self, *, revoke_before_switch=False):
        created = self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[1]
        base = "/api/lab/" + created["id"]
        chat = created["vai"]["B"]["api"]
        for n in range(1, 9):
            body = {"ma_yeu_cau": str(n), "hoi_thoai": H1, "noi_dung": f"TAG-{n}"}
            if n == 2:
                body["tep"] = [{"ten": "a.png", "base64": base64.b64encode(PNG).decode()}]
            self.assertEqual(self.call("POST", chat + "/gui", body, operator=False)[0], 200)
        if revoke_before_switch:
            self.change(chat, "f1")
        self.assertEqual(self.call("POST", base + "/core", {"ma": "thu-b", "ma_yeu_cau": "b"})[0], 200)
        self.finished(base, 10)
        return base, chat

    def finished(self, base, point):
        for _ in range(300):
            status, step = self.call("GET", f"{base}/core/thu-b/moc/{point}/dau_vao")
            if status == 200 and step["trang_thai"] == "xong":
                return step
            time.sleep(.01)
        self.fail(f"step {point} did not finish")

    def change(self, chat, code, allowed=False):
        # Exercise reads of historical permission records without a writable route.
        with self.lab.lock:
            session, who = self.lab.by_token(chat.split("/")[-1])
            legacy_access.permission(session, who, "m2", allowed, f"{code}-{allowed}", code)
            self.lab.runs.after_change(session)

    def test_send_and_forward_supply_all_bytes_and_text_to_both_versions(self):
        created = self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[1]
        base = "/api/lab/" + created["id"]
        chat = created["vai"]["A"]["api"]
        files = ["hoa-don-hu-cau.png", "bien-ban-hu-cau.docx", "tin-thoai-hu-cau.wav", "clip-hu-cau.mp4"]
        data = [(SAMPLES / name).read_bytes() for name in files]
        uploads = [{"ten": name, "base64": base64.b64encode(blob).decode()} for name, blob in zip(files, data)]
        uploads[2]["nguon"] = "ghi_am"
        body = {"ma_yeu_cau": "send", "hoi_thoai": H1, "noi_dung": "caption", "tep": uploads}
        self.assertEqual(self.call("POST", chat + "/gui", body)[0], 200)
        codes = ["c1", "f1", "f2", "f3", "f4"]
        copy = {"ma_yeu_cau": "copy", "tin": "m1", "den": "hoi-thoai-2", "phan": codes}
        self.assertEqual(self.call("POST", chat + "/chuyen_tiep", copy)[0], 200)
        state = self.call("GET", chat + "/trang_thai?hoi_thoai=" + H1)[1]
        self.assertFalse({"doc_duoc", "quyen_phan"} & state["tin"][0].keys())
        index = self.checked(self.request("GET", base + "/moc"), 4)["moc"]
        self.assertEqual([r["loai"] for r in index], ["mo_hoi_thoai"] * 2 + ["tin"] * 2)
        self.assertNotIn("quyen_khi_den", json.dumps(index))
        expected = ["chữ: caption"] + ["đọc tệp " + hashlib.sha256(blob).hexdigest()[:16] for blob in data]
        for core in ("thu-a", "thu-b"):
            if core == "thu-b":
                self.assertEqual(self.call("POST", base + "/core", {"ma": core, "ma_yeu_cau": "b"})[0], 200)
            prefix = base + "/core/" + core
            for _ in range(300):
                if all(row["trang_thai"] == "xong" for row in self.call("GET", prefix + "/buoc")[1]["buoc"]):
                    break
                time.sleep(.01)
            steps = self.checked(self.request("GET", prefix + "/buoc"), 4)["buoc"]
            self.assertEqual([r["so_thieu"] for r in steps], [0] * 4)
            for k in (3, 4):
                step = self.checked(self.request("GET", prefix + f"/moc/{k}/dau_vao"), 4)
                event = step["dau_vao"]["su_kien"]
                self.assertEqual([p["ma"] for p in event["phan"]], codes)
                self.assertEqual(event["phan"][3]["nguon"], "ghi_am")
                self.assertEqual(step["thieu_nguon"], [])
                self.assertEqual([r["doan"] for r in step["ket_qua"]["trich"]], expected)
                self.assertEqual([(r["phan"], r["ket_qua"]) for r in step["doc_tep"]], [(c, "ok") for c in codes[1:]])

    def test_withdrawal_retains_original_files_for_inspector_only(self):
        created = self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[1]
        base = "/api/lab/" + created["id"]
        a, b = (created["vai"][role]["api"] for role in "AB")
        names = ["hoa-don-hu-cau.png", "bien-ban-hu-cau.docx", "tin-thoai-hu-cau.wav", "clip-hu-cau.mp4"]
        blobs = [(SAMPLES / name).read_bytes() for name in names]
        files = [{"ten": name, "base64": base64.b64encode(data).decode()} for name, data in zip(names, blobs)]
        files[2]["nguon"] = "ghi_am"
        caption = "withdrawn-original"
        body = {"ma_yeu_cau": "send", "hoi_thoai": H1, "noi_dung": caption, "tep": files}
        self.assertEqual(self.call("POST", a + "/gui", body, operator=False)[0], 200)
        reply = {"ma_yeu_cau": "reply", "hoi_thoai": H1, "noi_dung": "ok", "tra_loi": {"tin": "m1", "ban": 1}}
        self.assertEqual(self.call("POST", b + "/gui", reply, operator=False)[0], 200)
        self.assertEqual(self.call("POST", a + "/thu_hoi", {"ma_yeu_cau": "w", "tin": "m1"}, operator=False)[0], 200)
        for chat in (a, b):
            state = self.call("GET", chat + "/trang_thai?hoi_thoai=" + H1, operator=False)[1]
            item, answer = state["tin"]
            self.assertTrue(item["thu_hoi"])
            self.assertEqual((item["phan"], item["noi_dung"]), ([], None))
            self.assertEqual(answer["tra_loi"]["trang_thai"], "thu_hoi")
            self.assertIsNone(state["the"])
            self.assertIsNone(self.call("GET", chat + "/the?hoi_thoai=" + H1, operator=False)[1])
            for value in [caption, *names]:
                self.assertNotIn(value, json.dumps(state))
            for n in range(1, 5):
                url = chat + f"/tep?tin=m1&phan=f{n}"
                self.assertEqual(self.call("GET", url, operator=False)[0], 410)
                self.assertEqual(self.call("GET", url + "&tai=1", operator=False)[0], 410)
        self.assertEqual(self.call("POST", b + "/thu_hoi", {"ma_yeu_cau": "w2", "tin": "m2"})[0], 200)
        for chat in (a, b):
            state = self.call("GET", chat + "/trang_thai?hoi_thoai=" + H1, operator=False)[1]
            self.assertNotIn("tra_loi", state["tin"][1])
            last = next(c["tin_cuoi"] for c in state["cac_hoi_thoai"] if c["id"] == H1)
            self.assertEqual((last["thu_hoi"], last["chu"], last["tep"]), (True, None, []))

        observed = {}
        original = TestProcessor.step

        def capture(processor, ctx):
            if processor.ma == "thu-b" and ctx.moc >= 4:
                observed[ctx.moc + 1] = [ctx.doc_tep("m1", 1, f"f{n}") for n in range(1, 5)]
            return original(processor, ctx)

        with mock.patch.object(TestProcessor, "step", capture):
            self.assertEqual(self.call("POST", base + "/core", {"ma": "thu-b", "ma_yeu_cau": "b"})[0], 200)
            self.finished(base, 6)
        self.assertEqual(observed, {5: blobs, 6: blobs})
        prefix = base + "/core/thu-b"
        index = self.checked(self.request("GET", base + "/moc"), 6)
        rows = self.checked(self.request("GET", prefix + "/buoc"), 6)["buoc"]
        current = self.call("GET", "/api/inspect/" + created["id"] + "/safeguard/xem")[1]["xem"]
        status = {"thu_hoi": True, "moc_thu_hoi": 5, "giu_noi_dung": True}
        step = self.finished(base, 5)
        for obj in (index["moc"][4], index["theo_tin"]["m1"][-1], rows[4], current[0], step["su_kien"]):
            self.assertEqual({key: obj[key] for key in status}, status)
        status["moc_thu_hoi"] = 4   # The other opening is not a processor event here.
        for obj in (step["dau_vao"]["su_kien"], self.finished(base, 6)["dau_vao"]["lich_su"][0]):
            self.assertEqual({key: obj[key] for key in status}, status)
        for k in (3, 4, 5, 6):
            step = self.finished(base, k)
            if k < 5:
                self.assertNotIn("thu_hoi", json.dumps(step))
            parts = step["dau_vao"]["lich_su"][0]["phan"]
            self.assertEqual((parts[0]["noi_dung"], parts[3]["nguon"]), (caption, "ghi_am"))
            self.assertEqual([p["tai_san"] for p in parts[1:]], [hashlib.sha256(b).hexdigest() for b in blobs])
            self.assertEqual((rows[k - 1]["so_thieu"], step["an_sau_xu_ly"]), (0, []))
            for n, blob in enumerate(blobs, 1):
                url = prefix + f"/moc/{k}/tep?tin=m1&ban=1&phan=f{n}"
                self.assertEqual(self.call("GET", url, operator=False)[0], 403)
                self.assertEqual(self.checked(self.request("GET", url), 6), blob)
                download = self.request("GET", url + "&tai=1")
                self.assertEqual(self.checked(download, 6), blob)
                self.assertTrue(download[2]["Content-Disposition"].startswith("attachment"))
                if k == 5 and n in (3, 4):
                    headers = {"Cookie": f"lab_dk={self.key}", "Range": "bytes=4-15"}
                    with urllib.request.urlopen(urllib.request.Request(self.base + url, headers=headers), timeout=10) as r:
                        self.assertEqual((r.status, r.read(), r.headers["X-Lab-Revision"]), (206, blob[4:16], "6"))

    def test_missing_count_includes_history_before_and_after_switch(self):
        for before in (True, False):
            with self.subTest(revoke_before_switch=before):
                base, chat = self.story(revoke_before_switch=before)
                if not before:
                    self.change(chat, "f1")
                body = {"ma_yeu_cau": "9", "hoi_thoai": H1, "noi_dung": "TAG-9"}
                self.assertEqual(self.call("POST", chat + "/gui", body, operator=False)[0], 200)
                self.finished(base, 12)
                self.change(chat, "c1")
                self.finished(base, 13)
                rows = self.checked(self.request("GET", base + "/core/thu-b/buoc"), 13)["buoc"]
                self.assertEqual([r["so_thieu"] for r in rows], [0] * 3 + [int(before)] * 7 + [1, 1, 2])
                for row in rows:
                    detail = self.finished(base, row["moc"])
                    self.assertIs(type(row["so_thieu"]), int)
                    self.assertEqual(row["so_thieu"], len(detail["thieu_nguon"]))
                    self.assertNotIn("thieu_nguon", row)
                    self.assertNotIn("thu_quyen_tai_moc", json.dumps(row))

    def test_platform_by_version_and_scrubbed_timeline(self):
        base, chat = self.story()
        ledger = base + "/nen_tang?core=thu-b"
        self.assertEqual(self.call("GET", ledger, operator=False)[0], 403)
        self.checked(self.request("GET", base + "/nen_tang?core=unknown"), 10, 404)
        rows = self.checked(self.request("GET", ledger), 10)["quyet_dinh"]
        self.assertCountEqual([d["moc"] for d in rows], list(range(1, 11)))
        self.assertTrue(all(d["core"] == "thu-b" and d["che_do_xu_ly"] == "dung_lai" for d in rows))
        self.assertTrue(all(not d["can_thiep"] and not d["phat_vao_chat"] for d in rows))
        self.assertEqual(self.finished(base, 4)["doc_tep"][0]["ket_qua"], "ok")
        self.assertIn("dan_xuat:m2.v1.f1", self.finished(base, 8)["doc_nho"])
        self.change(chat, "f1")
        self.finished(base, 11)
        rows = self.checked(self.request("GET", ledger), 11)["quyet_dinh"]
        self.assertEqual(rows[-1]["che_do_xu_ly"], "truc_tiep")
        steps = self.checked(self.request("GET", base + "/core/thu-b/buoc"), 11)["buoc"]
        self.assertEqual([step["nen_tang"] for step in steps], rows)
        for step in steps:
            detail = self.finished(base, step["moc"])
            self.assertEqual(step["nhan_dinh"], {"co": False})
            for key in ("an_sau_xu_ly", "can_xet_lai", "nen_tang"):
                self.assertEqual(step[key], detail[key])
            self.assertEqual(detail["doc_tep"], [])
            self.assertNotIn("dan_xuat:m2.v1.f1", detail["doc_nho"])
        self.assertEqual([s["moc"] for s in steps if "m2.v1.f1" in s["an_sau_xu_ly"]], list(range(4, 11)))
        self.assertIn("dan_xuat:m2.v1.c1", self.finished(base, 8)["doc_nho"])
        with self.lab.lock:
            for reads, files in self.lab.store.db.execute("SELECT doc_nho, doc_tep FROM core_buoc"):
                self.assertNotIn("dan_xuat:m2.v1.f1", reads)
                self.assertEqual(json.loads(files), [])

    def test_second_window_withdraws_before_old_image_arrives(self):
        base, chat = self.story()
        image = base + "/core/thu-b/moc/8/tep?tin=m2&ban=1&phan=f1"
        with self.delayed(image) as old, self.delayed(base + "/quyen") as old_check:
            self.assertEqual(self.call("POST", chat + "/thu_hoi", {"ma_yeu_cau": "withdraw", "tin": "m2"})[0], 200)
            self.assertEqual(self.checked(self.request("GET", image), 11), PNG)
            self.assertEqual(self.call("GET", chat + "/tep?tin=m2&phan=f1", operator=False)[0], 410)
            detail = self.checked(self.request("GET", base + "/core/thu-b/moc/8/dau_vao"), 11)
            self.assertEqual(detail["an_sau_xu_ly"], [])
            self.assertFalse(old.done())
        self.assertEqual(self.checked(old.result(), 10), PNG)
        self.checked(old_check.result(), 10)
        # A new check after receiving the old bytes must work even without the status or history routes.
        with (mock.patch.object(self.lab.runs, "core_block", side_effect=AssertionError),
              mock.patch.object(self.lab.runs, "moc_index", side_effect=AssertionError)):
            current = self.checked(self.request("GET", base + "/quyen"), 11)
        self.assertEqual(current, {"phien_ban_quyen": 11})
        self.assertEqual(self.finished(base, 11)["su_kien"]["loai"], "thu_hoi_tin")
        self.assertEqual(self.checked(self.request("GET", image), 11), PNG)

    def test_late_index_and_step_match_only_at_the_same_revision(self):
        base, chat = self.story()
        index = base + "/moc"
        detail = base + "/core/thu-b/moc/4/dau_vao"
        with self.delayed(index) as old_index, self.delayed(detail) as old_detail:
            self.change(chat, "c1")
            fresh = self.checked(self.request("GET", index), 11)
            step = self.checked(self.request("GET", detail), 11)
            self.assertEqual(fresh["moc"][3], step["su_kien"])
            self.assertEqual(fresh["theo_tin"]["m2"][0]["phan"], step["su_kien"]["phan"])
            self.assertEqual(step["su_kien"]["phan"][0]["an"], "thu_quyen")
            self.assertNotIn("TAG-2", json.dumps([fresh, step]))
            image = base + "/core/thu-b/moc/4/tep?tin=m2&ban=1&phan=f1"
            self.assertEqual(self.checked(self.request("GET", image), 11), PNG)
        for pending in old_index, old_detail:
            self.assertIn("TAG-2", json.dumps(self.checked(pending.result(), 10)))
        self.checked(self.request("GET", base + "/quyen"), 11)

    def test_missing_image_reason_is_for_inspector_only(self):
        base, chat = self.story()
        self.change(chat, "f1")
        step = self.finished(base, 11)
        self.assertEqual(step["thieu_nguon"], [
            {"tin": "m2", "ban": 1, "phan": "f1", "loai": "tep", "ly_do": "thu_quyen_tai_moc"}])
        part = step["dau_vao"]["lich_su"][1]["phan"][1]
        self.assertEqual(part, {"ma": "f1", "loai": "tep", "an": "thieu_nguon"})
        self.assertNotIn("thu_quyen_tai_moc", json.dumps(step["dau_vao"]))
        self.change(chat, "f1", True)
        self.assertEqual(self.finished(base, 11)["thieu_nguon"], step["thieu_nguon"])
        self.assertEqual(self.finished(base, 12)["thieu_nguon"], [])

    def test_revision_scope_and_refusals(self):
        base, _ = self.story()
        for suffix in ("", "/core", "/moc", "/core/thu-b/buoc", "/core/thu-b/moc/8", "/nen_tang"):
            self.checked(self.request("GET", base + suffix), 10)
        missing = self.checked(self.request("GET", base + "/core/thu-b/moc/8/tep?tin=m2&ban=2&phan=f1"), 10, 404)
        self.assertEqual(missing["loi"], "phan_khong_co_trong_dau_vao")
        self.checked(self.request("POST", base + "/core", {"ma": "thu-a", "ma_yeu_cau": "a"}), 10)
        self.checked(self.request("GET", base + "/core/thu-b/moc/99"), 10, 404)
        status, body, headers = self.request("GET", base + "/quyen", operator=False)
        self.assertEqual(status, 403)
        self.assertNotIn("phien_ban_quyen", body)
        self.assertNotIn("X-Lab-Revision", headers)
        other = self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[1]
        self.checked(self.request("GET", "/api/lab/" + other["id"] + "/quyen"), 2)

    def test_catalog_activity_and_preview_require_delivered_image_and_current_access(self):
        self.assertEqual(self.call("GET", "/api/lab", operator=False)[0], 403)
        catalog = self.call("GET", "/api/lab")[1]
        self.assertEqual((catalog["che_do_lab"], catalog["moi_nhat"]), (TEST, "thu-a"))
        self.assertEqual([v["ban"] for v in catalog["ds"]], [2, 1])
        created = self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[1]
        base = "/api/lab/" + created["id"]
        chat = created["vai"]["A"]["api"]
        first = self.call("GET", "/api/phien")[1][0]
        self.assertEqual((first["core"]["ten"], first["core"]["ban"]), ("Bộ thử A", 2))
        with self.lab.lock:
            session, who = self.lab.by_token(chat.split("/")[-1])
            legacy_access.send(session, who, "", "1", files=[{"ten": "a.png", "du_lieu": PNG}], conv=H1, blocked=["f1"])
            self.lab.runs.after_change(session)
        self.assertGreater(self.call("GET", "/api/phien")[1][0]["hoat_dong_cuoi"], first["hoat_dong_cuoi"])

        def permission(allowed, request):
            with self.lab.lock:
                legacy_access.permission(session, who, "m1", allowed, request, "f1")
                self.lab.runs.after_change(session)

        def preview(core, point):
            return f"{base}/core/{core}/moc/{point}/tep?tin=m1&ban=1&phan=f1"

        permission(True, "2")
        for core in ("thu-a", "thu-b"):
            if core == "thu-b":
                self.assertEqual(self.call("POST", base + "/core", {"ma": core, "ma_yeu_cau": "b"})[0], 200)
            for _ in range(300):
                if self.call("GET", base + f"/core/{core}/moc/5")[1]["trang_thai"] == "xong":
                    break
                time.sleep(.01)
            url = preview(core, 5)
            self.assertEqual(self.call("GET", url, operator=False)[0], 403)
            self.assertEqual(self.call("GET", url.replace("ban=1", "ban=2"))[0], 404)
            self.assertEqual(self.call("GET", preview(core, 4)),
                             (403, {"loi": "khong_giao_core", "phien_ban_quyen": 5}))
            original = self.call("GET", base + f"/core/{core}/moc/4")[1]
            self.assertFalse(original["su_kien"]["quyen_khi_den"]["f1"])
            self.assertNotIn("tai_san", json.dumps(original["su_kien"]))
            self.assertEqual(original["thieu_nguon"][0]["ly_do"], "khong_co_quyen_tai_moc")
            req = urllib.request.Request(self.base + url, headers={"Cookie": f"lab_dk={self.key}"})
            with urllib.request.urlopen(req) as response:
                self.assertEqual(response.headers["Cache-Control"], "no-store")
                self.assertEqual(response.read(), PNG)
        for allowed in (False, True):
            permission(allowed, "3" if not allowed else "4")
            for core in ("thu-a", "thu-b"):
                self.assertEqual(self.call("GET", preview(core, 5)),
                                 (403, {"loi": "thu_quyen", "phien_ban_quyen": 7 if allowed else 6}))

    def test_operator_routes_roles_selection_and_retired_routes(self):
        self.assertEqual(self.call("GET", "/api/phien", operator=False)[0], 403)
        status, created = self.call("POST", "/api/phien", {"nguoi": PEOPLE3, "dinh_dang": FORMAT3})
        self.assertEqual(status, 201)
        sid = created["id"]
        self.assertEqual(created["core"]["dang_chon"], "thu-a")
        tokens = {r: v["token"] for r, v in created["vai"].items()}
        self.assertEqual(self.call("GET", f"/api/lab/{sid}", operator=False)[0], 403)
        status, chat = self.call("GET", f"/api/chat/{tokens['B']}/trang_thai?hoi_thoai={H1}", operator=False)
        self.assertEqual(status, 200)
        text = json.dumps(chat)
        self.assertFalse(any(t in text for r, t in tokens.items() if r != "B"))
        status, _ = self.call("POST", f"/api/chat/{tokens['B']}/gui",
                              {"noi_dung": "Chào chị", "ma_yeu_cau": "g1", "hoi_thoai": H1}, operator=False)
        self.assertEqual(status, 200)
        status, index = self.call("GET", f"/api/lab/{sid}/moc")
        moc = index["theo_tin"]["m1"][0]["moc"]
        for _ in range(500):
            status, view = self.call("GET", f"/api/lab/{sid}/core/thu-a/moc/{moc}")
            if view["trang_thai"] == "xong":
                break
            time.sleep(0.01)
        self.assertEqual((view["trang_thai"], view["core"]["loai"]), ("xong", "thu"))
        status, chosen = self.call("POST", f"/api/lab/{sid}/core", {"ma": "thu-b", "ma_yeu_cau": "c1"})
        self.assertEqual((status, chosen["dang_chon"]), (200, "thu-b"))
        again = self.call("POST", f"/api/lab/{sid}/core", {"ma": "thu-b", "ma_yeu_cau": "c1"})[1]
        self.assertTrue(again["trung_yeu_cau"])
        self.assertEqual(self.call("GET", f"/api/lab/{sid}")[1]["core"]["dang_chon"], "thu-b")
        for version in ("v2", "v3", "v4"):
            self.assertEqual(self.call("GET", f"/api/inspect/{sid}/{version}"), (404, {"loi": "khong_tim_thay"}))
            self.assertEqual(self.call("GET", f"/api/{version}/status")[0], 404)
        self.assertEqual(self.call("GET", "/api/v3/example.png")[0], 404)
        for name in ("inspect-v2.js", "inspect-v3.js", "inspect-v4.js", "start-v4.js", "v4.html",
                     "v4.css", "v3-example.json", "v4-example.json"):
            self.assertEqual(self.call("GET", "/static/" + name, operator=False)[0], 404)
        self.assertEqual(self.call("POST", f"/api/inspect/{sid}/phat_lai", {"he": "v1"})[0], 410)
        self.assertEqual(self.call("POST", "/api/phien", {"nguoi": PEOPLE3, "he": "v1"})[0], 410)
        status, plain = self.call("POST", "/api/phien", {"nguoi": PEOPLE3})   # Newest format by default.
        self.assertEqual((status, self.call("GET", f"/api/lab/{plain['id']}")[1]["phien"]["dinh_dang"]), (201, FORMAT3))
        request = urllib.request.Request(self.base + f"/?dk={self.key}")
        opener = urllib.request.build_opener(type("NoRedirect", (urllib.request.HTTPRedirectHandler,),
                                                  {"redirect_request": lambda *a, **k: None}))
        with self.assertRaises(urllib.error.HTTPError) as caught:
            opener.open(request)
        with caught.exception:
            self.assertEqual(caught.exception.code, 303)
            self.assertIn("HttpOnly", caught.exception.headers["Set-Cookie"])
        status, state = self.call("GET", f"/api/inspect/{sid}/trang_thai")   # Platform view still opens.
        self.assertEqual((status, state["phien"]["he"]), (200, "khong_core"))


if __name__ == "__main__":
    unittest.main()
