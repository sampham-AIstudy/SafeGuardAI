"""Run retention and removal of revoked information even across damaged summaries."""
import sqlite3
from dataclasses import replace

from simulator.lab.core_runs import NORMAL, record_text
from simulator.lab.test_core_runs import Base, PNG


class Retention(Base):
    def setUp(self):
        super().setUp()
        specs = self.lab.runs.specs
        specs["third"] = replace(specs["thu-b"], ma="third")

    def versions(self, s):
        with self.lab.lock:
            return dict(self.lab.store.db.execute("SELECT core,luot FROM core_luot WHERE phien=?", (s.id,)))

    def test_return_promotes_previous_and_prunes_only_the_least_recent(self):
        s = self.create()
        self.send(s, "B", "text", files=[{"ten": "file.png", "du_lieu": PNG}])
        self.caught_up(s, "thu-a")
        for name in ("thu-b", "thu-a"):
            self.select(s, name)
            self.caught_up(s, name)
        pair = self.versions(s)
        self.assertEqual(set(pair), {"thu-a", "thu-b"})
        db = self.lab.store.db

        def contents():
            return [db.execute(f"SELECT * FROM {table}").fetchall() for table in ("thao_tac", "tep", "vet")]

        with self.lab.lock:
            old = contents()
        self.select(s, "third")
        self.caught_up(s, "third")
        self.assertEqual(set(self.versions(s)), {"third", "thu-a"})
        self.assertEqual(self.versions(s)["thu-a"], pair["thu-a"])
        with self.lab.lock:
            self.assertEqual(contents(), old)
            for table in ("core_buoc", "core_nho", "nen_tang_quyet_dinh"):
                self.assertFalse(db.execute(f"SELECT 1 FROM {table} WHERE core='thu-b'").fetchone())
            self.assertFalse(db.execute("SELECT 1 FROM core_van_tay WHERE luot=?", (pair["thu-b"],)).fetchone())

    def test_interrupted_prune_rolls_back_selection_and_steps(self):
        s = self.create()
        self.send(s, "B", "hello")
        self.caught_up(s, "thu-a")
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        before = self.versions(s)
        with self.lab.lock:
            db = self.lab.store.db
            db.execute("CREATE TRIGGER cut BEFORE DELETE ON core_luot BEGIN SELECT RAISE(ABORT,'stop'); END")
            with self.assertRaises(sqlite3.Error):
                self.select(s, "third")
            db.execute("DROP TRIGGER cut")
        self.lab.close()
        self.lab = self.open_lab()
        s = self.lab.session(s.id)
        self.caught_up(s, "thu-b")
        self.assertEqual(self.versions(s), before)
        self.assertEqual(len(self.rows(s, "thu-a")), 3)

    def test_late_result_of_an_evicted_run_never_reaches_memory_or_policy(self):
        s = self.create()
        self.caught_up(s, "thu-a")
        self.holds.hold("thu-a", 3)
        self.send(s, "A", "late")
        self.assertTrue(self.holds.reached["thu-a", 3].wait(3))
        for name in ("thu-b", "third"):
            self.select(s, name)
            self.caught_up(s, name)
        self.holds.release("thu-a", 3)
        self.wait(lambda: not self.lab.runs.busy(s.id))
        self.assertEqual(set(self.versions(s)), {"thu-b", "third"})
        self.assertFalse(self.memory(s, "thu-a"))
        self.assertFalse(self.rows(s, "thu-a"))

    def test_normal_start_finishes_an_interrupted_revocation(self):
        s = self.create()
        self.send(s, "B", "remove-on-open")
        self.caught_up(s, "thu-a")
        with self.lab.lock:
            db = self.lab.store.db
            db.execute("UPDATE core_buoc SET ket_qua='{' WHERE moc=1")
            db.execute("CREATE TRIGGER cut BEFORE UPDATE ON core_buoc BEGIN SELECT RAISE(ABORT,'stop'); END")
            self.revoke(s, "B", "m1", "c1")
            db.execute("DROP TRIGGER cut")
            self.assertIn("remove-on-open", str(db.execute("SELECT gia_tri FROM core_nho").fetchall()))
        self.lab.close()
        self.mode = NORMAL
        self.lab = self.open_lab()
        db = self.lab.store.db
        self.assertFalse(self.lab.sessions)
        self.assertNotIn("remove-on-open", str(db.execute("SELECT gia_tri FROM core_nho").fetchall()))
        self.assertNotIn("remove-on-open", str([record_text(v) for row in db.execute(
            "SELECT dau_vao,ket_qua FROM core_buoc") for v in row if v]))

    def test_faulty_result_does_not_keep_revoked_content(self):
        s = self.create()
        marker = "secret-technical-test"
        self.send(s, "B", marker)
        self.caught_up(s, "thu-a")
        with self.lab.lock:
            db = self.lab.store.db
            db.execute("UPDATE core_buoc SET ket_qua='{' WHERE moc=1")
        self.revoke(s, "B", "m1", "c1")
        with self.lab.lock:
            records = [record_text(v) for row in db.execute("SELECT dau_vao,ket_qua FROM core_buoc") for v in row if v]
            self.assertNotIn(marker, str(records))
            self.assertNotIn(marker, str(db.execute("SELECT * FROM core_nho").fetchall()))
            self.assertIn(marker, str(db.execute("SELECT * FROM thao_tac").fetchall()))
