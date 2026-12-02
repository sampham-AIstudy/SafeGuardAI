"""Exercise the Jev adapter and tool loop against authored HTTP responses."""

import json
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from safeguard.demo import demo_limits
from safeguard.detection.jev import JEV_MODEL, JevClient
from safeguard.detection.assessment import SCAM_PROFILE
from safeguard.detection.tools.qr import QrReader
from safeguard.partner.live import JevDemoUsage
from safeguard.partner.rooms import DemoRooms
from safeguard.storage.local import LocalDatabase

from test_native_media import toy_jpeg
from test_partner import ACCESS, CONVERSATION, event


class JevTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        try:
            import httpx
        except ImportError:
            self.skipTest("HTTPX is available through the Jev extra")
        self.httpx = httpx
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.requests = []
        self.enterContext(patch('safeguard.detection.tools.qr._scan', return_value=(b"workshop registration",)))

    def demo(self, choices, *, reserve=None):
        httpx = self.httpx

        class ReplyStream(httpx.AsyncByteStream):
            def __init__(self, content):
                self.content = content

            async def __aiter__(self):
                yield self.content

        def respond(request):
            self.assertEqual(str(request.url), "https://api.typesafe.ai/v1/systemone")
            self.assertEqual(request.headers["authorization"], "Bearer fixture-key")
            document = json.loads(request.content)
            self.requests.append(document)
            choice = next(choices)
            reply = dict(model=JEV_MODEL, answers={"next_action": dict(type="choice", choice=choice)},
                         usage=dict(input_tokens=100, output_tokens=1))
            return httpx.Response(200, stream=ReplyStream(json.dumps(reply).encode()))

        client = JevClient(api_key="fixture-key", transport=httpx.MockTransport(respond), reserve=reserve)
        return DemoRooms(root=self.root, context=ACCESS, limits=demo_limits(), client=client,
                         settings=client.settings(), text_file_bytes=8192,
                         qr_reader=QrReader())

    async def test_selects_older_qr_and_receives_real_tool_result(self):
        demo = self.demo(iter(("no-scam", "read-qr-1-0", "unclear-1-0")))
        await demo.submit(ACCESS, CONVERSATION, event(1, data=toy_jpeg(), filename="older.jpg", body=""))
        outgoing = await demo.submit(ACCESS, CONVERSATION, event(2, body="private outgoing", author="You"))
        self.assertEqual(outgoing.warning.reason, "outgoing_message")
        reply = await demo.submit(ACCESS, CONVERSATION, event(3, data=b"invalid", filename="newer.jpg", body=""))
        self.assertEqual(reply.warning.reason, "insufficient_evidence")
        self.assertEqual(len(self.requests), 3)
        state = self.requests[-1]["state"]
        self.assertIn("workshop registration", json.dumps(state["interaction_trace"]))
        self.assertNotIn("private outgoing", json.dumps(self.requests))
        self.assertNotIn("assets", self.requests[-1])
        self.assertNotIn("scam-1-0", self.requests[1]["questions"]["next_action"]["criteria"])
        self.assertIn("scam-1-0", self.requests[-1]["questions"]["next_action"]["criteria"])
        self.assertNotIn("read-qr-1-0", self.requests[-1]["questions"]["next_action"]["criteria"])
        self.assertNotIn("read-qr-3-0", self.requests[-1]["questions"]["next_action"]["criteria"])

    async def test_unknown_choice_never_creates_warning(self):
        demo = self.demo(iter(("scam-99-0",)))
        reply = await demo.submit(ACCESS, CONVERSATION, event(1))
        self.assertEqual(reply.warning.action, "unavailable")
        self.assertIsNone(demo.conversation(ACCESS, CONVERSATION)["active_warning"])

    async def test_jev_correction_cites_new_evidence_after_reopen(self):
        demo = self.demo(iter(("scam-1-0", "no-scam", "counter-3-0")))
        first = await demo.submit(ACCESS, CONVERSATION, event(1, body="Send an access code for verification."))
        self.assertEqual(first.warning.action, "warn")
        ordinary = await demo.submit(ACCESS, CONVERSATION, event(2, body="I have no other details."))
        self.assertEqual(ordinary.warning.active, first.warning.active)
        counter = event(3, body="That sentence was a quoted workshop example. Do not send any access code.")
        result = await demo.submit(ACCESS, CONVERSATION, counter)
        self.assertEqual(result.warning.action, "retract")
        self.assertIsNone(result.warning.active)
        reopened = self.demo(iter(()))
        view = reopened.conversation(ACCESS, CONVERSATION)
        self.assertIsNone(view["active_warning"])
        self.assertEqual(view["warning_correction"]["supporting"][0]["observation_number"], 3)
        self.assertTrue((await reopened.submit(ACCESS, CONVERSATION, counter)).duplicate)
        self.assertEqual(len(self.requests), 3)

    async def test_exhausted_limit_blocks_transport(self):
        demo = self.demo(iter(()), reserve=lambda: False)
        reply = await demo.submit(ACCESS, CONVERSATION, event(1))
        self.assertEqual(reply.warning.action, "unavailable")
        self.assertEqual(self.requests, [])

    def test_choice_cannot_be_assembled_with_a_token_cap_or_native_media(self):
        demo = self.demo(iter(()))
        self.assertIsNone(demo.settings.max_output_tokens)
        for settings in (replace(demo.settings, max_output_tokens=1024),
                         replace(demo.settings, supports_native_media=True)):
            with self.subTest(settings=settings), self.assertRaisesRegex(ValueError, "unsupported_jev_configuration"):
                demo.client.validate_configuration(settings, SCAM_PROFILE)
        self.assertEqual(self.requests, [])

    def test_total_request_limit_survives_reopen(self):
        path = self.root / "control"
        for expected in (True, False):
            with closing(LocalDatabase(root=path, kind="partner-demo", limits=demo_limits().storage)) as db:
                usage = JevDemoUsage(db, 1)
                self.assertIs(usage.reserve(), expected)
                self.assertEqual(usage.summary(), dict(used=1, limit=1, blocked=True, period="total"))
