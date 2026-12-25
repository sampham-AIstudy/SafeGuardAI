"""The operator key, checked on a real server process (T2).

Starting `python -m simulator.lab` covers what an in-process server cannot: the key the program prints is the key it
enforces, and the key file it writes is readable by its owner only. Run from the repository root:

    pixi run -e lab python -B -m unittest simulator.lab.test_t2_khoa -v
"""

import json
import re
import urllib.error
import urllib.request
import stat
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import closing
from http.client import HTTPConnection
from http.cookiejar import CookieJar
from pathlib import Path

from simulator.lab.server import cookie_name

ROOT = Path(__file__).resolve().parents[2]
PEOPLE = [{"ten": "Mây", "bao_ve": True}, {"ten": "Sỏi"}]


class Server:
    """One Lab server process on a free port, started the way a user starts it."""

    def __init__(self, db):
        # An open umask shows the permissions the program asks for, not those the test machine would add.
        self.process = subprocess.Popen([sys.executable, "-B", "-m", "simulator.lab", "--port", "0", "--db", str(db)],
                                        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                        encoding="utf-8", umask=0)
        watchdog = threading.Timer(20, self.process.kill)
        watchdog.start()
        printed = ""
        try:
            while "Dừng:" not in printed:
                line = self.process.stdout.readline()
                if not line:
                    raise AssertionError("server did not start: " + self.process.stderr.read())
                printed += line
        finally:
            watchdog.cancel()
        found = re.search(r"http://127\.0\.0\.1:(\d+)/\?dk=(\S+)", printed)
        if not found:
            raise AssertionError("no operator link printed")
        self.port, self.key = int(found[1]), found[2]

    def stop(self):
        self.process.terminate()
        try:
            self.process.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.communicate()

    def request(self, method, path, cookie=None, body=None):
        headers = {} if cookie is None else {"Cookie": cookie}
        if body is not None:
            headers["Content-Type"] = "application/json"
        with closing(HTTPConnection("127.0.0.1", self.port, timeout=10)) as connection:
            connection.request(method, path, None if body is None else json.dumps(body), headers)
            response = connection.getresponse()
            return response.status, response.read(), response.headers


class OperatorKeyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "lab.sqlite3"
        self.servers = []
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(lambda: [server.stop() for server in self.servers])

    def start(self, db=None):
        server = Server(db or self.db)
        self.servers.append(server)
        return server

    def wrong_cookies(self, key, other):
        values = ["", "sai", key[:-1], key + "x", key[1:], key.swapcase(), other]
        return [None, f"khac={key}", *(f"lab_dk={value}" for value in values if value != key)]

    def assert_key_absent(self, server, raw, headers, shown):
        # A plain assertTrue: a failure message must not print the key.
        self.assertTrue(server.key not in raw.decode("utf-8", "replace") + str(headers),
                        f"the answer to a refused request carries the operator key: {shown}")

    def assert_refused(self, server, method, path, cookie, body=None):
        status, raw, headers = server.request(method, path, cookie, body)
        shown = (method, path, "no cookie" if cookie is None else "wrong cookie")
        self.assertEqual(status, 403, shown)
        self.assertEqual(json.loads(raw)["loi"], "can_quyen_dieu_khien", shown)
        self.assert_key_absent(server, raw, headers, shown)

    def test_only_the_printed_key_opens_operator_pages(self):
        server = self.start()
        other = self.start(Path(self.tmp.name) / "khac.sqlite3")
        self.assertNotEqual(server.key, other.key)
        right = f"lab_dk={server.key}"
        status, raw, _ = server.request("POST", "/api/phien", right, {"nguoi": PEOPLE})
        self.assertEqual(status, 201)
        made = json.loads(raw)
        sid = made["id"]
        chat = made["vai"]["B"]["api"] + "/gui"          # One message, so that there is something to save.
        self.assertEqual(server.request("POST", chat, None, {"noi_dung": "Chào", "ma_yeu_cau": "t2"})[0], 200)
        reads = ["/", "/api/phien", "/api/he", "/api/lab", f"/lab/{sid}", f"/api/lab/{sid}", f"/api/lab/{sid}/moc",
                 f"/api/inspect/{sid}/trang_thai", f"/api/inspect/{sid}/dau_vao", f"/api/inspect/{sid}/nen_tang",
                 f"/api/kich_ban/{sid}/luu"]
        times = [step["luc"] for step in json.loads(server.request("GET", f"/api/kich_ban/{sid}/luu", right)[1])
                 ["su_kien"]]
        status, saved, _ = server.request("POST", f"/api/kich_ban/{sid}/luu", right, {"gio": times})
        self.assertEqual(status, 200)
        scenario = {"tep": saved.decode()}                # A file that really opens, so only the key stops it.
        status, raw, _ = server.request("POST", "/api/kich_ban/kiem", right, scenario)
        self.assertEqual(status, 200, raw)
        writes = [("/api/phien", {"nguoi": PEOPLE}), (f"/api/lab/{sid}/core", {"ma": None, "ma_yeu_cau": "t2"}),
                  (f"/api/kich_ban/{sid}/luu", {"gio": times}), ("/api/kich_ban/kiem", scenario),
                  ("/api/kich_ban/mo", {**scenario, "ma_yeu_cau": "t2-mo"})]
        for path in reads:                    # The right key works, so a refusal below is about the key.
            self.assertEqual(server.request("GET", path, right)[0], 200, path)
        roles = [role["token"] for role in made["vai"].values()]   # A chat window's token is not the key.
        for cookie in [*self.wrong_cookies(server.key, other.key), *(f"lab_dk={token}" for token in roles)]:
            for path in reads:
                self.assert_refused(server, "GET", path, cookie)
            for path, body in writes:
                self.assert_refused(server, "POST", path, cookie, body)
        sessions = json.loads(server.request("GET", "/api/phien", right)[1])
        self.assertEqual([item["id"] for item in sessions], [sid])   # No refused write created a session.
        for token in roles:                               # Nor does the operator link accept a chat token.
            status, raw, headers = server.request("GET", f"/?dk={token}")
            self.assertEqual((status, headers["Set-Cookie"]), (403, None))
            self.assert_key_absent(server, raw, headers, "operator link with a chat token")
        status, raw, _ = server.request("POST", "/api/kich_ban/mo", right, {**scenario, "ma_yeu_cau": "t2-mo"})
        self.assertEqual(status, 200, raw)                # The same request opens the file once the key is there.

    def test_the_link_gives_a_cookie_for_the_right_key_only(self):
        server = self.start()
        for wrong in ("sai", server.key[:-1], server.key + "x", server.key.swapcase(), ""):
            status, raw, headers = server.request("GET", f"/?dk={wrong}")
            self.assertEqual(status, 403, "a wrong key was accepted")
            self.assertIsNone(headers["Set-Cookie"], "a wrong key got a cookie")
            self.assert_key_absent(server, raw, headers, "operator link with a wrong key")
        status, _, headers = server.request("GET", f"/?dk={server.key}")
        self.assertEqual((status, headers["Location"]), (303, "/"))
        flags = {flag.strip() for flag in headers["Set-Cookie"].split(";")}
        self.assertLessEqual({f"{cookie_name(server.key)}={server.key}", "HttpOnly", "SameSite=Strict"}, flags)
        self.assertEqual(server.request("GET", "/api/phien", headers["Set-Cookie"].split(";")[0])[0], 200)

    def test_two_labs_on_two_ports_do_not_sign_each_other_out(self):
        first = self.start()
        second = self.start(Path(self.tmp.name) / "khac.sqlite3")
        # Like a browser, the jar keeps cookies by host: the port plays no part.
        browser = urllib.request.build_opener(urllib.request.ProxyHandler({}),
                                              urllib.request.HTTPCookieProcessor(CookieJar()))

        def status(server, path):
            try:
                with browser.open(f"http://127.0.0.1:{server.port}{path}", timeout=10) as response:
                    return response.status
            except urllib.error.HTTPError as error:
                return error.code

        for server in (first, second):
            self.assertEqual(status(server, f"/?dk={server.key}"), 200)
        self.assertEqual([status(server, "/api/phien") for server in (first, second)], [200, 200])

    def test_a_cookie_from_an_earlier_build_still_works_and_is_moved(self):
        server = self.start()
        status, _, headers = server.request("GET", "/api/phien", f"lab_dk={server.key}")
        self.assertEqual(status, 200)                  # Nobody has to open the operator link again.
        moved = headers["Set-Cookie"].split(";")[0]
        self.assertEqual(moved, f"{cookie_name(server.key)}={server.key}")
        status, _, headers = server.request("GET", "/api/phien", moved)
        self.assertEqual((status, headers["Set-Cookie"]), (200, None))

    def test_key_file_is_for_its_owner_only_and_survives_a_restart(self):
        first = self.start()
        path = Path(str(self.db) + ".dk")
        self.assertEqual(path.read_text().strip(), first.key)
        self.assertGreaterEqual(len(first.key), 24)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode) & 0o077, 0, oct(path.stat().st_mode))
        first.stop()
        again = self.start()
        self.assertEqual(again.key, first.key)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode) & 0o077, 0, oct(path.stat().st_mode))

    def test_a_key_file_that_was_already_there_is_closed_to_others(self):
        path = Path(str(self.db) + ".dk")
        for content in ("", "khoa-co-san-cua-bai-kiem-000000"):
            path.write_text(content)
            path.chmod(0o666)
            server = self.start()
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600, "empty file" if not content else "old key")
            self.assertEqual(path.read_text(), server.key)
            if content:
                self.assertEqual(server.key, content)      # An old key stays valid; only the access changes.
            server.stop()
            self.servers.remove(server)


if __name__ == "__main__":
    unittest.main()
