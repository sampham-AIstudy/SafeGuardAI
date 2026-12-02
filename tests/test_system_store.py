"""Shared observable store contract and interruption checks on authored fixtures."""

from dataclasses import replace
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from safeguard.domain import (
    Assessment, Claim, EvidenceRecord, EvidenceRef, Event, NoticeProposal, Part, Scope, StoreError,
)
from safeguard.storage.conversations import MemoryConversationStore, SQLiteConversationStore, _scope_key


A = Scope("tenant", "source", "account", "room")
B = replace(A, tenant="other")
CLEAR = Assessment("evaluated", "no_supported_risk")


def message(event="ev1", mid="m1", rev=1, text="invoice INV-104"):
    return Event(event, "upsert", mid, rev, "sender", parts=(Part("body", "text", text),))


def claim(mid="m1", code="destination"):
    return Claim(code, "sender", "INV-104", (EvidenceRef(mid, 1, "body", "span:0-7"),))


class StoreContract:
    def fresh(self, **options):
        if self.backend is SQLiteConversationStore:
            folder = self.enterContext(TemporaryDirectory())
            store = self.backend(folder, **options)
        else:
            store = self.backend(**options)
        self.addCleanup(store.close)
        return store

    def error(self, code, function, *args, **kwargs):
        with self.assertRaises(StoreError) as caught:
            function(*args, **kwargs)
        self.assertEqual(caught.exception.code, code)

    def test_alias_conflict_retry_during_overload_and_after_erase(self):
        store = self.fresh(max_pending=1)
        event = message()
        original = store.admit(A, event)
        alternate = replace(event, id="alias")
        self.assertEqual(store.admit(A, alternate), original)
        self.error("conflict", store.admit, A, message(event="alias", text="other"))
        self.error("backpressure", store.admit, B, event)
        self.assertEqual(store.watermarks(B), (0, 0, 0))
        store.admit(A, Event("delete", "delete", "m1", 2))
        self.assertEqual(store.admit(A, alternate), original)
        self.assertEqual(store.admit(A, event), original)
        self.error("stale_revision", store.admit, A, message("restore", rev=3))
        self.assertEqual(store.job_status(A, original.job_id).state, "superseded")

    def test_resolution_selects_slot_as_of_boundary(self):
        store = self.fresh()
        pending = Part("slot", "file", media_type="text/plain", availability="pending")
        parent = replace(message(), parts=(pending,))
        action = Event("resolve", "resolve", "m1", 1, parts=(replace(pending, body=b"complete", availability="available"),))
        self.error("missing_parent", store.admit, A, action)
        store.admit(A, parent)
        first = store.claim_next()
        resolved = store.admit(A, action)
        self.assertEqual(store.admit(A, replace(action, id="resolve2")), resolved)
        wrong = replace(action, id="changed", parts=(replace(action.parts[0], body=b"different"),))
        self.error("conflict", store.admit, A, wrong)
        self.assertEqual(store.view(first, recent=1)[0].parts, (pending,))
        reference = EvidenceRecord(EvidenceRef("m1", 1, "slot"), "reader", "v1", "abc", "detail")
        result = Assessment("evaluated", "available", evidence=(reference,))
        self.assertFalse(store.finish(first, result))
        self.assertTrue(store.finish(first, CLEAR))
        second = store.claim_next()
        self.assertEqual(store.view(second, recent=0)[0].parts, action.parts)
        self.assertTrue(store.finish(second, result))
        self.assertEqual(store.job_status(A, second.id).assessment.evidence, (reference,))
        store.admit(A, message("edit", rev=2, text="revised"))
        self.assertIsNone(store.job_status(A, second.id).assessment)
        self.error("stale_revision", store.admit, A, replace(action, id="stale"))
        self.assertEqual(store.admit(A, action), resolved)

    def test_cross_scope_running_boundaries_and_forged_job(self):
        store = self.fresh()
        first = store.admit(A, message())
        second = store.admit(A, message("next", "m2", text="later"))
        other = store.admit(B, message(text="private"))
        job = store.claim_next()
        self.assertEqual(job.id, first.job_id)
        self.assertEqual([m.message_id for m in store.view(job, recent=16)], ["m1"])
        forged = replace(job, scope=B)
        self.error("fenced", store.view, forged, recent=1)
        self.assertFalse(store.finish(forged, CLEAR))
        self.assertIsNone(store.job_status(B, first.job_id))
        concurrent = store.claim_next()
        self.assertEqual(concurrent.id, other.job_id)
        self.assertIsNone(store.claim_next())
        self.assertTrue(store.finish(concurrent, CLEAR))
        self.assertTrue(store.finish(job, CLEAR))
        self.assertEqual(store.watermarks(A), (2, 1, 1))
        job = store.claim_next()
        self.assertEqual(job.id, second.job_id)
        self.assertTrue(store.expire(job))
        self.assertFalse(store.finish(job, CLEAR))
        self.assertEqual(store.watermarks(A), (2, 2, 1))

    def test_lookup_selects_older_matching_scope_and_trigger(self):
        store = self.fresh()
        for i in range(9):
            event = message(f"e{i}", f"s{i}", text="find MÃ-104" if i in (1, 4) else "other")
            store.admit(A, event)
            job = store.claim_next()
            if i < 8:
                self.assertTrue(store.finish(job, CLEAR))
        ref = EvidenceRef("s2", 1, "body")
        view = store.view(job, recent=1, matches=1, terms=("MÃ-104",), anchors=(ref,))
        self.assertEqual([m.message_id for m in view], ["s2", "s4", "s8"])
        self.assertEqual([m.message_id for m in store.view(job, recent=0, terms=("absent",), matches=1)], ["s8"])

    def test_view_bytes_prioritize_trigger_and_fresh_query_restores_original(self):
        store = self.fresh(max_view_blob_bytes=6)
        for i in range(2):
            event = replace(message(f"ev{i}", f"m{i}"), parts=(Part("slot", "file", bytes([i]) * 4),))
            store.admit(A, event)
            job = store.claim_next()
            if i == 0:
                self.assertEqual(store.view(job, recent=1)[0].parts[0].body, bytes(4))
                self.assertTrue(store.finish(job, CLEAR))
        prior, trigger = store.view(job, recent=2)
        self.assertEqual((prior.parts[0].availability, prior.parts[0].body), ("unavailable", None))
        self.assertEqual(trigger.parts[0].body, bytes([1]) * 4)

    def test_view_rejects_corrupt_original_blob(self):
        store = self.fresh()
        parts = (Part("slot", "file", b"original"),)
        receipt = store.admit(A, replace(message(), parts=parts))
        job = store.claim_next()
        self.assertEqual(store.view(job, recent=1)[0].parts, parts)
        key = (_scope_key(A), "blob", "slot", receipt.position)
        for corrupt in (b"modified", b"short", "original", None):
            with self.subTest(corrupt=corrupt):
                store._index.put(key, corrupt)
                self.error("storage_integrity_failed", store.view, job, recent=1)

    def test_unknown_delete_fences_pending_work_and_refuses_old_create(self):
        store = self.fresh(max_pending=1)
        receipt = store.admit(A, message())
        old = store.claim_next()
        deletion = store.admit(A, Event("gone", "delete", "missing", 4))
        self.assertFalse(store.finish(old, CLEAR))
        self.assertEqual(store.job_status(A, receipt.job_id).state, "superseded")
        self.error("stale_revision", store.admit, A, message("late", "missing", 1))
        self.assertEqual(store.claim_next().id, deletion.job_id)

    def test_notice_fences_history_masking_snapshot_and_monotonic_ack(self):
        store = self.fresh()
        store.admit(A, message())
        self.assertTrue(store.finish(store.claim_next(), CLEAR))
        store.admit(A, message("ev2", "m2"))
        job = store.claim_next()
        first, second = claim(), claim("m2", "separate_reason")
        publication = NoticeProposal(0, "created", "notice", (first, second), "check_payment")
        result = Assessment("evaluated", "risk", (first, second))
        self.assertFalse(store.finish(job, result, replace(publication, expected_version=7)))
        self.assertTrue(store.finish(job, result, publication))
        delivered = store.feed(A, "one", 0, limit=1)
        self.assertEqual((delivered.next_position, delivered.changes[0].version), (1, 1))
        self.error("invalid_cursor", store.ack, A, "two", 1)
        self.error("invalid_cursor", store.feed, A, "two", 1)
        self.error("invalid_cursor", store.ack, B, "one", 1)
        store.admit(A, Event("del1", "delete", "m1", 2))
        self.assertEqual(store.active(A).claims, (second,))
        masked = store.feed(A, "one", 0, limit=1).changes[0]
        self.assertEqual((masked.claims, masked.reason), ((second,), "source_invalidated"))
        self.assertIsNone(store.job_status(A, job.id).assessment)
        store.trim_feed(A, 2)
        page = store.feed(A, "one", 1)
        self.assertTrue(page.reset)
        self.assertEqual((page.active[0].version, page.next_position), (2, 2))
        store.admit(A, Event("del2", "delete", "m2", 2))
        correction = store.feed(A, "one", page.next_position, limit=1)
        self.assertEqual([(c.action, c.version, c.position) for c in correction.changes], [("retracted", 3, 3)])
        self.assertTrue(store.finish(store.claim_next(), CLEAR))
        self.assertEqual(store.feed(A, "one", 2), correction)
        self.assertEqual(store.ack(A, "one", 3), 3)
        self.assertEqual(store.ack(A, "one", 1), 3)
        store.trim_feed(A, 3)
        empty = store.feed(A, "new", 0)
        self.assertEqual((empty.reset, empty.active, empty.next_position), (True, (), 3))
        store.admit(A, message("later", "m3"))
        job = store.claim_next()
        renewed = claim("m3")
        self.assertFalse(store.finish(job, CLEAR, replace(publication, claims=(renewed,))))
        self.assertTrue(store.finish(job, CLEAR, replace(publication, notice_id="new", claims=(renewed,))))
        self.assertEqual(store.active(A).version, 1)

    def test_withdrawal_orderings_and_unrelated_edit_fence(self):
        store = self.fresh()
        receipt = store.admit(A, message())
        job = store.claim_next()
        proposal = NoticeProposal(0, "created", "notice", (claim(),), "reason")
        self.assertTrue(store.finish(job, Assessment("evaluated", "risk", (claim(),)), proposal))
        store.admit(A, message("waiting", "waiting"))
        job = store.claim_next()
        self.assertEqual(store.reserve_dispatch(job), 1)
        store.withdraw(A, egress_only=True)
        self.error("forbidden", store.reserve_dispatch, job)
        self.assertEqual(store.view(job, recent=1)[0].message_id, "waiting")
        self.assertFalse(store.finish(job, Assessment("evaluated", "late_provider_result", (claim(),))))
        self.assertTrue(store.finish(job, Assessment("unavailable", "publication_fenced")))
        store.admit(A, message("fresh", "m2"))
        work = store.claim_next()
        store.admit(A, message("edit", "m2", 2))
        self.assertEqual(store.active(A).version, 1)
        self.assertFalse(store.finish(work, CLEAR))
        self.error("fenced", store.reserve_dispatch, work)
        latest = store.claim_next()
        store.withdraw(A)
        self.error("fenced", store.view, latest, recent=1)
        self.assertIsNone(store.active(A))
        self.assertIsNone(store.job_status(A, receipt.job_id).assessment)
        changes = store.feed(A, "local", 0).changes
        self.assertEqual([(change.action, change.claims) for change in changes], [("created", ()), ("retracted", ())])
        self.error("forbidden", store.admit, A, message("new"))
        store.admit(B, message())
        self.assertEqual(store.reserve_dispatch(store.claim_next()), 1)

    def test_atomic_boundaries_when_reply_or_transaction_fails(self):
        failures = set()
        def fault(stage):
            if stage in failures:
                failures.remove(stage)
                raise OSError("synthetic failure")
        store = self.fresh(fault=fault)
        event = replace(message(), parts=(Part("file", "file", b"authored"),))
        failures.add("before_admit_commit")
        with self.assertRaises(OSError):
            store.admit(A, event)
        self.assertEqual(store.watermarks(A), (0, 0, 0))
        self.assertIsNone(store.claim_next())
        failures.add("after_admit_commit")
        with self.assertRaises(OSError):
            store.admit(A, event)
        receipt = store.admit(A, event)
        job = store.claim_next()
        self.assertEqual((job.id, store.view(job, recent=1)[0].parts), (receipt.job_id, event.parts))
        evidence = Claim("risk", "sender", "object", (EvidenceRef("m1", 1, "file"),))
        result = Assessment("evaluated", "risk", (evidence,))
        proposal = NoticeProposal(0, "created", "notice", (evidence,), "review")
        failures.add("before_finish_commit")
        with self.assertRaises(OSError):
            store.finish(job, result, proposal)
        self.assertEqual(store.job_status(A, job.id).state, "running")
        self.assertIsNone(store.active(A))
        self.assertEqual(store.feed(A, "test", 0).next_position, 0)
        failures.add("after_finish_commit")
        with self.assertRaises(OSError):
            store.finish(job, result, proposal)
        self.assertEqual(store.job_status(A, job.id).assessment, result)
        self.assertFalse(store.finish(job, result, proposal))
        self.assertEqual(store.feed(A, "test", 0).next_position, 1)


class TestMemoryStore(StoreContract, unittest.TestCase):
    backend = MemoryConversationStore


class TestSQLiteStore(StoreContract, unittest.TestCase):
    backend = SQLiteConversationStore

    def test_owner_exclusion_and_recovery_with_durable_dispatch_budget(self):
        with TemporaryDirectory() as directory:
            store = SQLiteConversationStore(directory)
            self.addCleanup(store.close)
            self.error("storage_busy", SQLiteConversationStore, directory)
            original = store.admit(A, message())
            alias = store.admit(A, message("alias"))
            before = store.claim_next()
            self.assertEqual(store.reserve_dispatch(before), 1)
            store.close()
            new = SQLiteConversationStore(directory)
            self.addCleanup(new.close)
            after = new.claim_next()
            self.assertEqual((after.id, after.position, after.attempt), (before.id, before.position, 2))
            self.error("fenced", new.reserve_dispatch, before)
            self.assertFalse(new.finish(before, CLEAR))
            self.assertEqual(new.reserve_dispatch(after), 2)
            self.error("dispatch_limit", new.reserve_dispatch, after)
            self.assertTrue(new.finish(after, CLEAR))
            self.assertEqual(new.admit(A, message("alias")), alias)
            self.assertEqual(new.job_status(A, original.job_id).assessment, CLEAR)

    def test_database_page_limit_leaves_retryable_event_identity(self):
        with TemporaryDirectory() as directory:
            store = SQLiteConversationStore(directory, max_database_bytes=64 * 1024)
            self.addCleanup(store.close)
            large = replace(message(), parts=(Part("file", "file", b"x" * (96 * 1024)),))
            self.error("storage_failed", store.admit, A, large)
            self.assertEqual(store.watermarks(A), (0, 0, 0))
            self.assertIsNone(store.claim_next())
            small = replace(large, parts=(Part("file", "file", b"ok"),))
            receipt = store.admit(A, small)
            self.assertEqual(receipt.position, 1)
            self.assertEqual(store.view(store.claim_next(), recent=1)[0].parts, small.parts)

    def test_interrupted_final_attempt_settles_and_unblocks_successor(self):
        with TemporaryDirectory() as directory:
            store = SQLiteConversationStore(directory, max_attempts=1)
            one = store.admit(A, message())
            two = store.admit(A, message("e2", "m2"))
            self.assertEqual(store.claim_next().id, one.job_id)
            store.close()
            new = SQLiteConversationStore(directory, max_attempts=1)
            self.addCleanup(new.close)
            previous = new.job_status(A, one.job_id)
            self.assertEqual((previous.state, previous.assessment.code), ("unavailable", "attempts_exhausted"))
            self.assertEqual(new.watermarks(A), (2, 1, 0))
            self.assertEqual(new.claim_next().id, two.job_id)

    def test_process_death_at_admission_and_publication_commits(self):
        fixture = """
import os, sys
from safeguard.domain import *
from safeguard.storage.conversations import SQLiteConversationStore
folder, crash = sys.argv[1:]
def fault(stage):
    if stage == crash:
        os._exit(71)
store = SQLiteConversationStore(folder, fault=fault)
scope = Scope('tenant','source','account','room')
event = Event('evt','upsert','m',1,'sender',parts=(Part('asset','file',b'fixture'),))
store.admit(scope,event)
job = store.claim_next()
claim = Claim('risk','sender','o',(EvidenceRef('m',1,'asset'),))
store.finish(job,Assessment('evaluated','risk',(claim,)),NoticeProposal(0,'created','n',(claim,),'check'))
"""
        for phase in ("before_admit_commit", "after_admit_commit", "before_finish_commit", "after_finish_commit"):
            with self.subTest(phase=phase), TemporaryDirectory() as directory:
                environment = {"PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src")}
                child = subprocess.run([sys.executable, "-B", "-c", fixture, directory, phase],
                                       timeout=8, env=environment, capture_output=True)
                self.assertEqual(child.returncode, 71, child.stderr)
                store = SQLiteConversationStore(directory)
                try:
                    self.assertEqual(store.watermarks(A)[0], int(phase != "before_admit_commit"))
                    event = Event("evt", "upsert", "m", 1, "sender", parts=(Part("asset", "file", b"fixture"),))
                    receipt = store.admit(A, event)
                    if phase == "after_finish_commit":
                        self.assertIsNone(store.claim_next())
                        self.assertEqual(store.active(A).claims[0].code, "risk")
                        self.assertEqual(store.job_status(A, receipt.job_id).state, "completed")
                        self.assertEqual(len(store.feed(A, "test", 0).changes), 1)
                    else:
                        job = store.claim_next()
                        self.assertEqual(store.view(job, recent=1)[0].parts, event.parts)
                        self.assertIsNone(store.active(A))
                        self.assertEqual(store.feed(A, "test", 0).changes, ())
                        self.assertEqual(store.job_status(A, receipt.job_id).state, "running")
                finally:
                    store.close()
