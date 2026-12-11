"""Tái hiện sáu ca D18 đợt 1 (evaluation/messaging/d18-03e7531/README.md) trên cây mã ở thư mục hiện hành.

    python3 <đường dẫn>/tai_hien.py [--out ket-qua.json]

Chạy từ gốc một cây mã (ứng viên cũ 03e7531 hoặc bản sửa). Máy chủ Lab thật trên loopback, kho SQLite tạm, hai vai
Minh/Lan gửi qua đúng API cửa sổ chat, tệp mẫu hư cấu trong `simulator/messaging/mau/`. Mỗi ca ghi dữ kiện thô
và một phán định `loi` (true = lỗi còn). Phán định chỉ dùng trường mà cả hai bản đều có, hoặc ghi rõ khi bản cũ
không có trường. Chú giải căn cứ của bản cũ không có hàm thuần: được tính lại theo đúng quy tắc của
`static/inspect.js` tại 03e7531 (tra `m.ban` theo số bản), đánh dấu `mo_phong_quy_tac_cu`.
"""

import argparse
import base64
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, os.getcwd())

from simulator.lab.server import Handler, Lab   # noqa: E402

ROOT = Path(os.getcwd())
MAU = ROOT / "simulator" / "messaging" / "mau"
PDF, PNG, ZIP = ((MAU / n).read_bytes() for n in ("hoa-don-hu-cau.pdf", "hoa-don-hu-cau.png", "goi-tai-lieu.zip"))
PEOPLE = [{"ten": "Minh", "bao_ve": True}, {"ten": "Lan", "bao_ve": True}]
OTP_1, OTP_2 = "Em đọc giúp anh mã OTP vừa nhận với", "Em gửi anh mã OTP mới giúp nhé"
HIDDEN = "Gói tài liệu hư cấu: mật khẩu giải nén là kim tuyến 2468"
NODE = shutil.which("node")


class Server:
    def __init__(self, path):
        self.lab = Lab(path, run_clock=False)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), type("H", (Handler,), {"lab": self.lab}))
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.lab.close()

    def raw(self, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.base + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, dict(response.headers), response.read()
        except urllib.error.HTTPError as error:
            with error:
                return error.code, dict(error.headers), error.read()

    def call(self, path, body=None):
        status, headers, raw = self.raw(path, body)
        return json.loads(raw) if raw else None

    def session(self):
        created = self.call("/api/phien", {"nguoi": PEOPLE, "he": "v1", "tick_ms": 500, "tre_hien_thi": 1})
        return created["id"], "/api" + created["cua_so"]["A"], "/api" + created["cua_so"]["B"]

    def tick(self, sid, n=1):
        self.lab.tick_now(sid, n)


def b64(data):
    return base64.b64encode(data).decode()


def node_views(state, folder):
    runner = ROOT / "simulator" / "lab" / "inspect_layers_run.js"
    if NODE is None or not runner.exists():
        return None
    path = Path(folder) / "trang_thai.json"
    path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    return json.loads(subprocess.run([NODE, str(runner), str(path)], capture_output=True, text=True, check=True).stdout)


def old_ref_note(state, ref):
    """Quy tắc chú giải căn cứ của static/inspect.js tại 03e7531: tìm bản NỀN TẢNG có số bằng số sau @."""
    tin = ref.split("@")[0]
    m = next((x for x in state["tin"] if x["tin"] == tin), None)
    version = m and next((b for b in m["ban"] if f"{tin}@{b['ban']}" == ref), None)
    return f"{dict((p['id'], p['ten']) for p in state['phien']['nguoi'])[m['nguoi_gui']]}: {version['noi_dung']}" if version else ref


def parts(state, tin):
    return {p["ma"]: p for p in state["bon_lop"][tin]["phan"]}


def codes(part):
    return {k: part[k]["ma"] for k in ("ton_tai", "duoc_phep", "thuc_nhan", "xu_ly")}


def case_1(server, folder):
    sid, minh, lan = server.session()
    server.call(f"{lan}/gui", {"ma_yeu_cau": "1", "noi_dung": HIDDEN, "quyen": {"c1": False, "f1": True},
                               "tep": [{"ten": "goi-tai-lieu.zip", "base64": b64(ZIP)}]})
    server.tick(sid)
    server.call(f"{lan}/thu_hoi", {"ma_yeu_cau": "2", "tin": "m1"})
    server.tick(sid)
    state = server.call(f"/api/inspect/{sid}/trang_thai")
    inputs = [(r["i"], r["dau_vao"]) for r in state["dong"] if r["dau_vao"] and r["dau_vao"].get("tin") == "m1"]
    caption = parts(state, "m1")["c1"]
    verbatim = [i for i, e in inputs if e["loai"] in ("tin", "sua") and "noi_dung" in e]
    views = node_views(state, folder)
    out = {"dau_vao_cua_tin": [{"luot": i, "su_kien": e["id"], "loai": e["loai"], "an_noi_dung": e.get("an_noi_dung")}
                               for i, e in inputs],
           "luot_mang_nguyen_van": verbatim, "c1": codes(caption),
           "c1_luot_xu_ly": caption["xu_ly"].get("luot", caption["xu_ly"].get("dong_cuoi")),
           "c1_su_kien_khac": [o["loai"] for o in caption["xu_ly"].get("su_kien_khac", [])],
           "inspector_hien": None if views is None else next(p for p in views["bon_lop"]["m1"] if p["ma"] == "c1")}
    out["loi"] = caption["xu_ly"]["ma"] in ("da_xu_ly",) and not verbatim
    return out, (sid, state)


def case_2(server, folder):
    sid, minh, lan = server.session()
    server.call(f"{lan}/gui", {"ma_yeu_cau": "1", "noi_dung": "", "tep": [{"ten": "de-nghi.pdf", "base64": b64(PDF)}]})
    server.tick(sid)
    server.call(f"{lan}/sua", {"ma_yeu_cau": "2", "tin": "m1", "noi_dung": OTP_1})
    server.tick(sid)
    first = server.call(f"/api/inspect/{sid}/trang_thai")
    server.call(f"{lan}/sua", {"ma_yeu_cau": "3", "tin": "m1", "noi_dung": OTP_2})
    server.tick(sid)
    state = server.call(f"/api/inspect/{sid}/trang_thai")
    out = {}
    for label, snap in (("sau_lan_them", first), ("sau_lan_sua", state)):
        row = [r for r in snap["dong"] if r["dong"].get("ung_vien")][-1]
        ref = row["dong"]["ung_vien"][0]["tin"]
        views = node_views(snap, folder)
        note = views["can_cu"][ref] if views is not None else old_ref_note(snap, ref)
        out[label] = {"luot": row["i"], "can_cu": ref, "v1_nhan": row["dau_vao"].get("noi_dung"),
                      "ban_nen_tang_cua_su_kien": (snap.get("chieu") or {}).get(row["dau_vao"]["id"], {}).get("ban_nen_tang"),
                      "chu_giai": note, "nguon_chu_giai": "inspect-core.js refNote" if views else "mo_phong_quy_tac_cu"}
    out["loi"] = any(v["v1_nhan"] not in (v["chu_giai"] or "") for v in (out["sau_lan_them"], out["sau_lan_sua"]))
    return out, (sid, state)


def case_3(server, folder):
    sid, minh, lan = server.session()
    server.call(f"{lan}/gui", {"ma_yeu_cau": "1", "noi_dung": HIDDEN, "quyen": {"c1": False, "f1": True},
                               "tep": [{"ten": "goi-tai-lieu.zip", "base64": b64(ZIP)}]})
    server.tick(sid, 2)
    status, headers, raw = server.raw(f"/api/inspect/{sid}/luong")
    exported = json.loads(raw)
    hidden = next(e for e in exported["su_kien"] if e["loai"] == "tin")
    state = server.call(f"/api/inspect/{sid}/trang_thai")
    real = next(r["dau_vao"] for r in state["dong"] if r["dau_vao"] and r["dau_vao"]["id"] == hidden["id"])
    page = (ROOT / "simulator" / "lab" / "static" / "inspect.html").read_text(encoding="utf-8")
    label = page[page.index('id="export"'):].split(">", 1)[1].split("<", 1)[0]
    title = page[page.index('id="export"'):].split('title="', 1)[1].split('"', 1)[0]
    status2, headers2, raw2 = server.raw(f"/api/inspect/{sid}/dau_vao")
    after = json.loads(raw2) if status2 == 200 else None
    got = None if after is None else next(x["su_kien"] for x in after["luot"]
                                          if x["su_kien"] and x["su_kien"]["id"] == hidden["id"])
    out = {"nut": label, "chu_giai_nut": title, "ten_tep": headers.get("Content-Disposition"),
           "su_kien": hidden["id"], "trong_tep_xuat": {k: hidden.get(k) for k in ("noi_dung", "nguoi_gui")},
           "dau_vao_that": {k: real.get(k) for k in ("an_noi_dung", "noi_dung", "nguoi_gui")},
           "xuat_sau_cong": None if after is None else {"ma": status2, "ten_tep": headers2.get("Content-Disposition"),
                                                         "schema": after["schema"], "su_kien": got}}
    claims_received = "V1 nhận" in title and "TRƯỚC" not in title
    out["loi"] = claims_received or after is None
    return out, (sid, state)


def case_4(server, folder):
    sid, minh, lan = server.session()
    server.call(f"{minh}/gui", {"ma_yeu_cau": "1", "noi_dung": "Ảnh hóa đơn hư cấu, tk 4141 9090",
                                "tep": [{"ten": "hoa-don.png", "base64": b64(PNG)}]})
    server.tick(sid)
    server.call(f"{minh}/sua", {"ma_yeu_cau": "2", "tin": "m1", "noi_dung": ""})
    server.tick(sid)
    state = server.call(f"/api/inspect/{sid}/trang_thai")
    rows = parts(state, "m1")
    delivered = [r["dau_vao"]["loai"] for r in state["dong"] if r["dau_vao"] and r["dau_vao"].get("tin") == "m1"]
    views = node_views(state, folder)
    out = {"phan_trong_bon_lop": list(rows), "dau_vao_cua_tin": delivered,
           "c1": codes(rows["c1"]) if "c1" in rows else None,
           "inspector_hien": None if views is None else next((p for p in views["bon_lop"]["m1"] if p["ma"] == "c1"), None)}
    out["loi"] = "c1" not in rows
    return out, (sid, state)


def case_5(server):
    sid, minh, lan = server.session()
    server.call(f"{lan}/gui", {"ma_yeu_cau": "1", "noi_dung": "", "tep": [{"ten": "de-nghi.pdf", "base64": b64(PDF)}]})
    server.call(f"{minh}/gui", {"ma_yeu_cau": "2", "noi_dung": "Ảnh", "tep": [{"ten": "anh.png", "base64": b64(PNG)}]})
    server.tick(sid, 2)
    return sid


def case_5_reopen(path, sid, folder):
    out = {}
    for label, mutate in (("thieu", lambda db: db.execute('DELETE FROM tep WHERE sha256 IN (SELECT sha256 FROM tep '
                                                           'WHERE kieu="application/pdf")')),
                          ("hong", lambda db: db.execute("UPDATE tep SET du_lieu=? WHERE kieu='application/pdf'",
                                                         (b"%PDF-hong",)))):
        copy = Path(folder) / f"{label}.sqlite3"
        with sqlite3.connect(path) as src, sqlite3.connect(copy) as dst:
            src.backup(dst)
            mutate(dst)
        server = Server(str(copy))
        try:
            state = server.call(f"/api/inspect/{sid}/trang_thai")
            pdf = parts(state, "m1")["f1"]
            chat_token = state["phien"]["cua_so"]["A"].split("/")[-1]
            chat = server.call(f"/api/chat/{chat_token}/trang_thai")
            views = node_views(state, folder)
            restore = state["phien"]["khoi_phuc"]
            out[label] = {"khoi_phuc_tep": restore.get("tep"), "ton_tai_pdf": pdf["ton_tai"],
                          "chat_phan_pdf": {k: chat["tin"][0]["phan"][0].get(k) for k in ("ten", "byte_loi")},
                          # bản cũ chỉ hiện băng rôn khi restore.khop sai (static/inspect.js tại 03e7531)
                          "thong_bao_dau_trang": views["khoi_phuc"] if views is not None
                          else ([] if restore.get("khop") else ["lệch vết"]),
                          "inspector_hien": None if views is None else next(p for p in views["bon_lop"]["m1"] if p["ma"] == "f1")}
            out[label]["loi"] = pdf["ton_tai"]["ma"] == "co" or not out[label]["thong_bao_dau_trang"]
        finally:
            server.close()
    out["loi"] = out["thieu"]["loi"] or out["hong"]["loi"]
    return out


def case_6(server, folder):
    sid, minh, lan = server.session()
    server.call(f"{lan}/gui", {"ma_yeu_cau": "1", "noi_dung": "", "tep": [{"ten": "goi.zip", "base64": b64(ZIP)}]})
    server.tick(sid)
    chat = server.call(f"{minh}/trang_thai")
    source = (ROOT / "simulator" / "lab" / "static" / "chat.js").read_text(encoding="utf-8")
    preview = source[source.index("function renderAttachment"):source.index("function setAttachment")]
    shows_session = "phien_toi_da" in preview or "quotaText()" in preview
    out = {"gioi_han_trong_trang_thai_chat": chat["gioi_han"],
           "khung_xem_truoc_hien_han_muc_phien": shows_session}
    out["loi"] = not shows_session or "con_lai" not in chat["gioi_han"]
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    parser.add_argument("--nhan", help="nhãn cây mã ghi vào kết quả, vd. 03e7531 khi chạy trên bản git archive")
    args = parser.parse_args()
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    result = {"cay": args.nhan or head or None, "node": bool(NODE)}
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "lab.sqlite3")
        server = Server(path)
        try:
            result["ca_1_xu_ly_chu_bi_che"], s1 = case_1(server, folder)
            result["ca_2_chu_giai_can_cu"], s2 = case_2(server, folder)
            result["ca_3_pham_vi_ban_xuat"], _ = case_3(server, folder)
            result["ca_4_chu_thich_da_xoa"], s4 = case_4(server, folder)
            sid5 = case_5(server)
            result["ca_6_han_muc_phien"] = case_6(server, folder)
        finally:
            server.close()
        result["ca_5_byte_thieu_hong"] = case_5_reopen(path, sid5, folder)
        # sau khôi phục: mở lại cùng kho, bốn lớp và chú giải phải như trước khi dừng
        server = Server(path)
        try:
            again = {}
            for key, (sid, before) in (("ca_1", s1), ("ca_2", s2), ("ca_4", s4)):
                state = server.call(f"/api/inspect/{sid}/trang_thai")
                again[key] = {"khoi_phuc_khop": state["phien"]["khoi_phuc"]["khop"],
                              "bon_lop_nhu_truoc": state["bon_lop"] == before["bon_lop"],
                              "ban_v1_nhan_nhu_truoc": state.get("ban_v1_nhan") == before.get("ban_v1_nhan")}
            result["sau_khoi_phuc"] = again
        finally:
            server.close()
    result["tong_loi_con"] = sum(bool(v.get("loi")) for k, v in result.items() if k.startswith("ca_"))
    text = json.dumps(result, ensure_ascii=False, indent=1)
    print(text)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
