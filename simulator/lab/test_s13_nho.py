"""S13: the smaller faults left in session storage.

    python3 -m unittest simulator.lab.test_s13_nho -v
"""

import sqlite3
import tempfile
import threading
import time
import unittest
from pathlib import Path

from simulator.lab.core_runs import NORMAL
from simulator.lab.server import serve
from simulator.lab.test_core_runs import PEOPLE3, HttpBase


class BusyStore(HttpBase):
    """Another program holds the store's write lock. The Lab's clock runs, as it does when used."""
    mode = NORMAL

    def start_server(self):
        self.lab, self.httpd = serve(str(Path(self.tmp.name) / "lab.sqlite3"), port=0, mode=self.mode,
                                     operator_key=self.key)
        threading.Thread(target=self.httpd.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"

    def timed(self, *args):
        began = time.monotonic()
        code, answer = self.call(*args)
        return code, answer, time.monotonic() - began

    def test_nobody_waits_long_and_everything_resumes(self):
        made = self.call("POST", "/api/phien", {"nguoi": PEOPLE3})[1]
        send = made["vai"]["A"]["api"] + "/gui"
        body = {"noi_dung": "một", "hoi_thoai": "hoi-thoai-1", "ma_yeu_cau": "1"}
        other = sqlite3.connect(Path(self.tmp.name) / "lab.sqlite3", isolation_level=None)
        self.addCleanup(other.close)
        other.execute("BEGIN IMMEDIATE")
        time.sleep(0.7)                      # A tick is due meanwhile and cannot be saved.
        for _ in range(2):
            code, answer, took = self.timed("POST", send, body)
            self.assertEqual((code, answer["loi"]), (500, "khong_luu_duoc"))
            self.assertLess(took, 4)         # Was 15 to 19 seconds.
            code, _, took = self.timed("GET", "/api/phien")
            self.assertEqual(code, 200)
            self.assertLess(took, 2)         # Was 5 seconds: the clock held the Lab lock while it waited.
        other.execute("ROLLBACK")
        self.assertEqual(self.call("POST", send, body)[0], 200)


if __name__ == "__main__":
    unittest.main()
