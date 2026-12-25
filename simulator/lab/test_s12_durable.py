"""S12: what the Lab confirms is on the disk before it answers.

A power cut cannot be staged here, so the tests watch the level SQLite commits at: FULL waits for the disk,
NORMAL hands the data to the system and returns.

    python3 -m unittest simulator.lab.test_s12_durable -v
"""

import base64
import unittest
from unittest import mock

from simulator.lab.core_runs import NORMAL
from simulator.lab.scenario import Invalid
from simulator.lab.session import Session
from simulator.lab.test_core_runs import PEOPLE3, PNG, HttpBase
from simulator.lab.test_scenario import ROOT, SAMPLE


class Durable(HttpBase):
    mode = NORMAL

    def ok(self, path, body):
        code, answer = self.call("POST", path, body)
        self.assertIn(code, (200, 201), answer)
        return answer

    def watch(self):
        with self.lab.lock:
            db = self.lab.store.db
            level = {1: "NORMAL", 2: "FULL"}[db.execute("PRAGMA synchronous").fetchone()[0]]
            self.log = [f"PRAGMA synchronous={level}"]
            db.set_trace_callback(self.log.append)

    def commits(self):
        """(level, statements) of every transaction since watch(), oldest first."""
        done, level, open_ = [], None, []
        for sql in self.log:
            if sql.startswith("PRAGMA synchronous="):
                level = sql.split("=")[1]
            elif sql == "BEGIN":
                open_ = []
            elif sql == "COMMIT":
                done.append((level, open_))
                open_ = []     # Reads between transactions belong to none.
            else:
                open_.append(sql)
        return done

    def levels(self, table):
        return [level for level, statements in self.commits()
                if any(f"INTO {table} " in s for s in statements)]

    def session(self):
        made = self.ok("/api/phien", {"nguoi": PEOPLE3})
        return made["id"], *(made["vai"][role]["api"] for role in "AB")

    def test_every_confirmed_action_waits_for_the_disk(self):
        self.watch()
        sid, a, b = self.session()
        self.assertEqual(self.levels("phien"), ["FULL"])
        conv = "hoi-thoai-1"
        photo = [{"ten": "a.png", "base64": base64.b64encode(PNG).decode()}]
        for path, body in [(a + "/gui", {"noi_dung": "một", "hoi_thoai": conv, "ma_yeu_cau": "1"}),
                           (a + "/gui", {"noi_dung": "ảnh", "hoi_thoai": conv, "tep": photo, "ma_yeu_cau": "2"}),
                           (b + "/bien_nhan", {"muc": [{"tin": "m1", "ban": 1, "muc": "doc"}], "tab": "t",
                                               "hien_thi": "visible"}),
                           (a + "/sua", {"tin": "m1", "noi_dung": "hai", "ma_yeu_cau": "3"}),
                           (a + "/thu_hoi", {"tin": "m1", "ma_yeu_cau": "4"}),
                           (f"/api/inspect/{sid}/tam_loi", {"bat": True, "ma_yeu_cau": "5"}),
                           (f"/api/inspect/{sid}/cho_go", {"cho_go": False, "ma_yeu_cau": "6"})]:
            before = len(self.levels("thao_tac"))
            self.ok(path, body)
            with self.subTest(path=path):
                self.assertEqual(self.levels("thao_tac")[before:], ["FULL"])

    def scenario(self):
        opened = self.ok(ROOT + "mo", {"tep": SAMPLE, "ma_yeu_cau": "s12"})
        return ROOT + opened["id"] + "/phat"

    def assert_synced_after_the_last_step(self, steps):
        commits = self.commits()
        written = [i for i, (_, statements) in enumerate(commits)
                   if any("INTO thao_tac " in s for s in statements)]
        self.assertEqual([commits[i][0] for i in written], ["NORMAL"] * steps)
        self.assertIn(("FULL", ["PRAGMA user_version=0"]), commits[written[-1] + 1:])

    def test_show_all_waits_once_after_its_last_step(self):
        play = self.scenario()
        self.watch()
        self.ok(play, {"buoc": 0, "het": False})
        self.assertEqual(self.levels("thao_tac"), ["FULL"])      # One shown step is confirmed by itself.
        self.watch()
        self.ok(play, {"buoc": 1, "het": True})
        self.assert_synced_after_the_last_step(5)

    def test_show_all_that_fails_halfway_still_waits_for_what_it_showed(self):
        play = self.scenario()
        send, sent = Session.send, []

        def third_fails(session, *args, **kwargs):
            if len(sent) == 2:
                raise Invalid("Bước 3: thử lỗi.")
            sent.append(None)
            return send(session, *args, **kwargs)

        self.watch()
        with mock.patch.object(Session, "send", third_fails):
            code, _ = self.call("POST", play, {"buoc": 0, "het": True})
        self.assertEqual(code, 400)
        self.assert_synced_after_the_last_step(2)


if __name__ == "__main__":
    unittest.main()
