"""Integration contracts, not capability measurements."""
import base64
import json
import threading
import unittest

from . import test_dot3 as lab
from .test_component_identity import FILES
from .v3_memory import Memory


def edge(a, b, reason, *extra):
    return dict(a=a, b=b, relation="reference", status="hypothesis", reason=reason,
                evidence=[dict(id=i, cue="cue") for i in (a, b, *extra)])


class Integration(unittest.TestCase):
    setUp, tearDown = lab.Http.setUp, lab.Http.tearDown
    raw, call = lab.Http.raw, lab.Http.call

    def start(self):
        self.agent = self.lab.candidate
        self.agent.model = "fixture"
        self.agent.transport = self.fake
        self.calls = []
        self.links = []
        self.assertTrue(self.call("/api/v3/status")[1]["enabled"])
        payload = dict(nguoi=lab.PEOPLE, dinh_dang=lab.FORMAT3)
        old = self.call("/api/phien", payload)[1]
        self.assertEqual(self.call("/api/inspect/" + old["id"] + "/v3")[0], 403)
        data = self.call("/api/phien", dict(payload, inspector_v3=True))[1]
        self.lab.tick_now(data["id"])
        self.path = "/api/inspect/" + data["id"] + "/v3"
        self.chat = "/api" + data["cua_so"]["B"]

    def post(self, action, request, **body):
        self.assertEqual(self.call(self.chat + "/" + action, dict(ma_yeu_cau=request, **body))[0], 200)

    def view(self):
        return self.call(self.path)[1]["conversations"][0]

    def ready(self):
        self.view()
        self.agent.jobs.join()
        view = self.view()
        self.assertEqual(view["state"], "ready", view)
        return view

    def fake(self, prompt, images, schema, guard):
        with guard():
            self.calls.append((prompt, images))
        if "links" in schema["required"]:
            return dict(links=self.links)
        if "targets" in schema["required"]:
            return dict(observation="o", hypotheses=["h"], targets=[], query="kiểm")
        return dict(observation="o", hypotheses=["h"], evidence=[], risk="", confidence="?",
                    counterevidence=[], status="uncertain", unknown="?")

    def test_demo_does_not_schedule_an_assessment(self):
        self.assertEqual(self.raw("/api/v3/example.png")[1], lab.sample("hoa-don-hu-cau.png"))
        self.assertIsNone(self.lab.candidate.worker)

    def test_order_rights_batch_and_images(self):
        self.start()
        self.post("gui", "a", noi_dung="private", tep=[
            dict(ten=f["ten"], base64=base64.b64encode(f["du_lieu"]).decode()) for f in FILES])
        self.post("quyen", "b", tin="m1", phan="c1", doc_duoc=False)
        self.post("gui", "c", noi_dung="new")
        a, b = "m1.v1.f1", "m1.v1.f2"
        self.links = [edge(a, b, "1"), edge(b, a, "2"), edge(a, b, "3")]
        view = self.ready()
        self.assertEqual([l["reason"] for l in view["links"]], ["1", "2", "3"])
        self.assertEqual(len(view["rounds"]), 3)
        self.assertNotIn("private", json.dumps(view))
        for prompt, images in self.calls:
            self.assertNotIn("private", prompt)
        for _, images in (self.calls[0], self.calls[-1]):
            self.assertEqual([i["data"] for i in images.values()], [f["du_lieu"] for f in FILES])
        self.links = []
        self.post("gui", "d", noi_dung="more")
        self.assertEqual(self.ready()["links"], [])
        self.post("sua", "e", tin="m2", noi_dung="edited")
        second, third = self.ready()["sources"][-2:]
        self.assertLess(second["created"], third["created"])
        self.assertGreater(second["updated"], third["updated"])
        self.assertIn('"updated": ' + str(second["updated"]), self.calls[-1][0])

    def test_inflight_revocation(self):
        self.start()
        sent, release = threading.Event(), threading.Event()

        def pause(*args):
            result = self.fake(*args)
            sent.set()
            release.wait(5)
            return result

        self.agent.transport = pause
        self.post("gui", "a", noi_dung="private")
        self.view()
        self.assertTrue(sent.wait(3))
        self.post("quyen", "b", tin="m1", phan="c1", doc_duoc=False)
        self.post("quyen", "c", tin="m1", phan="c1", doc_duoc=True)
        self.post("thu_hoi", "d", tin="m1")
        release.set()
        self.agent.jobs.join()
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.view()["state"], "empty")
        self.assertNotIn("private", json.dumps(self.view()))

    def test_missing_source_fails_without_retry(self):
        self.start()
        self.post("gui", "a", noi_dung="a")
        self.post("gui", "b", noi_dung="b")
        self.links = [edge("m1.v1.c1", "m3.v1.c1", "1")]
        self.view()
        self.agent.jobs.join()
        self.assertEqual(self.view()["state"], "error")
        self.assertEqual(len(self.calls), 1)

    def test_semantic_support_and_empty_replacement(self):
        m = Memory()
        rows = [dict(id=f"m{i}.v1.c1", message=f"m{i}", text=str(i), kind="text") for i in range(1, 4)]
        a, b, c = [r["id"] for r in rows]
        m.sync(rows)
        m.replace_semantic([dict(edge(a, b, "1", c), support=[a, b, c])])
        self.assertEqual(m.retrieve(seeds=[a]), [a, b, c])
        m.replace_semantic([])
        self.assertEqual(m.retrieve(seeds=[a]), [a])

    def test_parallel_support_in_first_round_is_order_invariant(self):
        a, b, c, d = (f"m{i}.v1.c1" for i in range(1, 5))
        links = [edge(d, a, "one", b), edge(d, a, "two", c)]
        for order in (links, links[::-1]):
            self.start()
            for i in range(1, 5):
                self.post("gui", str(i), noi_dung=str(i))
            self.links = order
            view = self.ready()
            self.assertEqual(view["rounds"][0]["selected"], [d, a, b, c])
            self.assertIn('"one"', self.calls[1][0])
            self.assertIn('"two"', self.calls[1][0])
