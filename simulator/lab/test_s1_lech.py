"""S1: a session whose stored data changed is not analysed any further, says so and stays readable.

    python3 -m unittest simulator.lab.test_s1_lech -v
"""

import json
import sqlite3
import unittest
from contextlib import closing

from simulator.lab.core_runs import TEST
from simulator.lab.server import chat_state, inspect_state
from simulator.lab.session import Refused, Session
from simulator.lab.fixtures import legacy_access
from simulator.lab.test_core_runs import H1, PNG, Base


OLD, NEW = "Chuyển năm triệu vào tài khoản cũ", "Chuyển chín triệu vào tài khoản lạ"


def rewrite(path: str, sid: str, keys: tuple, old: str = OLD, new: str = NEW) -> None:
    """Change stored message text from outside the Lab, in the named copies of each operation."""
    with closing(sqlite3.connect(path)) as db, db:
        for number, raw in db.execute("SELECT so, du_lieu FROM thao_tac WHERE phien=?", (sid,)).fetchall():
            data = json.loads(raw)
            for key in keys:
                if key in data:
                    data[key] = json.loads(json.dumps(data[key], ensure_ascii=False).replace(old, new))
            db.execute("UPDATE thao_tac SET du_lieu=? WHERE phien=? AND so=?",
                       (json.dumps(data, ensure_ascii=False, sort_keys=True), sid, number))


def rewrite_event(path: str, sid: str, tin: str, change) -> None:
    """Apply one change from outside the Lab to every stored copy of the event that delivered tin."""
    with closing(sqlite3.connect(path)) as db, db:
        for number, raw in db.execute("SELECT so, du_lieu FROM thao_tac WHERE phien=?", (sid,)).fetchall():
            data = json.loads(raw)
            for event in (*data.get("nen_tang", []), *data.get("su_kien", [])):
                if event.get("loai") == "tin" and event.get("tin") == tin:
                    change(event)
            db.execute("UPDATE thao_tac SET du_lieu=? WHERE phien=? AND so=?",
                       (json.dumps(data, ensure_ascii=False, sort_keys=True), sid, number))


def set_in(event: dict, key: str, **values) -> None:
    """Only copies that hold the field get the new value; a copy never gains a field."""
    if key in event:
        event[key].update(values)


def dump(path: str, sid: str) -> dict:
    """Everything stored for one session, to show nothing was repaired or removed."""
    tables = ("phien", "thao_tac", "vet", "moc", "core_luot", "core_buoc", "core_nho", "nen_tang_quyet_dinh")
    with closing(sqlite3.connect(path)) as db:
        return {table: db.execute(f"SELECT * FROM {table} WHERE {'id' if table == 'phien' else 'phien'}=? "
                                  "ORDER BY 1,2,3", (sid,)).fetchall() for table in tables}


class Diverged(Base):
    def analysed(self):
        """A session whose selected test processor has read one message."""
        session = self.create()
        self.send(session, "B", OLD)
        self.tick(session.id, 2)
        self.caught_up(session, "thu-a")
        return session

    def tick(self, sid, count):
        with self.lab.lock:          # A running version writes on the same connection.
            self.lab.tick_now(sid, count)

    def reopen(self, sid):
        self.lab.close()
        self.lab = self.open_lab()
        with self.lab.lock:
            return self.lab.session(sid)

    def block(self, session):
        with self.lab.lock:
            return self.lab.runs.core_block(session)

    def assert_stopped(self, sid: str, reason: str) -> None:
        """Start the Lab on the changed file, send one more message and check that no version gets it."""
        before = dump(self.db, sid)          # Taken while the Lab is closed, right after the outside change.
        self.lab = self.open_lab()
        other = self.analysed()
        self.holds.calls.clear()
        with self.lab.lock:
            session = self.lab.session(sid)
            self.assertFalse(self.lab.runs.busy(sid))
        block = self.block(session)
        self.assertEqual({item["trang_thai"] for item in block["ds"]}, {"lech"})
        self.assertEqual(block["su_co"], {"lech": reason})
        self.send(session, "B", "Tin mới sau khi mở lại")
        self.select(session, "thu-b")
        self.tick(sid, 25)
        with self.lab.lock:
            self.assertFalse(self.lab.runs.busy(sid))
        self.assertEqual({item["trang_thai"] for item in self.block(session)["ds"]}, {"lech"})
        self.assertFalse(self.holds.calls, "a processor ran for the changed session")
        # Nothing stored was repaired or removed. The new message is the only addition.
        after = dump(self.db, sid)
        self.assertEqual(after["thao_tac"][:len(before["thao_tac"])], before["thao_tac"])
        self.assertEqual(len(after["thao_tac"]), len(before["thao_tac"]) + 1)
        for table in ("vet", "core_luot", "core_buoc", "core_nho", "nen_tang_quyet_dinh"):
            if table == "vet" and reason == "ban_ghi":
                continue      # The trace still matches, so the platform keeps writing it.
            if table == "core_luot":
                continue      # Choosing the other version adds its own row.
            self.assertEqual(after[table], before[table], table)
        # Still readable, and the other session is still analysed.
        with self.lab.lock:
            self.assertTrue(chat_state(session, "A", conv=H1)["tin"])
            self.assertTrue(inspect_state(session, 0)["tin"])
            self.assertTrue(self.lab.runs.steps(session, "thu-a"))
            self.assertTrue(self.lab.runs.step_view(session, "thu-a", self.moc_of(session, "m1"), with_input=True)["dau_vao"])
            healthy = self.lab.session(other.id)
        self.holds.calls.clear()
        self.send(healthy, "B", "Tin ở phiên lành")
        self.caught_up(healthy, "thu-a")
        self.assertTrue(self.holds.calls)
        with self.lab.lock:
            self.assertNotIn("su_co", self.lab.runs.core_block(healthy))
        # The answer is the same after another restart.
        session = self.reopen(sid)
        self.assertEqual(self.block(session)["su_co"], {"lech": reason})

    def test_platform_copy_changed(self):
        sid = self.analysed().id
        self.lab.close()
        rewrite(self.db, sid, ("nen_tang",))
        self.assert_stopped(sid, "chieu")

    def test_projected_copy_changed(self):
        sid = self.analysed().id
        self.lab.close()
        rewrite(self.db, sid, ("su_kien",))
        self.assert_stopped(sid, "chieu")

    def test_both_copies_changed_after_a_version_read_the_message(self):
        sid = self.analysed().id
        self.lab.close()
        rewrite(self.db, sid, ("nen_tang", "su_kien"))
        self.assert_stopped(sid, "ban_ghi")

    def test_a_changed_sender_reply_or_forward_source_after_a_version_read_it(self):
        """Both copies agree and the platform accepts them: only what the version was given still differs."""
        changes = {"sender": ("m2", lambda event: event.update(nguoi_gui="A")),
                   "reply": ("m3", lambda event: set_in(event, "tra_loi", tin="m2")),
                   "forward source": ("m4", lambda event: set_in(event, "chuyen_tiep", tac_gia="A")),
                   "nothing": ("m2", lambda event: None)}
        sessions = {}
        for name in changes:
            session = self.create()
            first = self.send(session, "B", OLD)
            second = self.send(session, "B", "Tin thứ hai")
            with self.lab.lock:
                session.send("A", "Trả lời tin đầu", "tl", reply={"tin": first, "ban": 1}, conv=H1)
                session.forward("A", second, "hoi-thoai-2", ["c1"], "ct")
                self.lab.runs.after_change(session)
            self.caught_up(session, "thu-a")
            sessions[name] = session.id
        self.lab.close()
        for name, (tin, change) in changes.items():
            rewrite_event(self.db, sessions[name], tin, change)
        self.lab = self.open_lab()
        for name, sid in sessions.items():
            with self.subTest(changed=name), self.lab.lock:
                session = self.lab.session(sid)
                self.assertIsNone(session.diverged)          # The checks made on loading all pass.
                self.assertEqual(self.lab.runs.divergence(session), None if name == "nothing" else "ban_ghi")

    def test_each_of_the_two_stops_holds_without_the_other(self):
        sid = self.analysed().id
        self.lab.close()
        rewrite(self.db, sid, ("nen_tang",))
        self.lab = self.open_lab()
        with self.lab.lock:
            session = self.lab.session(sid)
        started, wake = [], self.lab.runs._ensure_thread
        self.lab.runs._ensure_thread = lambda *key: started.append(key)
        self.send(session, "B", "Tin mới sau khi mở lại")        # First stop: nothing wakes a version.
        self.select(session, "thu-b")
        self.assertEqual(started, [])
        self.lab.runs._ensure_thread = wake
        before = dump(self.db, sid)
        self.holds.calls.clear()
        with self.lab.lock:
            wake(sid, "thu-b")                                    # Second stop: a woken version does nothing.
        self.wait(lambda: not self.lab.runs.busy(sid))
        self.assertFalse(self.holds.calls, "a processor ran for the changed session")
        self.assertEqual(dump(self.db, sid), before)

    def test_a_saved_trace_row_changed(self):
        sid = self.analysed().id
        self.lab.close()
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("UPDATE vet SET du_lieu=replace(du_lieu, '\"loai\": \"tin\"', '\"loai\": \"sua\"') "
                       "WHERE phien=?", (sid,))
        self.assert_stopped(sid, "vet")

    def test_a_stored_event_removed(self):
        session = self.analysed()
        sid = session.id
        self.send(session, "B", "Tin thứ hai")
        self.send(session, "A", "Tin thứ ba")
        self.caught_up(session, "thu-a")
        self.lab.close()
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("DELETE FROM thao_tac WHERE phien=? AND so=(SELECT so FROM thao_tac WHERE phien=? "
                       "AND du_lieu LIKE '%Tin thứ hai%')", (sid, sid))
        self.lab = self.open_lab()
        with self.lab.lock:
            session = self.lab.session(sid)
        self.assertIn("lech", self.block(session)["su_co"])
        self.assertEqual({item["trang_thai"] for item in self.block(session)["ds"]}, {"lech"})
        with self.lab.lock:
            self.assertFalse(self.lab.runs.busy(sid))
            self.assertTrue(chat_state(session, "A", conv=H1)["tin"])
            self.assertTrue(self.lab.runs.moc_index(session)["moc"])
            self.assertTrue(inspect_state(session, 0)["tin"])
            # A new ID would repeat a stored one, so nothing more is written into this history.
            with self.assertRaisesRegex(Refused, "du_lieu_phien_lech"):
                session.send("B", "Tin không được nhận", "sau-khi-thieu", conv=H1)

    def test_what_cannot_be_detected(self):
        """Both copies changed before any version read them: nothing else holds the old text."""
        with self.lab.lock:
            session = Session.create(self.lab.store, people=[{"ten": "Lan", "bao_ve": True}, {"ten": "Minh"}])
            session.send("B", OLD, "g1")
        sid = session.id
        self.lab.close()
        rewrite(self.db, sid, ("nen_tang", "su_kien"))
        self.lab = self.open_lab()
        with self.lab.lock:
            self.assertIsNone(self.lab.runs.divergence(self.lab.session(sid)))


class NoFalseAlarm(Base):
    def test_ordinary_use_of_every_feature_stays_analysed_after_restarts(self):
        session = self.create()
        sid = session.id
        first = self.send(session, "B", OLD)
        photo = self.send(session, "B", "Ảnh đây", files=[{"ten": "hoa-don.png", "du_lieu": PNG}])
        with self.lab.lock:
            session.send("A", "Trả lời tin đầu", "tl", reply={"tin": first, "ban": 1}, conv=H1)
            self.lab.runs.after_change(session)
        self.edit(session, "B", first, "Chuyển sáu triệu")
        self.select(session, "thu-b")
        self.caught_up(session, "thu-b")
        with self.lab.lock:
            session.forward("A", photo, "hoi-thoai-2", ["f1"], "ct")
            legacy_access.permission(session, "B", photo, False, "quyen", phan="f1")
            self.lab.runs.after_change(session)
            session.withdraw("B", first, "th")
            self.lab.runs.after_change(session)
        with self.lab.lock:
            self.lab.tick_now(sid, 3)
        self.caught_up(session, "thu-b")
        self.select(session, "thu-a")
        self.caught_up(session, "thu-a")
        for _ in range(2):
            self.lab.close()
            self.lab = self.open_lab()
            with self.lab.lock:
                session = self.lab.session(sid)
                self.assertIsNone(self.lab.runs.divergence(session), session.restore)
            self.send(session, "A", "Vẫn phân tích tiếp")
            self.caught_up(session, "thu-a")


if __name__ == "__main__":
    unittest.main()
