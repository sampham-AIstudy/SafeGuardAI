"""S3: one server per store file. Real server processes on free ports and temporary stores.

    python3 -m unittest simulator.lab.test_s3_hai_may -v
"""

import hashlib
import os
import signal
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

from simulator.lab.server import Lab


ROOT = Path(__file__).resolve().parents[2]


class Server:
    """Start `python -m simulator.lab` and read until it serves or gives up."""

    def __init__(self, db: str, cwd: str | None = None):
        self.process = subprocess.Popen(
            [sys.executable, "-B", "-m", "simulator.lab", "--port", "0", "--db", db],
            cwd=cwd or ROOT, env={**os.environ, "PYTHONPATH": str(ROOT)},
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        guard = threading.Timer(30, self.process.kill)
        guard.start()
        self.serving = False
        for line in self.process.stdout:
            if line.startswith("Dừng:"):
                self.serving = True
                break
        self.error = "" if self.serving else self.process.stderr.read()
        if not self.serving:
            self.process.wait(10)
        guard.cancel()

    def stop(self, how=signal.SIGINT):
        if self.process.poll() is None:
            self.process.send_signal(how)
        self.process.wait(10)
        for stream in (self.process.stdout, self.process.stderr):
            stream.close()


def fingerprint(folder: str) -> dict:
    """Every file of the store folder with its content, to show a refused server left no trace."""
    return {name: hashlib.sha256(Path(folder, name).read_bytes()).hexdigest() for name in sorted(os.listdir(folder))
            if not name.endswith("-shm") and not Path(folder, name).is_symlink()}


class OneServerPerStore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = os.path.join(self.tmp.name, "kho")
        os.mkdir(self.folder)
        self.db = os.path.join(self.folder, "lab.sqlite3")
        self.servers = []

    def tearDown(self):
        for server in self.servers:
            server.stop(signal.SIGKILL)
        self.tmp.cleanup()

    def start(self, db, cwd=None):
        self.servers.append(Server(db, cwd))
        return self.servers[-1]

    def test_every_path_to_the_same_file_is_refused_without_writing(self):
        first = self.start(self.db)
        self.assertTrue(first.serving, first.error)
        aliases = os.path.join(self.tmp.name, "loi-khac")
        os.mkdir(aliases)
        os.symlink(self.db, os.path.join(aliases, "lien-ket-mem.sqlite3"))
        os.symlink(self.folder, os.path.join(aliases, "thu-muc"))
        os.link(self.db, os.path.join(aliases, "lien-ket-cung.sqlite3"))
        ways = {"cùng đường dẫn": (self.db, None), "đường dẫn tương đối": ("lab.sqlite3", self.folder),
                "đi vòng": (os.path.join(self.folder, "..", "kho", "lab.sqlite3"), None),
                "liên kết mềm tới tệp": (os.path.join(aliases, "lien-ket-mem.sqlite3"), None),
                "liên kết mềm tới thư mục": (os.path.join(aliases, "thu-muc", "lab.sqlite3"), None),
                "liên kết cứng": (os.path.join(aliases, "lien-ket-cung.sqlite3"), None)}
        before = fingerprint(self.folder), sorted(os.listdir(aliases))
        for name, (path, cwd) in ways.items():
            with self.subTest(way=name):
                second = self.start(path, cwd)
                self.assertFalse(second.serving, "a second server started on the same store")
                self.assertEqual(second.process.returncode, 1)
                self.assertIn("đang được một máy chủ Lab khác mở", second.error)
                self.assertIn("Ctrl+C", second.error)
                self.assertIn("--db", second.error)
                self.assertNotIn("Traceback", second.error)
        self.assertEqual((fingerprint(self.folder), sorted(os.listdir(aliases))), before)
        self.assertIsNone(first.process.poll())

    def test_a_killed_server_leaves_nothing_to_delete(self):
        first = self.start(self.db)
        first.stop(signal.SIGKILL)
        again = self.start(self.db)
        self.assertTrue(again.serving, again.error)

    def test_a_stopped_server_releases_the_store(self):
        self.start(self.db).stop()
        again = self.start(self.db)
        self.assertTrue(again.serving, again.error)

    def test_two_stores_run_side_by_side(self):
        first, other = self.start(self.db), self.start(os.path.join(self.folder, "khac.sqlite3"))
        self.assertTrue(first.serving and other.serving, first.error + other.error)

    def test_one_process_cannot_open_the_same_store_twice(self):
        lab = Lab(self.db, run_clock=False)
        try:
            with self.assertRaisesRegex(Exception, "đang được một máy chủ Lab khác mở"):
                Lab(os.path.join(self.folder, ".", "lab.sqlite3"), run_clock=False).close()
            self.assertFalse(self.start(self.db).serving)    # The refusal above did not give the store away.
        finally:
            lab.close()
        Lab(self.db, run_clock=False).close()
        first, second = Lab(":memory:", run_clock=False), Lab(":memory:", run_clock=False)
        first.close()
        second.close()


if __name__ == "__main__":
    unittest.main()
