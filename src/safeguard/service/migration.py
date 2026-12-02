"""Offline migration of one quiesced legacy demo runtime into a separate SQLite store."""

import argparse
from collections import Counter
from contextlib import contextmanager, ExitStack
from dataclasses import asdict
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import stat

from safeguard.adapters import AdapterError
from safeguard.adapters.demo import create_demo_adapter
from safeguard.domain import Event, MAX_PART_BYTES, Part, Scope, StoreError, event_digest, validate_id
from safeguard.ingress.limits import InputLimits
from safeguard.memory.original_assets import AssetKey
from safeguard.partner.rooms import DEMO_OUTGOING_LABEL
from safeguard.storage.conversations import SQLiteConversationStore


_DATABASE = "metadata.sqlite"
_LOCK = ".owner.lock"
_SIDECARS = {f"{_DATABASE}-{suffix}" for suffix in ("journal", "wal", "shm")}
_MAX_DATABASE = 16 * 1024 * 1024
_MAX_SOURCE_BYTES = 64 * 1024 * 1024
_MAX_ROWS = 1024
_OBJECT = re.compile(r"[0-9a-f]{32}")
_DIGEST = re.compile(r"[0-9a-f]{64}")
_OBSERVATION_LIMITS = InputLimits(32768, 8192, 24, 8192, 16, 8)
_DERIVED_LIMITS = InputLimits(1024 * 1024, 1024 * 1024, 32, 131072, 16, 16)
_HISTORICAL = {"analysis": "agent-scam-analysis", "warnings": "warning-decision"}


class MigrationError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


@contextmanager
def _directory(path, *, parent=None):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        info = os.fstat(fd)
        if info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise MigrationError("unsafe_migration_directory")
        yield fd
    finally:
        os.close(fd)


@contextmanager
def _file(directory, name, ceiling):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise MigrationError("unsafe_migration_file")
        if info.st_size > ceiling:
            raise MigrationError("migration_size_limit")
        yield stream, info.st_size


@contextmanager
def _locked(directory):
    with _file(directory, _LOCK, 0) as (stream, _):
        try:
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise MigrationError("migration_storage_busy") from None
        yield


def _fingerprint(directory, *, originals=False):
    files = {}
    total = 0
    with os.scandir(directory) as entries:
        for entry in entries:
            name = entry.name
            if name in (_LOCK, _DATABASE):
                ceiling = 0 if name == _LOCK else _MAX_DATABASE
            elif originals and _OBJECT.fullmatch(name):
                ceiling = MAX_PART_BYTES
            elif name in _SIDECARS:
                raise MigrationError("migration_dirty_database")
            else:
                raise MigrationError("unexpected_migration_entry")
            with _file(directory, name, ceiling) as (stream, size):
                total += size
                if total > _MAX_SOURCE_BYTES or len(files) >= _MAX_ROWS:
                    raise MigrationError("migration_size_limit")
                data = stream.read(size + 1)
                if len(data) != size:
                    raise MigrationError("migration_source_changed")
                files[name] = [size, sha256(data).hexdigest()]
    if not {_LOCK, _DATABASE} <= files.keys():
        raise MigrationError("incomplete_migration_store")
    return files


@contextmanager
def _database(directory, kind, tables):
    uri = f"file:/proc/self/fd/{directory}/{_DATABASE}?mode=ro"
    with _file(directory, _DATABASE, _MAX_DATABASE if kind != "conversation-service-v1" else 128 * 1024 * 1024):
        db = sqlite3.connect(uri, uri=True, timeout=0.1)
        try:
            db.execute("PRAGMA query_only=ON")
            db.execute("PRAGMA trusted_schema=OFF")
            if db.execute("PRAGMA journal_mode").fetchone() != ("delete",):
                raise MigrationError("migration_dirty_database")
            schema = set(db.execute("SELECT type, name FROM sqlite_schema WHERE name NOT GLOB 'sqlite_*'"))
            if schema != {("table", name) for name in {*tables, "storage_identity"}}:
                raise MigrationError("unsupported_migration_schema")
            identity = db.execute("SELECT kind,version,store_id FROM storage_identity LIMIT 2").fetchall()
            if (len(identity) != 1 or identity[0][:2] != (kind, 1) or type(identity[0][2]) is not str
                    or not _OBJECT.fullmatch(identity[0][2])):
                raise MigrationError("unsupported_migration_schema")
            if db.execute("PRAGMA quick_check(1)").fetchone() != ("ok",):
                raise MigrationError("migration_database_integrity_failed")
            yield db, identity[0][2]
        finally:
            db.close()


def _rows(db, table, ceiling):
    for expected, (seq, raw) in enumerate(db.execute(
            f"SELECT seq, CASE WHEN length(payload) <= ? THEN payload END FROM {table} ORDER BY seq", (ceiling,)), 1):
        if expected > _MAX_ROWS or seq != expected or type(raw) is not bytes:
            raise MigrationError("invalid_legacy_sequence")
        yield seq, raw


def _catalog(db, files):
    catalog = {}
    names = set()
    for *fields, name, size, digest in db.execute(
            "SELECT source,account,conversation,message,asset,object_name,size,sha256 FROM originals"):
        key = AssetKey(*fields)
        if (type(name) is not str or not _OBJECT.fullmatch(name) or name in names or key in catalog
                or type(size) is not int or type(digest) is not str or not _DIGEST.fullmatch(digest)):
            raise MigrationError("invalid_legacy_catalog")
        if name not in files:
            raise MigrationError("legacy_original_file_missing")
        if files[name] != [size, digest]:
            raise MigrationError("legacy_original_digest_mismatch")
        names.add(name)
        catalog[key] = (name, size, digest)
    return catalog, names


def _message_parts(message, directory, catalog, used):
    parts, originals = [], []
    descriptors = {item["asset_id"]: item for item in message["assets"]}
    occupied = set(descriptors)
    for index, part in enumerate(message["content_parts"]):
        kind = part["kind"]
        if kind == "text":
            ident = f"legacy-text-{index}"
            while ident in occupied:
                ident += "-"
            parts.append(Part(ident, kind, part["text"]))
            continue
        ident = part["asset_id"]
        key = AssetKey.from_message(message, ident)
        if key in used:
            raise MigrationError("duplicate_legacy_part")
        if key not in catalog:
            raise MigrationError("legacy_original_reference_missing")
        name, size, digest = catalog[key]
        with _file(directory, name, MAX_PART_BYTES) as (stream, _):
            body = stream.read(size + 1)
        if len(body) != size or sha256(body).hexdigest() != digest:
            raise MigrationError("legacy_original_digest_mismatch")
        descriptor = descriptors[ident]
        if descriptor["declared_size_bytes"] not in (None, size):
            raise MigrationError("legacy_declared_size_mismatch")
        used.add(key)
        parts.append(Part(ident, kind, body, descriptor["declared_media_type"]))
        originals.append(dict(part_id=ident, size=size, sha256=digest, source_status=descriptor["source_status"]))
    return tuple(parts), originals


def _historical(db, store_id, positions, tenant):
    records = []
    for seq, raw in _rows(db, "derived_transactions", _DERIVED_LIMITS.max_bytes):
        doc = _DERIVED_LIMITS.decode(raw)
        _DERIVED_LIMITS.inspect(doc)
        boundary = doc["boundary"]
        key = boundary["key"]
        scope = Scope(tenant, key["source"], key["account_id"], key["conversation_id"])
        count = boundary["observed_count"]
        if boundary["store_id"] != store_id or type(count) is not int or not 1 <= count <= positions[scope]:
            raise MigrationError("invalid_legacy_derived_boundary")
        if not doc["writes"] or type(doc["writes"]) is not list:
            raise MigrationError("invalid_legacy_derived_record")
        for write in doc["writes"]:
            namespace = write["namespace"]
            if (namespace not in _HISTORICAL or write["record_id"] != "latest"
                    or write["profile"] != {"name": _HISTORICAL[namespace], "version": "1.0"}):
                raise MigrationError("unsupported_legacy_derived_profile")
            records.append(dict(disposition="historical_source_only", namespace=namespace, profile=write["profile"],
                                source_sequence=seq, scope=asdict(scope), observed_count=count,
                                transaction_sha256=sha256(raw).hexdigest()))
    return records


def _read_observations(memory, directory, catalog, tenant, partner_demo):
    adapter = create_demo_adapter()
    used, messages, positions = set(), set(), Counter()
    observations, mapping = [], []
    for seq, raw in _rows(memory, "observations", _OBSERVATION_LIMITS.max_bytes):
        document = _OBSERVATION_LIMITS.decode(raw)
        _OBSERVATION_LIMITS.inspect(document)
        message = adapter.verify_message(document)
        scope = Scope(tenant, message["source"], message["account_id"], message["conversation_id"])
        message_id = message["message_id"]
        if (scope, message_id) in messages:
            raise MigrationError("duplicate_legacy_message")
        messages.add((scope, message_id))
        positions[scope] += 1
        parts, originals = _message_parts(message, directory, catalog, used)
        outgoing = message["is_from_observed_account"] or (partner_demo and message["sender_id"] == DEMO_OUTGOING_LABEL)
        source_digest = sha256(raw).hexdigest()
        event = Event(f"legacy-v1-{source_digest}", "upsert", message_id, 1, message["sender_id"],
                      "outgoing" if outgoing else "incoming", parts, message["sent_at"] or message["observed_at"])
        position = positions[scope]
        observations.append((scope, event, position))
        mapping.append(dict(scope=asdict(scope), message_id=message_id, source_sequence=seq,
                            target_position=position, event_id=event.id, revision=event.revision,
                            direction=event.direction, part_ids=[part.id for part in parts],
                            legacy_observation_sha256=source_digest, canonical_event_sha256=event_digest(event),
                            originals=originals))
    return observations, mapping, positions, used


def _plan(memory, originals, before, tenant, partner_demo):
    with _database(memory, "conversation-memory", {"observations", "derived_transactions"}) as (db, store_id):
        with _database(originals, "original-assets", {"originals"}) as (assets, _):
            catalog, names = _catalog(assets, before["originals"])
        observations, mapping, positions, used = _read_observations(db, originals, catalog, tenant, partner_demo)
        historical = _historical(db, store_id, positions, tenant)
    orphans = [dict(catalog_key=asdict(key), object_name=name, size=size, sha256=digest)
               for key, (name, size, digest) in catalog.items() if key not in used]
    orphans.sort(key=lambda record: record["object_name"])
    for name, (size, digest) in sorted(before["originals"].items()):
        if _OBJECT.fullmatch(name) and name not in names:
            orphans.append(dict(object_name=name, size=size, sha256=digest))
    after = {"memory": _fingerprint(memory), "originals": _fingerprint(originals, originals=True)}
    if before != after:
        raise MigrationError("migration_source_changed")
    profile = "legacy-partner-demo-v1" if partner_demo else "legacy-demo-v1"
    report = dict(profile=profile, tenant=tenant, provider_egress="disabled_for_imported_scopes",
                  source_before=before, source_after=after,
                  observations=mapping, historical=historical, orphans_retained_at_source=orphans)
    return observations, report


def _apply(target, observations, report):
    try:
        target.mkdir(mode=0o700)
    except FileExistsError:
        with _directory(target) as directory, _locked(directory):
            if set(os.listdir(directory)) != {_LOCK, _DATABASE}:
                raise MigrationError("migration_target_not_replayable")
            with _database(directory, "conversation-service-v1", {"conversation_records"}) as (db, _):
                receipt = db.execute("""SELECT value FROM conversation_records
                    WHERE scope='' AND family='legacy_import' AND subject='' AND seq=0""").fetchone()
        if not receipt or json.loads(receipt[0]) != report:
            raise MigrationError("migration_target_conflict")
        return "already_applied"
    store = SQLiteConversationStore(target)
    try:
        store.import_observations(observations, report)
    finally:
        store.close()
    return "applied"


def migrate_legacy(source, *, tenant, target=None, partner_demo=False):
    """Return a dry-run report, or apply to a new target and persist its immutable receipt.

    The caller supplies an authorized authored fixture or quiesced consistent copy.
    This profile expects one legacy demo runtime or one partner room directory.
    """
    try:
        validate_id(tenant)
        if type(partner_demo) is not bool:
            raise MigrationError("invalid_legacy_profile")
        source = Path(os.path.abspath(source))
        target = Path(os.path.abspath(target)) if target is not None else None
        if source.resolve() != source or (target is not None and target.resolve() != target):
            raise MigrationError("migration_symlink_path")
        if target is not None and (target == source or source in target.parents or target in source.parents):
            raise MigrationError("migration_target_overlaps_source")
        with ExitStack() as stack:
            root = stack.enter_context(_directory(source))
            if set(os.listdir(root)) != {"memory", "originals"}:
                raise MigrationError("unsupported_legacy_root")
            memory = stack.enter_context(_directory("memory", parent=root))
            originals = stack.enter_context(_directory("originals", parent=root))
            stack.enter_context(_locked(memory))
            stack.enter_context(_locked(originals))
            before = {"memory": _fingerprint(memory), "originals": _fingerprint(originals, originals=True)}
            observations, report = _plan(memory, originals, before, tenant, partner_demo)
            status = "dry_run" if target is None else _apply(target, observations, report)
            return dict(report, status=status)
    except MigrationError:
        raise
    except StoreError as exc:
        raise MigrationError(exc.code) from None
    except (AdapterError, KeyError, TypeError, ValueError, OverflowError, OSError, sqlite3.Error):
        raise MigrationError("invalid_migration_input_or_storage") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="Authorized fixture or quiesced copy")
    parser.add_argument("--tenant", required=True)
    parser.add_argument("--partner-demo", action="store_true", help="Use the partner demo's outgoing sender rule.")
    parser.add_argument("--apply-to", type=Path, help="Separate target directory. Omit for dry-run.")
    args = parser.parse_args()
    try:
        report = migrate_legacy(args.source, tenant=args.tenant, target=args.apply_to, partner_demo=args.partner_demo)
    except MigrationError as error:
        parser.exit(1, json.dumps({"error": error.code}) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
