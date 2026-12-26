"""Regression checks for the six missed storage faults (T6)."""
import contextlib
import io
import os
from pathlib import Path
from unittest.mock import patch

from simulator.lab import lab_thu, store_lock
from simulator.lab.core_runs import NORMAL, TEST, registry
from simulator.lab.session import Refused
from simulator.lab.test_core_runs import Base


class Guards(Base):
    mode = NORMAL

    def timeout(self):
        return self.lab.store.db.execute("PRAGMA busy_timeout").fetchone()[0]

    def test_background_timeout(self):
        with self.lab.lock, self.lab.store.write(wait=False):
            self.assertEqual(self.timeout(), 100)

    def test_foreground_timeout_restored(self):
        with self.lab.lock:
            with self.assertRaises(RuntimeError), self.lab.store.write(wait=False):
                raise RuntimeError("cancelled")
            self.assertEqual(self.timeout(), 1500)

    def test_bad_window_row_is_skipped(self):
        bad, good = self.create(), self.create()
        token = next(iter(good.windows))
        with self.lab.lock:
            db = self.lab.store.db
            db.execute("UPDATE phien SET cua_so='{' WHERE id=?", (bad.id,))
            self.assertEqual(next(db.execute("SELECT id,cua_so FROM phien"))[0], bad.id)
            self.lab.sessions.clear()
            try:
                found, role = self.lab.by_token(token)
            except Refused:
                self.fail("the earlier damaged row blocked a valid window")
            self.assertEqual((found.id, role), (good.id, good.windows[token]))

    def test_listing_never_repairs_a_closed_session(self):
        s = self.create()
        self.send(s, "B", "test")
        self.lab.tick_now(s.id, 3)
        with self.lab.lock:
            db = self.lab.store.db
            self.lab.sessions.clear()
            # A missing suffix is repaired on opening, but listing must leave it alone.
            self.assertGreater(db.execute("DELETE FROM vet WHERE phien=?", (s.id,)).rowcount, 0)
            before = db.total_changes
            self.lab.closed_faults(s.id)
            self.assertEqual(db.total_changes, before)
            self.lab.session(s.id)
            self.assertGreater(db.total_changes, before)

    def test_equal_size_code_change(self):
        path = Path(self.tmp.name) / "same.py"
        with patch.object(lab_thu, "__file__", str(path)):
            path.write_bytes(b"flag = 0")
            original = registry(TEST)["thu-a"].van_tay
            stamp = path.stat().st_mtime_ns
            path.write_bytes(b"flag = 1")
            os.utime(path, ns=(stamp, stamp))
            self.assertNotEqual(registry(TEST)["thu-a"].van_tay, original)

    def test_warning_if_mode_does_not_stick(self):
        path = Path(self.tmp.name) / "mode-test"
        path.touch()
        path.chmod(0o644)
        errors = io.StringIO()
        with patch.object(Path, "chmod", return_value=None), contextlib.redirect_stderr(errors):
            store_lock.owner_only(path)
        self.assertIn("người dùng khác trên máy đọc được tệp mode-test", errors.getvalue())
