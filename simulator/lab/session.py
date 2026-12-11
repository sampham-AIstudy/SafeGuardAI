"""Phiên nhắn tin nghiên cứu: lưu SQLite, thao tác của hai danh tính hư cấu, khôi phục và phát lại.

Nhật ký gốc của một phiên là bảng `thao_tac` (mỗi thao tác được đóng dấu nhịp và mã yêu cầu duy nhất). Vết xử lý,
nhật ký lệnh và mốc đồng hồ thực được lưu kèm để xem lại, nhưng trạng thái của hệ và nền tảng luôn được dựng lại
bằng cách chạy lại nhật ký gốc qua `Engine`; phần tất định dựng lại phải khớp phần đã lưu.
"""

import json
import secrets
import sqlite3
import threading
import time

from simulator.lab.engine import CONV, Engine, compare, live_view, normalize_row, simulate

MAX_KY_TU = 2000
SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS phien(id TEXT PRIMARY KEY, tao_luc INTEGER, he TEXT, tick_ms INTEGER,
    cau_hinh TEXT, nguoi TEXT, cua_so TEXT, next_tick INTEGER, ten TEXT);
CREATE TABLE IF NOT EXISTS thao_tac(phien TEXT, so INTEGER, tick INTEGER, ma_yeu_cau TEXT, nguoi TEXT,
    loai TEXT, du_lieu TEXT, ket_qua TEXT, wall_ns INTEGER, PRIMARY KEY(phien, so), UNIQUE(phien, ma_yeu_cau));
CREATE TABLE IF NOT EXISTS vet(phien TEXT, so INTEGER, tick INTEGER, du_lieu TEXT, dau_vao TEXT,
    PRIMARY KEY(phien, so));
CREATE TABLE IF NOT EXISTS moc(phien TEXT, lenh INTEGER, du_lieu TEXT, PRIMARY KEY(phien, lenh));
CREATE TABLE IF NOT EXISTS phat_lai(id TEXT PRIMARY KEY, phien TEXT, he TEXT, tao_luc INTEGER, ket_thuc INTEGER,
    luong TEXT, ket_qua TEXT);
"""


class Refused(Exception):
    """Máy chủ từ chối thao tác (không tới nền tảng, không thành sự kiện)."""

    def __init__(self, code: str, status: int = 400):
        super().__init__(code)
        self.code, self.status = code, status


def _dumps(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


class Store:
    def __init__(self, path: str):
        self.db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=NORMAL")
        self.db.executescript(SCHEMA_SQL)
        self.lock = threading.RLock()

    def close(self):
        self.db.close()

    def sessions(self) -> list[dict]:
        rows = self.db.execute("SELECT id, tao_luc, he, tick_ms, nguoi, next_tick, ten FROM phien "
                               "ORDER BY tao_luc DESC").fetchall()
        out = []
        for sid, created, system, tick_ms, people, next_tick, name in rows:
            count = self.db.execute("SELECT COUNT(*) FROM thao_tac WHERE phien=? AND loai='gui'", (sid,)).fetchone()[0]
            replays = self.db.execute("SELECT COUNT(*) FROM phat_lai WHERE phien=?", (sid,)).fetchone()[0]
            out.append({"id": sid, "tao_luc": created, "he": system, "tick_ms": tick_ms, "nguoi": json.loads(people),
                        "nhip": next_tick, "ten": name, "so_tin": count, "so_phat_lai": replays})
        return out


class Session:
    """Một phiên sống. Mọi phương thức công khai phải được gọi khi giữ `store.lock`."""

    def __init__(self, store: Store, sid: str):
        self.store, self.id = store, sid
        row = store.db.execute("SELECT he, tick_ms, cau_hinh, nguoi, cua_so, next_tick, ten, tao_luc FROM phien "
                               "WHERE id=?", (sid,)).fetchone()
        if row is None:
            raise Refused("phien_khong_ton_tai", 404)
        self.system, self.tick_ms = row[0], row[1]
        self.base_config = json.loads(row[2])
        self.people = json.loads(row[3])            # [{"id","ten","bao_ve","danh_ba"}]
        self.windows = json.loads(row[4])           # token -> người
        self.name, self.created = row[6], row[7]
        self.engine = Engine(self.system, self.base_config)
        self.rejections: list[dict] = []
        self.restore = self._rebuild(row[5])
        self.open_tick = self.engine.next_tick

    # ---- tạo và khôi phục ----
    @staticmethod
    def create(store: Store, *, people: list[dict], system: str = "v1", tick_ms: int = 500,
               display_delay: int = 1, name: str = "") -> "Session":
        if len(people) != 2 or not all(str(p.get("ten", "")).strip() for p in people):
            raise Refused("can_hai_danh_tinh")
        ids = ["A", "B"]
        people = [{"id": ids[i], "ten": str(p["ten"]).strip()[:40], "bao_ve": bool(p.get("bao_ve")),
                   "danh_ba": bool(p.get("danh_ba"))} for i, p in enumerate(people)]
        if not any(p["bao_ve"] for p in people):
            raise Refused("can_it_nhat_mot_nguoi_duoc_bao_ve")
        if not 50 <= int(tick_ms) <= 10_000 or not 0 <= int(display_delay) <= 20:
            raise Refused("tham_so_nhip_khong_hop_le")
        Engine(system, {})   # kiểm tên hệ
        sid = time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(2)
        windows = {secrets.token_urlsafe(12): p["id"] for p in people}
        config = {"tre_hien_thi": int(display_delay)}
        store.db.execute("INSERT INTO phien VALUES (?,?,?,?,?,?,?,?,?)",
                         (sid, time.time_ns(), system, int(tick_ms), _dumps(config), _dumps(people), _dumps(windows),
                          0, name.strip()[:80] or f"Phiên {people[0]['ten']} – {people[1]['ten']}"))
        session = Session(store, sid)
        opening = {"loai": "mo_hoi_thoai", "hoi_thoai": CONV, "thanh_vien": [p["id"] for p in people],
                   "bao_ve": [p["id"] for p in people if p["bao_ve"]], "ten": {p["id"]: p["ten"] for p in people},
                   "danh_ba": {p["id"]: [q["id"] for q in people if q is not p] for p in people
                               if p["bao_ve"] and p["danh_ba"]}}
        session._record("mo_phien", None, "mo-phien", [opening], {"hoi_thoai": CONV})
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
        for event in op["du_lieu"]["su_kien"]:
            self.engine.add(event, op["wall"])

    def _rebuild(self, stored_next: int) -> dict:
        """Chạy lại nhật ký gốc; so phần tất định với vết đã lưu.

        Nhịp có thao tác nhưng chưa kịp lưu là đã đóng hoặc đang mở lúc máy chủ dừng: các nhịp trước nhịp thao tác
        cuối được xử lý ngay khi khôi phục, nhịp thao tác cuối thành nhịp đang mở.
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
        for index, row in enumerate(stored):   # giữ số đo đồng hồ thực của lần chạy gốc
            if index < rebuilt:
                self.engine.rows[index] = row
        for lenh, data in self.store.db.execute("SELECT lenh, du_lieu FROM moc WHERE phien=?", (self.id,)):
            self.engine.stamps[lenh] = json.loads(data)
        fixed = self._retry_origins()
        self._saved = {lenh: _dumps(data) for lenh, data in self.engine.stamps.items()}
        self.persisted_rows = min(len(stored), rebuilt)
        report = {"nhip_da_luu": stored_next, "nhip_xu_ly_khi_khoi_phuc": target - stored_next,
                  "dong_vet_da_luu": len(stored), "dong_vet_dung_lai": rebuilt, "khop": mismatch is None,
                  "lech_tu_dong": mismatch, "moc_thu_lai_da_chinh": fixed}
        if target != stored_next or rebuilt > len(stored):
            self._persist()
        return report

    def _retry_origins(self) -> int:
        """Giữ mốc giao gốc cho lần gửi lại qua khôi phục; trả số lần gửi đã chỉnh.

        Mọi lần gửi của cùng một nguồn (cùng người nhận, sự kiện và nhịp giao gốc) mang mốc của lần gửi đầu. Khi dựng
        lại, lịch thử lại của bộ máy mang đồng hồ của lúc dựng, nên được đặt lại theo lần gửi đầu đã lưu. Đồng hồ đơn
        điệu không qua được lần khởi động lại: độ trễ giao→nền tảng của lần gửi lại sau khôi phục là không biết (None).
        Dữ liệu lưu trước bản sửa có thể có lần gửi lại mang giờ dựng lại: khi đọc, mốc được chỉnh theo lần gửi đầu
        và độ trễ đơn điệu thành không biết. Không còn lần gửi đầu thì mốc gốc là không biết.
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

    # ---- ghi thao tác ----
    def _record(self, kind: str, who: str | None, request: str, events: list[dict], result: dict,
                tick: int | None = 0) -> dict:
        wall = time.time_ns()
        number = len(self.ops)
        counter = sum(len(op["du_lieu"].get("su_kien", [])) for op in self.ops)
        stamped = []
        for offset, event in enumerate(events):
            stamped.append({"id": f"e{counter + offset + 1}", **event, "gio_phat": tick, "gio_giao": tick})
        data = {"su_kien": stamped} if kind != "tam_loi" else result.pop("_cau_hinh")
        op = {"so": number, "tick": tick, "ma": request, "nguoi": who, "loai": kind, "du_lieu": data,
              "ket_qua": result, "wall": wall}
        self.store.db.execute("INSERT INTO thao_tac VALUES (?,?,?,?,?,?,?,?,?)",
                              (self.id, number, tick, request, who, kind, _dumps(data), _dumps(result), wall))
        self.ops.append(op)
        self._apply_op(op)
        return op

    def _duplicate(self, request: str) -> dict | None:
        if not request or not isinstance(request, str) or len(request) > 80:
            raise Refused("thieu_ma_yeu_cau")
        for op in self.ops:
            if op["ma"] == request:
                if op["tick"] is None:
                    raise Refused(op["ket_qua"]["tu_choi"], 409)
                return {**op["ket_qua"], "trung_yeu_cau": True}
        return None

    def refuse(self, who: str | None, kind: str, request: str | None, code: str, detail: dict) -> None:
        """Ghi lại một thao tác máy chủ từ chối; không thành sự kiện nền tảng."""
        request = request or ("tu-choi-" + secrets.token_hex(6))
        if any(op["ma"] == request for op in self.ops):
            return
        self._record(kind, who, request, [], {"tu_choi": code, **detail}, tick=None)

    def person(self, token: str) -> str:
        if token not in self.windows:
            raise Refused("cua_so_khong_hop_le", 404)
        return self.windows[token]

    def messages(self) -> dict:
        """Sự thật nền tảng về từng tin (kể cả thao tác chưa tới nhịp xử lý)."""
        out: dict[str, dict] = {}
        for op in self.ops:
            for event in op["du_lieu"].get("su_kien", []):
                kind, tin = event["loai"], event.get("tin")
                if kind == "tin":
                    preset = out.get(tin, {})          # quyền có thể được đặt ngay trước khi gửi
                    out[tin] = {"tin": tin, "nguoi_gui": event["nguoi_gui"], "ban": [], "thu_hoi": None,
                                "quyen": preset.get("quyen", []), "doc_duoc": preset.get("doc_duoc", True),
                                "gio_phat": event["gio_phat"], "wall": op["wall"]}
                if kind in ("tin", "sua"):
                    out[tin]["ban"].append({"ban": event["ban"], "noi_dung": event["noi_dung"], "nhip": event["gio_phat"],
                                            "id": event["id"], "wall": op["wall"]})
                elif kind == "thu_hoi_tin":
                    out[tin]["thu_hoi"] = {"nhip": event["gio_phat"], "id": event["id"], "wall": op["wall"]}
                elif kind == "quyen":
                    if tin not in out:   # quyền đặt trước khi tin được gửi
                        out[tin] = {"tin": tin, "nguoi_gui": None, "ban": [], "thu_hoi": None, "quyen": [],
                                    "doc_duoc": True, "gio_phat": event["gio_phat"], "wall": op["wall"]}
                    out[tin]["quyen"].append({"doc_duoc": event["doc_duoc"], "nhip": event["gio_phat"],
                                              "id": event["id"], "nguoi": op["nguoi"]})
                    out[tin]["doc_duoc"] = event["doc_duoc"]
        return out

    def _start(self, request: str):
        duplicate = self._duplicate(request)
        if duplicate is not None:
            return duplicate
        return None

    def send(self, who: str, text: str, request: str, readable: bool = True) -> dict:
        if (dup := self._start(request)) is not None:
            return dup
        text = str(text or "").strip()
        if not text:
            raise Refused("noi_dung_rong")
        if len(text) > MAX_KY_TU:
            raise Refused("noi_dung_qua_dai")
        tin = f"m{1 + sum(1 for op in self.ops if op['loai'] == 'gui')}"
        events = []
        if not readable:
            events.append({"loai": "quyen", "hoi_thoai": CONV, "tin": tin, "doc_duoc": False})
        events.append({"loai": "tin", "hoi_thoai": CONV, "tin": tin, "ban": 1, "nguoi_gui": who, "noi_dung": text})
        return self._record("gui", who, request, events, {"tin": tin, "nhip": self.open_tick},
                            tick=self.open_tick)["ket_qua"]

    def _own(self, who: str, tin: str, kind: str, request: str) -> dict:
        message = self.messages().get(tin)
        if message is None or not message["ban"]:
            self.refuse(who, kind, request, "tin_khong_ton_tai", {"tin": tin})
            raise Refused("tin_khong_ton_tai", 404)
        if message["nguoi_gui"] != who:
            self.refuse(who, kind, request, "khong_phai_tac_gia", {"tin": tin})
            raise Refused("khong_phai_tac_gia", 403)
        if message["thu_hoi"]:
            self.refuse(who, kind, request, "tin_da_thu_hoi", {"tin": tin})
            raise Refused("tin_da_thu_hoi", 409)
        return message

    def edit(self, who: str, tin: str, text: str, request: str) -> dict:
        if (dup := self._start(request)) is not None:
            return dup
        message = self._own(who, tin, "sua", request)
        text = str(text or "").strip()
        if not text:
            raise Refused("noi_dung_rong")
        if len(text) > MAX_KY_TU:
            raise Refused("noi_dung_qua_dai")
        if text == message["ban"][-1]["noi_dung"]:
            raise Refused("noi_dung_khong_doi")
        number = message["ban"][-1]["ban"] + 1
        event = {"loai": "sua", "hoi_thoai": CONV, "tin": tin, "ban": number, "nguoi_gui": who, "noi_dung": text}
        return self._record("sua", who, request, [event], {"tin": tin, "ban": number, "nhip": self.open_tick},
                            tick=self.open_tick)["ket_qua"]

    def withdraw(self, who: str, tin: str, request: str) -> dict:
        if (dup := self._start(request)) is not None:
            return dup
        self._own(who, tin, "thu_hoi", request)
        event = {"loai": "thu_hoi_tin", "hoi_thoai": CONV, "tin": tin, "nguoi_gui": who}
        return self._record("thu_hoi", who, request, [event], {"tin": tin, "nhip": self.open_tick},
                            tick=self.open_tick)["ket_qua"]

    def permission(self, who: str, tin: str, readable: bool, request: str) -> dict:
        if (dup := self._start(request)) is not None:
            return dup
        message = self.messages().get(tin)
        if message is None or not message["ban"]:
            self.refuse(who, "quyen", request, "tin_khong_ton_tai", {"tin": tin})
            raise Refused("tin_khong_ton_tai", 404)
        if message["doc_duoc"] == bool(readable):
            raise Refused("quyen_khong_doi", 409)
        event = {"loai": "quyen", "hoi_thoai": CONV, "tin": tin, "doc_duoc": bool(readable)}
        return self._record("quyen", who, request, [event], {"tin": tin, "doc_duoc": bool(readable),
                                                             "nhip": self.open_tick}, tick=self.open_tick)["ket_qua"]

    def revocable(self, allowed: bool, request: str) -> dict:
        if (dup := self._start(request)) is not None:
            return dup
        event = {"loai": "kha_nang", "hoi_thoai": CONV, "cho_go": bool(allowed)}
        return self._record("kha_nang", None, request, [event], {"cho_go": bool(allowed), "nhip": self.open_tick},
                            tick=self.open_tick)["ket_qua"]

    def outage(self, on: bool, request: str) -> dict:
        if (dup := self._start(request)) is not None:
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

    # ---- nhịp ----
    def tick(self) -> int:
        """Đóng nhịp đang mở; lưu vết, mốc và nhịp khi trạng thái đổi. Trả số dòng vết mới."""
        if self.engine.next_tick != self.open_tick:
            raise RuntimeError("nhịp phiên lệch với bộ máy")
        rows = self.engine.step()
        self.open_tick = self.engine.next_tick
        if rows or self._stamps_changed() or self.open_tick % 20 == 0:
            self._persist()
        return len(rows)

    def _stamps_changed(self) -> bool:
        return any(self._saved.get(lenh) != _dumps(data) for lenh, data in self.engine.stamps.items())

    def _persist(self) -> None:
        db = self.store.db
        db.execute("BEGIN")
        try:
            for index in range(self.persisted_rows, len(self.engine.rows)):
                row = self.engine.rows[index]
                db.execute("INSERT OR REPLACE INTO vet VALUES (?,?,?,?,?)",
                           (self.id, index, row["gio_giao"], _dumps(row), _dumps(self.engine.inputs[index])))
            self.persisted_rows = len(self.engine.rows)
            for lenh, data in self.engine.stamps.items():
                text = _dumps(data)
                if self._saved.get(lenh) != text:
                    db.execute("INSERT OR REPLACE INTO moc VALUES (?,?,?)", (self.id, lenh, text))
                    self._saved[lenh] = text
            db.execute("UPDATE phien SET next_tick=? WHERE id=?", (self.engine.next_tick, self.id))
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise

    def ack(self, who: str, lenh: int, tab: str | None = None) -> dict:
        """Giao diện người nhận xác nhận đã vẽ trạng thái thẻ do lệnh `lenh` tạo ra."""
        log = self.engine.plat.log
        if not isinstance(lenh, int) or not 0 <= lenh < len(log) or log[lenh]["lenh"].get("nguoi_nhan") != who:
            raise Refused("lenh_khong_thuoc_nguoi_nay", 403)
        stamp = self.engine.stamps.setdefault(lenh, {})
        if "trinh_duyet" not in stamp:
            stamp["trinh_duyet"] = time.time_ns()
            stamp["tab"] = tab if tab in ("visible", "hidden") else None
            self._persist()
        return {"ok": True}

    # ---- phát lại và kiểm tương đương ----
    def replay(self, system: str) -> dict:
        stream = self.engine.stream()
        sim = simulate(stream, system)
        live = live_view(self.engine)
        report = compare(live, sim) if system == self.system else None
        browser = self.environment_report()
        rid = f"{self.id}-pl{1 + self.store.db.execute('SELECT COUNT(*) FROM phat_lai WHERE phien=?', (self.id,)).fetchone()[0]}"
        plat = sim["_plat"]
        result = {"vet": sim["_rows"],
                  "nhat_ky": sim["nhat_ky"], "man_hinh": sim["man_hinh"], "tuong_duong": report,
                  "rieng_moi_truong": browser,
                  "so_sanh_he": None if report else _system_diff(live, sim)}
        result["vet_dau_vao"] = _row_inputs(sim["_rows"], plat.feed)
        self.store.db.execute("INSERT INTO phat_lai VALUES (?,?,?,?,?,?,?)",
                              (rid, self.id, system, time.time_ns(), stream["ket_thuc"], _dumps(stream), _dumps(result)))
        return {"id": rid, "he": system, "ket_thuc": stream["ket_thuc"], "tuong_duong": _brief(report),
                "so_sanh_he": result["so_sanh_he"]}

    def environment_report(self) -> dict:
        """Hành vi riêng của môi trường trình duyệt và đồng hồ thực: được ghi, không thuộc phép so tất định."""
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
    return {"khop": report["khop"],
            "ngu_nghia_xu_ly": {k: v["khop"] for k, v in report["ngu_nghia_xu_ly"].items()},
            "vong_doi_canh_bao": {k: v["khop"] for k, v in report["vong_doi_canh_bao"].items()}}


def _system_diff(live: dict, sim: dict) -> dict:
    """Khi phát lại qua hệ khác: đầu vào phải giống hệt; quyết định và lệnh được đếm để so hai hệ."""
    def count(view):
        accepted = [e for e in view["nhat_ky"] if e["chap_nhan"]]
        return {"luot": len(view["vet"]), "lenh": len(view["lenh"]), "lenh_duoc_nhan": len(accepted),
                "tao": sum(e["lenh"]["hanh_dong"] == "tao" for e in accepted)}
    return {"dau_vao_giong_nhau": live["dau_vao"] == sim["dau_vao"], "phien": count(live), "phat_lai": count(sim)}


def _row_inputs(rows: list, feed_entries: list) -> list:
    """Nối mỗi dòng vết của Simulator với sự kiện thực giao (theo thứ tự giao)."""
    out, index = [], 0
    for row in rows:
        if row["loai"] == "hen_gio":
            out.append(None)
            continue
        if row.get("su_kien") is None:
            out.append(None)
            continue
        # các dòng của cùng một sự kiện liền nhau; một sự kiện có đúng một dòng (hoặc một dòng lỗi)
        out.append(feed_entries[index][1])
        index += 1
    return out
