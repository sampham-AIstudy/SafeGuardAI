"""Core selection and isolated per-version runs for Lab sessions.

Each selected version processes each conversation separately. A returning version
resumes its own missing suffix. A step completed after deselection is saved without reaching policy.
Reconstructed decisions never go to Chat.

New messages supply every part. New withdrawals retain evidence for every version. Historical permission events remain
ordered and enforce the original limits on both historical and current reads.
"""

import copy
import hashlib
import json
import secrets
import sqlite3
import sys
import threading
import time
import traceback
import zlib
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from simulator.lab import lab_thu
from simulator.lab.lab_thu import LABEL as TEST_LABEL, TestProcessor
from simulator.lab.session import SAFEGUARD, Refused, Session, _dumps, store_fault
from simulator.messaging import protocol
from simulator.messaging.state import PlatformState

CORE_KINDS = ("mo_hoi_thoai", "tin", "sua", "thu_hoi_tin", "quyen")
NORMAL, TEST = "thuong", "kiem_thu"
SET_ASIDE = "~"      # In a stored version code: records of that version's earlier code, kept but never read again.
MODE_LABEL = {NORMAL: "Lab thường", TEST: "Kiểm kỹ thuật · bộ thử có nhãn, không phải Core"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS lab_phien(phien TEXT PRIMARY KEY, che_do TEXT, tao_luc INTEGER);
CREATE TABLE IF NOT EXISTS core_chon(phien TEXT, so INTEGER, luc INTEGER, core TEXT, ma_yeu_cau TEXT,
    tai_moc INTEGER, ly_do TEXT, PRIMARY KEY(phien, so), UNIQUE(phien, ma_yeu_cau));
CREATE TABLE IF NOT EXISTS core_luot(phien TEXT, core TEXT, luot TEXT, dau TEXT, tao_luc INTEGER,
    da_xu_ly_den INTEGER, khoi_phuc INTEGER, PRIMARY KEY(phien, core));
CREATE TABLE IF NOT EXISTS core_buoc(phien TEXT, core TEXT, moc INTEGER, luot TEXT, lan INTEGER,
    trang_thai TEXT, che_do_xu_ly TEXT, bat_dau INTEGER, xong INTEGER, dau_vao TEXT, ket_qua TEXT,
    thieu TEXT, khac TEXT, an_sau TEXT, doc_nho TEXT, doc_tep TEXT, loi TEXT, xong_sau_bo_chon INTEGER,
    PRIMARY KEY(phien, core, moc));
CREATE TABLE IF NOT EXISTS core_nho(phien TEXT, core TEXT, khoa TEXT, gia_tri TEXT, nguon TEXT, moc INTEGER,
    PRIMARY KEY(phien, core, khoa));
CREATE TABLE IF NOT EXISTS nen_tang_quyet_dinh(phien TEXT, so INTEGER, luc INTEGER, core TEXT, moc INTEGER,
    che_do_xu_ly TEXT, quyet_dinh TEXT, ly_do TEXT, can_thiep INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(phien, so));
CREATE UNIQUE INDEX IF NOT EXISTS quyet_dinh_theo_buoc ON nen_tang_quyet_dinh(phien, core, moc);
CREATE TABLE IF NOT EXISTS nen_tang_so_cuoi(phien TEXT PRIMARY KEY, so INTEGER NOT NULL);
-- Which code each run was made by. A table of its own: older builds insert into core_luot by position.
CREATE TABLE IF NOT EXISTS lab_chuyen(phien TEXT, moc INTEGER, dau TEXT, PRIMARY KEY(phien,moc));
CREATE TABLE IF NOT EXISTS core_gan_nhat(luot TEXT PRIMARY KEY, so INTEGER);
CREATE TABLE IF NOT EXISTS core_rieng(luot TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS core_van_tay(luot TEXT PRIMARY KEY, van_tay TEXT NOT NULL);
INSERT INTO nen_tang_so_cuoi SELECT phien, MAX(so) FROM nen_tang_quyet_dinh
    WHERE typeof(so) = 'integer' GROUP BY phien     -- A damaged number never keeps the server from starting.
    ON CONFLICT(phien) DO UPDATE SET so=excluded.so WHERE excluded.so > so;
"""


@dataclass(frozen=True)
class CoreSpec:
    ma: str
    ten: str
    ban: int          # Higher is newer. Creation selects the highest available.
    loai: str         # "that" for a real Core, "thu" for a labelled test processor.
    nhan: str
    make: object      # make(dau) -> processor with step(ctx) -> dict
    van_tay: str      # source_print() of the version's code. A run made by other code starts again from mốc 1.

    def view(self) -> dict:
        return {"ma": self.ma, "ten": self.ten, "ban": self.ban, "loai": self.loai, "nhan": self.nhan,
                "kha_dung": True}


def source_print(*files) -> str:
    """Fingerprint of a version's code, taken when the Lab starts. Name every file whose change alters a result."""
    digest = hashlib.sha256()
    for file in files:
        data = Path(file).read_bytes()
        digest.update(len(data).to_bytes(8, "big") + data)
    return digest.hexdigest()


def registry(mode: str, hooks: dict | None = None) -> dict[str, CoreSpec]:
    """No real Core is available to the Lab yet. Test mode registers two labelled test processors."""
    if mode == TEST:
        def maker(ma):
            return lambda dau: TestProcessor(ma, dau)
        code = source_print(lab_thu.__file__)
        return {"thu-b": CoreSpec("thu-b", "Bộ thử B", 1, "thu", TEST_LABEL, maker("thu-b"), code),
                "thu-a": CoreSpec("thu-a", "Bộ thử A", 2, "thu", TEST_LABEL, maker("thu-a"), code)}
    if mode != NORMAL:
        raise ValueError(f"unknown Lab mode: {mode}")
    return {}


# ---- Step records ----
# A step records the whole history it was given, so a session's records grow with the square of its messages. Inputs
# and results are stored compressed. Records written before are text: nothing converts them, and masking writes one
# back in the form it found it.
def pack_record(text: str) -> bytes:
    return zlib.compress(text.encode(), 6)


def record_text(stored):
    """The JSON of a stored step input or result, in either form."""
    if not isinstance(stored, bytes):
        return stored
    try:
        return zlib.decompress(stored).decode()
    except (zlib.error, UnicodeDecodeError) as exc:     # Damage of the same kind as JSON that does not parse.
        raise ValueError(f"compressed step record cannot be read: {exc}") from None


def _written_back(value, was):
    if value is None:
        return None
    return pack_record(_dumps(value)) if isinstance(was, bytes) else _dumps(value)


# ---- Platform history and the point-in-time gate ----
def platform_events(session) -> list[dict]:
    """All committed platform events in order. Event pN is mốc N."""
    events = [e for op in session.ops if op["tick"] is not None for e in op["du_lieu"].get("nen_tang", [])]
    for number, event in enumerate(events, 1):
        if event["id"] != f"p{number}" and session.diverged is None:   # A diverged session is still shown.
            raise RuntimeError(f"platform event order broken at {event['id']}")
    return events


def _same_event(seen: dict, event: dict, sent: dict) -> bool:
    """Whether a stored step input still describes the event now at its mốc. Hidden parts, clock readings and
    file names (never given to a Core) are not compared."""
    if seen.get("loai") != event["loai"] or seen.get("hoi_thoai") != event.get("hoi_thoai"):
        return False
    if any(seen[key] != event.get(key) for key in ("thanh_vien", "bao_ve", "tin", "ban", "doc_duoc") if key in seen):
        return False
    original = sent.get(event.get("tin"), {})
    if seen.get("nguoi_gui") is not None and seen["nguoi_gui"] != original.get("nguoi_gui"):
        return False
    for key, fields in (("tra_loi", ("tin", "ban")), ("chuyen_tiep", ("tin", "ban", "tac_gia"))):
        if key in seen and seen[key] != {field: (original.get(key) or {}).get(field) for field in fields}:
            return False
    if not isinstance(seen.get("phan"), list):
        return "phan" not in seen or seen["phan"] == event.get("phan")
    stored = {part["ma"]: part for part in event.get("phan", [])}
    if [part["ma"] for part in seen["phan"]] != list(stored):
        return False
    return all("an" in part or all(stored[part["ma"]].get(k) == v for k, v in part.items() if k != "ten")
               for part in seen["phan"])


def _num(tin: str) -> int:
    return int(tin[1:]) if tin[1:].isdigit() else 0


def hidden_now(platform: PlatformState) -> dict:
    """In the Safeguard view only legacy withdrawals or denied parts make a source unavailable."""
    out = {}
    for tin, message in platform.messages.items():
        if message["thu_hoi"]:
            out[(tin, None)] = "thu_hoi"
            continue
        for code, history in message["quyen"].items():
            if history and not history[-1]["doc_duoc"]:
                out[(tin, code)] = "thu_quyen"
    return out


def _reason(hidden: dict, tin: str, code: str | None) -> str | None:
    return hidden.get((tin, None)) or hidden.get((tin, code))


def _source_reason(hidden: dict, source: str) -> str | None:
    tin, _, rest = source.partition(".")
    code = rest.partition(".")[2]
    return _reason(hidden, tin, code)


def forward_digest(event):
    # Keep S1's integrity check outside the isolated input, even for a forwarded copy.
    return hashlib.sha256(_dumps(event.get("chuyen_tiep")).encode()).hexdigest()


class Conversation:
    """Private translation at the boundary. Never pass the platform map to the processor."""

    def __init__(self, events, conv):
        self.conv = conv
        self.prefix = f"{conv}:"
        self.local = {}
        for e in events:
            if e.get("hoi_thoai") == conv and e.get("tin") and e["loai"] in CORE_KINDS:
                self.local.setdefault(e["tin"], f"m{len(self.local) + 1}")
        self.original = {v: k for k, v in self.local.items()}

    def hidden(self, hidden):
        return {(self.local[t], p): v for (t, p), v in hidden.items() if t in self.local}

    def translate(self, row):
        if "tin" in row:
            row["tin"] = self.local[row["tin"]]
        if "tra_loi" in row:
            reply = row["tra_loi"]
            reply["tin"] = self.local[reply["tin"]]
        row.pop("chuyen_tiep", None)


def gate_view(state: PlatformState, now: PlatformState, blocked: dict, conv) -> tuple[list, list, list]:
    """Return (what the processor may see at moc, missing sources with reasons, differences from that moc).

    The processor view hides every part not readable both at moc and now as thieu_nguon, without saying
    when access ended. The two other lists are for the Inspector only.
    """
    view, missing, changed = [], [], []
    for tin in sorted(state.messages, key=_num):
        message = state.messages[tin]
        if not message["ban"] or message.get("hoi_thoai") != conv:
            continue
        current = now.messages.get(tin) or {}
        if message["thu_hoi"]:
            view.append({"tin": tin, "hoi_thoai": message.get("hoi_thoai"), "thu_hoi": True,
                         "moc_thu_hoi": int(message["thu_hoi"]["id"][1:]), "giu_noi_dung": False})
            continue
        version = message["ban"][-1]
        withdrawn_now = bool(current.get("thu_hoi"))
        parts = []
        for part in version["phan"]:
            at_moc = state.allowed(tin, part["ma"])
            if at_moc and not _reason(blocked, tin, part["ma"]):
                parts.append(copy.deepcopy(part))
                continue
            parts.append({"ma": part["ma"], "loai": part["loai"], "an": "thieu_nguon"})
            reason = ("khong_co_quyen_tai_moc" if not at_moc
                      else "thu_hoi_sau_moc" if withdrawn_now else "thu_quyen_sau_moc")
            item = {"tin": tin, "ban": version["ban"], "phan": part["ma"], "loai": part["loai"], "ly_do": reason}
            missing.append(item)
            if at_moc:
                changed.append(item.copy())
        entry = {"tin": tin, "ban": version["ban"], "su_kien": version["id"], "hoi_thoai": message.get("hoi_thoai"),
                 "nguoi_gui": message["nguoi_gui"] if any("an" not in p for p in parts) else None, "phan": parts}
        if "moc_thu_hoi" in message:
            entry.update(thu_hoi=True, moc_thu_hoi=message["moc_thu_hoi"], giu_noi_dung=True)
        if "tra_loi" in message:
            entry["tra_loi"] = {"tin": message["tra_loi"].get("tin"), "ban": message["tra_loi"].get("ban")}
        view.append(entry)
        if current.get("ban") and current["ban"][-1]["ban"] != version["ban"]:
            changed.append({"tin": tin, "ban_tai_moc": version["ban"], "ban_hien_hanh": current["ban"][-1]["ban"],
                            "ly_do": "da_sua_sau_moc"})
        if withdrawn_now:
            changed.append({"tin": tin, "ly_do": "thu_hoi_sau_moc"})
    return view, missing, changed


def inspector_missing(missing: list, events: list, moc: int) -> list:
    """Refine stored gate reasons for the Inspector only, including pre-existing records."""
    denied = {(m["tin"], m["phan"]): m for m in missing if m["ly_do"] == "khong_co_quyen_tai_moc"}
    if denied:
        # Initial denials precede the message. Only a later denial revokes granted
        # access. Never use a grant or revocation beyond the viewed event.
        sent = set()
        for i in range(moc):
            event = events[i]
            if event["loai"] == "tin":
                sent.add(event["tin"])
            elif event["loai"] == "quyen" and not event["doc_duoc"] and event["tin"] in sent:
                item = denied.get((event["tin"], event["phan"]))
                if item is not None:
                    item["ly_do"] = "thu_quyen_tai_moc"
    return missing


def gate_event(event: dict, moc: int, view: list) -> dict:
    """The event at moc as delivered to the processor, with parts gated like the history view."""
    kind = event["loai"]
    out = {"id": event["id"], "moc": moc, "loai": kind, "hoi_thoai": event.get("hoi_thoai")}
    if kind == "mo_hoi_thoai":
        out.update(thanh_vien=list(event["thanh_vien"]), bao_ve=list(event["bao_ve"]))
    elif kind in ("tin", "sua"):
        entry = next((m for m in view if m["tin"] == event["tin"]), {})
        out.update({k: copy.deepcopy(entry[k]) for k in ("tin", "ban", "nguoi_gui", "phan", "tra_loi", "chuyen_tiep")
                    if k in entry})
    elif kind == "thu_hoi_tin":
        out["tin"] = event["tin"]
    elif kind == "quyen":
        out.update(tin=event["tin"], phan=event.get("phan"), doc_duoc=event["doc_duoc"])
    return out


PROCESSOR_ZONE = timezone(timedelta(hours=7))


def processor_minute(stamp: str) -> str:
    """Project only the delivered clock, leaving the original offset and precision in the session."""
    source = datetime.fromisoformat(stamp)
    try:
        local = source.astimezone(PROCESSOR_ZONE)
    except OverflowError:
        # A valid file at either calendar limit can cross year 1 or 9999 in this zone.
        limit = datetime.min if source.year == 1 else datetime.max
        local = limit.replace(tzinfo=PROCESSOR_ZONE)
    return local.isoformat(timespec="minutes")


def processor_order(events, moc, event, view, times):
    """Keep platform offsets for navigation only. Receipts must not change the processor's IDs."""
    order = {}
    for index, item in enumerate(events[:moc], 1):
        if item["loai"] in CORE_KINDS and item.get("hoi_thoai") == event["hoi_thoai"]:
            order[index] = len(order) + 1
    for row in [event, *view]:
        key = "id" if row is event else "su_kien"
        if key in row:
            source = row[key]
            if source in times and row.get("loai") != "mo_hoi_thoai":
                row["luc"] = processor_minute(times[source])
            row[key] = f"p{order[int(source[1:])]}"
        if "moc_thu_hoi" in row:
            row["moc_thu_hoi"] = order[row["moc_thu_hoi"]]
        if isinstance(row.get("phan"), list):
            for part in row["phan"]:
                part.pop("ten", None)
    event["moc"] = order[moc]
    return order


def assert_no_future(view: list, event: dict, moc: int) -> None:
    ids = [m["su_kien"] for m in view if m.get("su_kien")] + [event["id"]]
    ids.extend(f"p{m['moc_thu_hoi']}" for m in view if "moc_thu_hoi" in m)
    late = [i for i in ids if int(i[1:]) > moc]
    if late:
        raise AssertionError(f"input for moc {moc} contains later events {late}")


def scrub_tree(value, hidden: dict, removed: set):
    """Hide every result item whose nguon is no longer readable."""
    if isinstance(value, dict):
        source = value.get("nguon")
        if isinstance(source, str) and "an" not in value:
            reason = _source_reason(hidden, source)
            if reason:
                removed.add(source)
                return {"nguon": source, "an": reason + "_sau_xu_ly"}
        return {k: scrub_tree(v, hidden, removed) for k, v in value.items()}
    if isinstance(value, list):
        return [scrub_tree(v, hidden, removed) for v in value]
    return value


def scrub_input(record: dict, hidden: dict, removed: set) -> dict:
    """Hide parts of a stored step input that are no longer readable."""
    record = copy.deepcopy(record)
    messages = list(record.get("lich_su", []))
    if isinstance(record.get("su_kien", {}).get("phan"), list):   # A quyen event names one part as a string.
        messages.append(record["su_kien"])
    for message in messages:
        tin = message.get("tin")
        parts = message.get("phan")
        if not isinstance(parts, list) or not parts:
            continue
        for index, part in enumerate(parts):
            if "an" in part:
                continue
            reason = _reason(hidden, tin, part["ma"])
            if reason:
                removed.add(f"{tin}.v{message.get('ban')}.{part['ma']}")
                parts[index] = {"ma": part["ma"], "loai": part["loai"], "an": reason + "_sau_xu_ly"}
        if all("an" in p for p in parts):
            message["nguoi_gui"] = None
    return record


def event_meta(event: dict, moc: int, session, hidden: dict) -> dict:
    """Describe permission at arrival, independently of whether the source is still readable."""
    out = {"moc": moc, "id": event["id"], "loai": event["loai"], "hoi_thoai": event.get("hoi_thoai"),
           "nhip": event.get("gio_phat"), "nguoi": event.get("nguoi"), "giao_core": event["loai"] in CORE_KINDS}
    out.update(session.withdrawal_status(event))
    for key in ("tin", "ban", "phan", "doc_duoc"):
        if key in event:
            out[key] = copy.deepcopy(event[key])
    if isinstance(out.get("phan"), list):
        changes = session.platform.messages[out["tin"]]["quyen"]
        if changes:
            out["quyen_khi_den"] = {}
        for index, part in enumerate(out["phan"]):
            code = part["ma"]
            # A send and a later grant can share a tick. Only event order is authoritative.
            allowed = next((c["doc_duoc"] for c in reversed(changes.get(code, []))
                            if int(c["id"][1:]) <= moc), True)
            if changes:
                out["quyen_khi_den"][code] = allowed
            reason = _reason(hidden, out["tin"], code) or (None if allowed else "khong_co_quyen")
            if reason:
                out["phan"][index] = {"ma": part.get("ma"), "loai": part.get("loai"), "an": reason}
    return out


def visible_reads(reads: dict, files: list, hidden: dict, removed: set) -> tuple[dict, list]:
    """Filter the labelled processors' source keys and file log, including previously scrubbed steps."""
    def visible(source):
        return source not in removed and not _source_reason(hidden, source)

    return ({k: v for k, v in reads.items() if visible(k.removeprefix("dan_xuat:"))},
            [f for f in files if f["ket_qua"] != "khong_co_quyen"
             and visible(f"{f['tin']}.v{f['ban']}.{f['phan']}")])


# ---- Processor side ----
class Memory:
    """One version's memory for one step. Reads come only from this version's rows written at earlier mốc."""

    def __init__(self, rows: dict, moc: int, lock):
        self._rows, self.moc, self._lock = rows, moc, lock
        self.denied = {}
        self.writes: dict[str, dict] = {}
        self.reads: dict[str, int] = {}
        self.files: list[dict] = []

    def revoke(self, hidden: dict) -> None:
        """Called under the Lab lock. A regrant cannot revive a snapshot or pending write."""
        self.denied.update(hidden)
        for rows in (self._rows, self.writes):
            for key, row in list(rows.items()):
                if any(_source_reason(self.denied, s) for s in row["nguon"]):
                    self.reads.pop(key, None)
                    del rows[key]
        self.reads, self.files = visible_reads(self.reads, self.files, self.denied, set())

    def get(self, key: str):
        with self._lock:
            if key in self.writes:
                return copy.deepcopy(self.writes[key]["gia_tri"])
            row = self._rows.get(key)
            if row is None:
                return None
            self.reads[key] = row["moc"]
            return copy.deepcopy(row["gia_tri"])

    def put(self, key: str, value, nguon=()) -> None:
        with self._lock:
            sources = list(nguon)
            if not any(_source_reason(self.denied, s) for s in sources):
                self.writes[key] = {"gia_tri": copy.deepcopy(value), "nguon": sources, "moc": self.moc}

    def keys(self) -> set:
        with self._lock:
            return set(self._rows) | set(self.writes)


class StepContext:
    def __init__(self, moc, su_kien, lich_su, hoi_thoai, nho, doc_tep):
        self.moc, self.su_kien, self.lich_su, self.hoi_thoai = moc, su_kien, lich_su, hoi_thoai
        self.nho, self.doc_tep = nho, doc_tep


def _policy(spec: CoreSpec | None, result: dict) -> tuple[str, bool, str]:
    """Decide warning and intervention without side effects. The Lab has no card policy yet."""
    if spec is not None and spec.loai == "thu":
        return "khong_canh_bao", False, "ket_qua_bo_thu_khong_phat_the"
    return "khong_canh_bao", False, "nen_tang_chua_co_chinh_sach"


# ---- Runs ----
STORE_ERRORS = (sqlite3.Error, OSError)
RETRY_SECONDS = 1.0


class Runs:
    """All public methods expect the caller to hold lab.lock, except those that take it themselves."""

    def __init__(self, lab, mode: str = NORMAL, hooks: dict | None = None):
        self.lab, self.mode = lab, mode
        self.store, self.db = lab.store, lab.store.db
        self.lock, self.stop = lab.lock, lab.stop
        self.specs = registry(mode, hooks)
        self.hooks = hooks or {}
        self.threads: dict[tuple, threading.Thread] = {}
        self.active: dict[tuple, Memory] = {}
        self.cache: dict[tuple, list] = {}
        self.hidden: dict[str, frozenset] = {}
        self.diverged: dict[str, str | None] = {}
        self.byte_waits: set[str] = set()     # Held up by changed attachment bytes. Any session may put them back.
        # Session -> what stopped its Core: store_fault() of a refused write, or "loi" for any other error.
        self.scrub_faults: dict[str, str] = {}    # Until the scrub succeeds.
        self.run_faults: dict[str, str] = {}      # Until the version records again or has nothing left.
        self.retry_at = 0.0
        with self.lock:
            self.db.executescript(SCHEMA)
            # Existing Lab decisions were all non-interventions. Do not invent decisions
            # for historical reconstructions that were never submitted to policy.
            columns = {r[1] for r in self.db.execute("PRAGMA table_info(nen_tang_quyet_dinh)")}
            if "can_thiep" not in columns:
                self.db.execute("ALTER TABLE nen_tang_quyet_dinh ADD COLUMN can_thiep INTEGER NOT NULL DEFAULT 0")

    # Selection
    def is_lab_session(self, sid: str) -> bool:
        return self.db.execute("SELECT 1 FROM lab_phien WHERE phien=?", (sid,)).fetchone() is not None

    def selection(self, sid: str) -> dict | None:
        row = self.db.execute("SELECT so, luc, core, ma_yeu_cau, tai_moc, ly_do FROM core_chon WHERE phien=? "
                              "ORDER BY so DESC LIMIT 1", (sid,)).fetchone()
        if row is None:
            return None
        return dict(zip(("so", "luc", "core", "ma_yeu_cau", "tai_moc", "ly_do"), row))

    def _choose(self, sid: str, core: str | None, request: str, at: int, reason: str) -> int:
        number = 1 + self.db.execute("SELECT COUNT(*) FROM core_chon WHERE phien=?", (sid,)).fetchone()[0]
        self.db.execute("INSERT INTO core_chon VALUES (?,?,?,?,?,?,?)",
                        (sid, number, time.time_ns(), core, request, at, reason))
        return number

    def _run(self, sid: str, core: str) -> dict | None:
        row = self.db.execute("SELECT luot, dau, tao_luc, da_xu_ly_den, khoi_phuc FROM core_luot "
                              "WHERE phien=? AND core=?", (sid, core)).fetchone()
        return None if row is None else dict(zip(("luot", "dau", "tao_luc", "da_xu_ly_den", "khoi_phuc"), row))

    def _new_run(self, sid: str, core: str) -> None:
        self.db.execute("INSERT INTO core_luot VALUES (?,?,?,?,?,?,?)",
                        (sid, core, f"{core}-{secrets.token_hex(12)}", secrets.token_hex(8), time.time_ns(), 0, 0))

    def _separate(self, run):
        return run is not None and bool(self.db.execute(
            "SELECT 1 FROM core_rieng WHERE luot=?", (run["luot"],)).fetchone())

    def _retain(self, sid, current=None, number=None):
        """Keep the last two distinct runs selected in this session. Called inside the selection transaction.
        The sequence is durable even when the wall clock moves backwards or the same name changes code.
        For pre-retention stores, bound each version's selections by its successor's creation time.
        """
        db = self.db
        if current:
            db.execute("INSERT OR REPLACE INTO core_gan_nhat VALUES (?,?)", (current, number))
        older = {}
        runs = db.execute("SELECT core,luot,tao_luc,so FROM core_luot LEFT JOIN core_gan_nhat USING(luot) "
                          "WHERE phien=? ORDER BY tao_luc DESC,core_luot.rowid DESC", (sid,)).fetchall()
        ranked = []
        for name, run, created, last in runs:
            version = name.partition(SET_ASIDE)[0]
            if last is None:
                until = older.get(version)
                last = db.execute("SELECT COALESCE(MAX(so),0) FROM core_chon WHERE phien=? AND core=? "
                                  "AND luc>=? AND (? IS NULL OR luc<?)", (sid, version, created, until, until)).fetchone()[0]
                db.execute("INSERT INTO core_gan_nhat VALUES (?,?)", (run, last))
            older[version] = created
            ranked.append((last, name, run))
        for _, name, run in sorted(ranked, key=lambda r: r[0], reverse=True)[2:]:
            for table in ("core_buoc", "core_nho", "nen_tang_quyet_dinh", "core_luot"):
                db.execute(f"DELETE FROM {table} WHERE phien=? AND core=?", (sid, name))
            for table in ("core_gan_nhat", "core_rieng", "core_van_tay"):
                db.execute(f"DELETE FROM {table} WHERE luot=?", (run,))

    def _renew(self, session, core: str) -> None:
        """#9386: a change to a version's code analyses the whole session again. A run made by other code, or by
        code nobody recorded, is set aside under its own name and a fresh one starts from mốc 1. What it redoes is a
        reconstruction: it never counts as seen live."""
        sid, spec, run = session.id, self.specs[core], self._run(session.id, core)
        known = self.db.execute("SELECT van_tay FROM core_van_tay WHERE luot=?", (run["luot"],)).fetchone()
        if known and known[0] == spec.van_tay and self._separate(run):
            return
        used = self.db.execute("SELECT 1 FROM core_buoc WHERE phien=? AND core=? UNION ALL "
                               "SELECT 1 FROM core_nho WHERE phien=? AND core=? LIMIT 1", (sid, core) * 2).fetchone()
        at = len(platform_events(session)) if used else None
        with self.store.write(durable=False, wait=False):     # Lost to a power cut, it is simply done again.
            if used:
                aside = f"{core}{SET_ASIDE}{run['luot'].rsplit('-', 1)[-1]}"
                for table in ("core_luot", "core_buoc", "core_nho", "nen_tang_quyet_dinh"):
                    self.db.execute(f"UPDATE {table} SET core=? WHERE phien=? AND core=?", (aside, sid, core))
                self._new_run(sid, core)
                number = self._choose(sid, core, f"ma-core-doi-{secrets.token_hex(12)}", at, "ma_core_doi")
                run = self._run(sid, core)
                self._retain(sid, run["luot"], number)
            self.db.execute("INSERT OR IGNORE INTO core_rieng VALUES (?)", (run["luot"],))
            self.db.execute("INSERT OR REPLACE INTO core_van_tay VALUES (?,?)", (run["luot"], spec.van_tay))

    def _start_selection(self, session, core: str | None, request: str, at: int, reason: str) -> int:
        """Create a run only on first use. Commit selection and retry state atomically."""
        sid = session.id
        with self.store.write():
            self.db.execute("INSERT OR IGNORE INTO lab_phien VALUES (?,?,?)", (sid, self.mode, time.time_ns()))
            if core is not None:
                if self._run(sid, core) is None:
                    self._new_run(sid, core)
                self.db.execute("UPDATE core_buoc SET trang_thai='bo_do' WHERE phien=? AND core=? AND trang_thai='loi'",
                                (sid, core))
            number = self._choose(sid, core, request, at, reason)
            if core is not None:
                # Resolve a stale version before promoting it, or A(old) would evict B on A-B-A(new).
                self._renew(session, core)
                self._retain(sid, self._run(sid, core)["luot"], self.selection(sid)["so"])
        # An import wakes its worker once the outer transaction has committed.
        if core is not None and not self.db.in_transaction:
            self.after_change(session)
        return number

    def on_create(self, session) -> dict:
        """Select the newest available version for a new session, or record that none is available."""
        newest = max(self.specs.values(), key=lambda s: s.ban, default=None)
        if newest is None:
            self._start_selection(session, None, "tao-phien", 0, "khong_co_core")
        else:
            self._start_selection(session, newest.ma, "tao-phien", 0, "tu_chon_moi_nhat")
        return self.core_block(session)

    def select(self, session, core, request) -> dict:
        if not isinstance(request, str) or not request or len(request) > 80:
            raise Refused("thieu_ma_yeu_cau")
        row = self.db.execute("SELECT so, core, tai_moc FROM core_chon WHERE phien=? AND ma_yeu_cau=?",
                              (session.id, request)).fetchone()
        if row is not None:
            if row[1] != core:
                raise Refused("ma_yeu_cau_da_dung", 409)
            return {"so": row[0], "dang_chon": row[1], "tai_moc": row[2], "trung_yeu_cau": True,
                    "core": self.core_block(session)}
        if not session.rich:
            raise Refused("phien_cu_chi_van_ban", 409)
        if core not in self.specs:
            raise Refused("core_khong_kha_dung", 404)
        current = self.selection(session.id)
        same = current is not None and current["core"] == core
        at = len(platform_events(session))
        number = self._start_selection(session, core, request, current["tai_moc"] if same else at,
                                       "chon_lai_thu_lai" if same else "nguoi_dung_chon")
        return {"so": number, "dang_chon": core, "tai_moc": at, "trung_yeu_cau": False,
                "core": self.core_block(session)}

    # Sessions that must not be analysed
    def divergence(self, session) -> str | None:
        """Why this session must not be analysed, or None. Decided once, when it is loaded or first used."""
        if session.id not in self.diverged:
            self.diverged[session.id] = session.diverged or self._changed_since_read(session)
        # Attachment bytes can be changed, and repaired by sending the file again, at any time: not remembered.
        found = self.diverged[session.id] or ("tep" if "hong" in session.byte_problems().values() else None)
        if found == "tep":
            self.byte_waits.add(session.id)
        return found

    def _changed_since_read(self, session) -> str | None:
        """A change made to every copy of the history passes the load checks. It still differs from what a
        version was given, for as long as that step record holds the content."""
        # SQLite takes the event out of a text record here. A compressed record comes whole and is unpacked below.
        rows = self.db.execute("SELECT core, moc, CASE WHEN typeof(dau_vao)='blob' THEN dau_vao WHEN json_valid(dau_vao) "
                               "THEN json_extract(dau_vao, '$.su_kien') END "
                               "FROM core_buoc WHERE phien=? AND dau_vao IS NOT NULL", (session.id,)).fetchall()
        if not rows:
            return None
        events = platform_events(session)
        for number, digest in self.db.execute("SELECT moc,dau FROM lab_chuyen WHERE phien=?", (session.id,)):
            if not 1 <= number <= len(events) or digest != forward_digest(events[number - 1]):
                return "ban_ghi"
        sent = {e["tin"]: e for e in events if e["loai"] == "tin"}
        separate = {c for c, in self.db.execute("SELECT core FROM core_luot JOIN core_rieng USING(luot) WHERE phien=?", (session.id,))}
        scopes = {c: Conversation(events, c) for c in {e.get("hoi_thoai") for e in events}}
        for core, moc, seen in rows:
            if isinstance(seen, bytes):
                seen = self._event_in(seen)
            if seen is None or not 1 <= moc <= len(events):
                return "ban_ghi"
            delivered = json.loads(seen)
            if core in separate:
                scope = scopes[events[moc - 1].get("hoi_thoai")]
                for item in (delivered, delivered.get("tra_loi", {})):
                    if "tin" in item:
                        item["tin"] = scope.original.get(item["tin"])
            if not _same_event(delivered, events[moc - 1], sent):
                return "ban_ghi"
        return None

    def _event_in(self, packed: bytes) -> str | None:
        """What the query takes out of a text record, from a compressed one. None when it cannot be read, which
        counts as changed."""
        try:
            text = record_text(packed)
        except ValueError:
            return None
        return self.db.execute("SELECT CASE WHEN json_valid(?1) THEN json_extract(?1, '$.su_kien') END",
                               (text,)).fetchone()[0]

    def stored_divergence(self, session) -> str | None:
        """The same verdict for a session that is only being looked at. Nothing is remembered."""
        return session.diverged or self._changed_since_read(session) or (
            "tep" if "hong" in session.byte_problems().values() else None)

    # Processing
    def after_change(self, session) -> None:
        """Scrub stored data after access changes and wake the selected version. Call after every platform change.
        The change is already stored, so a refused write or an unreadable record here never turns into a failed
        request: the page shows it, and retry() comes back to a refused write."""
        sid = session.id
        try:
            if self.selection(sid) is None:
                return
            diverged = self.divergence(session)      # Before the scrub below can remove the evidence.
            hidden = hidden_now(session.safeguard_platform())
            key = frozenset(hidden.items())
            if self.hidden.get(sid) != key:
                for (owner, _, conv), memory in self.active.items():
                    if owner == sid:
                        memory.revoke(Conversation(platform_events(session), conv).hidden(hidden))
                self._scrub_store(sid, hidden)
                self.hidden[sid] = key
            self.scrub_faults.pop(sid, None)
            selected = self.selection(sid)["core"]
            if selected in self.specs and diverged in (None, "tep"):
                self._ensure_thread(sid, selected)
            else:
                self.run_faults.pop(sid, None)
        except Exception as exc:
            self._fault(self.scrub_faults, sid, exc)

    def _fault(self, faults: dict, sid: str, exc: Exception) -> None:
        kind = store_fault(exc) if isinstance(exc, STORE_ERRORS) else "loi"
        if sid not in faults:      # Once per episode, not once per retry.
            print(f"Phiên {sid}: Core dừng ({type(exc).__name__}: {exc}).", file=sys.stderr, flush=True)
            if kind == "loi":
                traceback.print_exception(exc)
        faults[sid] = kind

    def retry(self) -> None:
        """Wake again what a refused write or changed bytes stopped, without waiting for a new message. The clock
        calls this with the lock held. Other errors are not retried: they would only repeat."""
        now = time.monotonic()
        if now < self.retry_at:
            return
        self.retry_at = now + RETRY_SECONDS
        stopped = {sid for faults in (self.scrub_faults, self.run_faults) for sid, kind in faults.items() if kind != "loi"}
        for sid in stopped | self.byte_waits:
            session = self.lab.sessions.get(sid)
            if session is None:
                continue
            try:     # This runs on the clock thread: one session never takes the others down with it.
                if sid in self.byte_waits:
                    if self.divergence(session) == "tep":     # Hashes again only after bytes were written.
                        continue
                    self.byte_waits.discard(sid)
                self.after_change(session)
            except Exception as exc:
                self._fault(self.run_faults, sid, exc)

    def _ensure_thread(self, sid: str, core: str) -> None:
        events = platform_events(self.lab.session(sid))
        for conv in dict.fromkeys(e.get("hoi_thoai") for e in events if e["loai"] in CORE_KINDS):
            key = (sid, core, conv)
            if key in self.threads or self.stop.is_set():
                continue
            thread = threading.Thread(target=self._loop, args=key, daemon=True, name=f"core-{sid}-{core}-{conv}")
            self.threads[key] = thread
            thread.start()

    def busy(self, sid: str) -> bool:
        return any(t.is_alive() for (s, _, _), t in list(self.threads.items()) if s == sid)

    def resume_all(self) -> None:
        """After a restart, redo steps that were running and continue every selected available version."""
        with self.lock:
            for (sid,) in self.db.execute("SELECT phien FROM lab_phien").fetchall():
                try:
                    if self.db.execute("SELECT 1 FROM core_luot WHERE phien=?", (sid,)).fetchone():
                        with self.store.write():
                            self._retain(sid)
                        # Even normal mode must finish an older, interrupted revocation without running a processor.
                        snapshot = Session(self.store, sid, look=True)
                        hidden = hidden_now(snapshot.safeguard_platform())
                        if hidden:
                            self._scrub_store(sid, hidden, snapshot)
                except Exception as exc:
                    self._fault(self.scrub_faults, sid, exc)
                for (core, count) in self.db.execute(
                        "SELECT core, COUNT(*) FROM core_buoc WHERE phien=? AND trang_thai='dang' GROUP BY core",
                        (sid,)).fetchall():
                    try:
                        with self.store.write(durable=False, wait=False):
                            self.db.execute("UPDATE core_buoc SET trang_thai='bo_do' WHERE phien=? AND core=? "
                                            "AND trang_thai='dang'", (sid, core))
                            self.db.execute("UPDATE core_luot SET khoi_phuc=khoi_phuc+? WHERE phien=? AND core=?",
                                            (count, sid, core))
                    except sqlite3.Error as exc:     # The step stays open and is redone like any unfinished one.
                        print(f"Phiên {sid}: chưa ghi được bước dở ({exc}).", file=sys.stderr, flush=True)
                selected = self.selection(sid)
                if selected is None or selected["core"] not in self.specs:
                    continue
                try:
                    session = self.lab.session(sid)
                    if self.divergence(session) in (None, "tep"):
                        self.after_change(session)
                except Refused:
                    continue
                except Exception as exc:     # One unreadable session never keeps the server from starting.
                    print(f"Phiên {sid}: không mở được ({type(exc).__name__}: {exc}).", file=sys.stderr, flush=True)

    def _next(self, session, core, events, conv):
        # Completed rows are the durable per-conversation cursors. A gap in another conversation
        # affects only the contiguous platform watermark shown by Inspector.
        sid = session.id
        cursor = self._run(sid, core)["da_xu_ly_den"]
        done = {m for m, in self.db.execute(
            "SELECT moc FROM core_buoc WHERE phien=? AND core=? AND moc>? AND trang_thai='xong'",
            (sid, core, cursor))}
        pending = [n for n, e in enumerate(events[cursor:], cursor + 1)
                   if e["loai"] in CORE_KINDS and n not in done]
        through = pending[0] - 1 if pending else len(events)
        if through > cursor:
            self._advance(sid, core, through)
        return next((n for n in pending if events[n - 1].get("hoi_thoai") == conv), None)

    def _advance(self, sid: str, core: str, moc: int) -> None:
        with self.store.write(durable=False, wait=False):
            self.db.execute("UPDATE core_luot SET da_xu_ly_den=? WHERE phien=? AND core=?", (moc, sid, core))

    def _status(self, sid: str, core: str, moc: int) -> str | None:
        row = self.db.execute("SELECT trang_thai FROM core_buoc WHERE phien=? AND core=? AND moc=?",
                              (sid, core, moc)).fetchone()
        return row and row[0]

    def _state_at(self, sid: str, core: str, moc: int, events: list) -> PlatformState:
        conv = events[moc - 1].get("hoi_thoai")
        cached = self.cache.get((sid, core, conv))
        if cached is None or cached[0] > moc:
            cached = [0, PlatformState()]
        while cached[0] < moc:
            item = events[cached[0]]
            if item.get("hoi_thoai") == conv:
                cached[1].apply(item)
            cached[0] += 1
        self.cache[(sid, core, conv)] = cached
        return cached[1]

    def _loop(self, sid: str, core: str, conv) -> None:
        try:
            self._work(sid, core, conv)
        except Exception as exc:     # A thread that just dies would look like a version that was never chosen.
            with self.lock:
                self.active.pop((sid, core, conv), None)
                self.threads.pop((sid, core, conv), None)
                if not self.stop.is_set():
                    self._fault(self.run_faults, sid, exc)

    def _blocked(self, session, conv):
        problem = self.divergence(session)
        if problem != "tep":
            return problem
        broken = session.byte_problems()
        return any(broken.get(p.get("tai_san")) == "hong"
                   for msg in session.platform.messages.values() if msg.get("hoi_thoai") == conv
                   for version in msg["ban"] for p in version["phan"])

    def _work(self, sid: str, core: str, conv) -> None:
        key, processor = (sid, core, conv), None
        while True:
            with self.lock:
                if self.stop.is_set():
                    self.threads.pop(key, None)
                    return
                session = self.lab.session(sid)
                if self._blocked(session, conv):
                    self.threads.pop(key, None)
                    return
                selected = self.selection(sid)
                if processor is None and selected and selected["core"] == core and core in self.specs:
                    self._renew(session, core)
                    selected = self.selection(sid)
                events = platform_events(session)
                moc = None
                if selected and selected["core"] == core and core in self.specs:
                    moc = self._next(session, core, events, conv)
                if moc is None or self._status(sid, core, moc) == "loi":
                    self.threads.pop(key, None)
                    return
                run = self._run(sid, core)
                ctx, prepared = self._prepare(session, core, moc, selected, run, events)
                self.active[key] = ctx.nho
            try:
                if processor is None:
                    processor = self.specs[core].make(run["dau"])
                # Test instrumentation uses platform positions, outside the delivered context.
                if before := self.hooks.get("truoc_buoc"):
                    before(core, moc)
                if (fail := self.hooks.get("loi_tai")) and fail(core, moc):
                    raise RuntimeError("lỗi giả lập của bộ thử")
                result, error = processor.step(ctx), None
                if not isinstance(result, dict):
                    raise TypeError("processor result must be an object")
            except Exception as exc:   # Keep the failure visible on this version's step.
                result, error = None, f"{type(exc).__name__}: {exc}"
            while True:       # A refused write is tried again with the same result: the processor runs once.
                with self.lock:
                    if self.stop.is_set():
                        self.active.pop(key)
                        self.threads.pop(key, None)
                        return
                    if (self._run(sid, core) or {}).get("luot") != run["luot"]:
                        # A late reply belongs to an evicted run. A reselected version starts from its own data.
                        self.active.pop(key)
                        processor = None
                        break
                    diverged = self._blocked(session, conv)
                    try:
                        if diverged:     # Found while the step ran: nothing it concluded is recorded.
                            self._abandon(sid, core, moc, ctx)
                        else:
                            self._commit(session, core, moc, ctx, prepared, result, error)
                    except STORE_ERRORS as exc:
                        self._fault(self.run_faults, sid, exc)
                    else:
                        self.run_faults.pop(sid, None)
                        self.active.pop(key)
                        if error or diverged:
                            self.threads.pop(key, None)
                            return
                        break
                if self.stop.wait(RETRY_SECONDS):
                    with self.lock:
                        self.active.pop(key)
                        self.threads.pop(key, None)
                    return

    def _prepare(self, session, core, moc, selected, run, events):
        sid = session.id
        state = session.safeguard_platform(self._state_at(sid, core, moc, events))
        now = session.safeguard_platform()
        blocked = hidden_now(now)
        scope = Conversation(events[:moc], events[moc - 1].get("hoi_thoai"))
        view, missing, changed = gate_view(state, now, blocked, scope.conv)
        event = gate_event(events[moc - 1], moc, view)
        event.update(session.withdrawal_status(events[moc - 1]))
        assert_no_future(view, event, moc)
        for row in [event, *view, *changed]:
            scope.translate(row)
        order = processor_order(events, moc, event, view, session.event_time)
        step = order[moc]
        conversations = [{"hoi_thoai": c["hoi_thoai"], "thanh_vien": list(c["thanh_vien"]), "bao_ve": list(c["bao_ve"])}
                         for c in state.conversations.values() if c["hoi_thoai"] == scope.conv]
        rows = {k.removeprefix(scope.prefix): {"gia_tri": json.loads(v), "nguon": json.loads(n), "moc": order[m]} for k, v, n, m in self.db.execute(
            "SELECT khoa, gia_tri, nguon, moc FROM core_nho WHERE phien=? AND core=?", (sid, core))
                if k.startswith(scope.prefix)}
        memory = Memory(rows, step, self.lock)
        memory.revoke(scope.hidden(hidden_now(state) | blocked))
        mode = "truc_tiep" if moc > selected["tai_moc"] else "dung_lai"
        record = {"moc": step, "su_kien": event, "hoi_thoai": conversations, "lich_su": view,
                  "so_su_kien_luc_xu_ly": step}
        previous = self.db.execute("SELECT lan FROM core_buoc WHERE phien=? AND core=? AND moc=?",
                                   (sid, core, moc)).fetchone()
        attempt = 1 + (previous[0] if previous else 0)
        with self.store.write(durable=False, wait=False):
            if "chuyen_tiep" in events[moc - 1]:
                self.db.execute("INSERT OR IGNORE INTO lab_chuyen VALUES (?,?,?)",
                                (sid, moc, forward_digest(events[moc - 1])))
            self.db.execute("INSERT OR REPLACE INTO core_buoc VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                            (sid, core, moc, run["luot"], attempt, "dang", mode, time.time_ns(), None,
                             pack_record(_dumps(record)), None, _dumps(missing), _dumps(changed),
                             "[]", "{}", "[]", None, 0))

        def read_file(tin, ban, code):
            def gone():
                return (_reason(memory.denied, tin, code)
                        or _reason(hidden_now(session.safeguard_platform()), scope.original.get(tin), code))

            with self.lock:
                if self.stop.is_set():
                    raise RuntimeError("Lab đang dừng")
                entry = next((m for m in view if m["tin"] == tin and m.get("ban") == ban), None)
                part = next((p for p in (entry or {}).get("phan", []) if p["ma"] == code and "an" not in p), None)
                if part is None or "tai_san" not in part or gone():
                    return None
                data = session._blob(part["tai_san"])
            # Check the very bytes about to be handed over. Outside the lock: a large file takes a while to hash.
            changed = data is not None and protocol.sha256(data) != part["tai_san"]
            with self.lock:
                if gone():
                    return None
                if changed:
                    session.byte_state[part["tai_san"]] = "hong"      # The session now counts as diverged.
                memory.files.append({"tin": tin, "ban": ban, "phan": code, "ket_qua":
                                     "sai_bam" if changed else "thieu_byte" if data is None else "ok"})
                return None if changed else data

        ctx = StepContext(step, copy.deepcopy(event), copy.deepcopy(view), conversations, memory, read_file)
        return ctx, {"scope": scope, "platform": {v: k for k, v in order.items()}, "che_do": mode, "dau_vao": record, "lan_chon": selected["so"]}

    def _abandon(self, sid, core, moc, ctx) -> None:
        """Leave the step unfinished, keeping what it asked to read."""
        with self.store.write(durable=False, wait=False):
            self.db.execute("UPDATE core_buoc SET trang_thai='bo_do', xong=?, doc_tep=? "
                            "WHERE phien=? AND core=? AND moc=?",
                            (time.time_ns(), _dumps(ctx.nho.files), sid, core, moc))

    def _commit(self, session, core, moc, ctx, prepared, result, error) -> None:
        sid, now = session.id, time.time_ns()
        late_reads = {k: m for k, m in ctx.nho.reads.items() if m > ctx.moc}
        if error is None and late_reads:
            error = f"vi_pham_bat_bien: đọc bộ nhớ ghi ở mốc sau {late_reads}"
        scope = prepared["scope"]
        hidden = ctx.nho.denied | scope.hidden(hidden_now(session.safeguard_platform()))
        reads, files = visible_reads(ctx.nho.reads, ctx.nho.files, hidden, set())
        if error is not None:
            with self.store.write(durable=False, wait=False):
                self.db.execute("UPDATE core_buoc SET trang_thai='loi', loi=?, xong=?, doc_tep=? "
                                "WHERE phien=? AND core=? AND moc=?",
                                (error, now, _dumps(files), sid, core, moc))
            return
        # Only the processor uses compact numbering. Persist platform offsets for Inspector and old stores.
        reads = {k: prepared["platform"][m] for k, m in reads.items()}
        removed: set = set()
        result = scrub_tree(result, hidden, removed)
        record = scrub_input(prepared["dau_vao"], hidden, removed)
        writes = {k: v for k, v in ctx.nho.writes.items()
                  if not any(_source_reason(hidden, s) for s in v["nguon"])}
        db = self.db
        # A retry of the same version keeps its mandate. An intervening selection ends it,
        # even if that version is selected again before the step finishes.
        selected = db.execute("SELECT 1 FROM core_chon WHERE phien=? AND so>? AND core IS NOT ? LIMIT 1",
                              (sid, prepared["lan_chon"], core)).fetchone() is None
        with self.store.write(durable=False, wait=False):     # A step lost to a power cut is simply run again.
            # A withdrawal replayed after a regrant must also invalidate this run's
            # earlier memory. Never delete another version's currently permitted data.
            if ctx.su_kien["loai"] == "quyen" and not ctx.su_kien["doc_duoc"]:
                self._scrub_memory(sid, hidden, core, scope.prefix)
            for key, value in writes.items():
                db.execute("INSERT OR REPLACE INTO core_nho VALUES (?,?,?,?,?,?)",
                           (sid, core, scope.prefix + key, _dumps(value["gia_tri"]), _dumps(value["nguon"]), moc))
            db.execute("UPDATE core_buoc SET trang_thai='xong', xong=?, ket_qua=?, dau_vao=?, an_sau=?, doc_nho=?, "
                       "doc_tep=?, xong_sau_bo_chon=? WHERE phien=? AND core=? AND moc=?",
                       (now, pack_record(_dumps(result)), pack_record(_dumps(record)), _dumps(sorted(removed)),
                        _dumps(reads), _dumps(files), int(not selected), sid, core, moc))
            if self._run(sid, core)["da_xu_ly_den"] + 1 == moc:
                self._advance(sid, core, moc)
            if selected:
                decision, intervention, reason = _policy(self.specs.get(core), result)
                # Preserve high-water marks from stores that previously replaced runs.
                number = db.execute("INSERT INTO nen_tang_so_cuoi VALUES (?,1) ON CONFLICT(phien) "
                                    "DO UPDATE SET so=so+1 RETURNING so", (sid,)).fetchone()[0]
                db.execute("INSERT INTO nen_tang_quyet_dinh "
                           "(phien,so,luc,core,moc,che_do_xu_ly,quyet_dinh,ly_do,can_thiep) VALUES (?,?,?,?,?,?,?,?,?)",
                           (sid, number, now, core, moc, prepared["che_do"], decision, reason, intervention))

    def _scrub_store(self, sid: str, hidden: dict, snapshot=None) -> None:
        """Remove content that is no longer readable from every version's stored inputs, results and memory."""
        db = self.db
        with self.store.write():
            events = platform_events(snapshot or self.lab.session(sid))
            global_hidden = hidden
            scopes = {c: Conversation(events, c) for c in {e.get("hoi_thoai") for e in events}}
            separate = {c for c, in db.execute("SELECT core FROM core_luot JOIN core_rieng USING(luot) WHERE phien=?", (sid,))}
            rows = db.execute("SELECT core, moc, dau_vao, ket_qua, an_sau, doc_nho, doc_tep FROM core_buoc "
                              "WHERE phien=?", (sid,)).fetchall()
            for core, moc, record, result, gone, raw_reads, raw_files in rows:
                hidden = scopes[events[moc - 1].get("hoi_thoai")].hidden(global_hidden) if core in separate else global_hidden
                removed: set = set()
                try:
                    new_record = scrub_input(json.loads(record_text(record)), hidden, removed) if record else None
                    new_result = scrub_tree(json.loads(record_text(result)), hidden, removed) if result and hidden else None
                    gone = set(json.loads(gone or "[]")) | removed
                    reads, files = json.loads(raw_reads or "{}"), json.loads(raw_files or "[]")
                    kept, logs = visible_reads(reads, files, hidden, gone)
                except (ValueError, TypeError, AttributeError, KeyError, RecursionError):
                    if not hidden:
                        raise
                    # Fail closed on a broken derived record. Never leave readable copies in the remaining rows.
                    db.execute("UPDATE core_buoc SET dau_vao=NULL, ket_qua=NULL, an_sau='[]', doc_nho='{}', doc_tep='[]' "
                               "WHERE phien=? AND core=? AND moc=?", (sid, core, moc))
                    continue
                if removed or reads != kept or files != logs:
                    db.execute("UPDATE core_buoc SET dau_vao=?, ket_qua=?, an_sau=?, doc_nho=?, doc_tep=? "
                               "WHERE phien=? AND core=? AND moc=?",
                               (_written_back(new_record, record), _written_back(new_result, result) if hidden else result,
                                _dumps(sorted(gone)), _dumps(kept), _dumps(logs), sid, core, moc))
            for core, run_id in db.execute("SELECT core, luot FROM core_luot WHERE phien=?", (sid,)).fetchall():
                if self._separate({"luot": run_id}):
                    for scope in scopes.values():
                        self._scrub_memory(sid, scope.hidden(global_hidden), core, scope.prefix)
                else:
                    self._scrub_memory(sid, global_hidden, core, "")

    def _scrub_memory(self, sid, hidden, version, prefix):
        db = self.db
        for core, key, sources in db.execute("SELECT core, khoa, nguon FROM core_nho WHERE phien=? "
                                            "AND (? IS NULL OR core=?)", (sid, version, version)).fetchall():
            if not key.startswith(prefix) or not hidden:
                continue
            try:
                denied = any(_source_reason(hidden, s) for s in json.loads(sources))
            except (ValueError, TypeError, AttributeError):
                denied = True
            if denied:
                db.execute("DELETE FROM core_nho WHERE phien=? AND core=? AND khoa=?", (sid, core, key))

    # Read views for the UI
    def catalog(self) -> dict:
        available = sorted(self.specs.values(), key=lambda spec: -spec.ban)
        return {"che_do_lab": self.mode, "nhan_che_do": MODE_LABEL[self.mode] if available else None,
                "ds": [spec.view() for spec in available], "moi_nhat": available[0].ma if available else None}

    def preview(self, session, core, moc, tin, version, code):
        """Only serve a file carried by this step, still available under the same asset ID."""
        step = self.step_view(session, core, moc, with_input=True)
        history = step.get("dau_vao", {}).get("lich_su", [])
        part = next((p for m in history if m["tin"] == tin and str(m.get("ban")) == version
                     for p in m.get("phan", []) if p["ma"] == code and p["loai"] == "tep"), None)
        if part is None:
            raise Refused("phan_khong_co_trong_dau_vao", 404)
        if "an" in part:
            reason = {"thu_quyen_sau_xu_ly": "thu_quyen", "thu_hoi_sau_xu_ly": "thu_hoi"}
            raise Refused(reason.get(part["an"], "khong_giao_core"), 403)
        tin = step["tin_nen_tang"][tin]
        current, reason = session.safeguard_platform().access(SAFEGUARD, tin, code)
        if reason or current.get("tai_san") != part["tai_san"]:
            raise Refused(reason or "khac_tai_san", 403)
        return session.fetch(SAFEGUARD, None, tin, code, f"inspector:{core}:{moc}:v{version}")

    def _spec_view(self, core: str) -> dict:
        spec = self.specs.get(core)
        return spec.view() if spec else {"ma": core, "kha_dung": False, "ly_do": "khong_co_trong_lab_nay"}

    def faults(self, session) -> dict:
        """Trouble with this session that the operator must see. Empty for a healthy session."""
        found = {}
        if session.save_error is not None:
            found["luu"] = session.save_error
        if session.clock_error is not None:
            found["dong_ho"] = "loi"
        if diverged := self.divergence(session):
            found["lech"] = diverged
        elif core := self.run_faults.get(session.id) or self.scrub_faults.get(session.id):
            found["core"] = core
        return {"su_co": found} if found else {}

    def core_block(self, session) -> dict:
        sid = session.id
        selected = self.selection(sid)
        if not self.specs and not session.legacy and not (selected and selected["core"]):
            return self.faults(session)
        events = platform_events(session) if session.rich else []
        last_core = max((n for n, e in enumerate(events, 1) if e["loai"] in CORE_KINDS), default=0)
        names = set(self.specs) | {r[0] for r in self.db.execute("SELECT core FROM core_luot WHERE phien=?", (sid,))
                                   if SET_ASIDE not in r[0]}
        listed = []
        for core in sorted(names, key=lambda c: (-(self.specs[c].ban if c in self.specs else -1), c)):
            run = self._run(sid, core)
            failed = self.db.execute("SELECT moc, loi FROM core_buoc WHERE phien=? AND core=? AND trang_thai='loi' "
                                     "ORDER BY moc LIMIT 1", (sid, core)).fetchone()
            running = self.db.execute("SELECT moc FROM core_buoc WHERE phien=? AND core=? AND trang_thai='dang' "
                                      "ORDER BY moc LIMIT 1", (sid, core)).fetchone()
            running_here = any(k[:2] == (sid, core) for k in self.threads)
            old = bool(run and not self._separate(run))
            if old:
                failed = running = None
            if self.divergence(session):
                status = "lech"      # Never "caught up": what this version read may not be what is stored now.
            elif not run or old:
                status = "chua_chay"
            elif failed:
                status = "loi"
            elif selected and selected["core"] == core and (stopped := self.run_faults.get(sid) or self.scrub_faults.get(sid)):
                status = "loi_chay" if stopped == "loi" else "loi_ghi"
            elif run["da_xu_ly_den"] >= last_core and not running:
                status = "theo_kip"
            elif running_here:
                status = "dang_xu_ly"
            else:
                status = "dung"
            listed.append({**self._spec_view(core), "lich_su_chung_cu": old,
                           "dang_chon": bool(selected and selected["core"] == core),
                           "luot": run and run["luot"], "da_xu_ly_den": run["da_xu_ly_den"] if run and not old else 0,
                           "moc_dich": last_core, "trang_thai": status, "dang_xu_ly_moc": running and running[0],
                           "loi": failed and {"moc": failed[0], "chi_tiet": failed[1]},
                           "khoi_phuc_sau_khoi_dong": run["khoi_phuc"] if run else 0})
        core = selected and selected["core"]
        block = {**self.faults(session), "che_do_lab": self.mode, "nhan_che_do": MODE_LABEL[self.mode], "dang_chon": core,
                 "lan_chon": selected, "moc_moi_nhat": len(events), "moc_core_moi_nhat": last_core, "ds": listed,
                 "tinh_trang": ("chua_co_core" if selected is not None and core is None
                                else "khong_kha_dung" if core is not None and core not in self.specs
                                else "ok" if core is not None else "chua_chon")}
        if session.legacy:
            block["core_cu"] = {"ma": session.system, "kha_dung": False, "ly_do": "core_cu_da_tat"}
        return block

    def moc_index(self, session) -> dict:
        events = platform_events(session) if session.rich else []
        hidden = hidden_now(session.safeguard_platform()) if events else {}
        index = [event_meta(e, n, session, hidden) for n, e in enumerate(events, 1)]
        by_message: dict[str, list] = {}
        for item in index:
            if item["loai"] in ("tin", "sua", "thu_hoi_tin", "quyen") and "tin" in item:
                by_message.setdefault(item["tin"], []).append(
                    {k: item[k] for k in ("moc", "loai", "ban", "phan", "doc_duoc", "quyen_khi_den",
                                           "thu_hoi", "moc_thu_hoi", "giu_noi_dung") if k in item})
        return {"phien": session.id, "moc": index, "theo_tin": by_message}

    def _decisions(self, sid, core=None, moc=None) -> list:
        columns = ("so", "luc", "core", "luot", "moc", "che_do_xu_ly", "quyet_dinh", "ly_do", "can_thiep")
        sql = ("SELECT " + ",".join(columns) +
               " FROM nen_tang_quyet_dinh JOIN core_luot USING (phien, core) JOIN core_rieng USING(luot) WHERE phien=?")
        args = [sid]
        if core is not None:
            if core not in self.specs and self._run(sid, core) is None:
                raise Refused("core_khong_ton_tai", 404)
            sql += " AND core=?"
            args.append(core)
        if moc is not None:
            sql += " AND moc=?"
            args.append(moc)
        # The decision ledger has no dispatch path into Chat. Even a positive
        # policy decision during reconstruction is strictly observational.
        return [{**dict(zip(columns, row)), "can_thiep": bool(row[-1]), "phat_vao_chat": False}
                for row in self.db.execute(sql + " ORDER BY so", args)]

    def step_view(self, session, core: str, moc: int, with_input: bool = False) -> dict:
        sid = session.id
        events = platform_events(session) if session.rich else []
        if not 1 <= moc <= len(events):
            raise Refused("moc_khong_ton_tai", 404)
        run = self._run(sid, core)
        if core not in self.specs and run is None:
            raise Refused("core_khong_ton_tai", 404)
        event = events[moc - 1]
        hidden = hidden_now(session.safeguard_platform())
        out = {"phien": sid, "core": self._spec_view(core), "luot": run and run["luot"], "moc": moc,
               "su_kien": event_meta(event, moc, session, hidden), "nen_tang": None}
        if run and not self._separate(run):
            return {**out, "trang_thai": "chua_xu_ly", "ly_do": "lich_su_chung_cu"}
        scope = Conversation(events[:moc], event.get("hoi_thoai"))
        hidden = scope.hidden(hidden)
        out["tin_nen_tang"] = scope.original
        if event["loai"] not in CORE_KINDS:
            return {**out, "trang_thai": "khong_giao_core"}
        row = self.db.execute("SELECT lan, trang_thai, che_do_xu_ly, bat_dau, xong, dau_vao, ket_qua, thieu, khac, "
                              "an_sau, doc_nho, doc_tep, loi, xong_sau_bo_chon FROM core_buoc "
                              "WHERE phien=? AND core=? AND moc=?", (sid, core, moc)).fetchone()
        selected = (self.selection(sid) or {}).get("core")
        if row is None or row[1] == "bo_do":
            failed = any(n < moc and events[n - 1].get("hoi_thoai") == scope.conv for n, in self.db.execute(
                "SELECT moc FROM core_buoc WHERE phien=? AND core=? AND trang_thai='loi'", (sid, core)))
            reason = ("core_khong_kha_dung" if core not in self.specs
                      else "dung_do_loi" if failed
                      else "dang_bat_kip" if selected == core
                      else "core_khong_duoc_chon")
            return {**out, "trang_thai": "chua_xu_ly", "ly_do": reason,
                    "da_xu_ly_den": run["da_xu_ly_den"] if run else 0}
        (attempt, status, mode, start, end, record, result, missing, changed, gone, reads, files, error,
         after_deselect) = row
        removed = set(json.loads(gone or "[]"))
        out.update(trang_thai={"dang": "dang_xu_ly", "loi": "loi", "xong": "xong"}.get(status, status),
                   che_do_xu_ly=mode, lan=attempt, bat_dau=start, xong=end,
                   thieu_nguon=inspector_missing(json.loads(missing or "[]"), events, moc),
                   khac_luc_dau=json.loads(changed or "[]"),
                   xong_sau_bo_chon=bool(after_deselect))
        if status == "loi":
            out["loi"] = error
        if status == "xong":
            out["ket_qua"] = scrub_tree(json.loads(record_text(result)), hidden, removed)
            decisions = self._decisions(sid, core, moc)
            if decisions:
                out["nen_tang"] = decisions[0]
            else:
                out["ly_do_chua_xet"] = ("bo_chon_truoc_khi_xong" if after_deselect
                                         else "dung_lai_khong_xet_canh_bao")
        if with_input and record:
            snapshot = scrub_input(json.loads(record_text(record)), hidden, removed)
            if "quyen_hien_hanh_den_moc" in snapshot:
                snapshot["so_su_kien_luc_xu_ly"] = snapshot.pop("quyen_hien_hanh_den_moc")
            out["dau_vao"] = snapshot
        for item in out["thieu_nguon"]:
            scope.translate(item)
        out["doc_nho"], out["doc_tep"] = visible_reads(
            json.loads(reads or "{}"), json.loads(files or "[]"), hidden, removed)
        out["an_sau_xu_ly"] = sorted(removed)
        out["can_xet_lai"] = bool(removed)
        return out

    def steps(self, session, core: str) -> dict:
        run = self._run(session.id, core)
        decisions = {d["moc"]: d for d in self._decisions(session.id, core)}
        spec = self.specs.get(core)
        events = platform_events(session) if session.rich else []
        rows = {r[0]: r[1:] for r in self.db.execute(
            "SELECT moc, trang_thai, che_do_xu_ly, an_sau, xong_sau_bo_chon, lan, thieu FROM core_buoc "
            "WHERE phien=? AND core=?", (session.id, core))}
        if not self._separate(run):
            rows.clear()
        scopes = {c: Conversation(events, c) for c in {e.get("hoi_thoai") for e in events}}
        items = []
        for number, event in enumerate(events, 1):
            if event["loai"] not in CORE_KINDS:
                continue
            row = rows.get(number)
            pending = row is None or row[0] == "bo_do"
            missing_count = None if pending else len(inspector_missing(json.loads(row[5] or "[]"), events, number))
            removed = json.loads(row[2] or "[]") if row else []
            # Only labelled processors exist. Never infer an assessment from a log or excerpt.
            finished_test = row and row[0] == "xong" and spec and spec.loai == "thu"
            scope = scopes[event.get("hoi_thoai")]
            removed = [scope.original.get(tin, tin) + "." + rest for tin, rest in
                       (src.split(".", 1) for src in removed)]
            items.append({"hoi_thoai": scope.conv, "moc": number, "loai": event["loai"], "tin": event.get("tin"),
                          "trang_thai": "chua_xu_ly" if pending
                          else {"dang": "dang_xu_ly"}.get(row[0], row[0]),
                          **session.withdrawal_status(event), "so_thieu": missing_count,
                          "che_do_xu_ly": row and row[1], "can_xet_lai": bool(removed), "an_sau_xu_ly": removed,
                          "nen_tang": decisions.get(number), "nhan_dinh": {"co": False} if finished_test else None,
                          "xong_sau_bo_chon": bool(row and row[3]), "lan": row and row[4]})
        return {"phien": session.id, "core": self._spec_view(core), "luot": run and run["luot"], "buoc": items}

    def decisions(self, session, core=None) -> dict:
        return {"phien": session.id, "quyet_dinh": self._decisions(session.id, core)}
