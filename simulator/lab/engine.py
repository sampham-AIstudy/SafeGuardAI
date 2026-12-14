"""Bộ máy phiên sống: xử lý từng nhịp với đúng ngữ nghĩa của Simulator (`experiments.integrated.run.execute`).

Phiên sống là một luồng `safeguard-stream/1` được ghi dần. Thao tác của người dùng trong nhịp đang mở được đóng dấu
nhịp đó (`gio_phat = gio_giao`). Khi nhịp đóng, bộ máy dựng lại sự thật nền tảng từ mọi sự kiện đã biết
(`Platform` gốc: thành viên, quyền đọc, thu hồi, cổng quyền), lấy các sự kiện giao ở nhịp này rồi chạy đúng thân
vòng lặp của `execute`: giao cho hệ, gửi lệnh, nhận phản hồi, hẹn thử lại, áp thay đổi đến hạn lên màn hình.

Vì sự kiện ở nhịp sau không đổi quyết định của cổng quyền ở nhịp trước, dãy giao của phiên sống là tiền tố của
dãy `gate` trên luồng xuất ra. `compare` kiểm điều đó và mọi phần tất định khác bằng cách chạy lại Simulator.

Đồng hồ thực (giờ máy, ns) được ghi riêng trong khóa `thuc` của bản ghi gửi và trong `moc`; chúng không thuộc phép
so tất định.
"""

import copy
import time

from experiments.integrated.run import SYSTEMS, _origin, _rss_kb, execute, make, screens
from simulator import feed
from simulator.platform import Platform

CONV = "hoi-thoai"
BIG = 10**9


class LivePlatform(Platform):
    """`Platform` gốc, dựng lại sự thật khi có sự kiện mới nhưng giữ thẻ, nhật ký lệnh và màn hình."""

    def __init__(self, config: dict):
        super().__init__({"nen_tang": config, "su_kien": []})

    def sync(self, stream: dict) -> None:
        fresh = Platform(stream)
        self.conversations, self.feed, self.outages, self.delay = (
            fresh.conversations, fresh.feed, fresh.outages, fresh.delay)


def _clean_config(config: dict, end: int) -> dict:
    """Cấu hình nền tảng trong phạm vi các nhịp đã xử lý (cửa sổ lỗi đang mở được cắt ở nhịp cuối)."""
    windows = []
    for window in config.get("tu_choi", []):
        if window["tu"] > end - 1:
            continue
        windows.append({**window, "den": min(window["den"], end - 1)})
    result = {"tre_hien_thi": config.get("tre_hien_thi", 0)}
    if windows:
        result["tu_choi"] = windows
    return result


class Engine:
    def __init__(self, system_name: str, config: dict):
        if system_name not in SYSTEMS:
            raise ValueError(f"hệ không có: {system_name}")
        self.system_name = system_name
        self.system = make(system_name)
        self.config = {"tre_hien_thi": int(config.get("tre_hien_thi", 0)),
                       "tu_choi": [dict(w) for w in config.get("tu_choi", [])]}
        self.events: list[dict] = []
        self.plat = LivePlatform(self.config)
        self.next_tick = 0
        self.fed = 0
        self.wake_at: set[int] = set()
        self.retry: dict[tuple, dict] = {}
        self.rows: list[dict] = []
        self.inputs: list[dict | None] = []   # sự kiện thực giao cho lượt tương ứng (None với lượt hẹn giờ)
        self.sends: list[dict] = []
        self.stamps: dict[int, dict] = {}     # số lệnh -> mốc đồng hồ thực (ns)
        self.op_wall: dict[str, int] = {}     # id sự kiện -> lúc máy chủ nhận thao tác tạo ra nó
        self._dirty = True

    # ---- dữ liệu vào ----
    def add(self, event: dict, wall_ns: int | None = None) -> None:
        if event["gio_giao"] < self.next_tick:
            raise ValueError("sự kiện thuộc nhịp đã đóng")
        self.events.append(event)
        if wall_ns is not None:
            self.op_wall.setdefault(event["id"], wall_ns)
        self._dirty = True

    def set_outage(self, on: bool, tick: int) -> None:
        """Bật/tắt nền tảng tạm lỗi (mọi lệnh) từ nhịp `tick` (nhịp đang mở)."""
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
        """Luồng chuẩn của các nhịp đã xử lý (mặc định), dùng để phát lại qua Simulator."""
        end = self.next_tick if end is None else end
        return {"schema": feed.SCHEMA, "hu_cau": True, "ket_thuc": max(end, 1),
                "nen_tang": _clean_config(self.config, max(end, 1)),
                "su_kien": [copy.deepcopy(e) for e in self.events if e["gio_giao"] < max(end, 1)]}

    # ---- một nhịp ----
    def step(self, release_ns: int | None = None) -> list[dict]:
        """Đóng nhịp `next_tick`; trả các dòng vết mới (rỗng nếu nhịp không có việc)."""
        tick = self.next_tick
        plat, system = self.plat, self.system
        if self._dirty:
            before = plat.feed[:self.fed]
            plat.sync({"nen_tang": self.config, "su_kien": self.events})
            if plat.feed[:self.fed] != before:
                raise RuntimeError("dãy giao đã xử lý bị đổi")
            self._dirty = False
        group = []
        while self.fed < len(plat.feed) and plat.feed[self.fed][0] <= tick:
            when, event = plat.feed[self.fed]
            if when < tick:
                raise RuntimeError(f"sự kiện giao ở nhịp {when} đến sau khi nhịp đã đóng")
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
            except Exception as exc:  # vết phải giữ cả lỗi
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
                    except Exception as exc:  # lỗi gửi cũng là vết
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
                        if origin["wall"] is not None:   # None: mốc gốc không còn (xem Session._retry_origins)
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

    # ---- đọc trạng thái ----
    def display_state(self, record: dict, final: bool = False) -> dict:
        """Trạng thái hiển thị của một lần gửi, theo cùng quy tắc `execute` dùng ở cuối lượt."""
        entry = self.plat.log[record["so"]] if record["so"] is not None else None
        if entry is None or not entry["chap_nhan"]:
            return {"trang_thai": "khong_nhan"}
        if entry["ap_dung_ns"] is None:
            return {"trang_thai": "chua_hien_truoc_ket_thuc" if final else "cho_hien", "hien_tu": entry["hien_tu"]}
        return {"trang_thai": "da_hien", "hien_tu": entry["hien_tu"],
                "tick_giao_den_hien": entry["hien_tu"] - record["goc"]["gio_giao"]}

    def screen_entry(self, recipient: str, tick: int | None = None, conv: str | None = None) -> dict | None:
        """Thẻ người nhận đang thấy và lệnh đã tạo ra trạng thái đó (None nếu chưa từng có lệnh được nhận).

        `conv`: chỉ xét lệnh của hội thoại đó (phiên nhiều hội thoại: mỗi hội thoại một thẻ riêng); None là mọi lệnh."""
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


# ---- phép so tất định với Simulator ----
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
    """Phần tất định của phiên sống ở cuối nhịp đã xử lý, cùng dạng với kết quả `execute`."""
    rows = []
    for row in engine.rows:
        row = copy.deepcopy(row)
        for send in row.get("gui", []):
            send["hien_thi"] = engine.display_state(send, final=True)
        rows.append(normalize_row(row))
    return {"dau_vao": [[t, e] for t, e in engine.plat.feed[:engine.fed]],
            "vet": rows, "lenh": [s for r in rows for s in r.get("gui", [])],
            "nhat_ky": [normalize_log(e) for e in engine.plat.log], "man_hinh": screens(engine.plat)}


def simulate(stream: dict, system_name: str) -> dict:
    rows, plat = execute(stream, system_name)
    rows = [normalize_row(r) for r in rows]
    return {"dau_vao": [[t, e] for t, e in plat.feed if t < stream["ket_thuc"]], "vet": rows,
            "lenh": [s for r in rows for s in r.get("gui", [])],
            "nhat_ky": [normalize_log(e) for e in plat.log], "man_hinh": screens(plat), "_plat": plat,
            "_rows": rows}


def compare(live: dict, sim: dict) -> dict:
    """So phần tất định. Nhóm A: ngữ nghĩa xử lý. Nhóm B: vòng đời cảnh báo."""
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
