"""Run the loopback-only messaging Lab, Inspector and tick clock.

Each chat URL identifies one fictional participant. Check authorship for edits
and withdrawals and membership for phase 3 threads. Return only messages and
cards for the caller's conversations. Inspector uses a separate route with a
session-wide view.

Operator routes (session list and creation, /lab, /inspect and their APIs) require the operator cookie when the
server has an operator key. Chat routes only need the participant token and never return another role's token.
Retired system activation and replay answer 410. Legacy Inspector V2/V3/V4 views have no routes.
"""

import base64
import binascii
from contextlib import contextmanager
import errno
import hashlib
import json
import mimetypes
import re
import secrets
import sqlite3
import sys
import tempfile
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import time
import traceback
import unicodedata
from http.cookies import SimpleCookie
from urllib.parse import parse_qs, quote, urlparse

from simulator.lab import scenario
from simulator.lab.core_runs import NORMAL, Runs
from simulator.lab.lab_systems import NO_CORE
from simulator.lab.layers import four_layers, v1_versions
from simulator.lab.metrics import percentiles
from simulator.lab.session import (FORMAT2, FORMAT3, SAFEGUARD, Refused, Session, Store, _brief, store_fault,
                                   unreadable)
from simulator.lab.store_lock import StoreLock
from simulator.messaging import protocol

STATIC = Path(__file__).with_name("static")
# Keep stale or restored files for retired systems inaccessible through /static.
RETIRED_VIEWS = {"inspect-v2.js", "inspect-v3.js", "inspect-v4.js", "start-v4.js",
                 "v4.html", "v4.css", "v3-example.json", "v4-example.json"}
PAGES = {"/": "home.html", "/lien-ket": "lien-ket.html"}
COOKIE = "lab_dk"      # The one name builds before S4 set for every store. Still accepted when it carries this key.
RETIRED = "core_cu_da_tat"
DIVERGED_EXPORT = ("Dữ liệu lưu của phiên này đã lệch so với lúc ghi nên Lab không lưu thành tệp: tệp sẽ mang theo nội "
                   "dung đã bị đổi. Hãy dùng tệp đã lưu từ trước khi lệch, hoặc tạo phiên mới.")
READ_FIELDS = {"doc_duoc", "quyen", "quyen_phan", "quyen_chon", "safeguard_doc_duoc"}
SMALL_BODY = 64_000
UPLOAD_BODY = 15_000_000     # Allow one 10 MiB file after base64 encoding plus text and JSON overhead.
UPLOAD_BODY_2 = 36_000_000   # lab-messaging/2 allows 25 MiB of files per message before base64 and framing.
CSP = "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' blob:; media-src 'self' blob:"
FILE_CSP = "default-src 'none'; img-src 'self'; media-src 'self'; style-src 'unsafe-inline'; sandbox"
INLINE = ("anh", "am_thanh", "video")    # Inline formats only. Download other types.
SAVE_RETRY_NS = 1_000_000_000           # A session that could not be saved tries again once a second.


class Lab:
    """Guard all live sessions and tick state with store.lock."""

    def __init__(self, db_path: str, run_clock: bool = True, mode: str = NORMAL, hooks: dict | None = None,
                 operator_key: str | None = None, store_lock: StoreLock | None = None):
        self.store_lock = store_lock or StoreLock(db_path)     # Before the first write. Raises StoreBusy.
        self.store = Store(db_path)
        self.lock = self.store.lock
        self.sessions: dict[str, Session] = {}
        self.checked: dict[str, dict] = {}     # closed_faults() of sessions not opened since the start.
        self.schedule: dict[str, tuple[int, int]] = {}   # ID to anchor time in ns and anchor tick.
        self.loading = threading.Lock()   # One scenario file is stored at a time, so cleanup can't take another's bytes.
        # Uploads wait in an unnamed file beside the database, not in memory.
        self.spool = None if db_path == ":memory:" else str(Path(db_path).resolve().parent)
        with self.lock:
            self.sweep_uploads()   # A stop while a file was being opened leaves bytes behind.
        self.stop = threading.Event()
        self.operator_key = operator_key
        self.runs = Runs(self, mode, hooks)
        self.clock = threading.Thread(target=self._run_clock, daemon=True) if run_clock else None
        if self.clock:
            self.clock.start()
        self.runs.resume_all()

    def close(self):
        self.stop.set()
        if self.clock:
            self.clock.join(timeout=2)
        with self.lock:
            self.store.close()
        self.store_lock.release()

    def sweep_uploads(self) -> None:
        """Drop bytes written for a file that never became a session, unless something else uses them now.
        This is housekeeping: when the store refuses it, the bytes wait for the next start.
        """
        try:
            with self.store.write(durable=False) as db:
                for (sha,) in db.execute("SELECT sha256 FROM tep_cho").fetchall():
                    if not db.execute("SELECT 1 FROM thao_tac WHERE instr(du_lieu, ?) UNION ALL "
                                      "SELECT 1 FROM kich_ban WHERE instr(tep, ?) LIMIT 1", (sha, sha)).fetchone():
                        db.execute("DELETE FROM tep WHERE sha256=?", (sha,))
                db.execute("DELETE FROM tep_cho")
        except sqlite3.Error as exc:
            print(f"Chưa dọn được tệp mở dở ({exc}).", file=sys.stderr, flush=True)

    def session(self, sid: str) -> Session:
        if sid not in self.sessions:
            try:
                session = Session(self.store, sid)
                self.runs.divergence(session)     # Decide before any step or cleanup touches what is stored.
            except (Refused, sqlite3.Error, OSError):
                raise
            except Exception as exc:     # A stored value nothing can be built from. The raw text is for the log.
                print(f"Phiên {sid}: dữ liệu lưu không đọc được ({type(exc).__name__}: {exc}).", file=sys.stderr,
                      flush=True)
                raise Refused("phien_hong", 500) from exc
            self.sessions[sid] = session
            self.schedule[sid] = (time.monotonic_ns(), session.open_tick)
        return self.sessions[sid]

    def list_item(self, item: dict) -> None:
        """Add to one row of the session list what only the open session or its Core selection knows."""
        sid = item["id"]
        item["phien_cu"] = item["he"] != NO_CORE
        if sid in self.sessions:
            item.update(self.runs.faults(self.sessions[sid]))
        else:
            item.update(self.closed_faults(sid))
        selected = self.runs.selection(sid)
        spec = self.runs.specs.get(selected["core"]) if selected else None
        if selected:
            item["hoat_dong_cuoi"] = max(item["hoat_dong_cuoi"], selected["luc"])
        if not self.runs.specs and not item["phien_cu"] and not (selected and selected["core"]):
            item["core"] = {}
            return
        item["core"] = None if selected is None else {
            "dang_chon": selected["core"], "ten": spec.ten if spec else None, "ban": spec.ban if spec else None,
            "kha_dung": selected["core"] in self.runs.specs if selected["core"] else None}

    def closed_faults(self, sid: str) -> dict:
        """What opening this session would report, without opening it: no clock starts and nothing is written."""
        if sid not in self.checked:
            found = self.runs.stored_divergence(Session(self.store, sid, look=True))
            fault = {"su_co": {"lech": found}} if found else {}
            if found == "tep":     # Another session can put the bytes back.
                return fault
            self.checked[sid] = fault
        return self.checked[sid]

    def by_token(self, token: str) -> tuple[Session, str]:
        for session in self.sessions.values():
            if token in session.windows:
                return session, session.windows[token]
        for (sid, windows) in self.store.db.execute("SELECT id, cua_so FROM phien"):
            try:
                found = token in json.loads(windows)
            except (ValueError, TypeError):
                continue     # One damaged row does not close the other sessions' windows.
            if found:
                session = self.session(sid)
                return session, session.windows[token]
        raise Refused("cua_so_khong_hop_le", 404)

    def _run_clock(self):
        retry_at: dict[str, int] = {}
        while not self.stop.wait(0.005):
            with self.lock:
                now = time.monotonic_ns()
                for sid, session in list(self.sessions.items()):
                    self._advance_clock(sid, session, now, retry_at)
                self.runs.retry()

    def _advance_clock(self, sid: str, session: Session, now: int, retry_at: dict) -> None:
        """Close the ticks this session owes. A failure stays with this session and never ends the clock."""
        if session.clock_error is not None:
            return
        try:
            if session.save_error is not None:
                # This session's clock waits until the file holds what memory holds.
                if now >= retry_at.get(sid, 0):
                    retry_at[sid] = now + SAVE_RETRY_NS
                    session.save()
                    self.schedule[sid] = (now, session.open_tick)    # No burst of catch-up ticks after the wait.
                return
            anchor, base = self.schedule[sid]
            budget = 500
            while budget and now >= anchor + (session.open_tick - base + 1) * session.tick_ms * 1_000_000:
                session.tick()
                budget -= 1
            if not budget:   # Shift the anchor after a long stall instead of dispatching a burst.
                self.schedule[sid] = (now, session.open_tick)
        except Exception as exc:
            retry_at[sid] = now + SAVE_RETRY_NS
            if session.save_error is None:     # Not a failed write: running on could build on broken state.
                session.clock_error = f"{type(exc).__name__}: {exc}"
                print(f"Phiên {sid}: đồng hồ dừng ({session.clock_error}).", file=sys.stderr, flush=True)

    def tick_now(self, sid: str, count: int = 1) -> None:
        """For tests with the clock disabled only."""
        session = self.session(sid)
        for _ in range(count):
            session.tick()


# UI projections
def _person(session: Session, pid: str) -> dict:
    return next(p for p in session.people if p["id"] == pid)


def _windows(session: Session) -> dict:
    return {pid: f"/chat/{token}" for token, pid in session.windows.items()}


def _roles(session: Session) -> dict:
    """Operator view only: every role with its own chat token. Chat APIs keep each role's permissions."""
    names = {p["id"]: p for p in session.people}
    return {pid: {"ten": names[pid]["ten"], "bao_ve": names[pid]["bao_ve"], "token": token, "chat": f"/chat/{token}",
                  "api": f"/api/chat/{token}"} for token, pid in session.windows.items()}


def _chat_parts(token: str, item: dict, byte_state: dict | None = None) -> list[dict]:
    """Return text or gated file URLs for current parts. byte_loi records missing or corrupt bytes
    detected at restore or last read.
    """
    out = []
    byte_state = byte_state or {}
    for part in item["ban"][-1].get("phan", []):
        if part["loai"] == "chu":
            out.append({"ma": part["ma"], "loai": "chu", "noi_dung": part["noi_dung"]})
        else:
            out.append({"ma": part["ma"], "loai": "tep", "dang": part["dang"], "ten": part["ten"], "kieu": part["kieu"],
                        "kich_thuoc": part["kich_thuoc"], "tai_san": part["tai_san"],
                        "url": f"/api/chat/{token}/tep?tin={item['tin']}&phan={part['ma']}&v={part['tai_san'][:12]}"})
            if "nguon" in part:
                out[-1]["nguon"] = part["nguon"]
            if part["tai_san"] in byte_state:
                out[-1]["byte_loi"] = byte_state[part["tai_san"]]
    return out


def _reply_view(session: Session, all_messages: dict, reply: dict) -> dict:
    """Quote the exact reply target version unless withdrawn."""
    source = all_messages.get(reply["tin"])
    view = {"tin": reply["tin"], "ban": reply["ban"]}
    if source is None or not source["ban"]:
        return {**view, "trang_thai": "khong_co"}
    view["nguoi_gui"] = source["nguoi_gui"]
    if source["thu_hoi"]:
        return {**view, "trang_thai": "thu_hoi"}
    version = next((v for v in source["ban"] if v["ban"] == reply["ban"]), source["ban"][-1])
    parts = version.get("phan", [])
    view.update(trang_thai="da_sua" if source["ban"][-1]["ban"] > reply["ban"] else "con",
                noi_dung=protocol.text_of(parts),
                tep=[{"dang": p["dang"], "ten": p["ten"], "nguon": p.get("nguon")} for p in protocol.files_of(parts)])
    return view


def _receipt_view(session: Session, item: dict, me: str) -> dict:
    """Report server storage, client receipt and visible bubble status for this version. Include previous receipts separately.
    """
    last = item["ban"][-1]
    view = {"ban": last["ban"], "luu": last.get("wall"), **(session.receipt_status(item["tin"], last["ban"], me) or {})}
    if "doc" not in view:
        for older in reversed(item["ban"][:-1]):
            status = session.receipt_status(item["tin"], older["ban"], me) or {}
            if status:
                view["ban_cu"] = {"ban": older["ban"], "muc": "doc" if "doc" in status else "nhan"}
                break
    return view


def _forward_view(session: Session, all_messages: dict, item: dict, me: str) -> dict:
    """Show original author and version. Only source members receive a link and current source status.
    """
    ref = item["chuyen_tiep"]
    view = {"tac_gia": ref["tac_gia"], "tac_gia_ten": _person(session, ref["tac_gia"])["ten"], "ban": ref["ban"]}
    if me in session.platform.members(ref["hoi_thoai"]):
        source = all_messages.get(ref["tin"])
        gone = source is None or bool(source["thu_hoi"])
        current = None if gone else source["ban"][-1]["ban"]
        view["nguon"] = {"hoi_thoai": ref["hoi_thoai"], "tin": ref["tin"], "ban_hien_hanh": current,
                         "trang_thai": "thu_hoi" if gone else "da_sua" if current > ref["ban"] else "con",
                         "dieu_huong": not gone}
    return view


def _forwarded_to(session: Session, all_messages: dict, item: dict, me: str) -> list[dict]:
    """List copies forwarded by me only, keeping other participants' activity private."""
    out = []
    for other in all_messages.values():
        ref = other.get("chuyen_tiep")
        if ref and ref["tin"] == item["tin"] and other["nguoi_gui"] == me and other["ban"]:
            peer = next(m for m in session.platform.members(other["hoi_thoai"]) if m != me)
            out.append({"hoi_thoai": other["hoi_thoai"], "tin": other["tin"], "toi": _person(session, peer)["ten"],
                        "thu_hoi": bool(other["thu_hoi"])})
    return out


def _basis_message(ref: str, messages: dict, conv: str | None) -> dict | None:
    """Accept only real IDs. Even a numeric suffix could otherwise be a quoted account number."""
    if not isinstance(ref, str):
        return None
    match = re.fullmatch(r"(m[0-9]+)(?:@([0-9]+)|\.v([0-9]+)\.([cf][0-9]+))?", ref)
    if not match:
        return None
    tin, version, component_version, part = match.groups()
    msg = messages.get(tin)
    if not msg or not msg["ban"] or (conv is not None and msg.get("hoi_thoai") not in (None, conv)):
        return None
    if version or component_version:
        cited = next((v for v in msg["ban"] if str(v["ban"]) == (version or component_version)), None)
        if not cited or (part and not any(p["ma"] == part for p in cited.get("phan", []))):
            return None
    return msg


def _basis_status(card: dict, messages: dict, conv: str | None) -> list[dict]:
    """Current state in reference order, independent of the original command tick."""
    statuses = []
    for ref in card.get("can_cu") or []:
        msg = _basis_message(ref, messages, conv)
        if not msg:
            statuses.append({"tin": None, "thu_hoi": None, "moc_thu_hoi": None})
            continue
        gone = msg["thu_hoi"]
        # Earlier text-only stores have eN events, not pN platform milestones.
        point = int(gone["id"][1:]) if gone and gone["id"].startswith("p") else None
        statuses.append({"tin": msg["tin"], "thu_hoi": bool(gone), "moc_thu_hoi": point})
    return statuses


def _safe_checks(checks: list[str]) -> list[str]:
    """Keep the intent of known legacy advice without copying any interpolated text."""
    verify = "Xác minh với người gửi qua một kênh bạn đã biết."
    result = []
    for check in checks:
        if not isinstance(check, str):
            continue
        if check == "kiểm tra người gửi qua kênh khác":
            advice = "kiểm tra người gửi qua kênh khác"
        elif check.startswith("không gửi ") and check.endswith(" cho bất kỳ ai, kể cả người xưng là nhân viên"):
            advice = "Không chia sẻ mật khẩu hoặc mã xác thực."
        elif check.startswith("không đăng nhập hay nhập thông tin qua liên kết "):
            advice = "Không đăng nhập qua liên kết trong tin nhắn."
        elif check.startswith("gọi lại ") and " qua số đã biết để xác nhận người nhận" in check:
            advice = "Gọi lại số bạn đã biết để xác nhận người nhận trước khi chuyển tiền."
        else:
            advice = verify
        if advice not in result:
            result.append(advice)
    return result or [verify]


_QuoteUnits = tuple[set[str], set[str]]


def _quote_units(folded: str) -> _QuoteUnits:
    """Conservative overlap check for cards without per-quote provenance.

    Even a partial literal quote of a word shares an adjacent pair of letters.
    Also guard standalone letters, individual digits (account numbers can lose
    separators) and symbols. Common pairs can over-hide unrelated cards. Never
    use this check as attribution for newly generated or paraphrased content.
    """
    units = {c for c in folded if not c.isalpha() and not c.isspace()}
    for word in re.findall(r"[^\W\d_]+", folded):
        if len(word) == 1:
            units.add(word)
        else:
            units.update(a + b for a, b in zip(word, word[1:]))
    # Match one-letter words even if the other side embeds them in a longer word.
    return units, units.union(folded)


def _quote_forms(text: str) -> tuple[_QuoteUnits, _QuoteUnits]:
    """Keep the original comparison and also catch missing or shifted Vietnamese marks."""
    folded = unicodedata.normalize("NFKC", text).casefold()
    # Vietnamese đ does not decompose into d and a combining mark.
    plain = "".join(c for c in unicodedata.normalize("NFD", folded) if not unicodedata.combining(c))
    plain = unicodedata.normalize("NFC", plain.replace("đ", "d"))
    exact = _quote_units(folded)
    return exact, (exact if plain == folded else _quote_units(plain))


def _may_quote_withdrawal(card: dict, messages: dict, issued: int) -> bool:
    """Check every chat, including earlier edits and independently forwarded copies."""
    wording = None
    for message in messages.values():
        if not message["thu_hoi"]:
            continue
        if not message["ban"]:
            return True
        for version in message["ban"]:
            if version["nhip"] > issued:
                continue  # A later version could not have supplied this command.
            if protocol.files_of(version.get("phan", [])) or not version["noi_dung"]:
                return True  # No reliable text projection of attachments.
            if wording is None:
                fields = [card["noi_dung"], *card["muc_kiem"]]
                if not all(isinstance(field, str) for field in fields):
                    return True
                wording = _quote_forms(" ".join(fields))
            for (card_units, card_fragments), (units, fragments) in zip(wording, _quote_forms(version["noi_dung"])):
                if not card_units.isdisjoint(fragments) or not units.isdisjoint(card_fragments):
                    return True
    return False


def _card_screen(session: Session, me: str, conv: str | None, messages: dict, *, inspector=False) -> dict | None:
    """Project the platform's current card without changing the command or its display clock."""
    screen = session.engine.screen_entry(me, conv=conv)
    if not screen or not screen["the"]:
        return screen
    command = session.engine.plat.log[screen["so"]]
    if conv is None and session.v3:
        # The unfiltered screen is the last applied command for this recipient.
        conv = command["lenh"]["hoi_thoai"]
    card = screen["the"]
    statuses = _basis_status(card, messages, conv)
    recalled = any(m["thu_hoi"] and (conv is None or m.get("hoi_thoai") == conv) for m in messages.values())
    if inspector:
        return {**screen, "the": {**card, "trang_thai_can_cu": statuses, "co_tin_thu_hoi": recalled}}

    # A card may quote an uncited message, even within its checklist. Never send those
    # strings to Chat after a withdrawal. Invalid or out-of-scope refs are not display text.
    visible = [(ref, status) for ref, status in zip(card.get("can_cu") or [], statuses) if status["tin"]]
    generic = (len(visible) != len(statuses) or any(s["thu_hoi"] for s in statuses)
               or _may_quote_withdrawal(card, messages, command["gio"]))
    view = {**card, "can_cu": [ref for ref, _ in visible], "trang_thai_can_cu": [s for _, s in visible],
            "co_tin_thu_hoi": recalled, "loi_chung": generic}
    if generic:
        view["noi_dung"] = ("Bạn đã xác minh yêu cầu này chưa?" if card.get("loai_the") == "hoi"
                            else "Hãy dừng lại và kiểm tra trước khi làm theo yêu cầu.")
        view["muc_kiem"] = _safe_checks(card.get("muc_kiem", []))
    return {**screen, "the": view}


def _conversation_item(session: Session, conv: dict, me: str, all_messages: dict) -> dict:
    """Summarize peer, latest message, unseen incoming count and visible warning.
    """
    peer = next(m for m in conv["thanh_vien"] if m != me)
    items = sorted((m for m in all_messages.values() if m.get("hoi_thoai") == conv["hoi_thoai"] and m["ban"]),
                   key=lambda m: int(m["tin"][1:]))
    last = items[-1] if items else None
    preview = None
    if last is not None:
        parts = last["ban"][-1].get("phan", [])
        preview = {"tin": last["tin"], "nguoi_gui": last["nguoi_gui"], "thu_hoi": bool(last["thu_hoi"]),
                   "wall": last["wall"], "chuyen_tiep": "chuyen_tiep" in last,
                   "chu": None if last["thu_hoi"] else protocol.text_of(parts),
                   "tep": [] if last["thu_hoi"] else [{"dang": f["dang"], "ten": f["ten"], "nguon": f.get("nguon")}
                                                      for f in protocol.files_of(parts)]}
        if session.playback:
            preview["luc"] = session.event_time[last["ban"][0]["id"]]
    unread = sum(1 for m in items if m["nguoi_gui"] == peer and not m["thu_hoi"]
                 and session.platform.receipt(m["tin"], me, "doc", m["ban"][-1]["ban"]) is None)
    # Pending peer messages provide IDs and versions only.
    # Fetch trang_thai?hoi_thoai= and acknowledge only versions actually returned.
    # Never acknowledge from this list. Mark read only when the active chat bubble becomes visible.
    pending = [{"tin": m["tin"], "ban": m["ban"][-1]["ban"]} for m in items if m["nguoi_gui"] == peer and not m["thu_hoi"]
               and session.platform.receipt(m["tin"], me, "nhan", m["ban"][-1]["ban"]) is None]
    screen = _card_screen(session, me, conv["hoi_thoai"], all_messages)
    card = screen and screen["the"]
    question = bool(card and card.get("loai_the") == "hoi")
    view = {"id": conv["hoi_thoai"], "ban": _person(session, peer), "tin_cuoi": preview, "chua_xem": unread,
            "can_bao_nhan": pending, "canh_bao": bool(card) and not question}
    if question:
        view["cau_hoi"] = True
    return view


def chat_state(session: Session, me: str, token: str = "", conv: str | None = None) -> dict:
    """Return chat state for me. In phase 3 include my conversation list and one membership-checked thread, defaulting to the first.
    """
    all_messages = session.messages()
    if session.v3:
        mine = session.conversations_of(me)
        current = next((c for c in mine if c["hoi_thoai"] == conv), mine[0])
        conv = current["hoi_thoai"]
        other = _person(session, next(m for m in current["thanh_vien"] if m != me))
    else:
        other = next(p for p in session.people if p["id"] != me)
    messages = []
    for item in sorted(all_messages.values(), key=lambda m: int(m["tin"][1:])):
        if not item["ban"]:
            continue
        if session.v3 and item.get("hoi_thoai") != conv:
            continue
        last = item["ban"][-1]
        gone = bool(item["thu_hoi"])
        entry = {"tin": item["tin"], "nguoi_gui": item["nguoi_gui"], "cua_toi": item["nguoi_gui"] == me,
                 "noi_dung": None if gone else last["noi_dung"], "ban": last["ban"],
                 "da_sua": last["ban"] > 1, "thu_hoi": gone,
                 "wall": item["wall"]}
        if session.playback:
            entry["luc"] = session.event_time[item["ban"][0]["id"]]
            if gone:
                entry["luc_thu_hoi"] = session.event_time[item["thu_hoi"]["id"]]
        if session.rich:
            entry["phan"] = [] if gone else _chat_parts(token, item, session.byte_problems())
        if session.v2:
            if not gone and entry["noi_dung"]:
                entry["lien_ket"] = protocol.links_of(entry["noi_dung"])
            if not gone and "tra_loi" in item:
                entry["tra_loi"] = _reply_view(session, all_messages, item["tra_loi"])
            if entry["cua_toi"] and not gone:
                entry["bien_nhan"] = _receipt_view(session, item, me)
            elif not gone:
                entry["da_bao"] = [level for level in protocol.RECEIPTS
                                   if session.platform.receipt(item["tin"], me, level, last["ban"]) is not None]
        if session.v3:
            if "chuyen_tiep" in item:
                entry["chuyen_tiep"] = _forward_view(session, all_messages, item, me)
            sent_on = _forwarded_to(session, all_messages, item, me)
            if sent_on:
                entry["da_chuyen_tiep"] = sent_on
        messages.append(entry)
    screen = _card_screen(session, me, conv if session.v3 else None, all_messages)
    out = {"phien": session.id, "ten_phien": session.name, "toi": _person(session, me),
           "ban": other, "nhip": session.open_tick, "tick_ms": session.tick_ms, "tin": messages, "the": screen,
           "he": session.system, "dinh_dang": session.format, "gioi_han": session.limits(),
           "tinh_nang": {k: v for k, v in session.rules.items() if isinstance(v, bool)}}
    if session.playback:
        out["dang_phat"] = session.playback.pending
        # The story's day, like a phone's date: the list shows the date of anything older.
        out["ngay_truyen"] = max(session.event_time.values(), default="")[:10]
    if session.v3:
        out["hoi_thoai"] = conv
        out["cac_hoi_thoai"] = [_conversation_item(session, c, me, all_messages) for c in session.conversations_of(me)]
    return out


def _chat_conversation(session: Session, me: str, conv, kind: str) -> str | None:
    """Reject and log attempts to view conversations outside the caller's membership."""
    if not session.v3 or conv is None:
        return None
    if conv not in session.platform.conversations:
        raise Refused("hoi_thoai_khong_ton_tai", 404)
    if me not in session.platform.members(conv):
        session.refuse(me, kind, None, "khong_trong_hoi_thoai", {"hoi_thoai": conv})
        raise Refused("khong_trong_hoi_thoai", 403)
    return conv


def _command(session: Session, entry: dict, messages: dict) -> dict:
    stamps = session.engine.stamps.get(entry["so"], {})
    applied = entry["ap_dung_ns"] is not None
    return {"so": entry["so"], "gio": entry["gio"], "sau_giao": entry["sau_giao"], "lenh": entry["lenh"],
            "trang_thai_can_cu": _basis_status(entry["lenh"], messages, entry["lenh"].get("hoi_thoai")),
            "chap_nhan": entry["chap_nhan"], "ly_do": entry["ly_do"], "hien_tu": entry["hien_tu"],
            "phien_ban": entry.get("phien_ban"), "da_ap_dung": applied,
            "trang_thai": ("tu_choi" if not entry["chap_nhan"] else "da_hien" if applied else "cho_hien"),
            "ket_qua": _outcome(session, entry, stamps), "moc": stamps, "ms": _durations(stamps)}


def _outcome(session: Session, entry: dict, stamps: dict) -> dict:
    """Distinguish command intent from outcome. Rejected commands leave
    the card unchanged and pending commands await their display tick.
    For tu_choi, the_may_chu refers to the send tick. For cho_ap_dung
    it refers to the current tick. In both cases xac_nhan refers to
    the originating command and acknowledgment time. After
    application, distinguish da_ap_dung_chua_xac_nhan and
    da_ap_dung_da_xac_nhan. A hidden or closed tab may never report a
    render. Server state cannot establish human observation.
    """
    if entry["chap_nhan"] and entry["ap_dung_ns"] is not None:
        return {"ma": "da_ap_dung_da_xac_nhan" if "trinh_duyet" in stamps else "da_ap_dung_chua_xac_nhan",
                "nhip": entry["hien_tu"]}
    rejected = not entry["chap_nhan"]
    recipient = entry["lenh"].get("nguoi_nhan")
    tick = entry["gio"] if rejected else session.engine.next_tick - 1
    # Server card for the command recipient and conversation.
    held = session.engine.screen_entry(recipient, tick, entry["lenh"].get("hoi_thoai")) if recipient else None
    moment = stamps.get("nhan") if rejected else None      # None compares with the current time.
    return {"ma": "tu_choi" if rejected else "cho_ap_dung", "nhip": tick,
            "the_may_chu": None if held is None else held["the"],
            "lenh_the": None if held is None else held["so"],
            "xac_nhan": _ack(session, held, moment)}


def _ack(session: Session, held: dict | None, moment: int | None) -> dict:
    """Check rendering acknowledgments
    for the command responsible for
    the current server card.
    Distinguish no command, pending
    and confirmed.
    """
    if held is None:
        return {"ma": "khong_co_lenh"}
    stamp = session.engine.stamps.get(held["so"], {})
    if "trinh_duyet" not in stamp:
        return {"ma": "chua_xac_nhan", "lenh": held["so"]}
    when = stamp["trinh_duyet"]
    code = ("da_xac_nhan" if moment is None or when <= moment else "xac_nhan_sau")
    return {"ma": code, "lenh": held["so"], "luc": when, "tab": stamp.get("tab")}


def _durations(stamps: dict) -> dict:
    def gap(a, b):
        return round((stamps[b] - stamps[a]) / 1e6, 2) if a in stamps and b in stamps else None
    return {"thao_tac_den_giao": gap("thao_tac", "giao"), "giao_den_nhan": gap("giao", "nhan"),
            "nhan_den_ap_dung": gap("nhan", "ap_dung"), "ap_dung_den_trinh_duyet": gap("ap_dung", "trinh_duyet"),
            "thao_tac_den_trinh_duyet": gap("thao_tac", "trinh_duyet"), "giao_den_ap_dung": gap("giao", "ap_dung")}


def inspect_state(session: Session, since: int) -> dict:
    engine = session.engine
    rows = [{"i": i, "dong": engine.rows[i], "dau_vao": engine.inputs[i]} for i in range(since, len(engine.rows))]
    messages = session.messages()
    commands = [_command(session, entry, messages) for entry in engine.plat.log]
    replays = [{"id": rid, "he": system, "tao_luc": created, "ket_thuc": end,
                "tuong_duong": _brief(json.loads(result)["tuong_duong"]),
                "so_sanh_he": json.loads(result)["so_sanh_he"]}
               for rid, system, created, end, result in session.store.db.execute(
                   "SELECT id, he, tao_luc, ket_thuc, ket_qua FROM phat_lai WHERE phien=? ORDER BY tao_luc",
                   (session.id,))]
    durations = {key: percentiles([c["ms"][key] for c in commands if c["ms"][key] is not None])
                 for key in ("giao_den_ap_dung", "ap_dung_den_trinh_duyet", "thao_tac_den_trinh_duyet")}
    return {"phien": {"id": session.id, "ten": session.name, "he": session.system, "tick_ms": session.tick_ms,
                      "tre_hien_thi": engine.config["tre_hien_thi"], "nhip": session.open_tick,
                      "nguoi": session.people, "cua_so": _windows(session), "tam_loi": engine.outage,
                      "cho_go": session.can_revoke, "khoi_phuc": session.restore, "tao_luc": session.created},
            "tin": sorted(messages.values(), key=lambda m: int(m["tin"][1:])),
            "dong": rows, "tong_dong": len(engine.rows), "lenh": commands,
            "man_hinh": {p["id"]: _card_screen(session, p["id"], None, messages, inspector=True) for p in session.people},
            "hoi_thoai": list(session.platform.conversations.values()) if session.rich else [],
            "man_hinh_hoi_thoai": {
                p["id"]: {c["hoi_thoai"]: _card_screen(session, p["id"], c["hoi_thoai"], messages, inspector=True)
                          for c in session.conversations_of(p["id"])}
                for p in session.people} if session.v3 else None,
            "tu_choi": [{"so": op["so"], "nguoi": op["nguoi"], "loai": op["loai"], **op["ket_qua"], "wall": op["wall"]}
                        for op in session.rejections],
            "thao_tac": [{"so": op["so"], "nhip": op["tick"], "nguoi": op["nguoi"], "loai": op["loai"],
                          "ket_qua": op["ket_qua"], "wall": op["wall"],
                          "su_kien": [e["id"] for e in op["du_lieu"].get("su_kien", [])],
                          "nen_tang": [e["id"] for e in op["du_lieu"].get("nen_tang", [])]}
                         for op in session.ops if op["tick"] is not None],
            "phat_lai": replays, "do_tre": durations, "moi_truong": session.environment_report(),
            "dinh_dang": session.format, "bon_lop": four_layers(session), "ban_v1_nhan": v1_versions(session),
            "byte": session.byte_report() if session.rich else None,
            "chieu": session.projection.origin if session.rich else None,
            "truy_cap": session.access_log() if session.rich else [],
            "gioi_han": session.limits(),
            "tinh_nang": {k: v for k, v in session.rules.items() if isinstance(v, bool)}}


RECEIVED_SCHEMA = "lab-dau-vao-sau-cong/1"


def received_inputs(session: Session) -> dict:
    """Show actual gated input per turn. Blocked parts retain metadata only (an_noi_dung)."""
    engine = session.engine
    return {"schema": RECEIVED_SCHEMA, "hu_cau": True, "phien": session.id, "he": session.system,
            "ket_thuc": engine.next_tick,
            "pham_vi": "Những gì hệ thực nhận sau cổng quyền nền tảng, theo lượt xử lý (lượt hẹn giờ không có sự kiện). "
                       "Không dùng để phát lại: luồng phát lại là luồng V1 trước cổng.",
            "luot": [{"luot": i, "nhip": engine.rows[i].get("gio_giao"), "su_kien": engine.inputs[i]}
                     for i in range(len(engine.rows))]}


def replay_detail(session: Session, rid: str) -> dict:
    row = session.store.db.execute("SELECT he, ket_thuc, luong, ket_qua FROM phat_lai WHERE id=? AND phien=?",
                                   (rid, session.id)).fetchone()
    if row is None:
        raise Refused("phat_lai_khong_ton_tai", 404)
    result = json.loads(row[3])
    return {"id": rid, "he": row[0], "ket_thuc": row[1], "luong": json.loads(row[2]), **result}


# ---- HTTP ----
def cookie_name(key: str) -> str:
    """One cookie per store. Browsers share cookies between ports, so a common name let one Lab sign the other out."""
    return f"{COOKIE}_{hashlib.sha256(key.encode()).hexdigest()[:12]}"


def operator_cookie(key: str) -> str:
    return f"{cookie_name(key)}={key}; HttpOnly; SameSite=Strict; Path=/"


class Handler(BaseHTTPRequestHandler):
    lab: Lab = None
    old_cookie = False
    server_version = "SafeguardLab/1"

    def log_message(self, format, *args):   # Suppress logging but return errors to the browser.
        pass

    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
        return host in ("127.0.0.1", "localhost", "::1")

    def _send(self, status: int, body: bytes, ctype: str, extra: dict | None = None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        extra = dict(extra or {})
        if self.old_cookie:     # Move a browser signed in by an earlier build to this store's own name.
            extra.setdefault("Set-Cookie", operator_cookie(self.lab.operator_key))
        self.send_header("Content-Security-Policy", extra.pop("Content-Security-Policy", CSP))
        for key, value in extra.items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, value, extra=None):
        self._send(status, json.dumps(value, ensure_ascii=False).encode(), "application/json; charset=utf-8", extra)

    def _file(self, body: FileBody, headers: dict | None = None):
        """Serve recognized image, audio and video bytes inline. Download other types or requests with tai=1.
        """
        part = body.part
        inline = part["dang"] in INLINE and not body.download
        name = part["ten"]
        ascii_name = "".join(ch if 32 <= ord(ch) < 127 and ch not in '"\\;' else "_" for ch in name) or "tep"
        disposition = (f'{"inline" if inline else "attachment"}; filename="{ascii_name}"; '
                       f"filename*=UTF-8''{quote(name, safe='')}")
        ctype = part["kieu"] if inline or part["dang"] == "pdf" else "application/octet-stream"
        extra = {**(headers or {}), "Content-Disposition": disposition, "Content-Security-Policy": FILE_CSP}
        data, status = body.data, 200
        if inline and part["dang"] in ("am_thanh", "video"):
            extra["Accept-Ranges"] = "bytes"
            wanted = _byte_range(self.headers.get("Range"), len(data))
            if wanted == "khong_thoa":
                return self._send(416, b"", ctype, {**extra, "Content-Range": f"bytes */{len(data)}"})
            if wanted is not None:
                start, end = wanted
                data, status = data[start:end + 1], 206
                extra["Content-Range"] = f"bytes {start}-{end}/{len(body.data)}"
        self._send(status, data, ctype, extra)

    def _static(self, name: str):
        path = (STATIC / name).resolve()
        if STATIC.resolve() not in path.parents or path.name in RETIRED_VIEWS or not path.is_file():
            return self._json(404, {"loi": "khong_tim_thay"})
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype == "application/javascript":
            ctype += "; charset=utf-8"
        self._send(200, path.read_bytes(), ctype)

    def _drain(self, length: int) -> None:
        """Read an oversized request so the client receives HTTP 413 instead of a dropped connection."""
        while length > 0:
            chunk = self.rfile.read(min(length, 1 << 20))
            if not chunk:
                break
            length -= len(chunk)

    @contextmanager
    def _upload(self):
        """Stream a scenario file of up to about 224 MiB to disk. The file has no name and goes with the request."""
        length = int(self.headers.get("Content-Length") or 0)
        if length > scenario.MAX_PACKAGE:
            self.close_connection = True
            if length <= 2 * scenario.MAX_PACKAGE:
                self._drain(length)
            raise Refused(scenario.TOO_LARGE, 413)
        with tempfile.TemporaryFile(dir=self.lab.spool) as stream:
            left = length
            while left > 0:
                chunk = self.rfile.read(min(left, 1 << 20))
                if not chunk:
                    raise scenario.Invalid(scenario.BROKEN)
                left -= len(chunk)
                try:
                    stream.write(chunk)
                    stream.flush()
                except OSError:
                    self.close_connection = True
                    self._drain(left)     # So that the browser receives the answer, not a dropped connection.
                    raise
            yield stream, length

    def _body(self, limit: int = SMALL_BODY) -> dict:
        if not (self.headers.get("Content-Type") or "").startswith("application/json"):
            raise Refused("can_json", 415)
        length = int(self.headers.get("Content-Length") or 0)
        if length > limit:
            self.close_connection = True
            if length <= 2 * UPLOAD_BODY_2:
                self._drain(length)
            raise Refused("qua_lon", 413)
        try:
            value = json.loads(self.rfile.read(length) or b"{}")
            # JSON accepts escaped lone surrogates. Reject before storing or building a response.
            def check(text):
                if isinstance(text, str):
                    if re.search(r"[\ud800-\udfff]", text):
                        raise Refused("ky_tu_hong")
                elif isinstance(text, (dict, list)):
                    for item in text:
                        check(item)
                        if isinstance(text, dict):
                            check(text[item])
            check(value)
        except (ValueError, RecursionError):
            raise Refused("json_khong_hop_le") from None
        if not isinstance(value, dict):
            raise Refused("json_khong_hop_le")
        return value

    def do_GET(self):
        with self.lab.store.request():
            self._dispatch("GET")

    def do_POST(self):
        with self.lab.store.request():
            self._dispatch("POST")

    def _operator_ok(self) -> bool:
        key = self.lab.operator_key
        if key is None:
            return True
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie") or "")
        except Exception:
            return False
        def carries(name):
            value = cookie[name].value if name in cookie else ""
            return secrets.compare_digest(value.encode(), key.encode())

        if carries(cookie_name(key)):
            return True
        self.old_cookie = carries(COOKIE)
        return self.old_cookie

    @staticmethod
    def _participant_route(method: str, parts: list) -> bool:
        """Routes that a participant token or a public asset authorizes by itself."""
        if parts[:1] == ["static"] or (len(parts) == 2 and parts[0] == "chat"):
            return True
        return parts[:2] == ["api", "chat"]

    def _dispatch(self, method: str):
        self.old_cookie = False
        if not self._host_ok():
            return self._json(403, {"loi": "host_khong_hop_le"})
        url = urlparse(self.path)
        parts = [p for p in url.path.split("/") if p]
        query = {k: v[-1] for k, v in parse_qs(url.query).items()}
        key = self.lab.operator_key
        if method == "GET" and url.path == "/" and key is not None and "dk" in query:
            if not secrets.compare_digest(query["dk"].encode(), key.encode()):
                return self._json(403, {"loi": "khoa_dieu_khien_sai"})
            return self._send(303, b"", "text/plain; charset=utf-8", {
                "Location": "/", "Set-Cookie": operator_cookie(key)})
        if not self._participant_route(method, parts) and not self._operator_ok():
            return self._json(403, {"loi": "can_quyen_dieu_khien",
                                    "chi_tiet": "Mở đường dẫn điều khiển in trong cửa sổ máy chủ Lab."})
        try:
            if method == "GET" and url.path in PAGES:
                return self._static(PAGES[url.path])
            if method == "GET" and parts[:1] == ["static"] and len(parts) == 2:
                return self._static(parts[1])
            if method == "GET" and len(parts) == 2 and parts[0] == "chat":
                self._loads(self.lab.by_token, parts[1])
                return self._static("chat.html")
            if method == "GET" and len(parts) == 2 and parts[0] == "inspect":
                with self.lab.lock:
                    self.lab.session(parts[1])
                # Preserve saved Inspector links without serving a legacy UI or forwarding query parameters.
                return self._send(303, b"", "text/plain; charset=utf-8", {
                    "Location": f"/lab/{quote(parts[1], safe='')}?i=1"})
            if method == "GET" and len(parts) == 2 and parts[0] == "lab":
                self._loads(self.lab.session, parts[1])
                if not (STATIC / "lab.html").is_file():
                    return self._json(404, {"loi": "trang_lab_chua_co", "chi_tiet": "Designer cung cấp static/lab.html."})
                return self._static("lab.html")
            if parts[:2] == ["api", "kich_ban"]:
                return self._scenario(method, parts[2:], query)
            if parts[:1] == ["api"]:
                upload = len(parts) == 4 and parts[1] == "chat" and parts[3] == "gui"
                limit = SMALL_BODY
                if upload and method == "POST":     # Use the window's session format to determine upload limits.
                    with self.lab.lock:
                        session, _ = self.lab.by_token(parts[2])
                        limit = UPLOAD_BODY_2 if session.v2 else UPLOAD_BODY
                body = self._body(limit) if method == "POST" else {}
                with self.lab.lock:
                    status, value, extra = self._api(method, parts[1:], query, body)
                    if method == "POST" and parts[1:2] == ["chat"] and parts[-1] in {
                            "gui", "sua", "thu_hoi", "chuyen_tiep"}:
                        # The selected version picks up new events whether or not anyone watches.
                        self.lab.runs.after_change(self.lab.by_token(parts[2])[0])
                if isinstance(value, FileBody):
                    return self._file(value, extra)
                return self._json(status, value, extra)
            return self._json(404, {"loi": "khong_tim_thay"})
        except scenario.Invalid as exc:
            return self._json(400, {"loi": str(exc)})
        except Refused as refusal:
            return self._json(refusal.status, {"loi": refusal.code})
        except Exception as exc:   # Return JSON on server errors for display.
            if isinstance(exc, sqlite3.Error) or getattr(exc, "errno", None) == errno.ENOSPC:
                return self._store_failed(method, parts, exc)
            where = "/".join(parts[:1] if parts[:1] == ["chat"] else parts[:2])     # Never a window token.
            print(f"Lỗi khi xử lý {method} /{where}:", file=sys.stderr)
            traceback.print_exception(exc)
            if parts[:2] == ["api", "kich_ban"]:
                return self._json(500, {"loi": "Không xử lý được tệp. Hãy thử lại."})
            return self._json(500, {"loi": "loi_may_chu"})

    def _loads(self, open_session, key: str) -> None:
        """Before serving a page. Unreadable stored data still gets the page, which shows the sentence for it."""
        with self.lab.lock:
            try:
                open_session(key)
            except Refused as refusal:
                if refusal.code != "phien_hong":
                    raise

    def _store_failed(self, method, parts, exc):
        """A write was rolled back, or the store could not be read. The raw text goes to the server log only."""
        print(f"Chưa ghi hoặc đọc được kho ({type(exc).__name__}: {exc}).", file=sys.stderr, flush=True)
        full = store_fault(exc) == "o_day"
        status = 507 if full else 500
        if parts[:2] == ["api", "kich_ban"]:     # The scenario pages show the sentence itself.
            return self._json(status, {"loi": "Ổ đĩa đầy nên chưa ghi được vào kho. Hãy giải phóng chỗ trống rồi thử lại."
                                       if full else "Không xử lý được tệp. Hãy thử lại."})
        code = "khong_luu_o_day" if full else "khong_luu_duoc" if method == "POST" else "kho_loi"
        return self._json(status, {"loi": code})

    def _scenario(self, method, parts, query):
        """Scenario files can reach 200 MiB. Read, check and send them outside the Lab lock and take it only
        for short database steps, so other sessions keep going.
        """
        lab = self.lab
        limit = 2 * scenario.MAX_BYTES + SMALL_BODY
        if method == "POST" and parts in (["kiem"], ["mo"]):
            if (self.headers.get("Content-Type") or "").startswith("application/octet-stream"):
                with self._upload() as (stream, size):
                    doc, index = scenario.read(stream, size)
                    return self._json(200, scenario.summary(doc) if parts == ["kiem"]
                                      else self._open_scenario(doc, index, stream, query))
            body = self._body(limit)   # A version 1 file sent as text.
            doc = scenario.parse(body.get("tep"))
            return self._json(200, scenario.summary(doc) if parts == ["kiem"]
                              else self._open_scenario(doc, {}, None, body))
        if len(parts) == 2 and parts[1] in ("phat", "luu"):
            body = self._body(limit) if method == "POST" else {}
            with lab.lock:
                session = lab.session(parts[0])
            if parts[1] == "phat" and session.playback:
                if method == "GET":
                    with lab.lock:
                        return self._json(200, session.playback.status())
                try:
                    status = session.playback.advance(session, body.get("buoc"), body.get("het"), lab.lock)
                finally:
                    with lab.lock:
                        lab.runs.after_change(session)
                return self._json(200, status)
            if parts[1] == "luu":
                if method == "POST" and not isinstance(body.get("gio"), list):
                    raise scenario.Invalid("Hãy kiểm tra lại giờ từng bước.")
                with lab.lock:
                    # "tep" is left to _check_saved(), which names the step and the file.
                    if lab.runs.divergence(session) not in (None, "tep"):
                        raise scenario.Invalid(DIVERGED_EXPORT)
                    doc = scenario.export(session, body.get("gio"))
                    recalled = set(session.retained)
                self._check_saved(session, doc)
                if method == "GET":
                    return self._json(200, _schedule_view(doc, recalled))
                if doc["schema"] == scenario.SCHEMA:
                    return self._json(200, doc)
                return self._package(session, doc)
        raise Refused("khong_tim_thay", 404)

    def _open_scenario(self, doc, index, stream, fields):
        """Store a checked file. Either the whole session appears or nothing stays in the database."""
        lab = self.lab
        request = fields.get("ma_yeu_cau")
        if not isinstance(request, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", request):
            raise Refused("thieu_ma_yeu_cau")
        filename = fields.get("ten_tep", "")
        unsafe = r"[/\\\x00-\x1f\x7f-\x9f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069\ud800-\udfff]"
        if not isinstance(filename, str) or re.search(unsafe, filename):
            raise scenario.Invalid("Hãy kiểm tra tên tệp.")
        name = re.sub(r"\.(json|kichban)$", "", filename, flags=re.I).lstrip()[:80].rstrip()
        three = len(doc["nguoi"]) == 3
        kinds = {item["sha256"]: item["kieu"] for item in doc.get("tep", [])}
        db = lab.store.db
        with lab.loading:
            with lab.lock:
                saved = db.execute("SELECT phien, tep FROM kich_ban WHERE yeu_cau=?", (request,)).fetchone()
                if saved:   # The first answer was lost. Return the session it created.
                    if json.loads(saved[1]) != doc:
                        raise Refused("ma_yeu_cau_da_dung", 409)
                    session = lab.session(saved[0])
                    if name and session.name != name:
                        raise Refused("ma_yeu_cau_da_dung", 409)
            if not saved:
                try:
                    for sha, (offset, length) in index.items():
                        stream.seek(offset)
                        data = stream.read(length)
                        with lab.lock:       # One file per lock hold.
                            with lab.store.write(durable=False):     # The session below syncs them.
                                written = Session._store_blob(db, sha, data, kinds[sha])
                                if written:
                                    db.execute("INSERT OR IGNORE INTO tep_cho VALUES (?)", (sha,))
                            if written:
                                lab.store.blob_writes += 1
                    with lab.lock:
                        with lab.store.write():
                            session = Session.create(lab.store, people=doc["nguoi"],
                                                     dinh_dang=FORMAT3 if three else FORMAT2,
                                                     name=name, script=(request, doc))
                            lab.runs.on_create(session)
                            db.execute("DELETE FROM tep_cho")
                        lab.sessions[session.id] = session
                        lab.schedule[session.id] = (time.monotonic_ns(), session.open_tick)
                        lab.runs.after_change(session)
                except BaseException:
                    with lab.lock:
                        lab.sweep_uploads()
                    raise
        # Three people open on A, who is in both conversations.
        role = "A" if three else next(p["id"] for p in session.people if p["bao_ve"])
        return {"id": session.id, "lab": f"/lab/{session.id}?vai={role}"}

    def _check_saved(self, session, doc):
        """Report lost bytes when the time table opens, not after the operator has edited the times."""
        for item in doc.get("tep", []):
            with self.lab.lock:
                data = session._blob(item["sha256"])
            if data is None or protocol.sha256(data) != item["sha256"]:
                n, name = scenario.first_use(doc, item["sha256"])
                if data is not None:
                    raise scenario.Invalid(f"Bước {n}: {name} đã bị đổi trong kho. Hãy gửi lại tệp gốc rồi thử lưu lại.")
                raise scenario.Invalid(f"Bước {n}: không tìm thấy {name} trong kho. Hãy gửi lại tệp gốc rồi thử lưu lại.")

    def _package(self, session, doc):
        """Send a version 2 file, holding one attachment in memory at a time."""
        head = scenario.pack(doc)
        self.send_response(200)
        for key, value in (("Content-Type", "application/octet-stream"),
                           ("Content-Length", str(len(head) + sum(item["kich_thuoc"] for item in doc["tep"]))),
                           ("Content-Disposition", "attachment"), ("Cache-Control", "no-store"),
                           ("X-Content-Type-Options", "nosniff"), ("Content-Security-Policy", FILE_CSP)):
            self.send_header(key, value)
        self.end_headers()
        try:
            self.wfile.write(head)
            for item in doc["tep"]:
                with self.lab.lock:
                    data = session._blob(item["sha256"])
                if data is None or len(data) != item["kich_thuoc"]:
                    break   # A short body makes the browser report a failed download.
                self.wfile.write(data)
        except OSError:
            pass   # The browser went away.
        self.close_connection = True

    def _api(self, method, parts, query, body):
        lab = self.lab
        if parts == ["he"] and method == "GET":
            return 200, [NO_CORE], None
        if parts == ["lab"] and method == "GET":
            return 200, lab.runs.catalog(), None
        if parts == ["phien"] and method == "GET":
            sessions = lab.store.sessions()
            for position, item in enumerate(sessions):
                if "su_co" in item:     # Already found unreadable.
                    continue
                try:
                    lab.list_item(item)
                    json.dumps(item)
                except Exception as exc:
                    sessions[position] = unreadable(item["id"], item["ten"], item["tao_luc"], exc)
            return 200, sessions, None
        if parts == ["phien"] and method == "POST":
            if body.get("he") not in (None, NO_CORE):
                raise Refused(RETIRED, 410)
            people = body.get("nguoi") or []
            default = FORMAT3 if isinstance(people, list) and len(people) == 3 else FORMAT2   # Newest for the count.
            request = body.get("ma_yeu_cau")
            db = lab.store.db
            saved = None
            if "ma_yeu_cau" in body:
                if not isinstance(request, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", request):
                    raise Refused("thieu_ma_yeu_cau")
                signature = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
                saved = db.execute("SELECT phien, dau FROM tao_phien WHERE yeu_cau=?", (request,)).fetchone()
            if saved:
                if saved[1] != signature:
                    raise Refused("ma_yeu_cau_da_dung", 409)
                session = lab.session(saved[0])
                core = lab.runs.core_block(session)
            else:
                # Persist the retry key and the initial selection together, before exposing the session.
                with lab.store.write():
                    session = Session.create(lab.store, people=people, system=NO_CORE,
                                             tick_ms=int(body.get("tick_ms", 500)),
                                             display_delay=int(body.get("tre_hien_thi", 1)),
                                             name=str(body.get("ten", "")), dinh_dang=str(body.get("dinh_dang") or default))
                    if request:
                        db.execute("INSERT INTO tao_phien VALUES (?,?,?)", (request, session.id, signature))
                    core = lab.runs.on_create(session)
                lab.sessions[session.id] = session
                lab.schedule[session.id] = (time.monotonic_ns(), session.open_tick)
                lab.runs.after_change(session)
            # Keep the inspector field for existing clients and bookmarks.
            out = {"id": session.id, "lab": f"/lab/{session.id}", "inspector": f"/inspect/{session.id}",
                   "cua_so": _windows(session), "vai": _roles(session), "core": core}
            if session.v3:
                out["hoi_thoai"] = [{"id": c["hoi_thoai"], "thanh_vien": c["thanh_vien"]}
                                    for c in session.platform.conversations.values()]
            return 201, out, None
        if len(parts) >= 2 and parts[0] == "lab":
            session = lab.session(parts[1])
            # Capture the committed horizon under the same lock as the gate. A delayed
            # response must never inherit a newer revision when it reaches the socket.
            revision = session.platform_count
            try:
                status, value, extra = self._lab_api(session, method, parts[2:], query, body)
            except (ValueError, TypeError, KeyError, AttributeError, IndexError, RecursionError):
                if method != "GET" or parts[2:3] != ["core"]:
                    raise
                status, value, extra = 500, {"loi": "buoc_hong"}, None
            except Refused as refusal:
                status, value, extra = refusal.status, {"loi": refusal.code}, None
            if isinstance(value, dict):
                value = {**value, "phien_ban_quyen": revision}
            return status, value, {**(extra or {}), "X-Lab-Revision": str(revision)}
        if len(parts) == 3 and parts[0] == "chat":
            session, me = lab.by_token(parts[1])
            action = parts[2] if len(parts) > 2 else None
            if method == "GET" and action == "trang_thai":
                conv = _chat_conversation(session, me, query.get("hoi_thoai"), "xem_hoi_thoai")
                return 200, chat_state(session, me, parts[1], conv), None
            if method == "GET" and action == "tep":
                part, data = session.fetch(me, me, query.get("tin", ""), query.get("phan", ""), "chat")
                return 200, FileBody(part, data, query.get("tai") == "1"), None
            if method == "GET" and action == "the":
                wanted = query.get("nguoi", me)
                if wanted != me:
                    session.refuse(me, "xem_the", None, "chi_xem_the_cua_minh", {"nguoi_bi_hoi": wanted})
                    raise Refused("chi_xem_the_cua_minh", 403)
                conv = _chat_conversation(session, me, query.get("hoi_thoai"), "xem_the")
                return 200, _card_screen(session, me, conv, session.messages()), None
            if method != "POST":
                raise Refused("khong_tim_thay", 404)
            request = body.get("ma_yeu_cau")
            if session.playback and action in {"gui", "sua", "thu_hoi", "chuyen_tiep"}:
                if session.playback.pending:
                    raise Refused("Hãy hiện hết các bước trước khi nhắn tiếp.", 409)
                if isinstance(request, str) and request.startswith("scenario-"):
                    raise Refused("ma_yeu_cau_da_dung", 409)
            if action == "quyen":
                raise Refused("quyen_doc_da_bo", 410)
            if action in {"gui", "chuyen_tiep", "sua"} and READ_FIELDS.intersection(body):
                raise Refused("quyen_doc_da_bo")
            if action == "gui":
                files = _decode_files(body.get("tep"), session.rules["tep_moi_tin"])
                result = session.send(me, body.get("noi_dung"), request, files=files, reply=body.get("tra_loi"),
                                      conv=body.get("hoi_thoai"))
                # Report current status to the sender even if the following Chat poll fails.
                if result.get("trung_yeu_cau"):
                    original = session.messages().get(result.get("tin"))
                    if original and original["nguoi_gui"] == me and original["thu_hoi"]:
                        result = {**result, "da_thu_hoi": True}
                return 200, result, None
            if action == "chuyen_tiep":
                seen = body.get("ban")
                if seen is not None and type(seen) is not int:
                    raise Refused("chuyen_tiep_khong_hop_le")
                return 200, session.forward(me, str(body.get("tin")), body.get("den"), body.get("phan"), request,
                                            seen_version=seen), None
            if action == "bien_nhan":
                return 200, session.receipts(me, body.get("muc"), body.get("tab"), body.get("hien_thi") == "visible",
                                             body.get("tieu_diem") is True), None
            if action == "sua":
                return 200, session.edit(me, str(body.get("tin")), body.get("noi_dung"), request), None
            if action == "thu_hoi":
                return 200, session.withdraw(me, str(body.get("tin")), request), None
            if action == "da_ve":
                return 200, session.ack(me, body.get("lenh"), body.get("tab")), None
            raise Refused("khong_tim_thay", 404)
        # Operator-only session diagnostics and saved exports remain independent of the retired page.
        if len(parts) >= 2 and parts[0] == "inspect":
            session = lab.session(parts[1])
            action = parts[2] if len(parts) > 2 else None
            if method == "GET" and action == "trang_thai":
                return 200, inspect_state(session, max(0, int(query.get("tu", 0)))), None
            if method == "GET" and action == "luong":
                # Pre-gate safeguard-stream/1 retains blocked content for replay.
                disposition = {"Content-Disposition": f'attachment; filename="luong-v1-truoc-cong-{session.id}.json"'}
                return 200, session.engine.stream(), disposition
            if method == "GET" and action == "dau_vao":
                disposition = {"Content-Disposition": f'attachment; filename="dau-vao-v1-sau-cong-{session.id}.json"'}
                return 200, received_inputs(session), disposition
            if method == "GET" and action == "phat_lai" and len(parts) == 4:
                return 200, replay_detail(session, parts[3]), None
            if method == "GET" and action == "nen_tang":
                disposition = {"Content-Disposition": f'attachment; filename="nen-tang-{session.id}.json"'}
                return 200, session.export_platform(), disposition
            if method == "GET" and action == "safeguard" and parts[3:] == ["xem"]:
                if not session.rich:
                    raise Refused("phien_cu_chi_van_ban", 404)
                return 200, {"xem": session.safeguard_view(), "nhip": session.open_tick,
                             "ghi_chu": "Nội dung hiện có cho Safeguard. Phần bị chặn trong kho cũ chỉ còn mã và loại."}, None
            if method == "GET" and action == "safeguard" and parts[3:] == ["tep"]:
                part, data = session.fetch(SAFEGUARD, None, query.get("tin", ""), query.get("phan", ""), "inspector")
                return 200, FileBody(part, data, query.get("tai") == "1"), None
            if method != "POST":
                raise Refused("khong_tim_thay", 404)
            if session.playback and session.playback.pending and action in {"tam_loi", "cho_go"}:
                raise Refused("Hãy hiện hết các bước trước khi thay đổi phiên.", 409)
            if action == "tam_loi":
                return 200, session.outage(bool(body.get("bat")), body.get("ma_yeu_cau")), None
            if action == "cho_go":
                return 200, session.revocable(bool(body.get("cho_go")), body.get("ma_yeu_cau")), None
            if action == "phat_lai":   # Replay ran a retired system on the pre-gate stream.
                raise Refused(RETIRED, 410)
        raise Refused("khong_tim_thay", 404)

    def _lab_api(self, session, method, rest, query, body):
        """Session page, Core selection and per-version records under the Lab lock."""
        lab = self.lab
        if method == "GET" and rest == ["quyen"]:
            return 200, {}, None  # Only the shared revision, no history scan or processor lookup.
        if method == "GET" and rest == []:
            return 200, {"phien": {"id": session.id, "ten": session.name, "tao_luc": session.created,
                                   "dinh_dang": session.format, "phien_cu": session.legacy,
                                   "lab_moi": lab.runs.is_lab_session(session.id)},
                         "nguoi": session.people, "vai": _roles(session),
                         "hoi_thoai": [{"id": c["hoi_thoai"], "thanh_vien": c["thanh_vien"], "bao_ve": c["bao_ve"]}
                                       for c in session.platform.conversations.values()] if session.rich else [],
                         **({"kich_ban": session.playback.status()} if session.playback else {}),
                         "core": lab.runs.core_block(session)}, None
        if rest == ["core"] and method == "GET":
            return 200, lab.runs.core_block(session), None
        if rest == ["core"] and method == "POST":
            return 200, lab.runs.select(session, body.get("ma"), body.get("ma_yeu_cau")), None
        if rest == ["moc"] and method == "GET":
            return 200, lab.runs.moc_index(session), None
        if rest == ["nen_tang"] and method == "GET":
            return 200, lab.runs.decisions(session, query.get("core")), None
        if method == "GET" and len(rest) == 3 and rest[0] == "core" and rest[2] == "buoc":
            return 200, lab.runs.steps(session, rest[1]), None
        if method == "GET" and len(rest) in (4, 5) and rest[0] == "core" and rest[2] == "moc":
            if not rest[3].isdecimal() or len(rest[3]) > 18 or rest[4:] not in ([], ["dau_vao"], ["tep"]):
                raise Refused("khong_tim_thay", 404)
            if rest[4:] == ["tep"]:
                part, data = lab.runs.preview(session, rest[1], int(rest[3]), query.get("tin"),
                                              query.get("ban"), query.get("phan"))
                return 200, FileBody(part, data, query.get("tai") == "1"), None
            return 200, lab.runs.step_view(session, rest[1], int(rest[3]), with_input=rest[4:] == ["dau_vao"]), None
        raise Refused("khong_tim_thay", 404)


def _schedule_view(doc: dict, recalled: set) -> dict:
    """The time editor says what each step sends but never repeats anything about a recalled message."""
    shown = scenario.contents(doc["su_kien"])
    assets = {item["sha256"]: item for item in doc.get("tep", [])}
    recipients = {step["tin"]: step["den"] for step in doc["su_kien"] if "den" in step}
    steps = []
    for step in doc["su_kien"]:
        view = {key: step[key] for key in ("luc", "tu", "den", "tin", "tra_loi", "thu_hoi") if key in step}
        if "thu_hoi" in step and recipients:
            view["den"] = recipients[step["thu_hoi"]]
        if "chuyen_tiep" in step:
            view["chuyen_tiep"] = step["chuyen_tiep"]["tin"]
        if "tin" in step:
            if step["tin"] in recalled:
                view["xem_truoc"] = "Tin đã thu hồi"
            else:
                text, files = shown[step["tin"]]
                if text is not None:
                    view["xem_truoc"] = text[:50] + ("…" if len(text) > 50 else "")
                if files:
                    view["tep"] = [scenario.shape(item, assets[item["sha256"]]) for _, item in files]
        steps.append(view)
    return {**{key: value for key, value in doc.items() if key != "tep"}, "su_kien": steps}


class FileBody:
    """Read file bytes after permission checks."""

    def __init__(self, part: dict, data: bytes, download: bool):
        self.part, self.data, self.download = part, data, download


def _byte_range(header: str | None, size: int):
    """Parse one bytes=a-b, a- or -n range. None means full response, khong_thoa means out of bounds.
    """
    if not header or not header.startswith("bytes=") or "," in header:
        return None
    first, _, last = header[6:].strip().partition("-")
    try:
        if first == "":
            count = int(last)
            if count <= 0:
                return "khong_thoa"
            return max(size - count, 0), size - 1
        start = int(first)
        end = min(int(last), size - 1) if last else size - 1
    except ValueError:
        return None
    if start >= size or end < start:
        return "khong_thoa"
    return start, end


def _decode_files(value, max_files: int = protocol.MAX_FILES_PER_MESSAGE) -> list[dict]:
    if value in (None, []):
        return []
    if not isinstance(value, list) or not all(isinstance(v, dict) for v in value):
        raise Refused("tep_khong_hop_le")
    if len(value) > max_files:
        raise Refused("qua_nhieu_tep")
    out = []
    for item in value:
        if READ_FIELDS.intersection(item):
            raise Refused("quyen_doc_da_bo")
        text = item.get("base64")
        if not isinstance(text, str) or len(text) > UPLOAD_BODY:
            raise Refused("tep_khong_hop_le")
        try:
            data = base64.b64decode(text, validate=True)
        except (binascii.Error, ValueError):
            raise Refused("tep_khong_hop_le") from None
        entry = {"ten": item.get("ten"), "du_lieu": data}
        if item.get("nguon") is not None:
            entry["nguon"] = item["nguon"]
        out.append(entry)
    return out


def serve(db_path: str, host: str = "127.0.0.1", port: int = 8765, *, run_clock: bool = True, mode: str = NORMAL,
          operator_key: str | None = None, hooks: dict | None = None, store_lock: StoreLock | None = None):
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit("Listen on loopback only (127.0.0.1).")
    lab = Lab(db_path, run_clock=run_clock, mode=mode, hooks=hooks, operator_key=operator_key, store_lock=store_lock)
    handler = type("BoundHandler", (Handler,), {"lab": lab})
    try:
        httpd = ThreadingHTTPServer((host, port), handler)
    except OSError:
        httpd = ThreadingHTTPServer((host, 0), handler)
    httpd.daemon_threads = True
    return lab, httpd
