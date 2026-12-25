"""S2 on a really full disk: a real server on a private 2 MiB tmpfs, no administrator rights needed.

The test starts itself again inside `unshare -Urm`, where it may mount its own tmpfs. It is skipped on a machine
that does not allow that; the main disk is never filled. Run from the repository root:

    pixi run -e lab python -B -m unittest simulator.lab.test_s2_o_day -v
"""

import itertools
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest

from simulator.lab.test_t2_khoa import PEOPLE, ROOT, Server

MOUNT = 'mount -t tmpfs -o size=2m tmpfs "$1"'


def can_mount() -> bool:
    if not shutil.which("unshare"):
        return False
    with tempfile.TemporaryDirectory() as folder:
        return subprocess.run(["unshare", "-Urm", "sh", "-c", MOUNT, "sh", folder], capture_output=True,
                              timeout=30).returncode == 0


@unittest.skipUnless(can_mount(), "máy này không cho gắn tmpfs riêng khi không có quyền quản trị")
class ReallyFullDisk(unittest.TestCase):
    def test_no_message_is_reported_sent_unless_it_is_in_the_file(self):
        with tempfile.TemporaryDirectory() as folder:
            done = subprocess.run(["unshare", "-Urm", "sh", "-c", MOUNT + ' && exec "$2" -B -m "$3" "$1"', "sh",
                                   folder, sys.executable, "simulator.lab.test_s2_o_day"],
                                  cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=180)
        self.assertEqual(done.returncode, 0, done.stderr[-3000:])
        report = json.loads(done.stdout.splitlines()[-1])
        self.assertGreater(report["refused_while_full"], 0, report)
        for stage in ("while_full", "after_freeing", "after_restart"):
            told, stored = report[stage]["told"], report[stage]["stored"]
            self.assertEqual(stored, told, stage)          # Every reported message, once, in order.
        self.assertEqual(report["still_in_trouble"], [], "a session did not recover by itself")
        self.assertTrue(report["clocks_advanced"], report)
        self.assertGreater(sum(map(len, report["after_restart"]["told"].values())),
                           sum(map(len, report["after_freeing"]["told"].values())))


# Everything below runs inside the private mount.
def fill(path: str) -> None:
    with open(path, "ab", buffering=0) as handle:
        for size in (65536, 4096, 512, 1):
            try:
                while True:
                    handle.write(b"x" * size)
            except OSError:
                pass


def scenario(disk: str) -> dict:
    db, filler = os.path.join(disk, "lab.sqlite3"), os.path.join(disk, "filler")
    servers = [Server(db)]

    def call(path, body=None):
        server = servers[-1]
        status, raw, _ = server.request("GET" if body is None else "POST", path, f"lab_dk={server.key}", body)
        return status, json.loads(raw)

    def stored() -> dict:
        reader = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=1)
        try:
            return {sid: [json.loads(data)["nen_tang"][0]["phan"][0]["noi_dung"] for (data,) in reader.execute(
                "SELECT du_lieu FROM thao_tac WHERE phien=? AND loai='gui' ORDER BY so", (sid,))] for sid in windows}
        finally:
            reader.close()

    def send(sid: str, text: str) -> int:
        status, _ = call(windows[sid] + "/gui", {"noi_dung": text, "ma_yeu_cau": f"yc{next(requests)}"})
        assert status == 200 or status >= 500, (status, _)     # Refused for the disk, not for a bad request.
        if status == 200:
            told[sid].append(text)
        return status

    def snapshot() -> dict:
        return {"told": {sid: list(texts) for sid, texts in told.items()}, "stored": stored()}

    windows, told, report, requests = {}, {}, {}, itertools.count()
    try:
        for _ in range(4):
            status, made = call("/api/phien", {"nguoi": PEOPLE})
            assert status == 201, made
            windows[made["id"]], told[made["id"]] = made["vai"]["A"]["api"], []
        for n, sid in enumerate(windows):
            assert send(sid, f"truoc {n}") == 200
        fill(filler)
        answers = [send(sid, f"day {turn} {n} " + "dài " * 40) for turn in range(10)
                   for n, sid in enumerate(windows)]
        report["refused_while_full"] = sum(status != 200 for status in answers)
        time.sleep(1.5)
        report["while_full"] = snapshot()

        os.remove(filler)          # Room again. No new message and no restart: the Lab has to find out by itself.
        ticks = {item["id"]: item["nhip"] for item in call("/api/phien")[1]}
        deadline = time.monotonic() + 8
        while True:
            time.sleep(0.6)
            listed = call("/api/phien")[1]
            trouble = [item["su_co"] for item in listed if "su_co" in item]
            advanced = all(item["nhip"] > ticks[item["id"]] for item in listed)
            if (not trouble and advanced) or time.monotonic() > deadline:
                break
        report["still_in_trouble"], report["clocks_advanced"] = trouble, advanced
        for n, sid in enumerate(windows):
            assert send(sid, f"sau {n}") == 200
        report["after_freeing"] = snapshot()

        fill(filler)               # Full again, and the server is killed outright.
        for n, sid in enumerate(windows):
            send(sid, f"day lan hai {n}")
        servers[-1].process.kill()
        servers[-1].stop()
        try:
            servers.append(Server(db))
            report["starts_while_full"] = True
            servers[-1].process.kill()
            servers[-1].stop()
        except AssertionError:
            report["starts_while_full"] = False
        os.remove(filler)
        servers.append(Server(db))
        for n, sid in enumerate(windows):
            assert send(sid, f"mo lai {n}") == 200
        report["after_restart"] = snapshot()
    finally:
        servers[-1].stop()
    return report


if __name__ == "__main__":
    if len(sys.argv) == 2:
        print(json.dumps(scenario(sys.argv[1]), ensure_ascii=False))
    else:
        unittest.main()
