"""Tái hiện lỗi chặn D18 đợt 1 tại 597bdcc (../d18-597bdcc/README.md) trên cây mã ở thư mục hiện hành.

    python3 <đường dẫn>/tai_hien.py --nhan <commit> [--out ket-qua.json]

Chạy từ gốc một cây mã (ứng viên cũ hoặc bản sửa). Máy chủ Lab thật trên loopback, SQLite tạm, hai vai gửi PDF mẫu
hư cấu qua đúng đường gửi của cửa sổ chat (HTTP, base64). Tình trạng dòng tài sản trước khi gửi lại:

- `dung`: byte đúng (đối chứng khử trùng); `hong`, `thieu`: sửa SQLite khi máy chủ dừng rồi mở lại;
- `hong_giua_phien`: ghi đè byte bằng một kết nối SQLite khác khi máy chủ đang chạy, không khởi động lại.

Mỗi tình trạng chạy hai nơi gửi lại: `phien_cu` (phiên đang có tin PDF) và `phien_moi` (phiên mới dùng chung kho).
Phần `rollback` cấy lỗi vào giao dịch ghi tin. Mỗi ca ghi dữ kiện thô và phán định `loi` (true = lỗi còn).
"""

import argparse
import base64
import hashlib
import json
import os
import sqlite3
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, os.getcwd())

from simulator.lab.server import Handler, Lab                    # noqa: E402
from simulator.lab.session import OLD_FORMAT, Session            # noqa: E402

PDF = Path("simulator/messaging/mau/hoa-don-hu-cau.pdf").read_bytes()
SHA = hashlib.sha256(PDF).hexdigest()
BROKEN = b"%PDF-error"
PEOPLE = [{"ten": "Minh", "bao_ve": True}, {"ten": "Lan", "bao_ve": True}]


def digest(data):
    return None if data is None else hashlib.sha256(data).hexdigest()


class FaultyDb:
    def __init__(self, db, fail=None, skip=None):
        self.db, self.fail, self.skip = db, fail, skip

    def execute(self, sql, *args):
        if self.fail and sql.startswith(self.fail):
            raise sqlite3.OperationalError("lỗi ghi giả lập")
        if self.skip and sql.startswith(self.skip):
            return self.db.execute("SELECT 1")
        return self.db.execute(sql, *args)

    def __getattr__(self, name):
        return getattr(self.db, name)


class Server:
    def __init__(self, folder):
        self.path = os.path.join(folder, "lab.sqlite3")
        self.lab = None
        self.start()

    def start(self):
        self.lab = Lab(self.path, run_clock=False)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), type("H", (Handler,), {"lab": self.lab}))
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def stop(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.lab.close()

    def restart(self, mutate=None):
        self.stop()
        if mutate:
            with sqlite3.connect(self.path) as db:
                mutate(db)
        self.start()

    def raw(self, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.base + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as err:
            with err:
                return err.code, err.read()

    def call(self, path, body=None):
        status, data = self.raw(path, body)
        return status, json.loads(data)

    def new_session(self):
        _, created = self.call("/api/phien", {"nguoi": PEOPLE, "he": "v1", "tick_ms": 100, "tre_hien_thi": 1})
        return created["id"], {pid: "/api" + path for pid, path in created["cua_so"].items()}

    def send_pdf(self, window, request, caption):
        return self.call(f"{window}/gui", {"ma_yeu_cau": request, "noi_dung": caption, "quyen": {"c1": True, "f1": False},
                                           "tep": [{"ten": "hoa-don-hu-cau.pdf",
                                                    "base64": base64.b64encode(PDF).decode()}]})

    def tick(self, sid, count=2):
        with self.lab.lock:
            self.lab.tick_now(sid, count)

    def chat(self, window):
        return self.call(f"{window}/trang_thai")[1]

    def pdf_part(self, window, tin):
        return next(p for m in self.chat(window)["tin"] if m["tin"] == tin for p in m["phan"] if p["ma"] == "f1")

    def open_file(self, window, tin):
        status, data = self.raw(self.pdf_part(window, tin)["url"])
        return {"http": status, "sha256_khop": digest(data) == SHA} if status == 200 else \
            {"http": status, "loi": json.loads(data)["loi"]}

    def byte_view(self, sid, window, tin):
        state = self.call(f"/api/inspect/{sid}/trang_thai")[1]
        f1 = next(p for p in state["bon_lop"][tin]["phan"] if p["ma"] == "f1")
        byte = state.get("byte") or {}
        return {"inspector_thieu": len(byte.get("thieu", [])), "inspector_hong": len(byte.get("hong", [])),
                "ton_tai_f1": f1["ton_tai"].get("byte", f1["ton_tai"]["ma"]),
                "chat_byte_loi": self.pdf_part(window, tin).get("byte_loi")}

    def stored(self):
        with sqlite3.connect(self.path) as db:
            rows = db.execute("SELECT kich_thuoc, du_lieu FROM tep WHERE sha256=?", (SHA,)).fetchall()
        return [{"kich_thuoc": size, "sha256_khop": digest(bytes(data)) == SHA, "so_byte": len(data)}
                for size, data in rows]

    def replay(self, sid):
        status, value = self.call(f"/api/inspect/{sid}/phat_lai", {"ma_yeu_cau": "pl", "he": "v1"})
        same = value.get("tuong_duong", {}) if status == 200 else {}
        return {"khop": same.get("khop"), "byte_tep": same.get("nen_tang", {}).get("byte_tep")}


def setup(server, condition):
    """Phiên chữ định dạng cũ + phiên PDF của Lan; đưa dòng tài sản về `condition`."""
    with server.lab.lock:
        legacy = Session.create(server.lab.store, people=PEOPLE, dinh_dang=OLD_FORMAT)
        legacy.send("A", "Tin chữ của phiên định dạng cũ", "1")
        legacy.tick()
    sid, win = server.new_session()
    _, sent = server.send_pdf(win["B"], "lan-dau", "Hóa đơn hư cấu")
    server.tick(sid)
    if condition == "thieu":
        server.restart(lambda db: db.execute("DELETE FROM tep WHERE sha256=?", (SHA,)))
    elif condition == "hong":
        server.restart(lambda db: db.execute("UPDATE tep SET du_lieu=? WHERE sha256=?", (BROKEN, SHA)))
    elif condition == "dung":
        server.restart()
    else:   # hong_giua_phien: kết nối khác ghi đè khi máy chủ đang chạy
        with sqlite3.connect(server.path) as db:
            db.execute("UPDATE tep SET du_lieu=? WHERE sha256=?", (BROKEN, SHA))
    return legacy.id, sid, win, sent["tin"]


def resend_case(condition, where):
    with tempfile.TemporaryDirectory() as folder:
        server = Server(folder)
        try:
            legacy, sid, win, first = setup(server, condition)
            out = {"truoc_gui_lai": server.byte_view(sid, win["A"], first)}
            if condition == "hong_giua_phien":    # chưa ai mở: Lab không quét kho liên tục
                out["mo_truoc_gui_lai"] = server.open_file(win["A"], first)
                out["sau_lan_mo_do"] = server.byte_view(sid, win["A"], first)
            target_sid, target = (sid, win) if where == "phien_cu" else server.new_session()
            used = server.chat(target["A"])["gioi_han"]["da_dung"]
            status, sent = server.send_pdf(target["A"], "gui-lai", "Gửi lại bản gốc")
            server.tick(target_sid)
            out["gui_lai"] = {"http": status, "tin": sent.get("tin"), "loi": sent.get("loi")}
            out["kho_sau_gui_lai"] = server.stored()
            out["sau_gui_lai_chua_mo"] = server.byte_view(sid, win["B"], first)
            out["mo_tin_cu_vai_kia"] = server.open_file(win["A"], first)
            out["mo_tin_moi_vai_kia"] = server.open_file(target["B"], sent["tin"]) if status == 200 else None
            status_sg, refused = server.call(f"/api/inspect/{sid}/safeguard/tep?tin={first}&phan=f1")
            out["safeguard_mo_tin_cu"] = {"http": status_sg, "loi": refused.get("loi")}
            out["han_muc"] = {"truoc": used, "sau": server.chat(target["A"])["gioi_han"]["da_dung"]}
            count = len(server.chat(target["A"])["tin"])
            status, again = server.send_pdf(target["A"], "gui-lai", "Gửi lại bản gốc")
            out["cung_ma_yeu_cau"] = {"http": status, "cung_tin": again.get("tin") == sent.get("tin"),
                                      "them_tin": len(server.chat(target["A"])["tin"]) - count}
            out["phat_lai"] = {"phien_co_pdf": server.replay(sid), "phien_gui_lai": server.replay(target_sid),
                               "phien_dinh_dang_cu": server.replay(legacy)}
            server.restart()
            out["mo_lai_may_chu"] = {
                name: {k: v for k, v in server.call(f"/api/inspect/{each}/trang_thai")[1]["phien"]["khoi_phuc"].items()
                       if k in ("khop", "chieu_khop") or k == "tep"}
                for name, each in (("phien_co_pdf", sid), ("phien_gui_lai", target_sid), ("phien_dinh_dang_cu", legacy))}
            for value in out["mo_lai_may_chu"].values():
                if isinstance(value.get("tep"), dict):
                    value["tep"] = {"khop": value["tep"]["khop"], "thieu": len(value["tep"]["thieu"]),
                                    "hong": len(value["tep"]["hong"])}
        finally:
            server.stop()
    after = out["sau_gui_lai_chua_mo"]
    out["loi"] = not (out["gui_lai"]["http"] == 200
                      and out["kho_sau_gui_lai"] == [{"kich_thuoc": len(PDF), "sha256_khop": True, "so_byte": len(PDF)}]
                      and after["inspector_thieu"] == after["inspector_hong"] == 0 and after["chat_byte_loi"] is None
                      and out["mo_tin_cu_vai_kia"] == out["mo_tin_moi_vai_kia"] == {"http": 200, "sha256_khop": True}
                      and out["safeguard_mo_tin_cu"]["http"] == 403
                      and out["han_muc"]["sau"] == (out["han_muc"]["truoc"] if where == "phien_cu" else len(PDF))
                      and out["cung_ma_yeu_cau"] == {"http": 200, "cung_tin": True, "them_tin": 0}
                      and all(v == {"khop": True, "byte_tep": True} for k, v in out["phat_lai"].items()
                              if k != "phien_dinh_dang_cu")
                      and out["phat_lai"]["phien_dinh_dang_cu"]["khop"] is True
                      and all(v["khop"] for v in out["mo_lai_may_chu"].values()))
    return out


def rollback_case(kind):
    with tempfile.TemporaryDirectory() as folder:
        server = Server(folder)
        try:
            _, sid, win, first = setup(server, "hong")
            count = len(server.chat(win["A"])["tin"])
            real = server.lab.store.db
            server.lab.store.db = FaultyDb(real, fail="INSERT INTO thao_tac") if kind == "ghi_thao_tac_loi" \
                else FaultyDb(real, skip="UPDATE tep")
            try:
                status, answer = server.send_pdf(win["A"], "gui-lai", "Gửi lại bản gốc")
            finally:
                server.lab.store.db = real
            out = {"gui_khi_loi": {"http": status, "loi": answer.get("loi"), "tin": answer.get("tin")},
                   "them_tin": len(server.chat(win["A"])["tin"]) - count,
                   "kho_sau_loi": server.stored(), "sau_loi": server.byte_view(sid, win["B"], first)}
            status, sent = server.send_pdf(win["A"], "gui-lai", "Gửi lại bản gốc")
            server.tick(sid)
            out["gui_lai_cung_ma"] = {"http": status, "tin": sent.get("tin")}
            out["kho_sau_gui_lai"] = server.stored()
            out["mo_tin_cu_vai_kia"] = server.open_file(win["B"], first)
        finally:
            server.stop()
    out["loi"] = not (out["gui_khi_loi"]["http"] >= 500 and out["gui_khi_loi"]["tin"] is None and out["them_tin"] == 0
                      and out["kho_sau_loi"] == [{"kich_thuoc": len(PDF), "sha256_khop": False, "so_byte": len(BROKEN)}]
                      and out["sau_loi"]["inspector_hong"] == 1
                      and out["gui_lai_cung_ma"]["http"] == 200
                      and out["mo_tin_cu_vai_kia"] == {"http": 200, "sha256_khop": True})
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--nhan", required=True)
    parser.add_argument("--out")
    args = parser.parse_args()
    result = {"cay": args.nhan, "pdf": {"sha256": SHA, "so_byte": len(PDF)}, "gui_lai": {}, "rollback": {}}
    for condition in ("dung", "hong", "thieu", "hong_giua_phien"):
        result["gui_lai"][condition] = {where: resend_case(condition, where) for where in ("phien_cu", "phien_moi")}
    for kind in ("ghi_thao_tac_loi", "ghi_byte_mat"):
        result["rollback"][kind] = rollback_case(kind)
    result["ca_loi"] = sorted([f"gui_lai.{c}.{w}" for c, v in result["gui_lai"].items() for w, x in v.items() if x["loi"]]
                              + [f"rollback.{k}" for k, x in result["rollback"].items() if x["loi"]])
    text = json.dumps(result, ensure_ascii=False, indent=1)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
