"""Read-only migration of authored legacy stores through the SQLite service boundary."""

import asyncio
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from safeguard.adapters.demo import create_demo_adapter
from safeguard.demo import demo_limits
from safeguard.domain import Event, Part, Scope, StoreError
from safeguard.ingress import AccessContext
from safeguard.memory.original_assets import AssetKey
from safeguard.runtime import open_agent_runtime
from safeguard.service.migration import MigrationError, migrate_legacy
from safeguard.storage.conversations import SQLiteConversationStore
from safeguard.warning import WarningPolicy
from test_agent_controller import SETTINGS, ScriptedClient
from test_warning import assessment


TENANT = "migration-tenant"
ACCOUNT = "workshop-owner"
ROOM = "workshop"
SECOND_ROOM = "newsroom"
SCOPE = Scope(TENANT, "demo", ACCOUNT, ROOM)
ACCESS = AccessContext(ACCOUNT, frozenset({ROOM, SECOND_ROOM}))
ORIGINAL = b"\x00\xc3\xa9\xff\nworkshop archive\r\n"
NOW = datetime(2026, 1, 3, tzinfo=timezone.utc)
IDENT = "file-1"


def fingerprint(root):
    return {str(path.relative_to(root)): (path.stat().st_mtime_ns, sha256(path.read_bytes()).hexdigest())
            for path in root.rglob("*") if path.is_file()}


class SystemMigrationTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.source = self.root / "legacy"
        self.source.mkdir(mode=0o700)
        self.target = self.root / "target"
        self.adapter = create_demo_adapter(clock=lambda: NOW)
        self.client = ScriptedClient([assessment("scam", 2)])

    def runtime(self):
        return open_agent_runtime(root=self.source, adapter=self.adapter, limits=demo_limits(),
                                  client=self.client, settings=SETTINGS, input_fit=lambda *_: True, reader=None)

    def record(self, runtime, message_id, *, room=ROOM, actor="contact", part=None,
               sent_at="2026-01-02T00:00:00Z"):
        native = dict(thread=room, id=message_id, author=actor, sent_at=sent_at)
        if part is None:
            native["body"] = "Please bring a notebook."
        else:
            native["content_parts"] = [{"kind": "text", "text": "Workshop archive attached."},
                                       {"kind": "file", "asset_id": part}]
            native["assets"] = [{"asset_id": part, "filename": "archive.bin",
                                 "declared_size_bytes": len(ORIGINAL), "declared_media_type": "application/octet-stream"}]
        message = self.adapter.receive(native, account_id=ACCOUNT, conversation_id=room)
        return runtime.intake.record(message, ACCESS)

    def import_fixture(self):
        with self.runtime() as runtime:
            self.record(runtime, "z-first")
            self.record(runtime, "between", room=SECOND_ROOM)
            key = AssetKey("demo", ACCOUNT, ROOM, "a-second", IDENT)
            source_receipt = runtime.originals.put(ACCESS, key, io.BytesIO(ORIGINAL))
            latter = self.record(runtime, "a-second", part=IDENT, sent_at="2025-12-31T23:59:59Z")
            model_result = asyncio.run(runtime.detection.run(latter))
            decision = WarningPolicy(runtime.memory, warn_on_scam=True).apply(latter, model_result)
            self.assertEqual(decision.action, "warn")
            self.record(runtime, "outgoing", actor="You")
            orphan_key = AssetKey("demo", ACCOUNT, ROOM, "orphan-message", "document")
            runtime.originals.put(ACCESS, orphan_key, io.BytesIO(b"Unmatched catalog entry."))
        orphan = self.source / "originals" / ("e" * 32)
        orphan.touch(mode=0o600)
        orphan.write_bytes(b"Unmatched generated file.")
        return source_receipt

    def test_dry_run_apply_and_repeat_preserve_source_order_and_exact_bytes(self):
        original = self.import_fixture()
        before = fingerprint(self.source)
        ordinary = migrate_legacy(self.source, tenant=TENANT)
        self.assertEqual(ordinary["observations"][3]["direction"], "incoming")
        report = migrate_legacy(self.source, tenant=TENANT, partner_demo=True)
        self.assertEqual(report["status"], "dry_run")
        self.assertEqual(report["source_before"], report["source_after"])
        self.assertFalse(self.target.exists())
        mapping = report["observations"]
        self.assertEqual([(row["message_id"], row["source_sequence"], row["target_position"]) for row in mapping],
                         [("z-first", 1, 1), ("between", 2, 1), ("a-second", 3, 2), ("outgoing", 4, 3)])
        uri = (self.source / "memory" / "metadata.sqlite").as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            source_digests = [sha256(raw).hexdigest() for (raw,) in db.execute(
                "SELECT payload FROM observations ORDER BY seq")]
        self.assertEqual([row["legacy_observation_sha256"] for row in mapping], source_digests)
        self.assertEqual(mapping[2]["originals"][0]["sha256"], original.sha256)
        self.assertEqual(mapping[3]["direction"], "outgoing")
        self.assertEqual([(row["namespace"], row["disposition"]) for row in report["historical"]],
                         [("analysis", "historical_source_only"), ("warnings", "historical_source_only")])
        self.assertEqual(len(report["orphans_retained_at_source"]), 2)
        self.assertIn("catalog_key", report["orphans_retained_at_source"][0])
        self.assertNotIn("catalog_key", report["orphans_retained_at_source"][1])
        self.assertEqual(fingerprint(self.source), before)

        applied = migrate_legacy(self.source, tenant=TENANT, target=self.target, partner_demo=True)
        self.assertEqual(applied, dict(report, status="applied"))
        target_before = fingerprint(self.target)
        self.assertEqual(migrate_legacy(self.source, tenant=TENANT, target=self.target, partner_demo=True),
                         dict(report, status="already_applied"))
        self.assertEqual(fingerprint(self.target), target_before)
        self.assertEqual(fingerprint(self.source), before)
        self.assertEqual(len(self.client.requests), 1)

        with closing(SQLiteConversationStore(self.target)) as store:
            self.assertEqual(store.watermarks(SCOPE), (3, 3, 0))
            self.assertIsNone(store.claim_next())
            self.assertIsNone(store.active(SCOPE))
            self.assertEqual(store.feed(SCOPE, "migration-consumer", 0).changes, ())
            replay = Event(mapping[0]["event_id"], "upsert", "z-first", 1, "contact", parts=(
                Part("legacy-text-0", "text", "Please bring a notebook."),), occurred_at="2026-01-02T00:00:00Z")
            receipt = store.admit(SCOPE, replay)
            self.assertEqual((receipt.disposition, receipt.position, receipt.job_id), ("imported", 1, None))
            self.assertIsNone(store.claim_next())
            trigger = Event("fresh-event", "upsert", "fresh-message", 1, "host")
            store.admit(SCOPE, trigger)
            job = store.claim_next()
            view = store.view(job, recent=4)
            self.assertEqual([(row.message_id, row.position) for row in view],
                             [("z-first", 1), ("a-second", 2), ("outgoing", 3), ("fresh-message", 4)])
            self.assertEqual(view[1].parts[1].body, ORIGINAL)
            self.assertEqual(sha256(view[1].parts[1].body).hexdigest(), original.sha256)
            self.assertEqual(view[2].direction, "outgoing")
            with self.assertRaisesRegex(StoreError, "^forbidden$"):
                store.reserve_dispatch(job)
        self.assertEqual(fingerprint(self.source), before)

    def test_missing_reference_and_catalog_file_fail_before_creating_target(self):
        with self.runtime() as runtime:
            self.record(runtime, "missing", part=IDENT)
        before = fingerprint(self.source)
        with self.assertRaisesRegex(MigrationError, "^legacy_original_reference_missing$"):
            migrate_legacy(self.source, tenant=TENANT, target=self.target)
        self.assertFalse(self.target.exists())
        self.assertEqual(fingerprint(self.source), before)

        with closing(sqlite3.connect(self.source / "originals" / "metadata.sqlite")) as db, db:
            db.execute("INSERT INTO originals VALUES (?,?,?,?,?,?,?,?)", (
                "demo", ACCOUNT, ROOM, "missing", IDENT, "1" * 32, len(ORIGINAL), sha256(ORIGINAL).hexdigest()))
        before = fingerprint(self.source)
        with self.assertRaisesRegex(MigrationError, "^legacy_original_file_missing$"):
            migrate_legacy(self.source, tenant=TENANT, target=self.target)
        self.assertFalse(self.target.exists())
        self.assertEqual(fingerprint(self.source), before)

    def test_digest_conflict_fails_without_source_mutation(self):
        with self.runtime() as runtime:
            key = AssetKey("demo", ACCOUNT, ROOM, "archive", IDENT)
            runtime.originals.put(ACCESS, key, io.BytesIO(ORIGINAL))
            self.record(runtime, "archive", part=IDENT)
        with closing(sqlite3.connect(self.source / "originals" / "metadata.sqlite")) as db, db:
            db.execute("UPDATE originals SET sha256=?", ("0" * 64,))
        before = fingerprint(self.source)
        with self.assertRaisesRegex(MigrationError, "^legacy_original_digest_mismatch$"):
            migrate_legacy(self.source, tenant=TENANT, target=self.target)
        self.assertFalse(self.target.exists())
        self.assertEqual(fingerprint(self.source), before)

    def test_rejects_busy_source_and_dirty_source_and_overlapping_target(self):
        with self.runtime() as runtime:
            self.record(runtime, "first")
            with self.assertRaisesRegex(MigrationError, "^migration_storage_busy$"):
                migrate_legacy(self.source, tenant=TENANT, target=self.target)
        with self.assertRaisesRegex(MigrationError, "^migration_target_overlaps_source$"):
            migrate_legacy(self.source, tenant=TENANT, target=self.source / "new")
        (self.source / "memory" / "metadata.sqlite-wal").touch(mode=0o600)
        before = fingerprint(self.source)
        with self.assertRaisesRegex(MigrationError, "^migration_dirty_database$"):
            migrate_legacy(self.source, tenant=TENANT, target=self.target)
        self.assertFalse(self.target.exists())
        self.assertEqual(fingerprint(self.source), before)

    def test_applies_from_read_only_source_files_and_directories(self):
        with self.runtime() as runtime:
            self.record(runtime, "first")
        paths = list(self.source.rglob("*")) + [self.source]
        original_modes = {path: path.stat().st_mode & 0o777 for path in paths}
        for path in paths:
            path.chmod(0o500 if path.is_dir() else 0o400)
        try:
            before = fingerprint(self.source)
            report = migrate_legacy(self.source, tenant=TENANT, target=self.target)
            self.assertEqual(report["status"], "applied")
            self.assertEqual(fingerprint(self.source), before)
        finally:
            for path in reversed(paths):
                path.chmod(original_modes[path])

    def test_unrelated_and_nonidentical_targets_are_never_written(self):
        with self.runtime() as runtime:
            self.record(runtime, "first")
        with closing(SQLiteConversationStore(self.target)) as store:
            store.admit(SCOPE, Event("other-event", "upsert", "other-message", 1, "host"))
        before = fingerprint(self.target)
        with self.assertRaisesRegex(MigrationError, "^migration_target_conflict$"):
            migrate_legacy(self.source, tenant=TENANT, target=self.target)
        self.assertEqual(fingerprint(self.target), before)

        separate = self.root / "previous-import"
        migrate_legacy(self.source, tenant=TENANT, target=separate)
        before = fingerprint(separate)
        with self.assertRaisesRegex(MigrationError, "^migration_target_conflict$"):
            migrate_legacy(self.source, tenant="different-tenant", target=separate)
        self.assertEqual(fingerprint(separate), before)

    def test_duplicate_legacy_message_fails_without_a_target(self):
        with self.runtime() as runtime:
            self.record(runtime, "same")
            self.record(runtime, "same")
        with self.assertRaisesRegex(MigrationError, "^duplicate_legacy_message$"):
            migrate_legacy(self.source, tenant=TENANT, target=self.target)
        self.assertFalse(self.target.exists())

    def test_fault_before_commit_rolls_back_observations_and_import_receipt(self):
        with self.runtime() as runtime:
            self.record(runtime, "first")

        def fault(phase):
            if phase == "before_import_commit":
                raise StoreError("fixture_import_fault")

        before = fingerprint(self.source)
        with patch("safeguard.service.migration.SQLiteConversationStore",
                   side_effect=lambda path: SQLiteConversationStore(path, fault=fault)):
            with self.assertRaisesRegex(MigrationError, "^fixture_import_fault$"):
                migrate_legacy(self.source, tenant=TENANT, target=self.target)
        with closing(SQLiteConversationStore(self.target)) as store:
            self.assertEqual(store.watermarks(SCOPE), (0, 0, 0))
            self.assertIsNone(store.claim_next())
        with self.assertRaisesRegex(MigrationError, "^migration_target_conflict$"):
            migrate_legacy(self.source, tenant=TENANT, target=self.target)
        self.assertEqual(fingerprint(self.source), before)

    def test_cli_routes_dry_run_and_explicit_apply(self):
        with self.runtime() as runtime:
            self.record(runtime, "first")
        source = Path(__file__).resolve().parents[1] / "src"
        command = [sys.executable, "-B", "-m", "safeguard.service.migration",
                   "--source", str(self.source), "--tenant", TENANT]
        env = dict(os.environ, PYTHONPATH=str(source))
        result = subprocess.run(command, env=env, timeout=5, check=True, capture_output=True)
        self.assertEqual(json.loads(result.stdout)["status"], "dry_run")
        self.assertFalse(self.target.exists())
        result = subprocess.run(command + ["--apply-to", str(self.target)], env=env, timeout=5,
                                check=True, capture_output=True)
        self.assertEqual(json.loads(result.stdout)["status"], "applied")

    def test_retry_after_commit_acknowledgement_fails_reads_immutable_receipt(self):
        with self.runtime() as runtime:
            self.record(runtime, "first")

        def fault(phase):
            if phase == "after_import_commit":
                raise StoreError("fixture_import_acknowledgement_fault")

        before = fingerprint(self.source)
        with patch("safeguard.service.migration.SQLiteConversationStore",
                   side_effect=lambda path: SQLiteConversationStore(path, fault=fault)):
            with self.assertRaisesRegex(MigrationError, "^fixture_import_acknowledgement_fault$"):
                migrate_legacy(self.source, tenant=TENANT, target=self.target)
        target_before = fingerprint(self.target)
        report = migrate_legacy(self.source, tenant=TENANT, target=self.target)
        self.assertEqual(report["status"], "already_applied")
        self.assertEqual(len(report["observations"]), 1)
        self.assertEqual(fingerprint(self.target), target_before)
        self.assertEqual(fingerprint(self.source), before)
