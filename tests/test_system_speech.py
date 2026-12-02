"""Check speech capability limits and preserve its advisory role."""

from base64 import b64encode
from contextlib import closing
from dataclasses import replace
from pathlib import Path
import os
import unittest

from safeguard.decisions import NoulAnswer
from safeguard.processing import ProcessingInput, ProcessingResult, ProcessingSegment, Processor, default_processors, _recipe
from safeguard.processing_speech import _transcript, _wav, speech_processors
from safeguard.service.fixture import FixtureDecisions
from safeguard.service.http import IntegrationRouter
from safeguard.service.runtime import open_service
from safeguard.storage.conversations import MemoryConversationStore

from test_system_service import _PRINCIPAL, _KEY, _request, _route


class SpeechContracts(unittest.TestCase):
    def test_non_speech_controls_and_utf8_transcript(self):
        self.assertEqual(_transcript(b"[BLANK_AUDIO]\n(Silence)."), "")
        self.assertEqual(_transcript(" Vui lòng chờ.\n".encode()), "Vui lòng chờ.")

    def test_speech_candidate_cannot_supply_a_warning_source(self):
        class Provider(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                rows = [row for row in batch.state["evidence"] if "source_status" in row]
                if rows:
                    row, = rows
                    self.assert_context_only(row, batch)
                    result.answers["risk"] = NoulAnswer(.97)
                    result.answers["support-1"] = NoulAnswer(.99)
                return result

            @staticmethod
            def assert_context_only(row, batch):
                assert "Unverified speech transcript" in row["source_status"]
                assert "send money" in row["content"]
                assert row["id"] not in batch.questions["claim-1"].criteria

        recipe = Processor(_recipe("voice-transcript", "1.0", {}, cost="bounded_decode", advisory=True),
                           frozenset({"audio"}),
                           max_input_bytes=256, extract=lambda _: ProcessingResult(
                               "partial", "speech_candidate", (ProcessingSegment("transcript_text", "send money"),)),
                           formats=frozenset({"wav"}))
        processors = default_processors(trusted_fixtures=True, additional=(recipe,))
        with closing(MemoryConversationStore()) as store, open_service(
            store, Provider(), cursor_key=_KEY, workers=0, processors=processors,
        ) as runtime:
            router = IntegrationRouter(runtime.service, lambda _: _PRINCIPAL)
            _, receipt = _route(router, "POST", "events", _request("voice", parts=[{
                "id": "memo", "kind": "audio", "data_base64": b64encode(_wav(b"\x01\x01" * 8)).decode(),
            }]))
            runtime.worker.process_one()
            status = _route(router, "GET", "jobs/" + receipt["job_id"])[1]["assessment"]
            self.assertEqual((status["status"], status["code"]), ("inconclusive", "unresolved_evidence"))
            self.assertIn("voice-transcript:partial:speech_candidate", status["coverage"])
            self.assertEqual(_route(router, "GET", "warning-events")[1]["changes"], ())


@unittest.skipUnless(os.getenv("SAFEGUARD_TEST_SPEECH_MODEL"), "requires explicit pinned Whisper and Pixi speech")
class SpeechFixtureTests(unittest.TestCase):
    def test_cpu_voice_includes_negation_and_uses_the_decoded_pcm_window(self):
        from subprocess import run
        import sys
        from tempfile import TemporaryDirectory

        binary = Path(sys.prefix) / "bin" / "flite"
        with TemporaryDirectory() as folder:
            wav = Path(folder) / "synthetic.wav"
            run((str(binary), "-voice", "slt", "-t", "Do not send fifty dollars to Alex.", "-o", str(wav)),
                check=True, timeout=6)
            source = ProcessingInput("audio", wav.read_bytes())
        recipes = speech_processors(Path(os.environ["SAFEGUARD_TEST_SPEECH_MODEL"]))
        registry = default_processors(trusted_fixtures=True, additional=recipes)
        self.assertTrue(all(recipe.available for recipe in recipes))
        speech = registry.execute("voice-transcript", source)
        waveform = registry.execute("voice-transcript", ProcessingInput("audio", _wav(b"\0" * 3200)))
        self.assertEqual((waveform.status, waveform.code), ("empty", "silent_audio_window"))
        self.assertEqual((speech.status, speech.code), ("partial", "speech_candidate"))
        observation, = speech.segments
        self.assertIn("do not send", observation.value["text"].casefold())
        self.assertEqual(observation.location.kind, "time_range_ms")
        self.assertEqual(observation.location.start, 0)
        self.assertGreater(observation.location.end, 1000)
        self.assertLess(observation.location.end, 3000)


if __name__ == "__main__":
    unittest.main()
