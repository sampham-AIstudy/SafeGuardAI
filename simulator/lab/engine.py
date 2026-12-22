"""Advance a live safeguard-stream/1 one tick at a time. Stamp
actions with the open tick. Actions use gio_phat =
gio_giao. On close rebuild membership, access and
withdrawals from all known events. Deliver this tick's
gated events, submit commands, process responses, schedule
retries and apply display changes due now. Future ticks
cannot change earlier access decisions, so the live
delivery sequence must be a prefix of the exported stream
after gate. compare verifies this and other deterministic
fields through replay. Wall-clock readings in thuc and moc
are nanoseconds and excluded from the comparison.
"""

import copy
import time

from simulator import feed
from simulator.lab.lab_systems import NO_CORE, NoCore
from simulator.lab.metrics import _rss_kb
from simulator.platform import Platform

CONV = "hoi-thoai"
BIG = 10**9


def _origin(release: int, tick: int, event_id: str | None) -> dict:
    return {"su_kien": event_id, "gio_giao": tick, "ns": release, "lan": 0}


def screens(plat: Platform) -> dict:
    result = {}
    for (conv, recipient), history in plat.history.items():
        result.setdefault(conv, {})[recipient] = [
            {"hien_tu": tick, "the": None if card is None else {
                "noi_dung": card.noi_dung, "muc_kiem": list(card.muc_kiem), "can_cu": list(card.can_cu),
                "phien_ban": card.phien_ban}} for tick, card in history]
    return result


class LivePlatform(Platform):
    """Rebuild platform truth on new events while retaining cards, commands and display state."""

    def __init__(self, config: dict):
        super().__init__({"nen_tang": config, "su_kien": []})

    def sync(self, stream: dict) -> None:
        fresh = Platform(stream)
        self.conversations, self.feed, self.outages, self.delay = (
            fresh.conversations, fresh.feed, fresh.outages, fresh.delay)


def _clean_config(config: dict, end: int) -> dict:
    """Clip failure windows to the last processed tick."""
    windows = []
    for window in config.get("tu_choi", []):
        if window["tu"] > end - 1:
            continue
        windows.append({**window, "den": min(window["den"], end - 1)})
    result = {"tre_hien_thi": config.get("tre_hien_thi", 0)}
    if windows:
        result["tu_choi"] = windows
    return result


LAB_SYSTEMS = {NO_CORE: NoCore}


class Engine:
    def __init__(self, system_name: str, config: dict, system=None):
        """Build only Lab platform systems. A retired system name needs an injected system
        (RecordedSystem); the engine never constructs a retired Core."""
        if system is None:
            if system_name in ("v1", "im_lang", "tu_khoa"):
                raise RetiredCore(f"core_cu_da_tat: {system_name}")
            if system_name not in LAB_SYSTEMS:
                raise ValueError(f"unknown system: {system_name}")
            system = LAB_SYSTEMS[system_name]()
        self.system_name = system_name
        self.system = system
        self.config = {"tre_hien_thi": int(config.get("tre_hien_thi", 0)),
                       "tu_choi": [dict(w) for w in config.get("tu_choi", [])]}
        self.events: list[dict] = []
        self.plat = LivePlatform(self.config)
        self.next_tick = 0
        self.fed = 0
        self.wake_at: set[int] = set()
        self.retry: dict[tuple, dict] = {}
        self.rows: list[dict] = []
        self.inputs: list[dict | None] = []   # Delivered event per turn, None for timers.
        self.sends: list[dict] = []
        self.stamps: dict[int, dict] = {}     # Command number to wall time in ns.
        self.op_wall: dict[str, int] = {}     # Event ID to server receipt time of its originating action.
        self._dirty = True

    # Inputs
    def add(self, event: dict, wall_ns: int | None = None) -> None:
        if event["gio_giao"] < self.next_tick:
            raise ValueError("event belongs to a closed tick")
        self.events.append(event)
        if wall_ns is not None:
            self.op_wall.setdefault(event["id"], wall_ns)
        self._dirty = True

    def set_outage(self, on: bool, tick: int) -> None:
        """Toggle failure of all platform commands from the current tick."""
        windows = self.config["tu_choi"]
        open_window = next((w for w in windows if w["den"] >= BIG), None)
        if on and open_window is None:
            windows.append({"tu": tick, "den": BIG})
        elif not on and open_window is not None:
            if open_window["tu"] > tick - 1:
                windows.remove(open_window)
            else:
                open_window["den"] = tick - 1
        self._dirty = True

    @property
    def outage(self) -> bool:
        return any(w["den"] >= BIG for w in self.config["tu_choi"])

    def stream(self, end: int | None = None) -> dict:
        """Export processed ticks for replay through Simulator."""
        end = self.next_tick if end is None else end
        return {"schema": feed.SCHEMA, "hu_cau": True, "ket_thuc": max(end, 1),
                "nen_tang": _clean_config(self.config, max(end, 1)),
                "su_kien": [copy.deepcopy(e) for e in self.events if e["gio_giao"] < max(end, 1)]}

    # Tick processing
    def step(self, release_ns: int | None = None) -> list[dict]:
        """Close next_tick and return new trace rows, possibly none."""
        tick = self.next_tick
        plat, system = self.plat, self.system
        if self._dirty:
            before = plat.feed[:self.fed]
            plat.sync({"nen_tang": self.config, "su_kien": self.events})
            if plat.feed[:self.fed] != before:
                raise RuntimeError("processed delivery sequence changed")
            self._dirty = False
        group = []
        while self.fed < len(plat.feed) and plat.feed[self.fed][0] <= tick:
            when, event = plat.feed[self.fed]
            if when < tick:
                raise RuntimeError(f"event arrived after its delivery tick {when} closed")
            group.append(event)
            self.fed += 1
        self.next_tick += 1
        if not group and tick not in self.wake_at and not plat.due(tick):
            return []
        release = time.perf_counter_ns() if release_ns is None else release_ns
        release_wall = time.time_ns()
        waiting = [e["so"] for e in plat.log if e["chap_nhan"] and e["ap_dung_ns"] is None]
        plat.advance(tick)
        for so in waiting:
            if plat.log[so]["ap_dung_ns"] is not None:
                self.stamps.setdefault(so, {})["ap_dung"] = release_wall
        work = [("su_kien", e) for e in group] + ([("hen_gio", None)] if tick in self.wake_at else [])
        self.wake_at.discard(tick)
        new_rows = []
        trigger_wall = None
        for index, (kind, event) in enumerate(work):
            begin = time.perf_counter_ns()
            cpu = time.thread_time_ns()
            error = None
            if kind == "su_kien":
                plat.handed += 1
                if not event.get("cap_lai"):
                    trigger_wall = self.op_wall.get(event["id"], trigger_wall)
            try:
                outputs = [system.handle(event, tick)] if kind == "su_kien" else system.wake(tick)
            except Exception as exc:  # Keep errors in the trace.
                error = f"{type(exc).__name__}: {exc}"
                outputs = []
            decided = time.perf_counter_ns()
            item_rows = []
            if error is not None:
                item_rows.append({"he": self.system_name, "su_kien": event["id"] if event else None, "loai": kind,
                                  "hoi_thoai": event["hoi_thoai"] if event else None, "gio_giao": tick,
                                  "loi": error, "quyet_dinh": []})
            for output in outputs:
                sent = []
                for command, want in output.commands:
                    key = (command["hoi_thoai"], command["nguoi_nhan"])
                    if kind == "su_kien":
                        origin = _origin(release, tick, event["id"])
                        origin["wall"], origin["thao_tac"] = release_wall, trigger_wall
                    else:
                        origin = self.retry.get(key) or {**_origin(release, tick, None), "wall": release_wall,
                                                         "thao_tac": None}
                    origin["lan"] += 1
                    try:
                        response = plat.command(command, tick)
                        state = system.feedback(command, want, response, tick)
                        entry = plat.log[-1]
                    except Exception as exc:  # Include send failures too.
                        response = {"chap_nhan": False, "ly_do": "loi_gui"}
                        state = {"trang_thai": "loi", "ly_do": f"{type(exc).__name__}: {exc}"}
                        entry = None
                    received_wall = time.time_ns()
                    if state.get("trang_thai") == "se_thu_lai":
                        self.retry[key] = origin
                    else:
                        self.retry.pop(key, None)
                    record = {"lenh": command, "nen_tang": response, "he_ghi": state,
                              "goc": {"su_kien": origin["su_kien"], "gio_giao": origin["gio_giao"],
                                      "lan_gui": origin["lan"]},
                              "so": None if entry is None else entry["so"],
                              "giao_den_nen_tang_ms": None if entry is None or origin["ns"] is None
                              else round((entry["dong_ho_ns"] - origin["ns"]) / 1e6, 4),
                              "thuc": {"giao": origin["wall"], "thao_tac": origin["thao_tac"]}}
                    if entry is not None:
                        stamp = self.stamps.setdefault(entry["so"], {})
                        stamp["nhan"] = received_wall
                        if origin["wall"] is not None:   # None means missing original timing. See Session._retry_origins.
                            stamp["giao"] = origin["wall"]
                        if origin["thao_tac"] is not None:
                            stamp["thao_tac"] = origin["thao_tac"]
                        if entry["ap_dung_ns"] is not None:
                            stamp["ap_dung"] = received_wall
                    sent.append(record)
                    self.sends.append({"record": record, "ns": origin["ns"]})
                row = dict(output.trace)
                row["gui"] = sent
                item_rows.append(row)
            if system.wakes:
                self.wake_at.add(tick + 1)
            finished = time.perf_counter_ns()
            measure = {"cho_ms": round((begin - release) / 1e6, 4), "quyet_dinh_ms": round((decided - begin) / 1e6, 4),
                       "giao_den_quyet_dinh_ms": round((decided - release) / 1e6, 4),
                       "xu_ly_ms": round((finished - begin) / 1e6, 4),
                       "cpu_ms": round((time.thread_time_ns() - cpu) / 1e6, 4),
                       "rss_dinh_kb": _rss_kb(), "hang_doi_con": len(work) - index - 1}
            for row in item_rows:
                row["do"] = measure
                self.rows.append(row)
                self.inputs.append(event)
            new_rows.extend(item_rows)
        return new_rows

    def run_until(self, end: int) -> None:
        while self.next_tick < end:
            self.step()

    # State access
    def display_state(self, record: dict, final: bool = False) -> dict:
        """Use the same end-of-turn display rules as execute."""
        entry = self.plat.log[record["so"]] if record["so"] is not None else None
        if entry is None or not entry["chap_nhan"]:
            return {"trang_thai": "khong_nhan"}
        if entry["ap_dung_ns"] is None:
            return {"trang_thai": "chua_hien_truoc_ket_thuc" if final else "cho_hien", "hien_tu": entry["hien_tu"]}
        return {"trang_thai": "da_hien", "hien_tu": entry["hien_tu"],
                "tick_giao_den_hien": entry["hien_tu"] - record["goc"]["gio_giao"]}

    def screen_entry(self, recipient: str, tick: int | None = None, conv: str | None = None) -> dict | None:
        """Return the visible card and originating command, or None if never accepted. Filter by conv when
        specified.
        """
        tick = self.next_tick - 1 if tick is None else tick
        current = None
        for entry in self.plat.log:
            if (entry["chap_nhan"] and entry["lenh"].get("nguoi_nhan") == recipient
                    and (conv is None or entry["lenh"].get("hoi_thoai") == conv)
                    and entry["hien_tu"] <= tick and entry["ap_dung_ns"] is not None):
                current = entry
        if current is None:
            return None
        card = self.plat.screen(current["lenh"]["hoi_thoai"], recipient, tick)
        view = None if card is None else {
            "noi_dung": card.noi_dung, "muc_kiem": list(card.muc_kiem), "can_cu": list(card.can_cu),
            "phien_ban": card.phien_ban}
        if view is not None and current["lenh"].get("loai_the") == "hoi":
            view["loai_the"] = "hoi"
        return {"so": current["so"], "hien_tu": current["hien_tu"], "the": view}


# Deterministic comparison with Simulator
TIMING = ("do", "giao_den_nen_tang_ms", "giao_den_hien_ms", "thuc")


def normalize_row(row: dict) -> dict:
    row = {k: v for k, v in row.items() if k not in TIMING}
    if "gui" in row:
        row["gui"] = [{k: v for k, v in s.items() if k not in TIMING} for s in row["gui"]]
    return row


def normalize_log(entry: dict) -> dict:
    out = {k: v for k, v in entry.items() if k not in ("dong_ho_ns", "ap_dung_ns")}
    out["da_ap_dung"] = entry["ap_dung_ns"] is not None
    return out


def _first_diff(left: list, right: list) -> dict | None:
    for index in range(max(len(left), len(right))):
        a = left[index] if index < len(left) else None
        b = right[index] if index < len(right) else None
        if a != b:
            return {"vi_tri": index, "phien": a, "simulator": b}
    return None


def _part(left: list, right: list) -> dict:
    diff = _first_diff(left, right)
    return {"khop": diff is None, "so_phien": len(left), "so_simulator": len(right), "lech_dau_tien": diff}


def live_view(engine: Engine) -> dict:
    """Return deterministic state after the last closed tick in execute format."""
    rows = []
    for row in engine.rows:
        row = copy.deepcopy(row)
        for send in row.get("gui", []):
            send["hien_thi"] = engine.display_state(send, final=True)
        rows.append(normalize_row(row))
    return {"dau_vao": [[t, e] for t, e in engine.plat.feed[:engine.fed]],
            "vet": rows, "lenh": [s for r in rows for s in r.get("gui", [])],
            "nhat_ky": [normalize_log(e) for e in engine.plat.log], "man_hinh": screens(engine.plat)}


class RetiredCore(RuntimeError):
    """Raised instead of running an old Core from any Lab path (#8914 point 8)."""


def simulate(stream: dict, system_name: str) -> dict:
    # Old Cores (v1, im_lang, tu_khoa) must not run from Lab code, replay or export tools.
    raise RetiredCore(f"core_cu_da_tat: Lab không chạy lại Core cũ ({system_name})")


def compare(live: dict, sim: dict) -> dict:
    """Compare processing semantics (A) and warning lifecycle (B)."""
    processing = {"dau_vao_sau_cong_quyen": _part(live["dau_vao"], sim["dau_vao"]),
                  "vet_va_quyet_dinh": _part(live["vet"], sim["vet"]),
                  "lenh_gui": _part([s["lenh"] for s in live["lenh"]], [s["lenh"] for s in sim["lenh"]])}
    lifecycle = {"ket_qua_nen_tang": _part(live["nhat_ky"], sim["nhat_ky"]),
                 "trang_thai_hien_thi": _part([s.get("hien_thi") for s in live["lenh"]],
                                              [s.get("hien_thi") for s in sim["lenh"]]),
                 "lich_su_man_hinh": {"khop": live["man_hinh"] == sim["man_hinh"],
                                      "phien": live["man_hinh"], "simulator": sim["man_hinh"]}}
    ok = all(p["khop"] for p in processing.values()) and all(p["khop"] for p in lifecycle.values())
    return {"khop": ok, "ngu_nghia_xu_ly": processing, "vong_doi_canh_bao": lifecycle}
