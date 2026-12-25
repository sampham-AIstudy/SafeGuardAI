"""S7: a Lab killed in the middle of creating a session leaves nothing of it behind.

A child process creates a session through the HTTP API and dies at one of the writes, without any cleanup, the way
a killed server does. The store is then read as the next start would read it.

    python3 -m unittest simulator.lab.test_s7_tao_do -v
"""

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# argv: store, table to die at ("" to survive), "new" or "file".
CHILD = """
import json, os, sys, threading, urllib.request
from simulator.lab.core_runs import TEST
from simulator.lab.server import serve

db, table, way = sys.argv[1:]
lab, httpd = serve(db, port=0, run_clock=False, mode=TEST)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
if table:
    lab.store.db.create_function("die", 0, lambda: os._exit(9))
    lab.store.db.execute(f"CREATE TEMP TRIGGER die AFTER INSERT ON main.{table} BEGIN SELECT die(); END")
if way == "new":
    path, body = "/api/phien", {"nguoi": [{"ten": "Lan", "bao_ve": True}, {"ten": "Minh"}], "ma_yeu_cau": "tao"}
else:
    sample = open("simulator/lab/fixtures/hoi-thoai-mau.json", encoding="utf-8").read()
    path, body = "/api/kich_ban/mo", {"tep": sample, "ma_yeu_cau": "mo"}
request = urllib.request.Request(f"http://127.0.0.1:{httpd.server_address[1]}{path}", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
urllib.request.urlopen(request, timeout=10).read()
httpd.shutdown()
lab.close()
"""

# The tables a new session writes to, in the order it reaches them.
WRITES = {"new": ("phien", "thao_tac", "tao_phien", "lab_phien", "core_luot", "core_chon"),
          "file": ("phien", "kich_ban", "thao_tac", "lab_phien", "core_luot", "core_chon")}
TABLES = sorted({table for tables in WRITES.values() for table in tables})


class Interrupted(unittest.TestCase):
    def create(self, table, way):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db = str(Path(tmp.name) / "lab.sqlite3")
        done = subprocess.run([sys.executable, "-B", "-c", CHILD, db, table, way], cwd=ROOT, capture_output=True,
                              text=True, timeout=60)
        with closing(sqlite3.connect(db)) as store:
            rows = {name: store.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0] for name in TABLES}
        return done, rows

    def test_dying_at_any_write_leaves_no_part_of_the_session(self):
        for way, tables in WRITES.items():
            done, rows = self.create("", way)          # Left alone, it writes to every table listed here.
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual({name for name, count in rows.items() if count}, set(tables))
            for table in tables:
                with self.subTest(way=way, died_at=table):
                    done, rows = self.create(table, way)
                    self.assertEqual(done.returncode, 9, done.stderr)
                    self.assertEqual(rows, dict.fromkeys(TABLES, 0))


if __name__ == "__main__":
    unittest.main()
