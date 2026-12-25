"""S14: the store holds every message and the Chat links, so only its owner can read its files.

    python3 -m unittest simulator.lab.test_s14_quyen -v
"""

import json
import stat
import tempfile
import unittest
from pathlib import Path

from simulator.lab.test_t2_khoa import PEOPLE, Server


class StoreFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        self.db = self.folder / "lab.sqlite3"
        self.servers = []
        self.addCleanup(lambda: [server.stop() for server in self.servers])

    def start(self, db=None):
        server = Server(db or self.db)      # Started with an open umask.
        self.servers.append(server)
        return server

    def stop(self, server):
        server.stop()
        self.servers.remove(server)

    def kill(self, server):
        """A killed server leaves the -wal and -shm files behind."""
        server.process.kill()
        server.process.communicate()
        self.servers.remove(server)

    def with_a_session(self, server) -> str:
        cookie = server.request("GET", f"/?dk={server.key}")[2]["Set-Cookie"].split(";")[0]
        status, made, _ = server.request("POST", "/api/phien", cookie, {"nguoi": PEOPLE, "ten": "giữ lại"})
        self.assertEqual(status, 201)
        return cookie

    def modes(self, folder=None) -> dict:
        return {path.name: stat.S_IMODE(path.stat().st_mode)
                for path in (folder or self.folder).iterdir() if not path.is_symlink() and path.is_file()}

    def assert_owner_only(self, names, folder=None):
        modes = self.modes(folder)
        self.assertLessEqual(set(names), set(modes))
        self.assertEqual({name: oct(mode) for name, mode in modes.items() if mode & 0o077}, {})

    def test_a_new_store_and_its_side_files_are_for_the_owner_only(self):
        server = self.start()
        self.with_a_session(server)
        self.assert_owner_only(["lab.sqlite3", "lab.sqlite3-wal", "lab.sqlite3-shm", "lab.sqlite3.dk"])
        self.stop(server)
        self.assert_owner_only(["lab.sqlite3", "lab.sqlite3.dk"])

    def test_a_store_left_open_to_others_is_closed_when_the_lab_opens_it(self):
        server = self.start()
        self.with_a_session(server)
        self.kill(server)
        names = ["lab.sqlite3", "lab.sqlite3-wal", "lab.sqlite3-shm", "lab.sqlite3.dk"]
        self.assertLessEqual(set(names), {path.name for path in self.folder.iterdir()})
        for name in names:
            (self.folder / name).chmod(0o666)        # As an earlier build could have left them.
        server = self.start()
        self.assert_owner_only(names)
        cookie = server.request("GET", f"/?dk={server.key}")[2]["Set-Cookie"].split(";")[0]
        status, rows, _ = server.request("GET", "/api/phien", cookie)
        self.assertEqual((status, [row["ten"] for row in json.loads(rows)]), (200, ["giữ lại"]))

    def test_a_link_to_the_store_closes_the_files_beside_the_real_one(self):
        server = self.start()
        self.with_a_session(server)
        self.kill(server)
        for name in ("lab.sqlite3", "lab.sqlite3-wal", "lab.sqlite3-shm"):
            (self.folder / name).chmod(0o644)
        other = self.folder / "other"
        other.mkdir()
        (other / "link.sqlite3").symlink_to(self.db)
        self.start(other / "link.sqlite3")
        self.assert_owner_only(["lab.sqlite3", "lab.sqlite3-wal", "lab.sqlite3-shm"])

    def test_a_second_server_that_is_refused_changes_nothing(self):
        self.with_a_session(self.start())
        self.db.chmod(0o640)
        with self.assertRaisesRegex(AssertionError, "đang được một máy chủ Lab khác mở"):
            self.start()
        self.assertEqual(stat.S_IMODE(self.db.stat().st_mode), 0o640)


if __name__ == "__main__":
    unittest.main()
