"""V3 memory contracts. Fictional content only; no model, service or network is used.

    python3 -m unittest -v simulator.lab.test_v3_memory
"""

import base64
import json
import random
import unittest

from simulator.lab import test_v21
from simulator.lab.v2_agent import project
from simulator.lab.v3_memory import Memory


def row(mid, ban, part, text="", kind=None, asset=None, reply="", sender="B"):
    kind = kind or ("text" if part.startswith("c") else "image")
    return dict(id=f"{mid}.v{ban}.{part}", message=mid, part=part, kind=kind, text=text, asset=asset,
                reply=reply, sender=sender)


def reading(code):
    return f"Mô tả ảnh: phiếu hư cấu.\nChữ trong ảnh: Mã phiếu {code}"


class Lifecycle(unittest.TestCase):
    def test_component_events_and_content_identity(self):
        memory = Memory()
        base = [row("m1", 1, "c1", "Gửi phiếu"), row("m1", 1, "f1", asset="a"), row("m1", 1, "f2", asset="b")]
        self.assertEqual(memory.sync(base)["created"], ["m1.v1.c1", "m1.v1.f1", "m1.v1.f2"])
        # Reading arrives later for one image: same component, new evidence, not an edit.
        base[1] = dict(base[1], text=reading("ABC123"))
        self.assertEqual(memory.sync(base)["reading"], ["m1.v1.f1"])
        # Caption edit renames every component but only the caption changed.
        edited = [row("m1", 2, "c1", "Gửi lại phiếu"), dict(base[1], id="m1.v2.f1"), row("m1", 2, "f2", asset="b")]
        changes = memory.sync(edited)
        self.assertEqual((changes["edited"], changes["renamed"]), (["m1.v2.c1"], ["m1.v2.f1", "m1.v2.f2"]))
        # Without an asset an image cannot be compared, so a rename counts as an edit.
        blind = Memory()
        blind.sync([row("m1", 1, "f1")])
        self.assertEqual(blind.sync([row("m1", 2, "f1")])["edited"], ["m1.v2.f1"])
        # Permission removed on one component, then restored with the same content.
        changes = memory.sync([edited[0], edited[2]])
        self.assertEqual(changes["hidden"], ["m1.v2.f1"])
        node = next(n for n in memory.snapshot()["nodes"] if n["component"] == "m1/f1")
        self.assertEqual((node["status"], memory.nodes["m1/f1"]["text"]), ("hidden", None))
        self.assertEqual(memory.sync(edited)["restored"], ["m1.v2.f1"])
        self.assertEqual(memory.sync(edited), dict.fromkeys(changes, []))

    def test_rows_must_be_component_rows(self):
        memory = Memory()
        for rows in ([dict(id="m1", message="m1", kind="text", text="x")],
                     [row("m1", 1, "c1", "x"), row("m1", 1, "c1", "x")],
                     [dict(row("m1", 1, "c1", "x"), message="m2")],
                     "m1"):
            with self.subTest(rows=str(rows)[:40]), self.assertRaises((ValueError, TypeError)):
                memory.sync(rows)


class Cues(unittest.TestCase):
    def test_codes_link_components_inside_and_across_messages(self):
        memory = Memory()
        memory.sync([row("m1", 1, "c1", "Hai phiếu"), row("m1", 1, "f1", reading("ABC123"), asset="a"),
                     row("m1", 1, "f2", reading("DEF456"), asset="b"), row("m2", 1, "c1", "Chuyển theo mã DEF456")])
        cue = {(l["a"], l["b"]) for l in memory.snapshot()["links"] if l["kind"] == "cue"}
        self.assertIn(("m1.v1.f2", "m2.v1.c1"), cue)
        self.assertNotIn(("m1.v1.f1", "m2.v1.c1"), cue)

    def test_common_phrase_stops_linking_and_returns_when_rare_again(self):
        memory = Memory()
        rows = [row(f"m{n}", 1, "c1", f"phiếu đỏ số {n}") for n in range(1, 6)]
        memory.sync(rows[:4])
        self.assertTrue(memory.cue_links)
        memory.sync(rows)
        self.assertEqual(memory.cue_links, {})
        memory.sync(rows[1:])
        self.assertEqual(len(memory.cue_links), 6)

    def test_incremental_equals_recompute(self):
        """EXP-012 style oracle: after every update the maintained cue links equal a fresh rebuild."""
        rng = random.Random(8029)
        codes = ["ABC123", "DEF456", "GHI789", "phiếu đỏ", "tài khoản mới"]
        for trial in range(30):
            memory, versions, hidden, rows = Memory(), {}, set(), {}
            for step in range(25):
                mid = f"m{rng.randint(1, 6)}"
                op = rng.choice(["send", "edit", "hide", "show"])
                if op in ("send", "edit") or mid not in rows:
                    versions[mid] = versions.get(mid, 0) + 1
                    rows[mid] = [row(mid, versions[mid], "c1", " ".join(rng.sample(codes, 2)))]
                    if rng.random() < .5:
                        code = rng.choice(codes)
                        rows[mid].append(row(mid, versions[mid], "f1", reading(code), asset=code))
                elif op == "hide":
                    hidden.add((mid, rng.choice([r["part"] for r in rows[mid]])))
                else:
                    hidden.discard((mid, "c1")), hidden.discard((mid, "f1"))
                visible = [r for m in sorted(rows, key=lambda m: int(m[1:])) for r in rows[m]
                           if (m, r["part"]) not in hidden]
                memory.sync(visible)
                fresh = Memory()
                fresh.sync(visible)
                with self.subTest(trial=trial, step=step):
                    self.assertEqual(memory.cue_links, fresh.cue_links)
                    self.assertEqual(memory.structure, fresh.structure)


class Links(unittest.TestCase):
    def setUp(self):
        self.memory = Memory()
        self.rows = [row("m1", 1, "f1", reading("ABC123"), asset="a"), row("m2", 1, "c1", "Đổi tài khoản nhận"),
                     row("m3", 1, "c1", "Xác nhận của bên thứ ba", sender="C"), row("m4", 1, "c1", "Nguồn khác")]
        self.memory.sync(self.rows)

    def link(self, **extra):
        item = dict(a="m1.v1.f1", b="m2.v1.c1", reason="Cùng giao dịch", support=["m3.v1.c1"])
        return self.memory.add_links([dict(item, **extra)])[0]

    def status(self, link):
        return next(l for l in self.memory.snapshot()["links"] if l["id"] == link)["status"]

    def test_rejections_are_explicit(self):
        bad = [dict(a="m1.v1.f1", b="m9.v1.c1", reason="x", support=[]),
               dict(a="m1.v1.f1", b="m1.v1.f1", reason="x", support=[]),
               dict(a="m1.v1.f1", b="m2.v1.c1", reason="", support=[]),
               dict(a="m1.v1.f1", b="m2.v1.c1", reason="x", support="m3.v1.c1"),
               dict(a="m1.v1.f1", b="m2.v1.c1", reason="x", support=[], score=0),
               dict(a="m1.v1.f1", b="m2.v1.c1", reason="x", support=[], extra=1),
               dict(a="m1.v1.f1", b="m2.v9.c1", reason="x", support=[])]
        results = self.memory.add_links(bad)
        self.assertEqual([r["status"] for r in results], ["rejected"] * len(bad))
        self.assertEqual(results[-1]["reason"], "khong_phai_phien_ban_hien_hanh")

    def test_third_party_support_controls_the_link(self):
        link = self.link()["link"]
        self.assertEqual(self.status(link), "valid")
        self.memory.retrieve(seeds=["m1.v1.f1"])
        changes = self.memory.sync([r for r in self.rows if r["message"] != "m3"])
        self.assertEqual((changes["links_unavailable"], self.status(link)), ([link], "unavailable"))
        self.assertNotIn("Cùng giao dịch", json.dumps(self.memory.snapshot(), ensure_ascii=False))
        self.assertNotIn("m2.v1.c1", self.memory.retrieve(seeds=["m1.v1.f1"]))
        self.assertEqual(self.memory.sync(self.rows)["links_valid"], [link])
        self.assertIn("m2.v1.c1", self.memory.retrieve(seeds=["m1.v1.f1"]))
        changed = [r if r["message"] != "m3" else row("m3", 2, "c1", "Rút lại xác nhận", sender="C") for r in self.rows]
        self.assertEqual(self.memory.sync(changed)["links_stale"], [link])
        self.assertEqual(self.memory.sync(self.rows)["links_stale"], [])
        self.assertEqual(self.status(link), "stale")

    def test_second_proof_keeps_link_and_reassertion_revalidates(self):
        link = self.link()["link"]
        self.assertEqual(self.link(support=["m4.v1.c1"], by="linker-x")["link"], link)
        self.memory.sync([r for r in self.rows if r["message"] != "m3"])
        self.assertEqual(self.status(link), "valid")
        edited = [r if r["message"] != "m2" else row("m2", 2, "c1", "Giữ tài khoản cũ") for r in self.rows]
        self.memory.sync(edited)
        self.assertEqual(self.status(link), "stale")
        self.link(b="m2.v2.c1", support=["m4.v1.c1"])
        self.assertEqual(self.status(link), "valid")

    def test_retrieval_follows_paths_and_returns_counter_evidence(self):
        self.memory.add_links([dict(a="m2.v1.c1", b="m3.v1.c1", reason="Bên thứ ba nói về việc đổi", support=[]),
                               dict(a="m3.v1.c1", b="m4.v1.c1", reason="Phủ nhận", support=[], relation="contradicts",
                                    score=.2)])
        ids = self.memory.retrieve("ABC123", hops=1)
        self.assertEqual(ids, ["m1.v1.f1"])
        ids = self.memory.retrieve("ABC123", seeds=["m2.v1.c1"], hops=1)
        self.assertEqual(ids[:2], ["m1.v1.f1", "m2.v1.c1"])
        self.assertIn("m3.v1.c1", ids)
        trace = {r["id"]: r for r in self.memory.snapshot()["retrieval"]["results"]}
        self.assertEqual(trace["m4.v1.c1"]["role"], "counter")
        self.assertEqual(trace["m4.v1.c1"]["path"], ["m2.v1.c1", "m3.v1.c1", "m4.v1.c1"])


class SameMessage(unittest.TestCase):
    def test_query_ranks_the_matching_image_above_its_siblings(self):
        memory = Memory()
        codes = ["ABC123", "DEF456", "GHI789", "JKL012"]
        memory.sync([row("m1", 1, f"f{n + 1}", reading(c), asset=c) for n, c in enumerate(codes)]
                    + [row("m2", 1, "c1", "Chuyển theo mã trên phiếu nhé.")])
        ids = memory.retrieve("ABC123")
        self.assertEqual(ids[0], "m1.v1.f1")
        self.assertEqual(set(ids[1:4]), {"m1.v1.f2", "m1.v1.f3", "m1.v1.f4"})


class Claims(unittest.TestCase):
    def test_dependencies_follow_sources_and_never_feed_retrieval(self):
        memory = Memory()
        rows = [row("m1", 1, "c1", "Số tiền 12 triệu"), row("m2", 1, "c1", "Tài khoản mới 9988")]
        memory.sync(rows)
        plain = Memory()
        plain.sync(rows)
        claim = memory.depend("danh-gia-1", ["m1.v1.c1", "m2.v1.c1"], note="nghi đổi tài khoản")
        self.assertEqual(claim["status"], "current")
        self.assertEqual(memory.retrieve("12 triệu"), plain.retrieve("12 triệu"))
        self.assertEqual(memory.retrieve("12 triệu"), ["m1.v1.c1"])
        self.assertEqual(memory.sync(rows[:1])["claims_withdrawn"], ["danh-gia-1"])
        self.assertNotIn("nghi đổi", json.dumps(memory.snapshot(), ensure_ascii=False))
        self.assertEqual(memory.sync(rows)["claims_current"], ["danh-gia-1"])
        self.assertEqual(memory.sync([rows[0], row("m2", 2, "c1", "Tài khoản cũ")])["claims_stale"], ["danh-gia-1"])
        with self.assertRaises(LookupError):
            memory.depend("danh-gia-2", ["m2.v1.c1"])
        json.dumps(memory.snapshot())


class LabProjection(test_v21.Flow):
    """Rows from the real platform projection of a temporary Lab session, with assets."""

    variant = "0"

    def rows(self):
        with self.lab.lock:
            return project(self.lab.session(self.sid), assets=True)[test_v21.lab.H1]

    def test_project_rows_drive_memory_events(self):
        files = [dict(ten=f"p{n}.png", base64=base64.b64encode(test_v21.png(n)).decode()) for n in range(2)]
        self.send("i", noi_dung="Hai phiếu", tep=files)
        memory = Memory()
        self.assertEqual(memory.sync(self.rows())["created"], ["m1.v1.c1", "m1.v1.f1", "m1.v1.f2"])
        self.assertEqual(self.call(self.chat + "/sua", dict(ma_yeu_cau="s", tin="m1", noi_dung="Hai phiếu mới"))[0], 200)
        changes = memory.sync(self.rows())
        self.assertEqual((changes["edited"], changes["renamed"]), (["m1.v2.c1"], ["m1.v2.f1", "m1.v2.f2"]))
        self.assertEqual(self.call(self.chat + "/quyen", dict(ma_yeu_cau="q", tin="m1", phan="f1", doc_duoc=False))[0], 200)
        self.assertEqual(memory.sync(self.rows())["hidden"], ["m1.v2.f1"])
        self.assertEqual(self.call(self.chat + "/thu_hoi", dict(ma_yeu_cau="t", tin="m1"))[0], 200)
        self.assertEqual(sorted(memory.sync(self.rows())["hidden"]), ["m1.v2.c1", "m1.v2.f2"])
        snapshot = json.dumps(memory.snapshot(), ensure_ascii=False)
        self.assertNotIn("Hai phiếu", snapshot)


if __name__ == "__main__":
    unittest.main()
