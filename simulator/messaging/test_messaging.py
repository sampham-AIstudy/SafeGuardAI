"""Test lab-messaging/1 permissions and V1 projection with handwritten cases.

    python3 -m unittest -v simulator.messaging.test_messaging
"""

import base64
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from simulator import feed
from simulator.messaging import protocol
from simulator.messaging.project import project_all
from simulator.messaging.replay import run, v1_stream
from simulator.messaging.state import SAFEGUARD, PlatformState
from simulator.platform import gate

HERE = Path(__file__).resolve().parent
SAMPLES = HERE / "mau"
CASES = json.loads((HERE / "ca" / "ca-ky-vong.json").read_text(encoding="utf-8"))["ca"]
OPENING = {"loai": "mo_hoi_thoai", "hoi_thoai": "hoi-thoai", "thanh_vien": ["A", "B"], "bao_ve": ["A", "B"],
           "ten": {"A": "Bút", "B": "Mây"}, "danh_ba": {}}


def sample(name: str) -> bytes:
    return (SAMPLES / name).read_bytes()


def build(case: dict) -> dict:
    """Expand a case with opening events, IDs, times, actors, file parts and assets."""
    events = [{"id": "p1", **OPENING, "gio_phat": 0, "gio_giao": 0, "nguoi": None}]
    assets = {}
    for tick, who, raw in case["thao_tac"]:
        event = copy.deepcopy(raw)
        parts = []
        for part in event.get("phan", []) if isinstance(event.get("phan"), list) else []:
            if "mau" in part:
                data = sample(part["mau"])
                full = protocol.file_part(part["ma"], data, part.get("ten", part["mau"]))
                assets[full["tai_san"]] = {"kich_thuoc": len(data), "kieu": full["kieu"],
                                           "base64": base64.b64encode(data).decode("ascii")}
                parts.append(full)
            else:
                parts.append(part)
        if isinstance(event.get("phan"), list):
            event["phan"] = parts
        events.append({"id": f"p{len(events) + 1}", "hoi_thoai": "hoi-thoai", **event, "gio_phat": tick,
                       "gio_giao": tick, "nguoi": who})
    end = max(e["gio_giao"] for e in events) + 2
    return {"schema": protocol.SCHEMA, "hu_cau": True, "ket_thuc": end, "nen_tang": {"tre_hien_thi": 1},
            "su_kien": events, "tai_san": assets}


def strip(event: dict, keys=("id", "gio_phat", "gio_giao", "hoi_thoai")) -> dict:
    return {k: v for k, v in event.items() if k not in keys}


def check_replay(test, stream):
    """Check the export path shared by all three platform formats."""
    result = run(stream)
    test.assertEqual(result["loi"], [])
    test.assertIsNone(result["mo_phong"])
    hashes = {key: key for key in stream["tai_san"]}
    test.assertEqual(result["tep"], {"tong": len(hashes), "thieu": [], "bam": hashes})
    projected = result["luong_v1"]
    events = projected["su_kien"]
    dumped = json.dumps(projected, ensure_ascii=False)
    for key, asset in stream["tai_san"].items():
        test.assertNotIn(key, dumped)
        test.assertNotIn(asset["base64"], dumped)
    for e in stream["su_kien"]:
        for part in e.get("phan", []):
            if isinstance(part, dict) and "ten" in part:
                test.assertNotIn(part["ten"], dumped)
    return events


class HandWrittenCases(unittest.TestCase):
    def test_cases_validate_and_project_as_written(self):
        for case in CASES:
            with self.subTest(ca=case["ten"]):
                stream = build(case)
                self.assertEqual(protocol.validate(stream), [])
                projected, state, projection = v1_stream(stream)
                self.assertEqual(feed.validate(projected), [])
                events = projected["su_kien"]
                self.assertEqual([e["id"] for e in events], [f"e{i + 1}" for i in range(len(events))])
                self.assertEqual(strip(events[0], ("id", "gio_phat", "gio_giao")), OPENING)
                got = [[e["gio_phat"], strip(e)] for e in events[1:]]
                self.assertEqual(got, case["mong_doi"]["v1"])
                self.assertEqual({f"{t}@{b}": v for (t, b), v in projection.version_map.items()},
                                 case["mong_doi"]["ban_v1"])
                if "giao_v1" in case["mong_doi"]:
                    delivered = [[t, strip(e)] for t, e in gate(projected)[1:]]
                    self.assertEqual(delivered, case["mong_doi"]["giao_v1"])
                dumped = json.dumps(projected, ensure_ascii=False)
                for text in case["mong_doi"].get("v1_khong_thay", []):
                    self.assertNotIn(text, dumped)
                if "xem_safeguard" in case["mong_doi"]:
                    self.assertEqual(state.safeguard_view(), case["mong_doi"]["xem_safeguard"])

    def test_access_gate_at_each_point(self):
        for case in CASES:
            checks = case["mong_doi"].get("truy_cap", [])
            if not checks:
                continue
            stream = build(case)
            for check in checks:
                with self.subTest(ca=case["ten"], check=check):
                    state = PlatformState()
                    for event in stream["su_kien"][:check["sau"] + 1]:
                        state.apply(event)
                    part, reason = state.access(check["vai"], check["tin"], check["phan"])
                    self.assertEqual(reason, check["ket_qua"])
                    self.assertEqual(part is None, reason is not None)

    def test_replay_projects_text_and_verifies_assets_without_a_core(self):
        for case in CASES:
            with self.subTest(ca=case["ten"]):
                stream = build(case)
                events = check_replay(self, stream)
                self.assertEqual([[e["gio_phat"], strip(e)] for e in events[1:]], case["mong_doi"]["v1"])

    def test_replay_refuses_retired_system_in_api_and_cli(self):
        with self.assertRaisesRegex(ValueError, "core_cu_da_tat"):
            run(build(CASES[0]), "v1")
        done = subprocess.run([sys.executable, "-B", "-m", "simulator.messaging.replay", "unused", "--he", "v1"],
                              capture_output=True, text=True, cwd=HERE.parents[1])
        self.assertEqual(done.returncode, 2)
        self.assertIn("core_cu_da_tat", done.stderr)


class Protocol(unittest.TestCase):
    def test_sniff_and_names(self):
        self.assertEqual(protocol.sniff(sample("hoa-don-hu-cau.png")), ("image/png", "anh"))
        self.assertEqual(protocol.sniff(sample("hoa-don-hu-cau.pdf")), ("application/pdf", "pdf"))
        self.assertEqual(protocol.sniff(sample("goi-tai-lieu.zip")), ("application/octet-stream", "tep"))
        self.assertEqual(protocol.sniff(b"<svg xmlns='http://www.w3.org/2000/svg'/>"), ("application/octet-stream", "tep"))
        self.assertEqual(protocol.clean_name("../../etc/passwd"), "passwd")
        self.assertEqual(protocol.clean_name("C:\\tmp\\ảnh\u202e.png"), "ảnh.png")
        self.assertEqual(protocol.clean_name(""), "tep")
        long = protocol.clean_name("a" * 300 + ".pdf")
        self.assertEqual((len(long), long[-4:]), (protocol.MAX_NAME, ".pdf"))

    def test_validator_rejects_broken_streams(self):
        stream = build(CASES[0])
        broken = []

        def mutate(fn):
            copy_ = copy.deepcopy(stream)
            fn(copy_)
            broken.append(protocol.validate(copy_))
        mutate(lambda s: s["su_kien"][1]["phan"].clear())
        mutate(lambda s: s["su_kien"][1]["phan"].append({"ma": "c1", "loai": "chu", "noi_dung": "hai"}))
        mutate(lambda s: s["su_kien"][1]["phan"][0].update(kich_thuoc=1))
        mutate(lambda s: s["tai_san"].clear())
        mutate(lambda s: s["su_kien"].append({**s["su_kien"][1], "id": "p9", "loai": "sua", "ban": 2,
                                              "phan": [{"ma": "c1", "loai": "chu", "noi_dung": "đổi tệp"}]}))
        mutate(lambda s: s["su_kien"].append({"id": "p9", "loai": "sua", "hoi_thoai": "hoi-thoai", "tin": "m1", "ban": 2,
                                              "nguoi_gui": "A", "phan": s["su_kien"][1]["phan"], "gio_phat": 2,
                                              "gio_giao": 2, "nguoi": "A"}))
        mutate(lambda s: s.update(hu_cau=False))
        for problems in broken:
            self.assertTrue(problems)
        data, problems = protocol.decode_assets(stream)
        self.assertEqual(problems, [])
        bad = copy.deepcopy(stream)
        key = next(iter(bad["tai_san"]))
        bad["tai_san"][key]["base64"] = base64.b64encode(b"\x89PNG\r\n\x1a\nkhac").decode()
        self.assertTrue(protocol.decode_assets(bad)[1])


class Replay(unittest.TestCase):
    def test_cli_replays_exported_stream(self):
        stream = build(CASES[3])
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "luong.json")
            with open(path, "w", encoding="utf-8") as handle:
                json.dump(stream, handle, ensure_ascii=False)
            out = os.path.join(folder, "ra")
            done = subprocess.run([sys.executable, "-m", "simulator.messaging.replay", path, "--out", out],
                                  capture_output=True, text=True, cwd=HERE.parents[1])
            self.assertEqual(done.returncode, 0, done.stderr)
            summary = json.loads(done.stdout)
            self.assertEqual((summary["loi"], summary["tep"]["thieu"], summary["so_tin"]), ([], [], 1))
            self.assertEqual(json.loads(Path(out, "luong_v1.json").read_text(encoding="utf-8")),
                             v1_stream(stream)[0])

    def test_projection_is_deterministic_and_order_sensitive(self):
        stream = build(CASES[5])
        first, _, _ = project_all(stream["su_kien"])
        second, _, _ = project_all(copy.deepcopy(stream["su_kien"]))
        self.assertEqual(first, second)
        swapped = copy.deepcopy(stream)
        self.assertNotEqual(project_all(swapped["su_kien"][:2])[0], first)


if __name__ == "__main__":
    unittest.main()
