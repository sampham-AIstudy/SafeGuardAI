"""Exercise the typed decision port and actual System One HTTP serialization offline."""

import asyncio
from base64 import b64decode
from dataclasses import replace
from hashlib import sha256
import json
import struct
from threading import Event, Thread
import unittest
from unittest.mock import Mock, patch
import zlib

from safeguard.decisions import (
    AssetRef, Box, BoxAnswer, BoxCoordinates, Choice, ChoiceAnswer, DecisionBatch, Noul,
    NoulAnswer, ProjectedAsset, Score, ScoreAnswer, Usage,
)
from safeguard.providers.jev import ENDPOINT, JEV_MODEL, JevTransport


class DecisionTransportTests(unittest.TestCase):
    def setUp(self):
        try:
            import httpx
        except ImportError:
            self.skipTest("HTTPX is available through the Jev extra")
        self.httpx = httpx
        self.requests = []
        self.batch = DecisionBatch(
            {"message": "A synthetic observation."},
            {"route": Choice("Choose a reader.", {"text": "Read text", "none": "Skip"}),
             "need": Noul("Is reading necessary?"),
             "impact": Score("Rate impact.", ("Low", "Medium", "High"))},
        )
        self.reply = {
            "model": JEV_MODEL,
            "answers": {
                "need": {"type": "noul", "noul": .28},
                "route": {"type": "choice", "choice": "none", "confidence": .84,
                          "probabilities": {"text": .08, "none": .92}},
                "impact": {"type": "score", "score": .7, "confidence": .25,
                           "probabilities": {"0": .4, "1": .5, "2": .1},
                           "legend": {"0": "Low", "1": "Medium", "2": "High"}},
            },
            "usage": {"input_tokens": 71, "output_tokens": 0},
            "new_field": "ignored",
        }

    def adapter(self, reply=None, **kwargs):
        async def respond(request):
            self.requests.append(request)
            if reply is None:
                return self.httpx.Response(200, json=self.reply)
            response = reply(request)
            return await response if asyncio.iscoroutine(response) else response

        return self.enterContext(JevTransport(api_key="synthetic-fixture",
            transport=self.httpx.MockTransport(respond), **kwargs))

    def test_mixed_batch_has_exact_wire_schema_and_request_identity(self):
        adapter = self.adapter()
        result = adapter.evaluate(self.batch, timeout=3)
        self.assertEqual(result.status, "ok")
        request, = self.requests
        self.assertEqual((request.method, str(request.url)), ("POST", ENDPOINT))
        self.assertEqual(request.headers["authorization"], "Bearer synthetic-fixture")
        self.assertNotIn("typesafe-danger-zone-images", request.headers)
        self.assertNotIn("typesafe-danger-zone-long-context", request.headers)
        self.assertEqual(json.loads(request.content), {
            "model": JEV_MODEL, "state": self.batch.state,
            "questions": {
                "route": {"type": "choice", "instructions": "Choose a reader.",
                          "criteria": {"text": "Read text", "none": "Skip"}},
                "need": {"type": "noul", "instructions": "Is reading necessary?"},
                "impact": {"type": "score", "instructions": "Rate impact.",
                           "criteria": ["Low", "Medium", "High"]},
            },
        })
        self.assertEqual(result.request_sha256, sha256(request.content).hexdigest())
        self.assertEqual((result.requested_model, result.returned_model, result.provider),
                         (JEV_MODEL, JEV_MODEL, "typesafe"))
        self.assertEqual(result.answers, {
            "route": ChoiceAnswer("none", .84, {"text": .08, "none": .92}),
            "need": NoulAnswer(.28),
            "impact": ScoreAnswer(.7, .25, {"0": "Low", "1": "Medium", "2": "High"},
                                  {"0": .4, "1": .5, "2": .1}),
        })
        self.assertEqual(result.usage, Usage(71, 0))
        self.assertTrue(result.attempted)
        self.assertEqual(adapter.evaluate(self.batch, timeout=3), result)
        adapter.close()
        self.assertEqual(adapter.evaluate(self.batch, timeout=3).status, "closed")
        self.assertEqual(len(self.requests), 2)

    def test_scoped_request_fails_closed_before_a_wire_attempt_and_settles_accounting(self):
        for outcome in (False, RuntimeError("permit storage unavailable"), True):
            with self.subTest(outcome=outcome):
                ledger = Mock()
                ledger.reserve.return_value = "fixture-reservation"
                permitted = Mock(side_effect=outcome if isinstance(outcome, Exception) else None,
                                 return_value=outcome)
                start = len(self.requests)
                adapter = self.adapter(accounting=ledger)
                result = adapter.evaluate_for_scope(self.batch, timeout=2, permit=permitted)
                attempt = outcome is True
                self.assertEqual((result.status, result.attempted), ("ok" if attempt else "egress_denied", attempt))
                self.assertEqual(len(self.requests) - start, int(attempt))
                self.assertEqual(ledger.reserve.call_args.args[0], result.request_sha256)
                permitted.assert_called_once_with(result.request_sha256)
                ledger.settle.assert_called_once_with("fixture-reservation", result)

    def test_rejects_malformed_answers_as_a_single_batch_preserving_usage(self):
        from copy import deepcopy
        base = self.reply
        adapter = self.adapter()
        for path, value in (
            (("answers",), {}), (("answers", "extra"), {}), (("answers", "need", "noul"), True),
            (("answers", "need", "noul"), 1.01), (("answers", "need", "type"), "score"),
            (("answers", "route", "choice"), "invented"),
            (("answers", "route", "choice"), "text"),
            (("answers", "route", "probabilities"), {"none": 1}),
            (("answers", "route", "confidence"), None), (("answers", "route", "confidence"), .05),
            (("answers", "impact", "confidence"), .99),
            (("answers", "route", "probabilities"), {"text": .1, "none": .1}),
            (("answers", "impact", "legend", "0"), "other"),
            (("answers", "impact", "score"), 2.1), (("answers", "impact", "score"), 1),
        ):
            with self.subTest(path=path, value=value):
                self.reply = deepcopy(base)
                node = self.reply
                for key in path[:-1]:
                    node = node[key]
                node[path[-1]] = value
                result = adapter.evaluate(self.batch, timeout=2)
                self.assertEqual((result.status, result.answers, result.usage),
                                 ("malformed_response", {}, Usage(71, 0)))
        self.reply = {**base, "model": "jev-other"}
        result = adapter.evaluate(self.batch, timeout=2)
        self.assertEqual((result.status, result.returned_model, result.answers),
                         ("model_mismatch", "jev-other", {}))

    def test_optional_usage_is_distinct_from_zero_and_invalid_values_fail(self):
        adapter = self.adapter()
        del self.reply["usage"]
        self.assertEqual(adapter.evaluate(self.batch, timeout=2).usage, Usage())
        for usage, accepted, counts in [
            ({"output_tokens": 0}, True, Usage(None, 0)),
            ({"input_tokens": False}, False, Usage()),
            ({"input_tokens": "8"}, False, Usage()),
            ({"input_tokens": -1}, False, Usage()),
            ([], False, Usage()),
        ]:
            with self.subTest(usage=usage):
                self.reply["usage"] = usage
                result = adapter.evaluate(self.batch, timeout=2)
                self.assertEqual(result.status, "ok" if accepted else "malformed_response")
                self.assertEqual(result.usage, counts)

    def test_live_observed_confidence_rounding_preserves_validation(self):
        options = {
            "ask-for-confirmation": "Confirm with the sender", "omit-date": "Omit",
            "report-both": "Mention both", "use-friday": "Friday", "use-saturday": "Saturday",
        }
        rubric = ("No risk", "Low", "Moderate", "High", "Severe")
        batch = DecisionBatch("An authored conflicting appointment date and a quantified hold.",
                              {"next_action": Choice("Choose.", options), "risk": Score("Rate.", rubric)})
        response = {"model": JEV_MODEL, "answers": {
            "next_action": {"type": "choice", "choice": "ask-for-confirmation", "confidence": .99,
                            "probabilities": dict(zip(options, (.99, 0, .01, 0, 0), strict=True))},
            "risk": {"type": "score", "score": 2.91, "confidence": .92,
                     "legend": {str(i): value for i, value in enumerate(rubric)},
                     "probabilities": {"0": .03, "1": 0, "2": 0, "3": .97, "4": 0}},
        }, "usage": {"input_tokens": 10, "output_tokens": 2}}
        adapter = self.adapter(lambda request: self.httpx.Response(200, json=response))
        parsed = adapter.evaluate(batch, timeout=2)
        self.assertEqual(parsed.status, "ok")
        self.assertEqual((parsed.answers["next_action"].confidence, parsed.answers["risk"].confidence), (.99, .92))
        response["answers"]["next_action"]["confidence"] = .96
        self.assertEqual(adapter.evaluate(batch, timeout=2).status, "malformed_response")
        response["answers"]["next_action"]["confidence"] = .99
        response["answers"]["risk"]["confidence"] = .89
        self.assertEqual(adapter.evaluate(batch, timeout=2).status, "malformed_response")

    def test_live_observed_score_rounding_preserves_distribution_constraints(self):
        reply = self.reply["answers"]["impact"]
        reply.update(score=1.16, confidence=.17, probabilities={"0": .20, "1": .45, "2": .35})
        adapter = self.adapter(lambda request: self.httpx.Response(200, json=self.reply))
        result = adapter.evaluate(self.batch, timeout=2)
        self.assertEqual(result.status, "ok")
        self.assertEqual(result.answers["impact"].score, 1.16)

        reply["score"] = 1.17
        self.assertEqual(adapter.evaluate(self.batch, timeout=2).status, "malformed_response")
        reply.update(score=1.16, probabilities={"0": .20, "1": .47, "2": .35})
        self.assertEqual(adapter.evaluate(self.batch, timeout=2).status, "malformed_response")

        # Printed thirds sum to .99. A precise but unnormalized vector fails.
        reply.update(score=1, confidence=0, probabilities={"0": .33, "1": .33, "2": .33})
        self.assertEqual(adapter.evaluate(self.batch, timeout=2).status, "ok")
        reply["probabilities"] = {"0": .331, "1": .331, "2": .331}
        self.assertEqual(adapter.evaluate(self.batch, timeout=2).status, "malformed_response")

    def test_context_limits_and_invalid_inputs_fail_before_reservation(self):
        ledger = Mock()
        adapter = self.adapter(accounting=ledger)
        cycle = []
        cycle.append(cycle)
        for batch, status in (
            (replace(self.batch, state=cycle), "limit_exceeded"),
            (replace(self.batch, state="a" * 140_000), "limit_exceeded"),
            (replace(self.batch, state=[float("inf")]), "invalid_request"),
            (replace(self.batch, state={1: "ambiguous key"}), "invalid_request"),
            (replace(self.batch, state=AssetRef("missing")), "invalid_request"),
            (replace(self.batch, questions={}), "invalid_request"),
            (replace(self.batch, questions={"bad id": Noul("text")}), "invalid_request"),
            (replace(self.batch, questions={"x": Score("text", ("one",))}), "invalid_request"),
            (replace(self.batch, questions={"x": Box("bound it")}), "images_denied"),
        ):
            with self.subTest(status=status):
                result = adapter.evaluate(batch, timeout=2)
                self.assertEqual((result.status, result.attempted), (status, False))
        self.assertEqual(adapter.evaluate(self.batch, timeout=0).status, "timeout")
        self.assertEqual(self.requests, [])
        ledger.reserve.assert_not_called()

    def test_wire_reservation_refusal_and_settlement(self):
        for permission, sends in [(None, False), ("attempt-1", True)]:
            activity = []
            ledger = Mock()

            def reserve(digest, size):
                activity.append(("reserve", digest, size))
                return permission

            def reply(request):
                activity.append(("send", sha256(request.content).hexdigest(), len(request.content)))
                return self.httpx.Response(200, json=self.reply)

            ledger.reserve.side_effect = reserve
            ledger.settle.side_effect = lambda attempt, result: activity.append(("settle", attempt, result))
            result = self.adapter(reply, accounting=ledger).evaluate(self.batch, timeout=2)
            self.assertEqual(result.attempted, sends)
            if sends:
                self.assertEqual(activity[0][1:], activity[1][1:])
                self.assertEqual(activity[2], ("settle", permission, result))
                self.assertEqual(result.usage, Usage(71, 0))
            else:
                self.assertEqual(result.status, "budget_denied")
                self.assertEqual(len(activity), 1)
        ledger = Mock()
        ledger.reserve.side_effect = OSError("fixture reservation failure")
        self.assertEqual(self.adapter(accounting=ledger).evaluate(self.batch, timeout=2).status, "accounting_error")
        self.assertEqual(len(self.requests), 1)
        ledger = Mock()
        ledger.reserve.return_value = "unique"
        ledger.settle.side_effect = OSError("fixture settlement failure")
        result = self.adapter(accounting=ledger).evaluate(self.batch, timeout=2)
        self.assertEqual((result.status, result.attempted, result.usage, result.answers),
                         ("accounting_error", True, Usage(71, 0), {}))

    def test_concurrent_call_reports_busy_without_a_second_reservation(self):
        started, release = Event(), Event()
        ledger = Mock()
        ledger.reserve.return_value = "unique"

        def respond(_):
            started.set()
            if not release.wait(2):
                raise AssertionError("Fixture did not release the first response")
            return self.httpx.Response(200, json=self.reply)

        adapter = self.adapter(respond, accounting=ledger)
        results = []
        worker = Thread(target=lambda: results.append(adapter.evaluate(self.batch, timeout=3)))
        worker.start()
        try:
            self.assertTrue(started.wait(1))
            busy = adapter.evaluate(self.batch, timeout=1)
            self.assertEqual((busy.status, busy.attempted), ("overloaded", False))
        finally:
            release.set()
            worker.join(3)
        self.assertEqual(len(self.requests), 1)
        self.assertEqual([r.status for r in results], ["ok"])
        ledger.reserve.assert_called_once()

    def test_timeout_cancels_slow_stream_and_settles_unknown_once(self):
        class SlowStream(self.httpx.AsyncByteStream):
            closed = False

            async def __aiter__(self):
                yield b"{"
                await asyncio.sleep(1)
                yield b"}"

            async def aclose(self):
                self.closed = True

        stream = SlowStream()
        ledger = Mock()
        ledger.reserve.return_value = "fixture-attempt"
        adapter = self.adapter(lambda _: self.httpx.Response(
            200, headers={"Content-Type": "application/json"}, stream=stream), accounting=ledger)
        result = adapter.evaluate(self.batch, timeout=.1)
        self.assertEqual((result.status, result.attempted, result.usage), ("timeout", True, Usage()))
        self.assertTrue(stream.closed)
        self.assertEqual(len(self.requests), 1)
        ledger.settle.assert_called_once_with("fixture-attempt", result)

    def test_response_framing_and_provider_errors_never_retry(self):
        adapter = self.adapter(lambda _: response)
        for response, expected in [
            (self.httpx.Response(status, headers={"Location": "https://elsewhere.invalid"}),
             outcome) for status, outcome in [
                (307, "request_rejected"), (400, "request_rejected"), (401, "authentication_error"),
                (402, "billing_error"), (413, "limit_exceeded"), (429, "rate_limited"), (500, "unavailable"), (529, "overloaded")]
        ] + [(self.httpx.Response(200, content=raw, headers={"content-type": "application/json"}),
              "malformed_response") for raw in [
                b'{"answers":{},"answers":{}}', b"\xff", b'{"x":NaN}', b" " * 140_000,
                b'{"x":1e999}', b"[" * 33 + b"]" * 33,
        ]]:
            with self.subTest(code=response.status_code, expected=expected):
                before = len(self.requests)
                result = adapter.evaluate(self.batch, timeout=2)
                self.assertEqual((result.status, result.answers, result.attempted), (expected, {}, True))
                self.assertEqual(len(self.requests), before + 1)
        def broken(_):
            raise self.httpx.ReadError("fixture network error")
        result = self.adapter(broken).evaluate(self.batch, timeout=2)
        self.assertEqual((result.status, result.usage, result.attempted), ("unavailable", Usage(), True))

    def image_batch(self):
        pixels = bytes([50, 40, 20]) * (280 * 280)
        asset = ProjectedAsset("crop_1", 280, 280, pixels)
        return DecisionBatch({"crop": AssetRef(asset.key), "description": "source crop_1"},
                             {"where": Box("Find the synthetic mark.")}, (asset,))

    def test_box_opt_in_serializes_only_normalized_pixels(self):
        self.reply["answers"] = {"where": {"type": "box", "confidence": None, "box": {
            "top": .1, "bottom": .7, "left": .2, "right": .9}}}
        batch = self.image_batch()
        self.assertEqual(self.adapter().evaluate(batch, timeout=2).status, "images_denied")
        adapter = self.adapter(allow_images=True)
        result = adapter.evaluate(batch, timeout=2)
        self.assertEqual(result.answers, {"where": BoxAnswer(BoxCoordinates(.1, .7, .2, .9), None)})
        request, = self.requests
        self.assertEqual(request.headers["typesafe-danger-zone-images"], "true")
        payload = json.loads(request.content)
        alias = payload["state"]["crop"]
        self.assertRegex(alias, "^[a-f0-9]{32}$")
        self.assertEqual(payload["state"]["description"], "source crop_1")
        self.assertEqual(list(payload["assets"]), [alias])
        self.assertEqual(payload["assets"][alias]["format"], "png")
        png = b64decode(payload["assets"][alias]["data_base64"], validate=True)
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", png[16:24]), (280, 280))
        pos = 8
        chunks = {}
        while pos < len(png):
            size, name = struct.unpack_from(">I4s", png, pos)
            data = png[pos+8:pos+8+size]
            self.assertEqual(zlib.crc32(name + data), struct.unpack_from(">I", png, pos+8+size)[0])
            chunks[name] = data
            pos += size + 12
        self.assertEqual(list(chunks), [b"IHDR", b"IDAT", b"IEND"])
        self.assertEqual(zlib.decompress(chunks[b"IDAT"]), (b"\0" + batch.assets[0].rgb[:840]) * 280)
        self.reply["answers"]["where"]["box"]["bottom"] = .05
        self.assertEqual(adapter.evaluate(batch, timeout=2).status, "malformed_response")
        del self.reply["answers"]["where"]["confidence"]
        self.assertEqual(adapter.evaluate(batch, timeout=2).status, "malformed_response")

    def test_unreferenced_or_ambiguous_images_are_rejected_locally(self):
        batch = self.image_batch()
        asset, = batch.assets
        adapter = self.adapter(allow_images=True)
        alias = "a" * 32
        for altered in (
            replace(batch, state={"description": asset.key}),
            replace(batch, assets=(asset, asset)),
            replace(batch, assets=(replace(asset, width=279),)),
            replace(batch, assets=(replace(asset, rgb=b"short pixels"),)),
            replace(batch, state={"crop": AssetRef(asset.key), "desc": "injected " + alias}),
            replace(batch, questions={"where": Box("locate " + alias)}),
            replace(batch, state=[AssetRef(asset.key)] * 40),
        ):
            with patch("safeguard.providers.jev.uuid4", return_value=Mock(hex=alias)):
                result = adapter.evaluate(altered, timeout=2)
            self.assertIn(result.status, ("invalid_request", "limit_exceeded"))
            self.assertFalse(result.attempted)
        self.assertEqual(self.requests, [])
