"""S8, #9386: after a version's code changes, the Lab analyses the whole session again, using nothing the old
code left, even when the version number was not raised.

    python3 -m unittest simulator.lab.test_s8_ma_doi -v
"""

import json
import time
import unittest
from pathlib import Path
from unittest import mock

from simulator.lab import lab_thu
from simulator.lab.core_runs import record_text
from simulator.lab.test_core_runs import Base


class ChangedCode(Base):
    def rows(self, sql, *args):
        with self.lab.lock:
            return self.lab.store.db.execute(sql, args).fetchall()

    def idle(self, s):
        end = time.monotonic() + 10
        while self.lab.runs.busy(s.id):
            self.assertLess(time.monotonic(), end, "the version did not finish")
            time.sleep(0.01)

    def session_with_history(self):
        s = self.create()
        for text in ("một", "hai"):
            self.send(s, "A", text)
        self.idle(s)
        return s

    def restart(self, sid):
        self.lab.close()
        self.lab = self.open_lab()
        with self.lab.lock:
            s = self.lab.session(sid)
        self.idle(s)
        return s

    def change_the_code(self):
        """The Lab started after this reads other bytes for the test processors; their number stays the same."""
        edited = Path(self.tmp.name) / "lab_thu.py"
        edited.write_bytes(Path(lab_thu.__file__).read_bytes() + b"\n# edited\n")
        patch = mock.patch.object(lab_thu, "__file__", str(edited))
        patch.start()
        self.addCleanup(patch.stop)

    def run_of(self, s, core="thu-a"):
        return self.rows("SELECT luot, dau, da_xu_ly_den FROM core_luot WHERE phien=? AND core=?", s.id, core)[0]

    def steps(self, s, core="thu-a"):
        rows = self.rows("SELECT moc, che_do_xu_ly, lan, ket_qua FROM core_buoc WHERE phien=? AND core=? "
                         "ORDER BY moc", s.id, core)
        return [(moc, mode, attempt, record_text(result)) for moc, mode, attempt, result in rows]

    def memory(self, s, core="thu-a"):
        return self.rows("SELECT khoa, gia_tri FROM core_nho WHERE phien=? AND core=? ORDER BY khoa", s.id, core)

    def marks(self, s):
        """Run markers inside the latest result: which run's memory it was built from."""
        return {item["dau"] for item in json.loads(self.steps(s)[-1][3])["trich"]}

    def test_the_same_code_keeps_its_run(self):
        s = self.session_with_history()
        before = self.run_of(s), self.steps(s), self.memory(s)
        s = self.restart(s.id)
        self.assertEqual((self.run_of(s), self.steps(s), self.memory(s)), before)

    def assert_analysed_again(self, s, old_run, old_steps, old_memory):
        run = self.run_of(s)
        self.assertNotEqual(run[:2], old_run[:2])
        self.assertEqual([(moc, mode, attempt) for moc, mode, attempt, _ in self.steps(s)],
                         [(moc, "dung_lai", 1) for moc, *_ in old_steps])
        self.assertEqual(self.marks(s), {run[1]})
        self.assertNotIn(old_run[1], str(self.memory(s)) + str(self.steps(s)))
        # The old records stay in the store under another name, out of the version list.
        aside = "thu-a~" + old_run[0].rsplit("-", 1)[-1]
        self.assertEqual(self.memory(s, aside), old_memory)
        self.assertEqual(self.steps(s, aside), old_steps)
        with self.lab.lock:
            block = self.lab.runs.core_block(s)
            self.assertEqual(self.lab.runs.step_view(s, aside, old_steps[-1][0])["trang_thai"], "xong")
        self.assertEqual([item["ma"] for item in block["ds"]], ["thu-a", "thu-b"])
        self.assertEqual(block["ds"][0]["trang_thai"], "theo_kip")
        self.assertEqual((block["lan_chon"]["ly_do"], block["lan_chon"]["tai_moc"]), ("ma_core_doi", old_run[2]))

    def test_changed_code_analyses_everything_again_from_the_first_step(self):
        s = self.session_with_history()
        old = self.run_of(s), self.steps(s), self.memory(s)
        self.change_the_code()
        s = self.restart(s.id)
        self.assert_analysed_again(s, *old)
        self.send(s, "A", "ba")                # What arrives afterwards is live again.
        self.idle(s)
        self.assertEqual(self.steps(s)[-1][1], "truc_tiep")
        self.assertEqual(self.marks(s), {self.run_of(s)[1]})
        again = self.run_of(s), self.steps(s), self.memory(s)
        s = self.restart(s.id)                 # Once only: the new code is now the recorded one.
        self.assertEqual((self.run_of(s), self.steps(s), self.memory(s)), again)

    def test_a_run_from_before_the_code_was_recorded_is_not_trusted(self):
        s = self.session_with_history()
        old = self.run_of(s), self.steps(s), self.memory(s)
        with self.lab.lock:
            self.lab.store.db.execute("DROP TABLE core_van_tay")
        s = self.restart(s.id)
        self.assert_analysed_again(s, *old)

    def test_a_version_returned_to_after_its_code_changed_starts_again(self):
        s = self.session_with_history()
        old = self.run_of(s), self.steps(s), self.memory(s)
        self.select(s, "thu-b")
        self.idle(s)
        self.change_the_code()
        s = self.restart(s.id)
        self.assertFalse(self.rows("SELECT 1 FROM core_luot WHERE luot=?", old[0][0]))  # B and new B remain.
        previous = self.run_of(s, "thu-b")
        self.select(s, "thu-a")
        self.idle(s)
        self.assertNotEqual(self.run_of(s)[:2], old[0][:2])
        self.assertEqual(self.marks(s), {self.run_of(s)[1]})
        self.assertTrue(all(row[1:3] == ("dung_lai", 1) for row in self.steps(s)))
        self.assertEqual(self.run_of(s, "thu-b"), previous)
        self.assertFalse(self.rows("SELECT 1 FROM core_luot WHERE luot=?", old[0][0]))


if __name__ == "__main__":
    unittest.main()
