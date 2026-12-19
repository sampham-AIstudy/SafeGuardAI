"""Adversarial contract controls. No real run directory or dataset is modified."""

import hashlib
import os
import tempfile
import unittest
from pathlib import Path

from .. import contract, data, sampling
from .fixtures import HERE, store


class Protocol(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)

    def test_nested_keys(self):
        obj = {"turns": [[{"role": "user", "has_answer": False}]]}
        self.assertEqual(contract.leaked_keys(obj, {"has_answer"}),
                         ["payload.turns[0][0].has_answer"])

    def test_seeded_sample(self):
        population = ["p", "q", "r", "s"]
        args = dict(benchmark="b", benchmark_version="1", condition="c")
        sample = sampling.sample(population, 2, "t", **args)
        self.assertEqual(sample["item_ids"],
                         sorted(population, key=lambda k: hashlib.sha256(b"t\0" + k.encode()).digest())[:2])
        other = sampling.sample(population[::-1], 3, "t", **args)
        self.assertEqual(sample["item_ids"], other["item_ids"][:2])
        for version, condition in (("1", "d"), ("2", "c")):
            with self.assertRaises(ValueError):
                sampling.check_against(sample, population, "b", version, condition)
        with self.assertRaises(ValueError):
            sampling.sample(population * 2, 1, "t", **args)
        # Recomputing the checksum must not authorize a post-hoc replacement.
        altered = other["item_ids"][1:]
        sample.update(item_ids=altered, sha256=sampling.ids_sha256(altered))
        store(self.root, "s.json", sample)
        with self.assertRaises(ValueError):
            sampling.check_against(sampling.load(self.root / "s.json"), population, "b", "1", "c")

    def restore_and_verify(self, full):
        path = self.root / "locked"
        path.write_bytes(b"x")
        files = [contract.LockedFile("locked", hashlib.sha256(b"x").hexdigest(), 1)]
        cache = data.VerifyCache(self.root / "cache.json")
        self.assertTrue(data.verify(files, self.root, cache=cache)["ok"])
        old = path.stat()
        path.write_bytes(b"y")
        os.utime(path, ns=(old.st_atime_ns, old.st_mtime_ns))
        return data.verify(files, self.root, cache=cache, full=full)["ok"]

    def test_full_hash(self):
        self.assertFalse(self.restore_and_verify(full=True))

    def test_cache_after_restore(self):
        self.assertFalse(self.restore_and_verify(full=False),
                         "same-length replacement passed cached verification")

    def worker(self, source):
        import sys
        from ..system import Worker

        w = Worker([sys.executable, "-B", "-c", source], cwd=self.root, env={},
                   stderr_path=self.root / "err", stdout_log=self.root / "out")
        self.addCleanup(w.kill)
        return w

    def test_timeout_restart(self):
        w = self.worker('''import sys, time
for line in sys.stdin:
    if "slow" in line:
        time.sleep(0.3)
    print('{"schema":"eval-io/1","type":"prediction","task_key":"k","output":{}}', flush=True)
''')
        self.assertEqual(w.ask('{"slow":1}', "k", .05)["status"], "timeout")
        self.assertEqual(w.ask("{}", "k", 2)["status"], "received")
        self.assertEqual(w.starts, 2)

    def test_timeout_includes_write(self):
        # A receiver taking time before reading a long context may fill the pipe.
        # Finite pause avoids hanging even if the implementation has no write timeout.
        w = self.worker("import time; time.sleep(.6); input(); time.sleep(.1)")
        result = w.ask('"' + "x" * (2 << 20) + '"', "k", .05)
        self.assertEqual(result["status"], "timeout")
        self.assertLess(result["resources"]["wall_ms"], 450)

    def test_trace_attribution(self):
        """Exercise only the handler with in-memory doubles, no sockets or model."""
        import io
        import json
        from unittest.mock import Mock, patch
        from .. import trace
        from .fixtures import MARK

        body = json.dumps({"messages": [{"content": [
            {"text": MARK}, {"image_url": {"url": "data:image/png;base64,eA=="}}]}]}).encode()
        log = self.root / "trace"
        handler = Mock(headers={"Content-Length": str(len(body)), "X-Eval-Task": "other"},
                       command="POST", path="/", rfile=io.BytesIO(body), wfile=io.BytesIO())
        with patch.object(trace, "ThreadingHTTPServer"), patch.object(trace, "is_loopback", return_value=True), \
                patch.object(trace.http.client, "HTTPConnection") as conn:
            reply = conn.return_value.getresponse.return_value
            reply.read.return_value = b"{}"
            reply.getheaders.return_value = []
            reply.status = 200
            proxy = trace.TraceProxy("http://127.0.0.1", log)
            proxy.current_task = "current"
            proxy._relay(handler)
        raw = log.read_text()
        row = json.loads(raw)
        self.assertNotIn(MARK, raw)
        self.assertEqual(row["images"][0]["sha256"], hashlib.sha256(b"x").hexdigest())
        self.assertEqual(row["request_sha256"], hashlib.sha256(body).hexdigest())
        self.assertNotEqual(row["task_key"], "other", "the caller replaced the observed task key")

    def test_declared_population(self):
        ids = ["p", "q"]
        sample = sampling.sample(ids, 1, "t", benchmark="b", benchmark_version="1", condition="c")
        sample["population"] = 1
        store(self.root, "manifest.json", sample)
        with self.assertRaises(ValueError):
            sampling.check_against(sampling.load(self.root / "manifest.json"), ids, "b", "1", "c")
