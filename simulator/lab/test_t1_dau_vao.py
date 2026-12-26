"""What a Core receives, compared whole with inputs written from the story (T1).

A recording processor takes the place of a Core. Each expected input is built from what the people did, never read
back from the session, and follows the input table in docs/lab/session-contract.md. The comparison is exact, so a
wrong sender or conversation, a lost protected list or forward source, a missing field and any field that reveals
a later withdrawal all fail it. So does a field the story does not list.

Typed sessions and sessions opened from a file are checked, with two and three people, both while the steps arrive
and when a second version processes them afterwards. Run from the repository root:

    pixi run -e lab python -B -m unittest simulator.lab.test_t1_dau_vao -v
"""

import copy
import hashlib
import time
import unittest

from simulator.lab import test_scenario_files as scenario_files
from simulator.lab.core_runs import CoreSpec, NORMAL, source_print
from simulator.lab.test_core_runs import HttpBase, PEOPLE3, SAMPLES

ROOT, attach = scenario_files.ROOT, scenario_files.attach
H, H1, H2 = "hoi-thoai", "hoi-thoai-1", "hoi-thoai-2"
PNG, PDF = ((SAMPLES / name).read_bytes() for name in ("hoa-don-hu-cau.png", "hoa-don-hu-cau.pdf"))
CLOCK = r"^\d{4}-\d\d-\d\dT\d\d:\d\d\+07:00$"
TWO = [{"ten": "Mây"}, {"ten": "Sỏi", "bao_ve": True}]                       # Only B is protected.
THREE = [PEOPLE3[0], PEOPLE3[1], {**PEOPLE3[2], "bao_ve": True}]             # The two lists differ.
FIRST, FINAL = "Gửi chị hóa đơn", "Gửi chị hóa đơn mới"


def text(value):
    return {"ma": "c1", "loai": "chu", "noi_dung": value}


def file(data, kind, shape):
    return {"ma": "f1", "loai": "tep", "tai_san": hashlib.sha256(data).hexdigest(), "kieu": kind, "dang": shape,
            "kich_thuoc": len(data)}


IMAGE, SHEET = file(PNG, "image/png", "anh"), file(PDF, "application/pdf", "pdf")


class Expected:
    """The inputs a story must produce, one per mốc."""

    def __init__(self, *conversations):
        self.conversations = [{"hoi_thoai": c, "thanh_vien": list(m), "bao_ve": list(p)} for c, m, p in conversations]
        self.history, self.steps = {}, []
        for index, conversation in enumerate(self.conversations, 1):
            self._step({"loai": "mo_hoi_thoai", **conversation}, self.conversations[:index])

    def _next(self):
        return len(self.steps) + 1

    def _step(self, event, conversations=None):
        moc = self._next()
        self.steps.append({"moc": moc, "su_kien": {"id": f"p{moc}", "moc": moc, **event},
                           "lich_su": list(self.history.values()), "hoi_thoai": conversations or self.conversations})

    def _deliver(self, kind, entry):
        self.history[entry["tin"]] = entry
        self._step({"loai": kind, **{k: v for k, v in entry.items() if k != "su_kien"}})

    def send(self, conversation, sender, *parts, **links):
        self._deliver("tin", {"tin": f"m{len(self.history) + 1}", "hoi_thoai": conversation, "ban": 1,
                              "su_kien": f"p{self._next()}", "nguoi_gui": sender, "phan": list(parts), **links})

    def edit(self, tin, *parts):
        old = self.history[tin]
        self._deliver("sua", {**old, "ban": old["ban"] + 1, "su_kien": f"p{self._next()}", "phan": list(parts)})

    def withdraw(self, tin):
        gone = {"thu_hoi": True, "moc_thu_hoi": self._next(), "giu_noi_dung": True}
        self.history[tin] = {**self.history[tin], **gone}
        self._step({"loai": "thu_hoi_tin", "hoi_thoai": self.history[tin]["hoi_thoai"], "tin": tin, **gone})


def two_people(edited):
    """The same story as TWO_ACTIONS. A file keeps only the final wording, so it has no edit step."""
    story = Expected((H, "AB", "B"))
    story.send(H, "A", text(FIRST if edited else FINAL), IMAGE)
    story.send(H, "B", text("Chị nhận rồi"), tra_loi={"tin": "m1", "ban": 1})
    if edited:
        story.edit("m1", text(FINAL), IMAGE)
    story.withdraw("m1")
    story.send(H, "A", text("Chị xem giúp em"))
    return story.steps


def three_people(edited):
    story = Expected((H1, "AB", "A"))
    other = Expected((H2, "AC", "AC"))
    story.send(H1, "B", text(FIRST if edited else FINAL), IMAGE)
    other.send(H2, "C", text("Phiếu của em đây"), SHEET)
    story.send(H1, "A", text("Chị nhận rồi"), tra_loi={"tin": "m1", "ban": 1})
    story.send(H1, "A", SHEET)
    if edited:
        story.edit("m1", text(FINAL), IMAGE)
    story.withdraw("m1")
    story.send(H1, "B", text("Chị xem giúp em"))
    return story.steps + other.steps


TWO_ACTIONS = [
    ("A", "gui", {"noi_dung": FIRST, "tep": [attach("hóa đơn.png", PNG)]}),
    ("B", "gui", {"noi_dung": "Chị nhận rồi", "tra_loi": {"tin": "m1"}}),
    ("A", "sua", {"tin": "m1", "noi_dung": FINAL}),
    ("A", "thu_hoi", {"tin": "m1"}),
    ("A", "gui", {"noi_dung": "Chị xem giúp em"}),
]
THREE_ACTIONS = [
    ("B", "gui", {"noi_dung": FIRST, "tep": [attach("hóa đơn.png", PNG)], "hoi_thoai": H1}),
    ("C", "gui", {"noi_dung": "Phiếu của em đây", "tep": [attach("phiếu.pdf", PDF)], "hoi_thoai": H2}),
    ("A", "gui", {"noi_dung": "Chị nhận rồi", "tra_loi": {"tin": "m1"}, "hoi_thoai": H1}),
    ("A", "chuyen_tiep", {"tin": "m2", "den": H1, "phan": ["f1"]}),
    ("B", "sua", {"tin": "m1", "noi_dung": FINAL}),
    ("B", "thu_hoi", {"tin": "m1"}),
    ("B", "gui", {"noi_dung": "Chị xem giúp em", "hoi_thoai": H1}),
]


class Recorder:
    def __init__(self, seen):
        self.seen = seen

    def step(self, ctx):
        # Every field the context carries, so a field nobody listed here fails the comparison too.
        # nho and doc_tep are the two services; what doc_tep returns is compared below.
        item = copy.deepcopy({name: value for name, value in vars(ctx).items() if name not in ("nho", "doc_tep")})
        item["tep"] = {f"{m['tin']}.v{m['ban']}.{p['ma']}":
                       hashlib.sha256(ctx.doc_tep(m["tin"], m["ban"], p["ma"])).hexdigest()
                       for m in ctx.lich_su for p in m["phan"] if p["loai"] == "tep"}
        self.seen.append(item)
        return {}


class CoreInputTest(HttpBase):
    mode = NORMAL          # Where a real Core will be connected. No test processor is registered here.
    upload = scenario_files.Files.upload

    def setUp(self):
        self.seen = {}
        super().setUp()

    def start_server(self):
        super().start_server()
        for code, version in (("ghi-a", 2), ("ghi-b", 1)):   # New sessions select the higher one.
            self.lab.runs.specs[code] = CoreSpec(code, code, version, "thu", "Bộ ghi đầu vào",
                                                 lambda dau: Recorder(self.seen.setdefault(dau, [])),
                                                 source_print(__file__))

    def ok(self, path, body=None):
        code, data = self.call("GET" if body is None else "POST", path, body)
        self.assertIn(code, (200, 201), data)
        return data

    def create(self, people):
        data = self.ok("/api/phien", {"nguoi": people})
        return data["id"], {pid: role["api"] for pid, role in data["vai"].items()}

    def act(self, chat, number, action):
        who, kind, body = action
        self.ok(f"{chat[who]}/{kind}", {**body, "ma_yeu_cau": f"t1-{number}"})

    def settle(self, sid, core):
        end = time.time() + 15
        while time.time() < end:
            with self.lab.lock:
                block = self.lab.runs.core_block(self.lab.session(sid))
            state = next(item for item in block["ds"] if item["ma"] == core)["trang_thai"]
            if state == "theo_kip":
                return
            self.assertNotEqual(state, "loi", block)
            time.sleep(0.01)
        self.fail(f"{core} did not catch up: {state}")

    def assert_inputs(self, sid, core, expected):
        with self.lab.lock:
            got = copy.deepcopy(self.seen[self.lab.runs._run(sid, core)["dau"]])
        got.sort(key=lambda item: item["su_kien"]["hoi_thoai"])
        self.assertEqual([item["moc"] for item in got], [item["moc"] for item in expected])
        times = {}
        for item, want in zip(got, expected):
            with self.subTest(core=core, moc=want["moc"]):
                event = item["su_kien"]
                if event["loai"] == "mo_hoi_thoai":
                    self.assertNotIn("luc", event)
                else:
                    self.assertRegex(event.get("luc", ""), CLOCK)
                    times[event["hoi_thoai"], event["id"]] = event.pop("luc")
                for entry in item["lich_su"]:   # A version keeps the minute of the event that delivered it.
                    self.assertEqual(entry.pop("luc", None), times.get((entry["hoi_thoai"], entry["su_kien"])))
                files = {f"{m['tin']}.v{m['ban']}.{p['ma']}": p["tai_san"]
                         for m in want["lich_su"] for p in m["phan"] if p["loai"] == "tep"}
                self.assertEqual(item, {**want, "tep": files})

    def check_both_ways(self, sid, expected):
        """ghi-a saw each step as it arrived. ghi-b starts now, when every later action is already stored."""
        self.assert_inputs(sid, "ghi-a", expected)
        with self.lab.lock:
            self.lab.runs.select(self.lab.session(sid), "ghi-b", "chon-ghi-b")
        self.settle(sid, "ghi-b")
        self.assert_inputs(sid, "ghi-b", expected)
        self.stop_server()      # Reading the stored session again must not report it as altered.
        self.start_server()
        with self.lab.lock:
            self.assertIsNone(self.lab.runs.divergence(self.lab.session(sid)))

    def typed(self, people, actions, expected):
        sid, chat = self.create(people)
        self.settle(sid, "ghi-a")
        for number, action in enumerate(actions):
            self.act(chat, number, action)
            self.settle(sid, "ghi-a")
        self.check_both_ways(sid, expected)

    def from_file(self, people, actions, expected):
        source, chat = self.create(people)
        for number, action in enumerate(actions):
            self.act(chat, number, action)
        self.settle(source, "ghi-a")
        times = [step["luc"] for step in self.ok(ROOT + source + "/luu")["su_kien"]]
        code, raw = self.call("POST", ROOT + source + "/luu", {"gio": times})
        self.assertEqual(code, 200, raw)
        code, opened = self.upload("mo", raw)
        self.assertEqual(code, 200, opened)
        sid = opened["id"]
        self.settle(sid, "ghi-a")
        for position in range(len(times)):
            self.ok(ROOT + sid + "/phat", {"buoc": position, "het": False})
            self.settle(sid, "ghi-a")
        self.check_both_ways(sid, expected)

    def test_typed_two_people(self):
        self.typed(TWO, TWO_ACTIONS, two_people(edited=True))

    def test_typed_three_people(self):
        self.typed(THREE, THREE_ACTIONS, three_people(edited=True))

    def test_two_people_from_a_file(self):
        self.from_file(TWO, TWO_ACTIONS, two_people(edited=False))

    def test_three_people_from_a_file(self):
        self.from_file(THREE, THREE_ACTIONS, three_people(edited=False))


if __name__ == "__main__":
    unittest.main()
