"""Persist two or three fictional identities and replay their actions in SQLite.

The thao_tac table is authoritative. Every operation has a tick and a unique
request ID. Retain traces, commands and wall times for inspection. Rebuild
system and platform state through Engine and verify deterministic results
against the saved trace.
"""

import base64
import contextlib
import copy
import errno
import json
import secrets
import sqlite3
import threading
import sys
import time

from simulator import feed
from simulator.lab import scenario
from simulator.lab.engine import CONV, Engine, normalize_row
from simulator.lab.lab_systems import NO_CORE, RecordedSystem
from simulator.messaging import protocol
from simulator.messaging.project import V1Projection
from simulator.messaging.state import SAFEGUARD, PlatformState

MAX_KY_TU = 2000
# How long a write waits for another program to let go of the store. Every write holds the one Lab lock, so the wait
# is everyone's wait. Clock and Core writes are tried again anyway and barely wait.
WAIT_MS, BACKGROUND_WAIT_MS = 1500, 100
MAX_BIEN_NHAN_MOI_LO = 200    # Batch receipts by gioi_han.bien_nhan_moi_lo.
OLD_FORMAT = feed.SCHEMA            # Pre-D38 sessions store the original safeguard-stream/1 text log.
NEW_FORMAT = protocol.SCHEMA        # lab-messaging/1 stores platform events and projects them for V1.
FORMAT2 = protocol.SCHEMA2          # lab-messaging/2 adds multiple attachments, media, replies and receipts.
FORMAT3 = protocol.SCHEMA3          # lab-messaging/3 adds three identities, two direct chats and forwarding.
RICH_FORMATS = (NEW_FORMAT, FORMAT2, FORMAT3)
# A belongs to both two-person conversations. Groups are unsupported.
CONVERSATIONS_3 = (("hoi-thoai-1", ("A", "B")), ("hoi-thoai-2", ("A", "C")))
STATUS = {"tin_khong_ton_tai": 404, "phan_khong_thuoc_ban_hien_hanh": 404, "phan_khong_phai_tep": 404,
          "khong_co_quyen": 403, "khong_trong_hoi_thoai": 403, "tin_da_thu_hoi": 410, "tep_thieu": 500,
          "hoi_thoai_khong_ton_tai": 404,
          "tep_hong": 500, "phien_cu_chi_van_ban": 404}
SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS tao_phien(yeu_cau TEXT PRIMARY KEY, phien TEXT UNIQUE NOT NULL, dau TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS kich_ban(phien TEXT PRIMARY KEY, yeu_cau TEXT UNIQUE, tep TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS phien(id TEXT PRIMARY KEY, tao_luc INTEGER, he TEXT, tick_ms INTEGER,
    cau_hinh TEXT, nguoi TEXT, cua_so TEXT, next_tick INTEGER, ten TEXT);
CREATE TABLE IF NOT EXISTS thao_tac(phien TEXT, so INTEGER, tick INTEGER, ma_yeu_cau TEXT, nguoi TEXT,
    loai TEXT, du_lieu TEXT, ket_qua TEXT, wall_ns INTEGER, PRIMARY KEY(phien, so), UNIQUE(phien, ma_yeu_cau));
CREATE TABLE IF NOT EXISTS vet(phien TEXT, so INTEGER, tick INTEGER, du_lieu TEXT, dau_vao TEXT,
    PRIMARY KEY(phien, so));
CREATE TABLE IF NOT EXISTS moc(phien TEXT, lenh INTEGER, du_lieu TEXT, PRIMARY KEY(phien, lenh));
CREATE TABLE IF NOT EXISTS phat_lai(id TEXT PRIMARY KEY, phien TEXT, he TEXT, tao_luc INTEGER, ket_thuc INTEGER,
    luong TEXT, ket_qua TEXT);
CREATE TABLE IF NOT EXISTS tep(sha256 TEXT PRIMARY KEY, kich_thuoc INTEGER, kieu TEXT, du_lieu BLOB);
CREATE TABLE IF NOT EXISTS tep_cho(sha256 TEXT PRIMARY KEY);   -- Written for a scenario still being opened.
CREATE TABLE IF NOT EXISTS truy_cap(phien TEXT, so INTEGER, wall INTEGER, vai TEXT, nguoi TEXT, tin TEXT, phan TEXT,
    tai_san TEXT, nguon TEXT, ket_qua TEXT, PRIMARY KEY(phien, so));
"""


class Refused(Exception):
    """Server rejection before an operation becomes a platform event."""

    def __init__(self, code: str, status: int = 400):
        super().__init__(code)
        self.code, self.status = code, status


def _dumps(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def store_fault(exc: BaseException) -> str:
    """Name a refused write for the operator: o_day for a full disk, else khac. The raw text is for the log."""
    full = (getattr(exc, "errno", None) == errno.ENOSPC or getattr(exc, "sqlite_errorname", "") == "SQLITE_FULL"
            or "disk is full" in str(exc))
    return "o_day" if full else "khac"


class Store:
    def __init__(self, path: str):
        self.db = sqlite3.connect(path, timeout=WAIT_MS / 1000, check_same_thread=False, isolation_level=None)
        self.db.execute("PRAGMA journal_mode=WAL")
        # FULL: a finished write is on the disk, not only handed to the system, so a message shown as sent
        # survives a power cut. write() relaxes this for what the operator was never told is saved.
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript(SCHEMA_SQL)
        self._level = "FULL"
        self._batch = 0       # Open batch() blocks. Guarded by self.lock like the connection itself.
        self.lock = threading.RLock()
        # Increment after each transaction that stores or restores tep bytes.
        # Other sessions in this process then recheck missing or corrupt assets.
        self.blob_writes = 0
        self._request = threading.local()
        self._depth = 0       # Open write() blocks. Guarded by self.lock like the connection itself.

    @contextlib.contextmanager
    def request(self):
        """Include time queued behind other windows in this request's SQLite wait budget."""
        self._request.deadline = time.monotonic() + WAIT_MS / 1000
        try:
            yield
        finally:
            del self._request.deadline

    @contextlib.contextmanager
    def write(self, durable=True, wait=True):
        """One all-or-nothing write. Every write goes through here. Hold self.lock.

        Leaving the outermost block means the data is in the file. Anything else raises and keeps nothing.
        A nested block reaches the file only with the outermost one, so inside it update memory only for
        objects that are dropped when the outer block fails.

        durable=False skips the wait for the disk. A power cut may then lose the latest such writes, never an
        earlier durable one, so use it only for what can be redone or was never confirmed to anyone.
        wait=False is for writes that are tried again by themselves: they give up at once on a busy store.
        The outermost block decides both.
        """
        db, depth = self.db, self._depth
        timeout = WAIT_MS
        name = f"ghi_{depth}"
        if not depth and db.in_transaction:
            # An earlier rollback failed. Writing into that transaction would never reach the file.
            db.execute("ROLLBACK")
        if not depth:     # SQLite refuses to change this inside a transaction.
            level = "FULL" if durable and not self._batch else "NORMAL"
            if level != self._level:
                db.execute(f"PRAGMA synchronous={level}")
                self._level = level
            if not wait:
                timeout = BACKGROUND_WAIT_MS
            elif (deadline := getattr(self._request, "deadline", None)) is not None:
                timeout = max(0, int((deadline - time.monotonic()) * 1000))
            if timeout != WAIT_MS:
                db.execute(f"PRAGMA busy_timeout={timeout}")
        try:
            db.execute(f"SAVEPOINT {name}" if depth else "BEGIN")
            self._depth = depth + 1
            yield db
            db.execute(f"RELEASE {name}" if depth else "COMMIT")
        except BaseException:
            # A failed RELEASE of a top savepoint keeps the transaction open, and after some errors SQLite
            # has already dropped it. Undo only what is still there.
            if db.in_transaction:
                if depth:
                    db.execute(f"ROLLBACK TO {name}")
                    db.execute(f"RELEASE {name}")
                else:
                    db.execute("ROLLBACK")
            raise
        finally:
            self._depth = depth
            if not depth and timeout != WAIT_MS:
                db.execute(f"PRAGMA busy_timeout={WAIT_MS}")

    @contextlib.contextmanager
    def batch(self):
        """Many writes under one lock hold that are confirmed together: they skip the wait for the disk, and
        the caller runs sync() before it says they are saved. Hold self.lock."""
        self._batch += 1
        try:
            yield
        finally:
            self._batch -= 1

    def sync(self):
        """Put every finished write on the disk. Hold self.lock, outside write() and batch()."""
        with self.write() as db:
            db.execute("PRAGMA user_version=0")     # Unused value; rewriting it gives the commit a page to flush.

    def close(self):
        self.db.close()

    def sessions(self) -> list[dict]:
        rows = self.db.execute("SELECT id, tao_luc, he, tick_ms, nguoi, next_tick, ten, cau_hinh FROM phien "
                               "ORDER BY tao_luc DESC").fetchall()
        out = []
        for row in rows:
            try:
                item = self._summary(*row)
                _dumps(item)          # A stored value of the wrong kind must not take the whole list down.
            except Exception as exc:
                item = unreadable(row[0], row[6], row[1], exc)
            out.append(item)
        return out

    def _summary(self, sid, created, system, tick_ms, people, next_tick, name, config) -> dict:
        count, last = self.db.execute(
            "SELECT COUNT(CASE WHEN loai IN ('gui','chuyen_tiep') THEN 1 END), MAX(wall_ns) "
            "FROM thao_tac WHERE phien=? AND tick IS NOT NULL", (sid,)).fetchone()
        replays = self.db.execute("SELECT COUNT(*) FROM phat_lai WHERE phien=?", (sid,)).fetchone()[0]
        script = self.db.execute("SELECT json_array_length(tep, '$.su_kien') FROM kich_ban WHERE phien=?",
                                 (sid,)).fetchone()
        if script:
            # One stored operation per step shown. Counting them here does not load and start the session.
            shown = self.db.execute("SELECT COUNT(*) FROM thao_tac WHERE phien=? AND tick IS NOT NULL "
                                    "AND ma_yeu_cau LIKE 'scenario-%'", (sid,)).fetchone()[0]
        people = json.loads(people)
        if not isinstance(people, list) or not all(isinstance(p, dict) for p in people):
            raise ValueError("nguoi is not a list of people")
        return {**({"kich_ban": {"buoc": shown, "tong": script[0]}} if script else {}), "id": sid, "tao_luc": created,
                "he": system, "tick_ms": tick_ms, "nguoi": people, "nhip": next_tick, "ten": name, "so_tin": count,
                "so_phat_lai": replays, "hoat_dong_cuoi": max(created, last or 0),
                "dinh_dang": json.loads(config).get("dinh_dang", OLD_FORMAT)}


def unreadable(sid, name, created, exc: Exception) -> dict:
    """The list's row for a session whose stored values cannot be read. The raw text is for the log."""
    print(f"Phiên {sid}: dữ liệu lưu không đọc được ({type(exc).__name__}: {exc}).", file=sys.stderr, flush=True)
    return {"id": str(sid), "ten": name if isinstance(name, str) else None,
            "tao_luc": created if isinstance(created, int) else 0, "nguoi": [], "su_co": {"doc": "hong"}}


class Session:
    """Hold store.lock when calling any public method of a live session."""

    def __init__(self, store: Store, sid: str, look: bool = False):
        """look=True reads a session only to report on it: nothing is written."""
        self.store, self.id, self.look = store, sid, look
        row = store.db.execute("SELECT he, tick_ms, cau_hinh, nguoi, cua_so, next_tick, ten, tao_luc FROM phien "
                               "WHERE id=?", (sid,)).fetchone()
        if row is None:
            raise Refused("phien_khong_ton_tai", 404)
        self.system, self.tick_ms = row[0], row[1]
        self.base_config = json.loads(row[2])
        self.people = json.loads(row[3])            # [{"id","ten","bao_ve","danh_ba"}]
        self.windows = json.loads(row[4])           # Token to participant.
        if not isinstance(self.people, list) or not all(
                isinstance(p, dict) and isinstance(p.get("id"), str) and isinstance(p.get("ten"), str)
                for p in self.people):
            raise ValueError("invalid people")
        if not isinstance(row[7], int) or not isinstance(self.tick_ms, int) or self.tick_ms <= 0:
            raise ValueError("invalid session time")
        if not isinstance(self.windows, dict) or not all(isinstance(who, str) for who in self.windows.values()):
            raise ValueError("cua_so is not a token table")
        self.name, self.created = row[6], row[7]
        self.format = self.base_config.get("dinh_dang", OLD_FORMAT)
        # A session created with a retired system replays its saved commands; the system itself never runs.
        self.legacy = self.system != NO_CORE
        recorded = None
        if self.legacy:
            recorded = RecordedSystem(self.system, [json.loads(r[0]) for r in store.db.execute(
                "SELECT du_lieu FROM vet WHERE phien=? ORDER BY so", (sid,))])
        self.engine = Engine(self.system, self.base_config, system=recorded)
        self.rejections: list[dict] = []
        self.platform = PlatformState()          # Platform truth for lab-messaging/1.
        self.projection = V1Projection()         # chieu-v1/1 projection into the engine stream.
        self.platform_count = 0                  # Persisted platform event count.
        self.retained: dict[str, str] = {}       # Message -> exact withdrawal event retained for Safeguard.
        self.event_wall: dict[str, int] = {}     # Platform event ID to server receipt time.
        self.event_time = {}
        script = store.db.execute("SELECT tep FROM kich_ban WHERE phien=?", (sid,)).fetchone()
        self.playback = scenario.Playback(json.loads(script[0])) if script else None
        self.projection_mismatch: int | None = None
        self.byte_state: dict[str, str] = {}     # SHA-256 to thieu or hong for verified inaccessible bytes.
        self._blob_seen = store.blob_writes      # Last store write reflected by byte_state.
        self.save_error: str | None = None       # store_fault() of a refused write. Cleared by the next save.
        self.clock_error: str | None = None      # An unexpected engine error stopped this session's clock.
        self.diverged: str | None = None         # Stored copies no longer agree. Shown, never analysed or repaired.
        self.restore = self._rebuild(row[5])
        self.open_tick = self.engine.next_tick

    @property
    def rich(self) -> bool:
        """Check for a platform event log."""
        return self.format in RICH_FORMATS

    @property
    def v2(self) -> bool:
        """Check for phase 2 features in /2 and /3 including multiple files, media, replies and receipts."""
        return self.format in (FORMAT2, FORMAT3)

    @property
    def v3(self) -> bool:
        """Check for phase 3 conversations and forwarding."""
        return self.format == FORMAT3

    def conversations_of(self, who: str) -> list[dict]:
        """List conversations that include who, just one in phases 1 and 2."""
        if not self.rich:
            return [{"hoi_thoai": CONV, "thanh_vien": [p["id"] for p in self.people]}]
        return self.platform.conversations_of(who)

    def conversation_for(self, who: str, conv, kind: str, request: str | None = None) -> str:
        """Resolve a send target by membership. Allow omission only for a unique conversation.
        """
        if not self.v3:
            return CONV
        mine = [c["hoi_thoai"] for c in self.platform.conversations_of(who)]
        if conv is None:
            if len(mine) != 1:
                raise Refused("thieu_hoi_thoai")
            return mine[0]
        conv = str(conv)
        if conv not in self.platform.conversations:
            raise Refused("hoi_thoai_khong_ton_tai", 404)
        if conv not in mine:
            self.refuse(who, kind, request, "khong_trong_hoi_thoai", {"hoi_thoai": conv})
            raise Refused("khong_trong_hoi_thoai", 403)
        return conv

    def _member_of_message(self, who: str, message: dict, kind: str, request: str | None) -> None:
        """Limit phase 3 message operations to conversation members."""
        if self.v3 and who not in self.platform.members(message.get("hoi_thoai")):
            self.refuse(who, kind, request, "khong_trong_hoi_thoai", {"tin": message["tin"]})
            raise Refused("khong_trong_hoi_thoai", 403)

    @property
    def rules(self) -> dict:
        return protocol.rules(self.format)

    # Creation and recovery
    @staticmethod
    def create(store: Store, *, people: list[dict], system: str = NO_CORE, tick_ms: int = 500,
               display_delay: int = 1, name: str = "", dinh_dang: str = NEW_FORMAT,
               script: tuple[str, dict] | None = None) -> "Session":
        if dinh_dang == FORMAT3:
            if len(people) != 3 or not all(str(p.get("ten", "")).strip() for p in people):
                raise Refused("can_ba_danh_tinh")
        elif len(people) != 2 or not all(str(p.get("ten", "")).strip() for p in people):
            raise Refused("can_hai_danh_tinh")
        ids = ["A", "B", "C"]
        people = [{"id": ids[i], "ten": str(p["ten"]).strip()[:40], "bao_ve": bool(p.get("bao_ve")),
                   "danh_ba": bool(p.get("danh_ba"))} for i, p in enumerate(people)]
        if not any(p["bao_ve"] for p in people):
            raise Refused("can_it_nhat_mot_nguoi_duoc_bao_ve")
        if not 50 <= int(tick_ms) <= 10_000 or not 0 <= int(display_delay) <= 20:
            raise Refused("tham_so_nhip_khong_hop_le")
        if system != NO_CORE:   # Retired systems are never created or run again.
            raise Refused("core_cu_da_tat", 410)
        if dinh_dang not in (OLD_FORMAT, *RICH_FORMATS):
            raise Refused("dinh_dang_khong_ho_tro")
        groups = CONVERSATIONS_3 if dinh_dang == FORMAT3 else ((CONV, tuple(p["id"] for p in people)),)
        openings = []
        for conv, ids_in in groups:
            members = [p for p in people if p["id"] in ids_in]
            openings.append({"loai": "mo_hoi_thoai", "hoi_thoai": conv, "thanh_vien": [p["id"] for p in members],
                             "bao_ve": [p["id"] for p in members if p["bao_ve"]],
                             "ten": {p["id"]: p["ten"] for p in members},
                             "danh_ba": {p["id"]: [q["id"] for q in members if q is not p] for p in members
                                         if p["bao_ve"] and p["danh_ba"]}})
        if any(not o["bao_ve"] for o in openings):
            raise Refused("moi_hoi_thoai_can_mot_nguoi_duoc_bao_ve")
        sid = time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(2)
        windows = {secrets.token_urlsafe(12): p["id"] for p in people}
        config = {"tre_hien_thi": int(display_delay)}
        if dinh_dang in RICH_FORMATS:
            config["dinh_dang"] = dinh_dang
        with store.write() as db:      # The whole session appears, or nothing does.
            db.execute("INSERT INTO phien VALUES (?,?,?,?,?,?,?,?,?)",
                       (sid, time.time_ns(), system, int(tick_ms), _dumps(config), _dumps(people), _dumps(windows),
                        0, name.strip()[:80] or "Phiên " + " – ".join(p["ten"] for p in people)))
            if script:
                db.execute("INSERT INTO kich_ban VALUES (?,?,?)", (sid, script[0], _dumps(script[1])))
            session = Session(store, sid)
            result = {"hoi_thoai": CONV} if len(openings) == 1 else {"hoi_thoai": [o["hoi_thoai"] for o in openings]}
            session._record("mo_phien", None, "mo-phien", openings, result)
        return session

    def _load_ops(self) -> list[dict]:
        rows = self.store.db.execute("SELECT so, tick, ma_yeu_cau, nguoi, loai, du_lieu, ket_qua, wall_ns FROM thao_tac "
                                     "WHERE phien=? ORDER BY so", (self.id,)).fetchall()
        return [{"so": r[0], "tick": r[1], "ma": r[2], "nguoi": r[3], "loai": r[4], "du_lieu": json.loads(r[5]),
                 "ket_qua": json.loads(r[6]), "wall": r[7]} for r in rows]

    def _apply_op(self, op: dict) -> None:
        if op["tick"] is None:
            self.rejections.append(op)
            return
        if op["loai"] == "tam_loi":
            self.engine.set_outage(op["du_lieu"]["bat"], op["tick"])
            return
        if "nen_tang" in op["du_lieu"]:          # Rebuild the platform and compare the projection with stored data.
            derived = []
            for event in op["du_lieu"]["nen_tang"]:
                self.platform.apply(event)
                if event["loai"] == "thu_hoi_tin" and op["du_lieu"].get("giu_cho_safeguard") is True:
                    self.retained[event["tin"]] = event["id"]
                self.event_wall[event["id"]] = op["wall"]
                stamp = self.playback.applied(event, op["wall"]) if self.playback else scenario.real_time(op["wall"])
                if stamp is not None:
                    self.event_time[event["id"]] = stamp
                derived.extend(self.projection.project(event, self.platform))
            self.platform_count += len(op["du_lieu"]["nen_tang"])
            if derived != op["du_lieu"]["su_kien"] and self.projection_mismatch is None:
                self.projection_mismatch = op["so"]
        for event in op["du_lieu"]["su_kien"]:
            self.engine.add(event, op["wall"])

    def _rebuild(self, stored_next: int) -> dict:
        """Replay the original log and compare deterministic state with the saved trace.

        On recovery, process pending ticks before the last recorded operation.
        Leave the final operation's tick open for the resumed session.
        """
        self.ops = self._load_ops()
        by_tick: dict[int, list] = {}
        for op in self.ops:
            if op["tick"] is None:
                self.rejections.append(op)
            else:
                by_tick.setdefault(op["tick"], []).append(op)
        last = max(by_tick, default=0)
        target = max(stored_next, last)
        for tick in range(target):
            for op in by_tick.get(tick, []):
                self._apply_op(op)
            self.engine.step()
        for tick in sorted(t for t in by_tick if t >= target):
            for op in by_tick[tick]:
                self._apply_op(op)
        stored = [json.loads(r[0]) for r in self.store.db.execute(
            "SELECT du_lieu FROM vet WHERE phien=? ORDER BY so", (self.id,))]
        rebuilt = len(self.engine.rows)
        mismatch = None
        if len(stored) > rebuilt:
            mismatch = rebuilt
        else:
            mismatch = next((i for i in range(len(stored))
                             if normalize_row(stored[i]) != normalize_row(self.engine.rows[i])), None)
        for index, row in enumerate(stored):   # Retain original wall-clock measurements.
            if index < rebuilt:
                self.engine.rows[index] = row
        for lenh, data in self.store.db.execute("SELECT lenh, du_lieu FROM moc WHERE phien=?", (self.id,)):
            self.engine.stamps[lenh] = json.loads(data)
        fixed = self._retry_origins()
        self._saved = {lenh: _dumps(data) for lenh, data in self.engine.stamps.items()}
        self.persisted_rows = min(len(stored), rebuilt)
        report = {"nhip_da_luu": stored_next, "nhip_xu_ly_khi_khoi_phuc": target - stored_next,
                  "dong_vet_da_luu": len(stored), "dong_vet_dung_lai": rebuilt, "khop": mismatch is None,
                  "lech_tu_dong": mismatch, "moc_thu_lai_da_chinh": fixed, "dinh_dang": self.format}
        if self.rich:
            report["chieu_khop"] = self.projection_mismatch is None
            report["chieu_lech_tu_thao_tac"] = self.projection_mismatch
            report["tep"] = self.verify_files()
            self.byte_state = {**{sha: "thieu" for sha in report["tep"]["thieu"]},
                               **{sha: "hong" for sha in report["tep"]["hong"]}}
        ids = [e["id"] for op in self.ops if op["tick"] is not None for e in op["du_lieu"].get("nen_tang", [])]
        if ids != [f"p{n}" for n in range(1, len(ids) + 1)]:
            self.diverged = "thu_tu"
        elif self.projection_mismatch is not None:
            self.diverged = "chieu"
        elif mismatch is not None:
            self.diverged = "vet"
        if (target != stored_next or rebuilt > len(stored)) and not self.look:
            try:
                self.save()
            except Exception:
                pass     # The session stays viewable. save_error says why and the clock writes it again.
        return report

    def _retry_origins(self) -> int:
        """Restore delivery timestamps on retries and return the number adjusted.

        Group by recipient, original event and delivery tick. Replace reconstruction
        times with the first saved send time, including retries stored by older builds.
        A monotonic clock cannot span restarts, so keep post-recovery latency unknown.
        If the original send is missing, the delivery timestamp is unknown as well.
        Never infer an original timestamp from replay time.
        """
        unknown = {"giao": None, "thao_tac": None}

        def head_of(key, goc):
            head = heads.get(key)
            if head is None or (head["goc"]["su_kien"], head["goc"]["gio_giao"]) != (goc["su_kien"], goc["gio_giao"]):
                return dict(unknown)
            return dict(head.get("thuc") or unknown)

        heads: dict[tuple, dict] = {}
        fixed = 0
        for row in self.engine.rows:
            for send in row.get("gui", []):
                key = (send["lenh"].get("hoi_thoai"), send["lenh"].get("nguoi_nhan"))
                if send["goc"]["lan_gui"] == 1:
                    heads[key] = send
                    continue
                want = head_of(key, send["goc"])
                if send.get("thuc") == want:
                    continue
                send["thuc"], send["giao_den_nen_tang_ms"] = want, None
                fixed += 1
                stamp = self.engine.stamps.get(send["so"]) if send["so"] is not None else None
                for field in ("giao", "thao_tac") if stamp is not None else ():
                    if want[field] is None:
                        stamp.pop(field, None)
                    else:
                        stamp[field] = want[field]
        for key, origin in self.engine.retry.items():
            want = head_of(key, origin)
            origin["wall"], origin["thao_tac"], origin["ns"] = want["giao"], want["thao_tac"], None
        return fixed

    # Recording actions
    def _record(self, kind: str, who: str | None, request: str, events: list[dict], result: dict,
                tick: int | None = 0, blobs: list[tuple[str, bytes, str]] = (), *, retain_withdrawal: bool = False) -> dict:
        """Project platform events on a copy. Commit events, V1 projection and new file
        bytes in one SQLite transaction or leave the session unchanged."""
        if self.diverged == "thu_tu":     # A new ID would repeat a stored one and join two different messages.
            raise Refused("du_lieu_phien_lech", 409)
        wall = time.time_ns()
        number = len(self.ops)
        if kind == "tam_loi":
            data = result.pop("_cau_hinh")
        elif self.rich and tick is not None:
            platform = [{"id": f"p{self.platform_count + i + 1}", **event, "gio_phat": tick, "gio_giao": tick,
                         "nguoi": who} for i, event in enumerate(events)]
            state, projection = self.platform.clone(), self.projection.clone()
            derived = []
            for event in platform:
                state.apply(event)
                derived.extend(projection.project(event, state))
            data = {"su_kien": derived, "nen_tang": platform}
            if retain_withdrawal:
                # Persist in the same operation, outside the shared messaging protocol.
                # A missing marker always means the original removal policy.
                data["giu_cho_safeguard"] = True
        else:
            counter = sum(len(op["du_lieu"].get("su_kien", [])) for op in self.ops)
            stamped = [{"id": f"e{counter + offset + 1}", **event, "gio_phat": tick, "gio_giao": tick}
                       for offset, event in enumerate(events)]
            data = {"su_kien": stamped}
            if self.rich:
                data["nen_tang"] = []
        op = {"so": number, "tick": tick, "ma": request, "nguoi": who, "loai": kind, "du_lieu": data,
              "ket_qua": result, "wall": wall}
        try:
            with self.store.write() as db:
                written = [sha for sha, payload, kind_of in blobs if self._store_blob(db, sha, payload, kind_of)]
                self._insert_op(db, (self.id, number, tick, request, who, kind, _dumps(data), _dumps(result), wall))
        except sqlite3.Error as exc:
            if self.diverged is None:     # A diverged session saves no tick state, so nothing would clear this.
                print(f"Phiên {self.id}: chưa ghi được kho ({type(exc).__name__}: {exc}).", file=sys.stderr, flush=True)
                self.save_error = store_fault(exc)     # The page says it at once; the clock tries again.
            raise
        if written:
            self.store.blob_writes += 1
        self.ops.append(op)
        self._apply_op(op)
        for sha, _, _ in blobs:            # Bytes verified in the committed transaction.
            self.byte_state.pop(sha, None)
        return op

    @staticmethod
    def _store_blob(db, sha: str, payload: bytes, kind_of: str) -> bool:
        """Within the message transaction deduplicate intact assets by sha, insert missing bytes or repair corrupt rows with verified uploads. Read back and roll back on mismatch. Return whether bytes were written.

        """
        if protocol.sha256(payload) != sha:
            raise Refused("tep_tai_len_sai_bam", 400)
        row = db.execute("SELECT kich_thuoc, du_lieu FROM tep WHERE sha256=?", (sha,)).fetchone()
        if row is not None and row[0] == len(payload) and protocol.sha256(bytes(row[1])) == sha:
            return False
        if row is None:
            db.execute("INSERT INTO tep VALUES (?,?,?,?)", (sha, len(payload), kind_of, payload))
        else:
            db.execute("UPDATE tep SET kich_thuoc=?, kieu=?, du_lieu=? WHERE sha256=?", (len(payload), kind_of, payload, sha))
        back = db.execute("SELECT kich_thuoc, du_lieu FROM tep WHERE sha256=?", (sha,)).fetchone()
        if back is None or back[0] != len(payload) or protocol.sha256(bytes(back[1])) != sha:
            raise Refused("tep_khong_luu_duoc", 500)
        return True

    @staticmethod
    def _insert_op(db, values: tuple) -> None:
        db.execute("INSERT INTO thao_tac VALUES (?,?,?,?,?,?,?,?,?)", values)

    def _duplicate(self, request: str, kind: str, who: str | None, same) -> dict | None:
        """The stored answer when this is a retry: the same action, by the same person, on the same thing. A code
        already used for anything else is refused. Answering it with that other result would report an action as
        done that never happened."""
        if not request or not isinstance(request, str) or len(request) > 80:
            raise Refused("thieu_ma_yeu_cau")
        for op in self.ops:
            if op["ma"] == request:
                if (op["loai"], op["nguoi"]) != (kind, who):
                    raise Refused("ma_yeu_cau_da_dung", 409)
                if op["tick"] is None:     # A refusal is not stored with what was asked for.
                    raise Refused(op["ket_qua"]["tu_choi"], 409)
                if not same(op):
                    raise Refused("ma_yeu_cau_da_dung", 409)
                result = {**op["ket_qua"], "trung_yeu_cau": True}
                if op["loai"] in ("gui", "chuyen_tiep"):
                    # Do not return retired read flags when retrying a pre-#9409 operation.
                    result.pop("phan", None)
                    result.pop("quyen_chon", None)
                return result
        return None

    def refuse(self, who: str | None, kind: str, request: str | None, code: str, detail: dict) -> None:
        """Log a server rejection without creating a platform event."""
        request = request or ("tu-choi-" + secrets.token_hex(6))
        if any(op["ma"] == request for op in self.ops):
            return
        self._record(kind, who, request, [], {"tu_choi": code, **detail}, tick=None)

    def person(self, token: str) -> str:
        if token not in self.windows:
            raise Refused("cua_so_khong_hop_le", 404)
        return self.windows[token]

    def messages(self) -> dict:
        """Include pending operations in the platform view of each message."""
        if self.rich:
            return self._rich_messages()
        out: dict[str, dict] = {}
        for op in self.ops:
            for event in op["du_lieu"].get("su_kien", []):
                kind, tin = event["loai"], event.get("tin")
                if kind == "tin":
                    preset = out.get(tin, {})          # Permissions can precede sending.
                    out[tin] = {"tin": tin, "nguoi_gui": event["nguoi_gui"], "ban": [], "thu_hoi": None,
                                "quyen": preset.get("quyen", []), "doc_duoc": preset.get("doc_duoc", True),
                                "gio_phat": event["gio_phat"], "wall": op["wall"]}
                if kind in ("tin", "sua"):
                    out[tin]["ban"].append({"ban": event["ban"], "noi_dung": event["noi_dung"], "nhip": event["gio_phat"],
                                            "id": event["id"], "wall": op["wall"]})
                elif kind == "thu_hoi_tin":
                    out[tin]["thu_hoi"] = {"nhip": event["gio_phat"], "id": event["id"], "wall": op["wall"]}
                elif kind == "quyen":
                    if tin not in out:   # Pre-send permission.
                        out[tin] = {"tin": tin, "nguoi_gui": None, "ban": [], "thu_hoi": None, "quyen": [],
                                    "doc_duoc": True, "gio_phat": event["gio_phat"], "wall": op["wall"]}
                    out[tin]["quyen"].append({"doc_duoc": event["doc_duoc"], "nhip": event["gio_phat"],
                                              "id": event["id"], "nguoi": op["nguoi"]})
                    out[tin]["doc_duoc"] = event["doc_duoc"]
        return out

    def _rich_messages(self) -> dict:
        out = self.platform.legacy_messages()
        wall = self.event_wall
        for message in out.values():
            first = message["ban"][0]["id"] if message["ban"] else (message["quyen"][0]["id"] if message["quyen"] else None)
            message["wall"] = wall.get(first)
            for version in message["ban"]:
                version["wall"] = wall.get(version["id"])
            if message["thu_hoi"]:
                message["thu_hoi"] = {**message["thu_hoi"], "wall": wall.get(message["thu_hoi"]["id"])}
        return out

    def _start(self, request: str, kind: str, who: str | None, same):
        duplicate = self._duplicate(request, kind, who, same)
        if duplicate is not None:
            return duplicate
        return None

    @staticmethod
    def _asked(op: dict) -> tuple[dict, str]:
        """The message event an operation stored, and its words."""
        events = op["du_lieu"].get("nen_tang") or op["du_lieu"]["su_kien"]
        event = next(e for e in events if e["loai"] in ("tin", "sua"))     # Old sends stored permissions first.
        return event, event["noi_dung"] if "noi_dung" in event else protocol.text_of(event["phan"]) or ""

    def _same_send(self, op: dict, text, files, conv) -> bool:
        """Text, file bytes and conversation. A reply link is left out: a voice message keeps its code while the
        reply target can still be changed, and it must not be sent twice."""
        event, words = self._asked(op)
        sent = [part["tai_san"] for part in protocol.files_of(event.get("phan", []))]
        data = [item.get("du_lieu") if isinstance(item, dict) else None for item in files or []]
        return (words == self._text(text) and (conv is None or str(conv) == event["hoi_thoai"])
                and all(isinstance(d, (bytes, bytearray)) for d in data)
                and sent == [protocol.sha256(bytes(d)) for d in data])

    def _same_forward(self, op: dict, tin, dest, codes) -> bool:
        event, _ = self._asked(op)
        return (str(tin) == event["chuyen_tiep"]["tin"] and (dest is None or str(dest) == event["hoi_thoai"])
                and isinstance(codes, list) and sorted(map(str, codes)) == sorted(p["ma"] for p in event["phan"]))

    @staticmethod
    def _text(text) -> str:
        text = str(text or "").strip()
        if len(text) > MAX_KY_TU:
            raise Refused("noi_dung_qua_dai")
        return text

    def send(self, who: str, text: str, request: str, *, files: list[dict] | None = None,
             reply: dict | None = None, conv: str | None = None) -> dict:
        """Send a single event with all supplied parts in order."""
        if (dup := self._start(request, "gui", who, lambda op: self._same_send(op, text, files, conv))) is not None:
            return dup
        conv = self.conversation_for(who, conv, "gui", request)
        text = self._text(text)
        files = list(files or [])
        if files and not self.rich:
            raise Refused("phien_cu_chi_van_ban")
        if reply is not None:
            reply = self._reply_target(who, reply, request, conv)
        if not text and not files:
            raise Refused("noi_dung_rong")
        tin = self._next_tin()
        if not self.rich:
            events = [{"loai": "tin", "hoi_thoai": conv, "tin": tin, "ban": 1, "nguoi_gui": who, "noi_dung": text}]
            return self._record("gui", who, request, events, {"tin": tin, "nhip": self.open_tick},
                                tick=self.open_tick)["ket_qua"]
        rules = self.rules
        if len(files) > rules["tep_moi_tin"]:
            raise Refused("qua_nhieu_tep")
        parts, blobs = ([protocol.text_part(text)] if text else []), []
        known = set(self.platform.assets())
        extra = total = 0
        for index, item in enumerate(files, 1):
            data = item.get("du_lieu") if isinstance(item, dict) else None
            if not isinstance(data, (bytes, bytearray)) or not data:
                raise Refused("tep_rong")
            data = bytes(data)
            if len(data) > rules["tep_toi_da"]:
                raise Refused("tep_qua_lon", 413)
            total += len(data)
            if total > rules["tin_tep_toi_da"]:
                raise Refused("tep_tong_qua_lon", 413)
            source = item.get("nguon")
            if source is not None and (not rules["ghi_am"] or source != protocol.VOICE):
                raise Refused("nguon_tep_khong_ho_tro")
            part = protocol.file_part(f"f{index}", data, item.get("ten"), self.format, source)
            if source is not None and part["dang"] != "am_thanh":
                raise Refused("ghi_am_khong_phai_am_thanh", 415)
            if part["tai_san"] not in known:
                extra += len(data)
                known.add(part["tai_san"])
            parts.append(part)
            blobs.append((part["tai_san"], data, part["kieu"]))
        if extra and self.used_bytes() + extra > protocol.MAX_SESSION:
            raise Refused("vuot_han_muc_phien", 413)
        message = {"loai": "tin", "hoi_thoai": conv, "tin": tin, "ban": 1, "nguoi_gui": who, "phan": parts}
        result = {"tin": tin, "nhip": self.open_tick}
        if self.v3:
            result["hoi_thoai"] = conv
        if reply is not None:
            message["tra_loi"] = reply
            result["tra_loi"] = reply
        return self._record("gui", who, request, [message], result, tick=self.open_tick, blobs=blobs)["ket_qua"]

    def _next_tin(self) -> str:
        """Count sends and forwards across conversations to assign a session-wide ID."""
        return f"m{1 + sum(1 for op in self.ops if op['loai'] in ('gui', 'chuyen_tiep') and op['tick'] is not None)}"

    def _reply_target(self, who: str, reply, request: str, conv: str | None = None) -> dict:
        """Validate a live reply target and the
        version seen by the sender in /2 or /3.
        """
        if not self.v2:
            raise Refused("phien_khong_ho_tro_tra_loi")
        if not isinstance(reply, dict) or not isinstance(reply.get("tin"), str):
            raise Refused("tra_loi_khong_hop_le")
        source = self.messages().get(reply["tin"])
        if source is None or not source["ban"]:
            self.refuse(who, "gui", request, "tin_goc_khong_ton_tai", {"tra_loi": reply["tin"]})
            raise Refused("tin_goc_khong_ton_tai", 404)
        if self.v3 and source.get("hoi_thoai") != conv:
            self.refuse(who, "gui", request, "tra_loi_khac_hoi_thoai", {"tra_loi": reply["tin"], "hoi_thoai": conv})
            raise Refused("tra_loi_khac_hoi_thoai", 403)
        if source["thu_hoi"]:
            self.refuse(who, "gui", request, "tin_goc_da_thu_hoi", {"tra_loi": reply["tin"]})
            raise Refused("tin_goc_da_thu_hoi", 409)
        current = source["ban"][-1]["ban"]
        version = reply.get("ban", current)
        if type(version) is not int or not 1 <= version <= current:
            raise Refused("ban_goc_khong_ton_tai", 404)
        return {"tin": reply["tin"], "ban": version}

    def receipts(self, who: str, items: list, tab: str, visible: bool, focus: bool = False) -> dict:
        """Record batched receipts by message, version
        and level. nhan includes hidden tabs. doc
        requires a visible bubble and implies nhan.
        """
        if not self.v2:
            raise Refused("phien_khong_ho_tro_bien_nhan")
        if not isinstance(tab, str) or not 0 < len(tab) <= 64:
            raise Refused("tab_khong_hop_le")
        if not isinstance(items, list) or not 0 < len(items) <= MAX_BIEN_NHAN_MOI_LO:
            raise Refused("bien_nhan_khong_hop_le")
        state = "visible" if visible else "hidden"
        messages, events, report, seen = self.messages(), [], [], set()
        for item in items:
            tin = item.get("tin") if isinstance(item, dict) else None
            version, level = (item.get("ban"), item.get("muc")) if isinstance(item, dict) else (None, None)
            message = messages.get(tin) if isinstance(tin, str) else None
            reason = None
            if message is None or not message["ban"]:
                reason = "tin_khong_ton_tai"
            elif message["thu_hoi"]:
                reason = "tin_da_thu_hoi"
            elif self.v3 and who not in self.platform.members(message.get("hoi_thoai")):
                reason = "khong_trong_hoi_thoai"
            elif message["nguoi_gui"] == who:
                reason = "nguoi_gui_khong_bao_nhan"
            elif type(version) is not int or not 1 <= version <= message["ban"][-1]["ban"]:
                reason = "ban_khong_ton_tai"
            elif level not in protocol.RECEIPTS:
                reason = "muc_khong_hop_le"
            elif level == "doc" and not visible:
                reason = "doc_can_tab_dang_hien"
            if reason:
                report.append({"tin": tin, "ban": version, "muc": level, "ket_qua": reason})
                continue
            for need in (("nhan", "doc") if level == "doc" else ("nhan",)):
                key = (tin, version, need)
                if key in seen or self.platform.receipt(tin, who, need, version) is not None:
                    if need == level:
                        report.append({"tin": tin, "ban": version, "muc": need, "ket_qua": "da_co"})
                    continue
                seen.add(key)
                events.append({"loai": "bien_nhan", "hoi_thoai": message.get("hoi_thoai") or CONV, "tin": tin,
                               "ban": version, "muc": need,
                               "tab": tab, "hien_thi": state, "tieu_diem": bool(focus)})
                report.append({"tin": tin, "ban": version, "muc": need, "ket_qua": "ghi"})
        if events:
            request = "bien-nhan-" + secrets.token_hex(8)
            self._record("bien_nhan", who, request, events, {"so": len(events), "nhip": self.open_tick},
                         tick=self.open_tick)
        return {"ghi": len(events), "muc": report}

    def receipt_status(self, tin: str, version: int, viewer: str) -> dict | None:
        """Return server timestamps and reporting tabs for each delivery level of a version."""
        message = self.platform.messages.get(tin)
        if message is None:
            return None
        out = {}
        for level in protocol.RECEIPTS:
            hit = next((r for r in message.get("bien_nhan", []) if r["ban"] == version and r["muc"] == level
                        and r["nguoi"] != viewer), None)
            if hit is not None:
                out[level] = {"nhip": hit["nhip"], "wall": self.event_wall.get(hit["id"]), "hien_thi": hit["hien_thi"],
                              "nguoi": hit["nguoi"]}
        return out

    def _own(self, who: str, tin: str, kind: str, request: str) -> dict:
        message = self.messages().get(tin)
        if message is None or not message["ban"]:
            self.refuse(who, kind, request, "tin_khong_ton_tai", {"tin": tin})
            raise Refused("tin_khong_ton_tai", 404)
        self._member_of_message(who, message, kind, request)
        if message["nguoi_gui"] != who:
            self.refuse(who, kind, request, "khong_phai_tac_gia", {"tin": tin})
            raise Refused("khong_phai_tac_gia", 403)
        if message["thu_hoi"]:
            self.refuse(who, kind, request, "tin_da_thu_hoi", {"tin": tin})
            raise Refused("tin_da_thu_hoi", 409)
        return message

    def edit(self, who: str, tin: str, text: str, request: str) -> dict:
        """Edit text without changing attachments. An empty caption removes the text part."""
        if (dup := self._start(request, "sua", who, lambda op: op["ket_qua"]["tin"] == tin
                               and self._asked(op)[1] == self._text(text))) is not None:
            return dup
        message = self._own(who, tin, "sua", request)
        if "chuyen_tiep" in message:
            self.refuse(who, "sua", request, "tin_chuyen_tiep_khong_sua", {"tin": tin})
            raise Refused("tin_chuyen_tiep_khong_sua", 409)
        text = self._text(text)
        files = protocol.files_of(message["ban"][-1].get("phan", [])) if self.rich else []
        if not text and not files:
            raise Refused("noi_dung_rong")
        if text == message["ban"][-1]["noi_dung"]:
            raise Refused("noi_dung_khong_doi")
        number = message["ban"][-1]["ban"] + 1
        event = {"loai": "sua", "hoi_thoai": message.get("hoi_thoai") or CONV, "tin": tin, "ban": number, "nguoi_gui": who}
        if self.rich:
            event["phan"] = ([protocol.text_part(text)] if text else []) + files
        else:
            event["noi_dung"] = text
        return self._record("sua", who, request, [event], {"tin": tin, "ban": number, "nhip": self.open_tick},
                            tick=self.open_tick)["ket_qua"]

    def withdraw(self, who: str, tin: str, request: str) -> dict:
        if (dup := self._start(request, "thu_hoi", who, lambda op: op["ket_qua"]["tin"] == tin)) is not None:
            return dup
        message = self._own(who, tin, "thu_hoi", request)
        event = {"loai": "thu_hoi_tin", "hoi_thoai": message.get("hoi_thoai") or CONV, "tin": tin, "nguoi_gui": who}
        return self._record("thu_hoi", who, request, [event], {"tin": tin, "nhip": self.open_tick},
                            tick=self.open_tick, retain_withdrawal=True)["ket_qua"]

    def forward(self, who: str, tin: str, dest, codes, request: str, *, seen_version=None) -> dict:
        """Copy selected current parts without granting access to the original conversation."""
        if (dup := self._start(request, "chuyen_tiep", who,
                               lambda op: self._same_forward(op, tin, dest, codes))) is not None:
            return dup
        if not self.v3:
            raise Refused("phien_khong_ho_tro_chuyen_tiep")
        source = self.messages().get(str(tin))
        if source is None or not source["ban"]:
            self.refuse(who, "chuyen_tiep", request, "tin_khong_ton_tai", {"tin": tin})
            raise Refused("tin_khong_ton_tai", 404)
        self._member_of_message(who, source, "chuyen_tiep", request)
        if source["thu_hoi"]:
            self.refuse(who, "chuyen_tiep", request, "tin_goc_da_thu_hoi", {"tin": tin})
            raise Refused("tin_goc_da_thu_hoi", 409)
        if dest is None:
            raise Refused("thieu_hoi_thoai")
        dest = self.conversation_for(who, dest, "chuyen_tiep", request)
        if dest == source["hoi_thoai"]:
            raise Refused("chuyen_tiep_cung_hoi_thoai")
        version = source["ban"][-1]
        if seen_version is not None and seen_version != version["ban"]:
            self.refuse(who, "chuyen_tiep", request, "tin_goc_da_doi", {"tin": tin, "ban_da_thay": seen_version,
                                                                        "ban_hien_hanh": version["ban"]})
            raise Refused("tin_goc_da_doi", 409)
        by_code = {part["ma"]: part for part in version["phan"]}
        if not isinstance(codes, list) or not codes or not all(isinstance(c, str) for c in codes):
            raise Refused("phan_chuyen_tiep_khong_hop_le")
        if len(set(codes)) != len(codes) or any(c not in by_code for c in codes):
            raise Refused("phan_khong_ton_tai", 404)
        # A new copy is fully visible to Safeguard. Never promote a restricted legacy part.
        if any(not self.platform.allowed(source["tin"], code) for code in codes):
            raise Refused("phan_cu_bi_chan", 409)
        parts = [copy.deepcopy(part) for part in version["phan"] if part["ma"] in codes]   # Preserve source order.
        for part in protocol.files_of(parts):
            problem = self._check_bytes(part["tai_san"])
            if problem:
                code = "tep_thieu" if problem == "thieu" else "tep_hong"
                raise Refused(code, STATUS[code])
        copy_tin = self._next_tin()
        ref = {"hoi_thoai": source["hoi_thoai"], "tin": source["tin"], "ban": version["ban"],
               "tac_gia": source["nguoi_gui"]}
        message = {"loai": "tin", "hoi_thoai": dest, "tin": copy_tin, "ban": 1, "nguoi_gui": who,
                   "phan": parts, "chuyen_tiep": ref}
        result = {"tin": copy_tin, "hoi_thoai": dest, "nhip": self.open_tick, "chuyen_tiep": ref}
        return self._record("chuyen_tiep", who, request, [message], result, tick=self.open_tick)["ket_qua"]

    def revocable(self, allowed: bool, request: str) -> dict:
        if (dup := self._start(request, "kha_nang", None,
                               lambda op: op["ket_qua"]["cho_go"] == bool(allowed))) is not None:
            return dup
        convs = list(self.platform.conversations) if self.v3 else [CONV]   # Apply to all conversations in phase 3.
        events = [{"loai": "kha_nang", "hoi_thoai": conv, "cho_go": bool(allowed)} for conv in convs]
        return self._record("kha_nang", None, request, events, {"cho_go": bool(allowed), "nhip": self.open_tick},
                            tick=self.open_tick)["ket_qua"]

    # File bytes, permissions and quotas
    def used_bytes(self) -> int:
        return sum(a["kich_thuoc"] for a in self.platform.assets().values())

    def limits(self) -> dict:
        used = self.used_bytes() if self.rich else 0
        rules = self.rules
        out = {"tep_toi_da": rules["tep_toi_da"], "phien_toi_da": rules["phien_toi_da"],
               "tep_moi_tin": rules["tep_moi_tin"], "ky_tu_toi_da": MAX_KY_TU,
               "da_dung": used, "con_lai": max(protocol.MAX_SESSION - used, 0)}
        if self.v2:
            out["tin_tep_toi_da"] = rules["tin_tep_toi_da"]
            out["bien_nhan_moi_lo"] = MAX_BIEN_NHAN_MOI_LO
        return out

    def _check_bytes(self, sha: str) -> str | None:
        """Verify asset bytes, update byte_state and return thieu, hong or None."""
        data = self._blob(sha)
        problem = "thieu" if data is None else "hong" if protocol.sha256(data) != sha else None
        if problem:
            self.byte_state[sha] = problem
        else:
            self.byte_state.pop(sha, None)
        return problem

    def byte_problems(self) -> dict[str, str]:
        """Rehash missing or corrupt assets after another session writes to the shared store.
        """
        if self._blob_seen != self.store.blob_writes:
            self._blob_seen = self.store.blob_writes
            for sha in list(self.byte_state):
                self._check_bytes(sha)
        return self.byte_state

    def byte_report(self) -> dict:
        """Report byte integrity from restore and subsequent reads and writes."""
        assets = self.platform.assets() if self.rich else {}
        problems = self.byte_problems()
        return {"tong": len(assets), "thieu": sorted(k for k, v in problems.items() if v == "thieu"),
                "hong": sorted(k for k, v in problems.items() if v == "hong"),
                "kiem_luc_mo": self.restore is not None and "tep" in self.restore}

    def _blob(self, sha: str) -> bytes | None:
        row = self.store.db.execute("SELECT du_lieu FROM tep WHERE sha256=?", (sha,)).fetchone()
        return None if row is None else bytes(row[0])

    def verify_files(self) -> dict:
        """Check that every referenced asset exists in tep with the expected hash."""
        assets = self.platform.assets()
        missing, broken = [], []
        for sha, meta in sorted(assets.items()):
            data = self._blob(sha)
            if data is None:
                missing.append(sha)
            elif protocol.sha256(data) != sha or len(data) != meta["kich_thuoc"]:
                broken.append(sha)
        return {"tong": len(assets), "byte": sum(a["kich_thuoc"] for a in assets.values()), "thieu": missing,
                "hong": broken, "khop": not missing and not broken}

    def safeguard_platform(self, state: PlatformState | None = None) -> PlatformState:
        """Read-only access projection for one prefix. Never change Chat or the cached replay."""
        state = self.platform if state is None else state
        if not self.retained:
            return state
        view = copy.copy(state)
        view.messages = state.messages.copy()
        for tin, event_id in self.retained.items():
            message = state.messages.get(tin)
            if message and message["thu_hoi"] and message["thu_hoi"]["id"] == event_id:
                # PlatformState.access checks the withdrawal before individual legacy restrictions.
                # Lift only that first check and keep the effective milestone for Core history.
                view.messages[tin] = {**message, "thu_hoi": None, "moc_thu_hoi": int(event_id[1:])}
        return view

    def withdrawal_status(self, event: dict) -> dict:
        if event["loai"] != "thu_hoi_tin":
            return {}
        return self._withdrawal_info(event["tin"], event["id"])

    def _withdrawal_info(self, tin: str, event_id: str) -> dict:
        return {"thu_hoi": True, "moc_thu_hoi": int(event_id[1:]), "giu_noi_dung": self.retained.get(tin) == event_id}

    def safeguard_view(self) -> list[dict]:
        messages = self.safeguard_platform().safeguard_view()
        for item in messages:
            tin = item["tin"]
            withdrawal = self.platform.messages[tin]["thu_hoi"]
            if withdrawal:
                item.update(self._withdrawal_info(tin, withdrawal["id"]))
        return messages

    def fetch(self, role: str, who: str | None, tin: str, code: str, source: str) -> tuple[dict, bytes]:
        """Gate file access and record allowed and blocked reads in truy_cap."""
        if not self.rich:
            raise Refused("phien_cu_chi_van_ban", STATUS["phien_cu_chi_van_ban"])
        platform = self.safeguard_platform() if role == SAFEGUARD else self.platform
        part, reason = platform.access(role, str(tin), str(code))
        data = None
        if part is not None and part["loai"] != "tep":
            part, reason = None, "phan_khong_phai_tep"
        if part is not None:
            data = self._blob(part["tai_san"])
            if data is None:
                reason = "tep_thieu"
            elif protocol.sha256(data) != part["tai_san"]:
                reason = "tep_hong"
            if reason:
                self.byte_state[part["tai_san"]] = "thieu" if reason == "tep_thieu" else "hong"
            else:
                self.byte_state.pop(part["tai_san"], None)
        with self.store.write(durable=False) as db:
            number = db.execute("SELECT COUNT(*) FROM truy_cap WHERE phien=?", (self.id,)).fetchone()[0]
            db.execute("INSERT INTO truy_cap VALUES (?,?,?,?,?,?,?,?,?,?)",
                       (self.id, number, time.time_ns(), role, who, str(tin), str(code),
                        part["tai_san"] if part else None, source, reason or "cho_phep"))
        if reason:
            raise Refused(reason, STATUS.get(reason, 400))
        return part, data

    def access_log(self) -> list[dict]:
        keys = ("so", "wall", "vai", "nguoi", "tin", "phan", "tai_san", "nguon", "ket_qua")
        return [dict(zip(keys, row)) for row in self.store.db.execute(
            "SELECT so, wall, vai, nguoi, tin, phan, tai_san, nguon, ket_qua FROM truy_cap WHERE phien=? ORDER BY so",
            (self.id,))]

    def platform_events(self, end: int | None = None) -> list[dict]:
        end = self.engine.next_tick if end is None else end
        return [event for op in self.ops if op["tick"] is not None
                for event in op["du_lieu"].get("nen_tang", []) if event["gio_giao"] < max(end, 1)]

    def export_platform(self, end: int | None = None, with_bytes: bool = True) -> dict:
        """Export processed platform ticks for simulator.messaging.replay.
        """
        if not self.rich:
            raise Refused("phien_cu_chi_van_ban", STATUS["phien_cu_chi_van_ban"])
        end = max(self.engine.next_tick if end is None else end, 1)
        events = self.platform_events(end)
        state = PlatformState()
        for event in events:
            state.apply(event)
        assets = {}
        for sha, meta in sorted(state.assets().items()):
            assets[sha] = dict(meta)
            if with_bytes:
                data = self._blob(sha)
                assets[sha]["base64"] = base64.b64encode(data).decode("ascii") if data is not None else None
        return {"schema": self.format, "hu_cau": True, "ket_thuc": end, "nen_tang": self.engine.stream(end)["nen_tang"],
                "phep_chieu": protocol.PROJECTION, "phien": self.id, "su_kien": copy.deepcopy(events),
                "tai_san": assets,
                "pham_vi": "Các nhịp đã xử lý (< ket_thuc). Thao tác ở nhịp đang mở và thao tác máy chủ từ chối không có "
                           "trong luồng."}

    def outage(self, on: bool, request: str) -> dict:
        if (dup := self._start(request, "tam_loi", None,
                               lambda op: op["ket_qua"]["tam_loi"] == bool(on))) is not None:
            return dup
        return self._record("tam_loi", None, request, [], {"tam_loi": bool(on), "nhip": self.open_tick,
                                                          "_cau_hinh": {"bat": bool(on)}},
                            tick=self.open_tick)["ket_qua"]

    @property
    def can_revoke(self) -> bool:
        state = True
        for op in self.ops:
            for event in op["du_lieu"].get("su_kien", []):
                if event["loai"] == "kha_nang":
                    state = event["cho_go"]
        return state

    # Ticks
    def tick(self) -> int:
        """Close the tick, save changed state and timing, and return the new trace row count."""
        if self.engine.next_tick != self.open_tick:
            raise RuntimeError("session and engine ticks differ")
        rows = self.engine.step()
        self.open_tick = self.engine.next_tick
        if rows or self.save_error or self._stamps_changed() or self.open_tick % 20 == 0:
            self._persist()
        return len(rows)

    def _stamps_changed(self) -> bool:
        return any(self._saved.get(lenh) != _dumps(data) for lenh, data in self.engine.stamps.items())

    def save(self) -> None:
        """Write tick state not yet in the file. Raises when the store refuses it; calling again is safe."""
        self._persist()

    def _persist(self) -> None:
        """Write new trace rows, timing stamps and the tick cursor in one transaction.

        The in-memory cursors move only after COMMIT, so a failed write is written again by the next call.
        A diverged session keeps its stored trace as it was: rows rebuilt from changed data never replace it.
        """
        if self.diverged is not None:
            return
        rows, stamps = len(self.engine.rows), {}
        try:
            with self.store.write(durable=False, wait=False) as db:     # Rebuilt from the stored operations.
                for index in range(self.persisted_rows, rows):
                    row = self.engine.rows[index]
                    db.execute("INSERT OR REPLACE INTO vet VALUES (?,?,?,?,?)",
                               (self.id, index, row["gio_giao"], _dumps(row), _dumps(self.engine.inputs[index])))
                for lenh, data in self.engine.stamps.items():
                    text = _dumps(data)
                    if self._saved.get(lenh) != text:
                        db.execute("INSERT OR REPLACE INTO moc VALUES (?,?,?)", (self.id, lenh, text))
                        stamps[lenh] = text
                db.execute("UPDATE phien SET next_tick=? WHERE id=?", (self.engine.next_tick, self.id))
        except Exception as exc:
            if self.save_error is None:
                print(f"Phiên {self.id}: chưa ghi được kho ({type(exc).__name__}: {exc}).", file=sys.stderr, flush=True)
            self.save_error = store_fault(exc)
            raise
        if self.save_error is not None:
            print(f"Phiên {self.id}: đã ghi lại được kho.", file=sys.stderr, flush=True)
        self.persisted_rows, self.save_error = rows, None
        self._saved.update(stamps)

    def ack(self, who: str, lenh: int, tab: str | None = None) -> dict:
        """Acknowledge rendering of the card state created by lenh."""
        log = self.engine.plat.log
        if not isinstance(lenh, int) or not 0 <= lenh < len(log) or log[lenh]["lenh"].get("nguoi_nhan") != who:
            raise Refused("lenh_khong_thuoc_nguoi_nay", 403)
        stamp = self.engine.stamps.setdefault(lenh, {})
        if "trinh_duyet" not in stamp:
            stamp["trinh_duyet"] = time.time_ns()
            stamp["tab"] = tab if tab in ("visible", "hidden") else None
            self._persist()
        return {"ok": True}

    # Replay and parity checks
    def replay(self, system: str) -> dict:
        """Retired. Replay ran a retired system over the pre-gate stream; saved replays stay readable."""
        raise Refused("core_cu_da_tat", 410)

    def _platform_check(self, exported: dict, result: dict, stream: dict) -> dict:
        """Group D checks whether independent replay reproduces the V1 stream, platform truth and file bytes."""
        end = exported["ket_thuc"]
        live_summary = self.platform.summary(end - 1)
        files = result["tep"]
        wanted = sorted(_stream_assets(exported))
        hashes_ok = not files["thieu"] and all(files["bam"].get(k) == k for k in wanted)
        parts = {"luong_hop_le": {"khop": not result["loi"], "loi": result["loi"][:20]},
                 "chieu_v1": {"khop": result["luong_v1"] == stream,
                              "so_phien": len(stream["su_kien"]), "so_simulator": len(result["luong_v1"]["su_kien"]),
                              "lech_dau_tien": _first_event_diff(stream["su_kien"], result["luong_v1"]["su_kien"])},
                 "su_that_nen_tang": {"khop": result["nen_tang"] == live_summary,
                                      "so_tin": len(live_summary["tin"])},
                 "byte_tep": {"khop": hashes_ok, "tong": files["tong"], "thieu": files["thieu"]}}
        if self.v2:   # Compare phase 2–3 relations separately to localize discrepancies.
            def pick(summary, key):
                return {tin: m[key] for tin, m in summary["tin"].items() if key in m}
            keys = (("tra_loi", "quan_he_tra_loi"), ("bien_nhan", "bien_nhan"))
            if self.v3:
                keys += (("hoi_thoai", "hoi_thoai_cua_tin"), ("chuyen_tiep", "quan_he_chuyen_tiep"))
                parts["cac_hoi_thoai"] = {"khop": live_summary.get("cac_hoi_thoai") == result["nen_tang"].get("cac_hoi_thoai"),
                                          "so_phien": len(live_summary.get("cac_hoi_thoai") or {}),
                                          "so_simulator": len(result["nen_tang"].get("cac_hoi_thoai") or {})}
            for key, label in keys:
                live, again = pick(live_summary, key), pick(result["nen_tang"], key)
                parts[label] = {"khop": live == again, "so_phien": sum(len(v) if key == "bien_nhan" else 1
                                                                      for v in live.values()),
                                "so_simulator": sum(len(v) if key == "bien_nhan" else 1 for v in again.values())}
        return {"khop": all(p["khop"] for p in parts.values()), **parts,
                "su_kien_nen_tang": len(exported["su_kien"]), "phep_chieu": protocol.PROJECTION,
                "_sim": result["mo_phong"]}

    def environment_report(self) -> dict:
        """Record browser and wall-clock behavior outside deterministic comparisons."""
        accepted = [e["so"] for e in self.engine.plat.log if e["chap_nhan"] and e["ap_dung_ns"] is not None]
        acked = [so for so in accepted if "trinh_duyet" in self.engine.stamps.get(so, {})]
        return {"lenh_da_ap_dung": len(accepted), "trinh_duyet_xac_nhan": len(acked),
                "chua_xac_nhan": [so for so in accepted if so not in acked],
                "thao_tac_may_chu_tu_choi": len(self.rejections),
                "ghi_chu": ["Đồng hồ thực, thời điểm nhịp đóng, độ trễ thăm dò của trình duyệt và xác nhận đã vẽ không "
                            "được so với Simulator.",
                            "Yêu cầu gửi lại cùng mã được máy chủ khử trùng trước khi thành sự kiện; thao tác bị máy chủ "
                            "từ chối không vào luồng.",
                            "Tab đóng hoặc ẩn có thể không gửi xác nhận đã vẽ; lệnh và màn hình phía máy chủ vẫn đủ."]}


def _brief(report: dict | None) -> dict | None:
    if report is None:
        return None
    out = {"khop": report["khop"],
           "ngu_nghia_xu_ly": {k: v["khop"] for k, v in report["ngu_nghia_xu_ly"].items()},
           "vong_doi_canh_bao": {k: v["khop"] for k, v in report["vong_doi_canh_bao"].items()}}
    if "nen_tang" in report:
        out["nen_tang"] = _brief_platform(report["nen_tang"])
    return out


def _brief_platform(report: dict) -> dict:
    return {k: v["khop"] for k, v in report.items() if isinstance(v, dict) and "khop" in v}


def _stream_assets(stream: dict) -> dict:
    state = PlatformState()
    for event in stream["su_kien"]:
        state.apply(event)
    return state.assets()


def _first_event_diff(left: list, right: list) -> dict | None:
    for index in range(max(len(left), len(right))):
        a = left[index] if index < len(left) else None
        b = right[index] if index < len(right) else None
        if a != b:
            return {"vi_tri": index, "phien": a, "phat_lai": b}
    return None
