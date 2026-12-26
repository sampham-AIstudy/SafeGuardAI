"""S11: step records are stored compressed and read back exactly, next to the text records of earlier builds.

    python3 -m unittest simulator.lab.test_s11_nen -v
"""

import contextlib
import hashlib
import io
import json
import sqlite3
import zlib
from contextlib import closing
from pathlib import Path
from unittest import mock

from simulator.lab.lab_thu import TestProcessor
from simulator.lab.test_core_runs import PEOPLE3, PNG, Base, HttpBase

PHOTO = [{"ten": "a.png", "du_lieu": PNG, "nguon": None}]
SEEN = "đọc tệp " + hashlib.sha256(PNG).hexdigest()[:16]     # What a test processor records about the photo.


def dumps(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def text_of(stored):
    return zlib.decompress(stored).decode() if isinstance(stored, bytes) else stored


class Records(Base):
    def records(self) -> dict:
        """(session, version, mốc) to the stored input and result, exactly as they are in the file."""
        with self.lab.lock:
            return {(sid, core, moc): (given, answered) for sid, core, moc, given, answered in self.lab.store.db.execute(
                "SELECT phien, core, moc, dau_vao, ket_qua FROM core_buoc")}

    def as_an_earlier_build_stored(self, which=lambda moc: True):
        """Turn compressed records back into the text an earlier build would have written."""
        with self.lab.lock, self.lab.store.write() as db:
            for (sid, core, moc), (given, answered) in self.records().items():
                if which(moc):
                    db.execute("UPDATE core_buoc SET dau_vao=?, ket_qua=? WHERE phien=? AND core=? AND moc=?",
                               (text_of(given), text_of(answered), sid, core, moc))

    def reopen(self, sid):
        self.lab.close()
        self.lab = self.open_lab()
        with self.lab.lock:
            return self.lab.session(sid)

    def views(self, s) -> dict:
        """What the Inspector is given for every step, as bytes."""
        with self.lab.lock:
            return {item["moc"]: dumps(self.lab.runs.step_view(s, "thu-a", item["moc"], with_input=True)).encode()
                    for item in self.lab.runs.steps(s, "thu-a")["buoc"]}

    def faults(self, s) -> dict:
        with self.lab.lock:
            return self.lab.runs.faults(s)

    def talk(self, s):
        self.send(s, "A", "Ảnh chụp giấy tờ đây, nhớ kiểm tra nhé", files=PHOTO)
        first = self.send(s, "B", "Chuyển năm triệu vào tài khoản này trước mười giờ")
        self.send(s, "A", "Để mình hỏi lại đã")
        self.edit(s, "B", first, "Chuyển chín triệu vào tài khoản này trước mười giờ")
        self.caught_up(s, "thu-a")


class Compressed(Records):
    def test_a_record_is_smaller_and_holds_exactly_what_the_processor_got(self):
        given, answered, step = {}, {}, TestProcessor.step

        def watch(processor, ctx):
            key = ctx.su_kien["hoi_thoai"], ctx.su_kien["id"]
            given[key] = dumps([ctx.su_kien, ctx.hoi_thoai, ctx.lich_su])
            result = step(processor, ctx)
            answered[key] = dumps(result)
            return result

        with mock.patch.object(TestProcessor, "step", watch):
            s = self.create()
            for n in range(30):
                self.send(s, "AB"[n % 2], f"Tin số {n}: nhớ kiểm tra lại số tài khoản trước khi chuyển tiền nhé")
            self.caught_up(s, "thu-a")
        records = self.records()
        self.assertEqual(len(records), 32)       # Two conversation openings and thirty messages.
        for stored_input, stored_result in records.values():
            self.assertIsInstance(stored_input, bytes)
            self.assertIsInstance(stored_result, bytes)
            record = json.loads(text_of(stored_input))
            key = record["su_kien"]["hoi_thoai"], record["su_kien"]["id"]
            self.assertEqual(text_of(stored_input), dumps(record))       # The same canonical JSON as before.
            self.assertEqual(dumps([record["su_kien"], record["hoi_thoai"], record["lich_su"]]), given[key])
            self.assertEqual(text_of(stored_result), answered[key])
        for column in (0, 1):
            self.assertLess(sum(len(r[column]) for r in records.values()) * 4,
                            sum(len(text_of(r[column]).encode()) for r in records.values()))

    def test_the_inspector_shows_the_same_bytes_from_either_form(self):
        s = self.create()
        self.talk(s)
        compressed = self.views(s)
        self.as_an_earlier_build_stored()
        s = self.reopen(s.id)
        self.assertEqual(self.views(s), compressed)
        self.assertEqual(self.faults(s), {})

    def test_a_store_with_both_forms_goes_on_and_converts_nothing(self):
        s = self.create()
        self.talk(s)
        self.as_an_earlier_build_stored()
        old, shown = self.records(), self.views(s)
        s = self.reopen(s.id)
        self.assertEqual(self.faults(s), {})
        self.send(s, "A", "Mình không chuyển đâu")
        self.caught_up(s, "thu-a")
        records = self.records()
        self.assertEqual({key: records[key] for key in old}, old)        # Not converted, not rewritten.
        self.assertGreater(len(records), len(old))
        views = self.views(s)
        self.assertEqual({moc: views[moc] for moc in shown}, shown)
        self.assertEqual(self.faults(self.reopen(s.id)), {})

    def test_masking_reaches_both_forms_and_keeps_each_form(self):
        s = self.create()
        self.talk(s)
        self.as_an_earlier_build_stored(lambda moc: moc % 2 == 0)
        before = self.records()
        with_photo = [k for k, (_, answered) in before.items() if SEEN in text_of(answered)]
        self.assertEqual({isinstance(before[k][1], bytes) for k in with_photo}, {True, False})
        self.revoke(s, "A", "m1", "f1")
        self.caught_up(s, "thu-a")
        records = self.records()
        for key, (stored_input, stored_result) in before.items():
            self.assertEqual([type(v) for v in records[key]], [type(stored_input), type(stored_result)], key)
        for key, (stored_input, stored_result) in records.items():
            self.assertNotIn(SEEN, text_of(stored_result), key)
            record = json.loads(text_of(stored_input))
            for message in record["lich_su"]:
                if message["tin"] == "m1":
                    self.assertTrue(all("an" in part for part in message["phan"] if part["ma"] == "f1"), key)
        for moc, view in self.views(s).items():
            self.assertNotIn(SEEN, view.decode(), moc)

    def test_a_compressed_record_that_no_longer_matches_is_noticed(self):
        s = self.create()
        self.talk(s)
        with self.lab.lock, self.lab.store.write() as db:
            for moc, stored in db.execute("SELECT moc, dau_vao FROM core_buoc WHERE phien=?", (s.id,)).fetchall():
                changed = text_of(stored).replace("năm triệu", "một triệu")
                db.execute("UPDATE core_buoc SET dau_vao=? WHERE phien=? AND moc=?",
                           (zlib.compress(changed.encode()), s.id, moc))
        self.assertEqual(self.faults(self.reopen(s.id)), {"su_co": {"lech": "ban_ghi"}})


class UnreadableRecord(HttpBase):
    """A compressed record that cannot be unpacked stays with its own session."""

    def setUp(self):
        super().setUp()
        quiet = contextlib.redirect_stderr(io.StringIO())        # The server logs what the page is not given.
        quiet.__enter__()
        self.addCleanup(quiet.__exit__, None, None, None)
        self.x, self.y = self.made("x"), self.made("y")

    def made(self, name):
        made = self.call("POST", "/api/phien", {"nguoi": PEOPLE3, "ten": name})[1]
        self.assertEqual(self.say(made, "1", "một"), 200)
        return made

    def say(self, made, code, text):
        body = {"noi_dung": text, "hoi_thoai": "hoi-thoai-1", "ma_yeu_cau": code}
        status = self.call("POST", made["vai"]["A"]["api"] + "/gui", body)[0]
        with self.lab.lock:
            self.lab.tick_now(made["id"], 3)
        self.wait_until_idle(made["id"])
        return status

    def wait_until_idle(self, sid):
        import time
        end = time.monotonic() + 10
        while self.lab.runs.busy(sid):
            self.assertLess(time.monotonic(), end, "the version did not finish")
            time.sleep(0.01)

    def damage(self, column, value):
        """Replace one stored record of session x while the Lab is down."""
        self.stop_server()
        with closing(sqlite3.connect(Path(self.tmp.name) / "lab.sqlite3")) as db, db:
            moc, stored = db.execute(f"SELECT moc, {column} FROM core_buoc WHERE phien=? ORDER BY moc DESC LIMIT 1",
                                     (self.x["id"],)).fetchone()
            db.execute(f"UPDATE core_buoc SET {column}=? WHERE phien=? AND moc=?",
                       (value(stored), self.x["id"], moc))
        self.start_server()
        return moc

    def listed(self):
        code, rows = self.call("GET", "/api/phien")
        self.assertEqual(code, 200)
        return {row["ten"]: row for row in rows}

    def assert_the_other_session_works(self):
        self.assertNotIn("su_co", self.listed()["y"])
        self.assertEqual(self.say(self.y, "2", "hai"), 200)
        self.assertEqual(self.call("GET", f"/api/lab/{self.y['id']}")[0], 200)

    def step(self, made, moc):
        return self.call("GET", f"/api/lab/{made['id']}/core/thu-a/moc/{moc}/dau_vao")

    def test_an_input_that_cannot_be_unpacked_marks_only_its_session(self):
        for name, value in (("cut off", lambda stored: stored[:len(stored) // 2]),
                            ("not compressed data", lambda stored: b"not zlib at all")):
            with self.subTest(name):
                self.damage("dau_vao", value)
                self.assertEqual(self.listed()["x"]["su_co"], {"lech": "ban_ghi"})
                self.assertEqual(self.call("GET", f"/api/lab/{self.x['id']}")[0], 200)
                self.assert_the_other_session_works()

    def test_a_result_that_cannot_be_unpacked_fails_only_its_own_step(self):
        moc = self.damage("ket_qua", lambda stored: stored[:-6])
        code, answer = self.step(self.x, moc)
        self.assertEqual((code, answer), (500, {"loi": "loi_may_chu"}))       # No raw error reaches the page.
        self.assertEqual(self.say(self.x, "2", "hai"), 200)
        self.assert_the_other_session_works()
        self.assertEqual(self.step(self.y, moc)[0], 200)
