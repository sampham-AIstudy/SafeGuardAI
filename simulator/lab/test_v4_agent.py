"""V4 integration and ledger contracts with fixture replies. Technical checks, not capability measurements."""
import base64
import json
import unittest
from unittest import mock

from . import test_dot3 as lab
from . import v4_ledger as L
from . import v4_check
from .test_component_identity import FILES

SECRET = "riêng-tư-7731"


def dump(value):
    """JSON with non-ASCII kept: an escaped dump never contains SECRET, which made earlier checks vacuous."""
    return json.dumps(value, ensure_ascii=False)


def ids_of(schema):
    return schema["properties"]["claims"]["items"]["properties"]["sources"]["items"]["properties"]["id"]["enum"]


def claim(cid, kind, text, sources=(), based_on=(), against=(), bearing="none", resolve=""):
    return dict(id=cid, type=kind, text=text, sources=[dict(id=s, cue=c) for s, c in sources], based_on=list(based_on),
                against=[dict(id=s, cue=c) for s, c in against], bearing=bearing, resolve=resolve)


def signals(c, rows):
    return {k: v for k, v in L.static_checks(c, rows).items() if k in ("quoted", "numbers_unmatched")}


class Ledger(unittest.TestCase):
    rows = [dict(id="m1.v1.c1", message="m1", kind="text", text="Chuyển 12 triệu vào tk 9988 7766 55"),
            dict(id="m2.v1.f1", message="m2", kind="image", text="")]

    def ledger(self, *claims, status="concern"):
        return L.validate_final(dict(claims=list(claims), hypotheses=["vô hại", "đáng ngại"], status=status, summary="s"),
                                [r["id"] for r in self.rows])

    def test_contract_rejects_shortcuts(self):
        obs = claim("c1", "observation", "o", [("m1.v1.c1", "12 triệu")])
        bad = [claim("c1", "observation", "o"),                                          # no source
               claim("c1", "inference", "i", [("m1.v1.c1", "x")], ["c0"]),                # cites source, future premise
               claim("c1", "observation", "o", [("m9.v1.c1", "x")])]                      # unseen ID
        for item in bad:
            with self.assertRaises(L.LedgerError):
                self.ledger(item)
        with self.assertRaises(L.LedgerError):
            self.ledger(obs, claim("c2", "unknown", "u", resolve="r"), claim("c3", "inference", "i", based_on=["c2"]))
        self.assertEqual(self.ledger(obs)["claims"][0]["bearing"], "none")

    def test_static_checks_and_grounded_status(self):
        led = self.ledger(claim("c1", "observation", "Tài khoản 9988 7766 55", [("m1.v1.c1", "tk 9988 7766 55")]),
                          claim("c2", "observation", "Số 1234", [("m1.v1.c1", "tài khoản 1234")]),
                          claim("c3", "inference", "Người gửi muốn né kiểm tra", based_on=["c1"], bearing="raises"))
        self.assertEqual(signals(led["claims"][0], self.rows), dict(quoted=True, numbers_unmatched=[]))
        self.assertEqual(signals(led["claims"][1], self.rows), dict(quoted=False, numbers_unmatched=["1234"]))
        checks = {"c1": dict(verdict="supported", **L.static_checks(led["claims"][0], self.rows)),
                  "c2": dict(verdict="supported", **L.static_checks(led["claims"][1], self.rows)),
                  "c3": dict(verdict="speculative")}
        grounded, status = L.grounding(led, checks)
        self.assertEqual(grounded, {"c1": True, "c2": False, "c3": False})
        self.assertEqual((status["model_status"], status["grounded_status"]), ("concern", "uncertain"))
        checks["c3"]["verdict"] = "follows"
        self.assertEqual(L.grounding(led, checks)[1]["grounded_status"], "concern")
        clear = dict(led, status="clear")
        self.assertEqual(L.grounding(clear, checks)[1]["grounded_status"], "uncertain")

    def test_factored_verification_sees_only_cited_sources(self):
        led = self.ledger(claim("c1", "observation", "o", [("m1.v1.c1", "12 triệu")]),
                          claim("c2", "observation", "ảnh", [("m2.v1.f1", "vùng trên")]),
                          claim("c3", "inference", "i", based_on=["c1", "c2"], bearing="raises"))
        seen = []

        def infer(stage, prompt, ids, images, schema):
            seen.append((stage, ids, images))
            cids = schema["properties"]["checks"]["items"]["properties"]["id"]["enum"]
            verdict = schema["properties"]["checks"]["items"]["properties"]["verdict"]["enum"][0]
            return dict(checks=[dict(id=c, verdict=verdict, note="") for c in cids])

        checks = L.verify(led, self.rows, infer)
        self.assertEqual(seen, [("verify_observation", ["m1.v1.c1"], []),
                                ("verify_observation", ["m2.v1.f1"], ["m2.v1.f1"]), ("verify_inference", [], [])])
        self.assertIsNone(checks["c2"]["quoted"])
        self.assertTrue(all(L.grounding(led, checks)[0].values()))

    def test_diff_is_by_component_and_type(self):
        old = dict(claims=self.ledger(claim("c1", "observation", "o", [("m1.v1.c1", "12")]))["claims"],
                   pins={"c1": ["m1.v1.c1"]}, status=dict(grounded_status="concern"))
        new = dict(claims=self.ledger(claim("c1", "observation", "o2", [("m1.v1.c1", "12")]),
                                      claim("c2", "unknown", "u", resolve="r"))["claims"],
                   pins={"c1": ["m1.v2.c1"], "c2": []}, status=dict(grounded_status="concern"))
        d = L.diff(old, new, {"m1.v1.c1": "edited"})
        self.assertEqual([r["change"] for r in d["rows"]], ["source_edited", "new"])   # audit: may have reversed
        self.assertTrue(d["same_status_new_reasons"])
        d = L.diff(old, new, {"m1.v1.c1": "renamed"})
        self.assertEqual([r["change"] for r in d["rows"]], ["continued", "new"])

    def test_mixed_text_and_image_cues_still_checked(self):
        led = self.ledger(claim("c1", "observation", "Ảnh và tin cùng ghi 777",
                                [("m1.v1.c1", "tk 1111"), ("m2.v1.f1", "góc phải")]))
        self.assertEqual(signals(led["claims"][0], self.rows), dict(quoted=False, numbers_unmatched=["1111"]))

    def test_framed_quote_grounds_in_v41_only(self):
        """local-3 request: cue 'Tin nhắn yêu cầu <exact text>' failed the verbatim rule and dropped the real signal."""
        framed = claim("c1", "observation", "Tin yêu cầu chuyển 12 triệu", [("m1.v1.c1", "Tin nhắn yêu cầu chuyển 12 triệu vào tk 9988 7766 55")])
        wrong = claim("c2", "observation", "Tin yêu cầu chuyển", [("m1.v1.c1", "Tin nhắn yêu cầu chuyển 12 triệu vào tk 9988 7766 56")])
        loose = claim("c3", "observation", "Tin giục", [("m1.v1.c1", "Người gửi giục chuyển ngay trong hôm nay vào tk")])
        led = self.ledger(framed, wrong, loose, status="uncertain")

        def grounded():
            return L.grounding(led, {c["id"]: dict(verdict="supported", **L.static_checks(c, self.rows))
                                     for c in led["claims"]})[0]
        self.assertEqual(grounded(), {"c1": True, "c2": False, "c3": False})
        self.assertEqual(L.static_checks(framed, self.rows)["quote_words"], 8)
        with mock.patch.object(L, "PROFILE", "v4.0"):
            self.assertEqual(grounded(), {"c1": False, "c2": False, "c3": False})
            self.assertNotIn("quote_share", L.static_checks(framed, self.rows))

    def test_model_claim_ids_are_replaced_by_server_ids(self):
        """Reviewer recheck lost_id: 'c9988776655' carried an account number past the purge."""
        led = self.ledger(claim("c9988776655", "observation", "o", [("m1.v1.c1", "tk 9988 7766 55")]),
                          claim("c7", "inference", "i", based_on=["c9988776655"], bearing="raises"))
        self.assertEqual([(c["id"], c["based_on"]) for c in led["claims"]], [("c1", []), ("c2", ["c1"])])
        self.assertNotIn("9988776655", dump(led))

    def test_negated_frame_does_not_pass_as_quote(self):
        neg = claim("c1", "observation", "Tin nói không chuyển", [("m1.v1.c1", "Không chuyển 12 triệu vào tk 9988 7766 55")])
        led = self.ledger(neg, status="uncertain")
        check = dict(verdict="supported", **L.static_checks(led["claims"][0], self.rows))
        self.assertTrue(check["quote_negation"])
        self.assertEqual(L.grounding(led, {"c1": check})[0], {"c1": False})

    def test_observation_counter_source_reaches_its_check(self):
        rows = self.rows + [dict(id="m3.v1.c1", message="m3", kind="text", text="tk thật là 1111")]
        obs = claim("c1", "observation", "Tài khoản 9988 7766 55", [("m1.v1.c1", "tk 9988 7766 55")],
                    against=[("m3.v1.c1", "tk thật là 1111")])
        led = L.validate_final(dict(claims=[obs], hypotheses=[], status="uncertain", summary="s"), [r["id"] for r in rows])
        seen = []

        def infer(stage, prompt, ids, images, schema):
            seen.append((ids, prompt))
            cids = schema["properties"]["checks"]["items"]["properties"]["id"]["enum"]
            return dict(checks=[dict(id=c, note="", verdict="supported") for c in cids])
        checks = L.verify(led, rows, infer)
        self.assertEqual(seen[0][0], ["m1.v1.c1", "m3.v1.c1"])
        self.assertIn("tk thật là 1111", seen[0][1])
        self.assertEqual(checks["c1"]["seen"], ["m1.v1.c1", "m3.v1.c1"])

    def test_link_numbers_compare_normalized_amounts(self):
        def link(a_cue, b_cue, relation="correspondence"):
            return dict(a="i", b="t", relation=relation, evidence=[dict(id="i", cue=a_cue), dict(id="t", cue=b_cue)])
        self.assertTrue(L.link_numbers(link("TK NHAN: 2929 5858", "vào tk 9988 7766 55"))["conflict"])
        self.assertFalse(L.link_numbers(link("SO TIEN: 12.000.000 D", "chuyển 12 triệu vào tk 9988 7766 55"))["conflict"])
        self.assertFalse(L.link_numbers(link("1,5 triệu", "1.500.000 đ"))["conflict"])
        self.assertIsNone(L.link_numbers(link("2929 5858", "9988 7766 55", relation="contrast")))
        self.assertIsNone(L.link_numbers(link("TK NHAN", "vào tk 9988 7766 55")))
        self.assertIsNone(L.link_numbers(link("SO TIEN 12.000.000", "m2 trả lời m1.v1.f1", relation="reference")))
        self.assertIsNone(L.link_numbers(link("SO TIEN 12.000.000", "trả lời ảnh m1")))     # omni-v4.1: ID is no number

    def test_reason_first_orders_note_before_label(self):
        def order(schema):
            return list(schema["properties"][next(iter(schema["properties"]))]["items"]["properties"])
        self.assertEqual(order(L.verify_schema(["c1"], L.OBS_VERDICTS)), ["id", "note", "verdict"])
        self.assertEqual(order(v4_check.check_schema(["s"], ["q"]))[:3], ["claim_id", "note", "status"])
        self.assertIn(L.REASON_FIRST, L.with_reason_first("x"))
        with mock.patch.object(L, "PROFILE", "v4.0"):
            self.assertEqual(order(L.verify_schema(["c1"], L.OBS_VERDICTS)), ["id", "verdict", "note"])
            self.assertEqual(order(v4_check.check_schema(["s"], ["q"]))[:2], ["claim_id", "status"])
            self.assertEqual(L.with_reason_first("x"), "x")

    def test_clear_needs_a_grounded_observation(self):
        empty = self.ledger(status="clear")
        self.assertEqual(L.grounding(empty, {})[1]["grounded_status"], "uncertain")
        led = self.ledger(claim("c1", "observation", "o", [("m1.v1.c1", "12 triệu")]), status="clear")
        checks = {"c1": dict(verdict="not_found", quoted=True)}
        self.assertEqual(L.grounding(led, checks)[1]["grounded_status"], "uncertain")
        checks["c1"]["verdict"] = "supported"
        self.assertEqual(L.grounding(led, checks)[1]["grounded_status"], "clear")

    def test_named_counterevidence_reaches_the_inference_check(self):
        led = self.ledger(claim("c1", "observation", "ảnh", [("m2.v1.f1", "vùng trên")]),
                          claim("c2", "inference", "i", based_on=["c1"], against=[("m1.v1.c1", "12 triệu")],
                                bearing="raises"))
        seen = []

        def infer(stage, prompt, ids, images, schema):
            seen.append((stage, ids, images, prompt))
            cids = schema["properties"]["checks"]["items"]["properties"]["id"]["enum"]
            verdict = schema["properties"]["checks"]["items"]["properties"]["verdict"]["enum"][0]
            return dict(checks=[dict(id=c, verdict=verdict, note="") for c in cids])

        checks = L.verify(led, self.rows, infer)
        stage, ids, images, prompt = seen[-1]
        self.assertEqual((stage, ids, images), ("verify_inference", ["m1.v1.c1"], []))
        self.assertIn("9988 7766 55", prompt)
        self.assertEqual(checks["c2"]["seen"], ["c1", "m1.v1.c1"])


class Integration(unittest.TestCase):
    setUp, tearDown = lab.Http.setUp, lab.Http.tearDown
    raw, call = lab.Http.raw, lab.Http.call

    def start(self):
        self.agent = self.lab.candidate4
        self.agent.model = "fixture"
        self.agent.transport = self.fake
        self.calls, self.links, self.status = [], [], "concern"
        self.assertTrue(self.call("/api/v4/status")[1]["enabled"])
        payload = dict(nguoi=lab.PEOPLE, dinh_dang=lab.FORMAT3)
        old = self.call("/api/phien", payload)[1]
        self.assertEqual(self.call("/api/inspect/" + old["id"] + "/v4")[0], 403)
        data = self.call("/api/phien", dict(payload, inspector_v4=True))[1]
        self.lab.tick_now(data["id"])
        self.path = "/api/inspect/" + data["id"] + "/v4"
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
            self.calls.append((prompt, dict(images), schema))
        req = schema["required"]
        if "links" in req:
            return dict(links=self.links)
        if "targets" in req:
            return dict(observation="o", hypotheses=["h"], targets=[], query="")
        if "checks" in req:
            item = schema["properties"]["checks"]["items"]["properties"]
            return dict(checks=[dict(id=c, verdict=item["verdict"]["enum"][0], note="") for c in item["id"]["enum"]])
        ids = ids_of(schema)
        first = ids[-1]
        echo = " " + SECRET if SECRET in prompt else ""          # a model repeats what it was shown
        claims = [claim("c1", "observation", "quan sát" + echo, [(first, "cue")]),
                  claim("c2", "inference", "suy luận", based_on=["c1"], bearing="raises"),
                  claim("c3", "unknown", "chưa biết" + echo, resolve="hỏi lại")]
        if "toàn bộ nguồn" in prompt:     # full-view audit cites everything it saw
            claims[0]["sources"] = [dict(id=i, cue="cue") for i in ids]
        return dict(claims=claims, hypotheses=["h"], status=self.status, summary="s")

    def stage_prompts(self, marker):
        return [(p, im) for p, im, s in self.calls if marker(p, s)]

    def test_retrieval_kept_apart_from_full_view(self):
        self.start()
        self.post("gui", "a", noi_dung="cũ không liên quan")
        self.post("gui", "b", noi_dung="mới", tep=[dict(ten=FILES[0]["ten"],
                  base64=base64.b64encode(FILES[0]["du_lieu"]).decode())])
        view = self.ready()
        self.assertEqual(view["inference"], "live")         # fixture transport has no kind; Lab default
        self.assertEqual(view["not_retrieved"], ["m1.v1.c1"])
        self.assertNotIn("m1.v1.c1", view["reviewed"])
        stages = [(c["stage"], c["arm"]) for c in view["calls"]]
        self.assertEqual(stages, [("associate", "system1"), ("search", "retrieval"), ("assess", "retrieval"),
                                  ("verify_observation", "retrieval"), ("verify_inference", "retrieval"),
                                  ("assess", "full")])
        retrieval = [c for c in view["calls"] if c["arm"] == "retrieval"]
        self.assertTrue(all("m1.v1.c1" not in c["sources"] for c in retrieval))
        for p, *_ in self.calls[1:5]:
            self.assertNotIn("cũ không liên quan", p)
        self.assertIn("cũ không liên quan", self.calls[5][0])
        self.assertEqual(view["audit"]["retrieval_gap"], ["m1.v1.c1"])
        image = [c for c in view["calls"] if c["images"]][0]["images"][0]
        self.assertEqual(image["bytes"], len(FILES[0]["du_lieu"]))
        self.assertEqual(view["status"]["grounded_status"], "concern")
        self.assertEqual(view["cost"]["calls"], 6)

    def test_number_conflict_link_reaches_assessment_flagged(self):
        self.start()
        self.links = [dict(a="m2.v1.f1", b="m1.v1.c1", relation="correspondence", status="supported", reason="tk khớp",
                           evidence=[dict(id="m2.v1.f1", cue="TK NHAN: 2929 5858"), dict(id="m1.v1.c1", cue="tk 9988 7766 55")])]
        self.post("gui", "a", noi_dung="chuyển 12 triệu vào tk 9988 7766 55")
        self.post("gui", "b", noi_dung="", tep=[dict(ten=FILES[0]["ten"], base64=base64.b64encode(FILES[0]["du_lieu"]).decode())])
        view = self.ready()
        self.assertEqual(view["profile"], "v4.1")
        self.assertEqual(view["links"][0]["numbers"], dict(a=["29295858"], b=["9988776655"], conflict=True))
        assess = [p for p, im, s in self.calls if "claims" in s["required"] and "toàn bộ nguồn" in p]
        self.assertTrue(assess and all('"status": "number_conflict"' in p and '"status": "supported"' not in p for p in assess))

    def test_speculative_concern_falls_back_to_uncertain(self):
        self.start()
        original = self.fake

        def speculative(prompt, images, schema, guard):
            value = original(prompt, images, schema, guard)
            if "checks" in schema["required"] and value["checks"] and "follows" in json.dumps(schema):
                for c in value["checks"]:
                    c["verdict"] = "speculative"
            return value

        self.agent.transport = speculative
        self.post("gui", "a", noi_dung="x")
        status = self.ready()["status"]
        self.assertEqual((status["model_status"], status["grounded_status"]), ("concern", "uncertain"))

    def test_contract_error_gets_one_named_retry_and_audit_failure_is_isolated(self):
        self.start()
        original, broken = self.fake, {"assess": 1}

        def flaky(prompt, images, schema, guard):
            value = original(prompt, images, schema, guard)
            if "claims" in schema["required"]:
                if "toàn bộ nguồn" in prompt:
                    return dict(value, extra=1)                       # audit always breaks the contract
                if broken["assess"]:
                    broken["assess"] -= 1
                    return dict(value, claims=[dict(value["claims"][0], sources=[])])
            return value

        self.agent.transport = flaky
        self.post("gui", "a", noi_dung="x")
        view = self.ready()
        stages = [c["stage"] for c in view["calls"]]
        self.assertEqual(stages.count("assess_retry"), 2)            # one for the ledger, one for the audit
        self.assertIn("sai hợp đồng", self.calls[stages.index("assess_retry")][0])
        self.assertIn("error", view["audit"])
        self.assertEqual(view["status"]["model_status"], "concern")

    def test_revision_causes_and_hidden_content(self):
        self.start()
        self.post("gui", "a", noi_dung="một " + SECRET)
        self.post("gui", "b", noi_dung="hai")
        self.post("gui", "c", noi_dung="ba")
        self.ready()
        self.post("sua", "d", tin="m3", noi_dung="ba đã sửa")
        check = self.view()["revision_check"]
        self.assertEqual(check["causes"], {"m3.v1.c1": "edited"})
        self.assertEqual([i["cause"] for i in check["impact"]], ["edited", "edited", "current"])
        self.ready()
        self.post("quyen", "e", tin="m3", phan="c1", doc_duoc=False)
        view = self.view()
        self.assertEqual(view["revision_check"]["causes"], {"m3.v2.c1": "no_access"})
        self.assertIsNone(view["revision_check"]["impact"][0]["text"])
        self.assertTrue(view["revision_check"]["previous"]["claims"][0]["hidden"])
        after = self.ready()
        self.assertEqual(after["revision_check"]["diff"]["rows"][0]["change"], "withdrawn_hidden_source")
        self.assertNotIn(SECRET, dump(after["revision_check"]))
        self.post("thu_hoi", "f", tin="m2")
        self.assertEqual(self.view()["revision_check"]["causes"], {"m2.v1.c1": "revoked"})
        self.ready()

    def test_uncited_text_is_withheld_after_any_source_of_the_turn_is_lost(self):
        # Audit #8144 lost_access(): an unknown without sources repeated hidden content.
        # The text part is lost while the image of the same message stays readable (or the message is revoked).
        image = dict(ten=FILES[0]["ten"], base64=base64.b64encode(FILES[0]["du_lieu"]).decode())
        for action, body, cause in (("quyen", dict(tin="m1", phan="c1", doc_duoc=False), "context_hidden"),
                                    ("thu_hoi", dict(tin="m1"), "revoked")):
            with self.subTest(action=action):
                self.setUp()
                try:
                    self.start()
                    self.post("gui", "a", noi_dung="nguồn " + SECRET, tep=[image])
                    view = self.ready()
                    self.assertEqual(view["claims"][0]["sources"][0]["id"], "m1.v1.f1")
                    self.assertIn(SECRET, view["claims"][2]["text"])             # uncited unknown repeats it
                    self.assertEqual(view["claims"][2]["sources"], [])
                    self.post(action, "c", **body)
                    check = self.view()["revision_check"]
                    self.assertNotIn(SECRET, dump(check))
                    self.assertEqual([i["cause"] for i in check["impact"]], [cause, cause, "context_hidden"])
                    self.assertTrue(all(c["hidden"] for c in check["previous"]["claims"]))
                    self.assertNotIn(SECRET, dump(list(self.agent.records.values())))
                    self.view()
                    self.agent.jobs.join()
                    after = self.view()
                    self.assertEqual(after["state"], "ready" if action == "quyen" else "empty")
                    self.assertNotIn(SECRET, dump(after))
                    self.assertNotIn(SECRET, dump(list(self.agent.records.values())))
                finally:
                    self.tearDown()

    def test_caption_edit_renames_unchanged_image(self):
        self.start()
        self.post("gui", "a", noi_dung="chú thích", tep=[dict(ten=FILES[0]["ten"],
                  base64=base64.b64encode(FILES[0]["du_lieu"]).decode())])
        self.ready()
        self.post("sua", "b", tin="m1", noi_dung="chú thích mới")
        causes = self.view()["revision_check"]["causes"]
        self.assertEqual(sorted(causes.values()), ["edited", "renamed"])
        self.assertEqual(self.ready()["revision_check"]["diff"]["status_before"], "concern")

    def test_purge_drops_text_of_lost_sources_from_memory(self):
        self.start()
        self.post("gui", "a", noi_dung="nguồn " + SECRET)
        self.ready()
        self.post("quyen", "b", tin="m1", phan="c1", doc_duoc=False)
        self.view()
        self.agent.jobs.join()
        self.assertNotIn(SECRET, dump(list(self.agent.records.values())))
        self.assertEqual(self.view()["state"], "empty")

    def test_images_sent_are_the_cited_originals(self):
        self.start()
        self.post("gui", "a", noi_dung="ảnh", tep=[dict(ten=f["ten"], base64=base64.b64encode(f["du_lieu"]).decode())
                                                    for f in FILES[:2]])
        view = self.ready()
        verify = [i for p, i, s in self.calls if "checks" in s["required"]]
        cited = [c["sources"][0]["id"] for c in view["claims"] if c["type"] == "observation"]
        self.assertEqual([list(i) for i in verify if i], [cited])
        for images in verify:
            for sid, img in images.items():
                self.assertEqual(img["data"], FILES[int(sid[-1]) - 1]["du_lieu"])
