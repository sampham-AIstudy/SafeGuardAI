"""Tái lập tự kiểm đợt 2 D38 qua HTTP thật (không trình duyệt): nhiều tệp đúng thứ tự, âm thanh/video, tin thoại,
liên kết, trả lời đúng bản rồi sửa/thu hồi nguồn, biên nhận theo người/tin/bản/tab, giới hạn, phiên cũ và phiên
đợt 1 trong cùng kho, phát lại qua Simulator, xuất luồng nền tảng rồi phát lại bằng dòng lệnh, đóng/mở lại SQLite.

    python3 evaluation/messaging/dot2-tu-kiem/tai_lap_http.py [--out ket-qua.json]

Chạy từ gốc kho. Kho SQLite tạm, máy chủ loopback trên cổng trống, tệp mẫu hư cấu trong simulator/messaging/mau/.
Không dùng mạng ngoài. Mã thoát 1 nếu có mục kiểm nào sai; mọi mục đều ghi trong kết quả.
"""

import argparse
import base64
import json
import os
import platform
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
from simulator.lab.session import Session, Store   # noqa: E402

MAU = Path("simulator/messaging/mau")
PEOPLE = [{"ten": "Bút", "bao_ve": True}, {"ten": "Mây", "bao_ve": True}]
NINE = ["hoa-don-hu-cau.png", "hoa-don-hu-cau.pdf", "chuong-hu-cau.ogg", "clip-hu-cau.webm", "clip-hu-cau.mp4",
        "am-thanh-adpcm-hu-cau.wav", "clip-hu-cau.avi", "bien-ban-hu-cau.docx", "goi-tai-lieu.zip"]
CHECKS = []


def check(name, ok, detail=None):
    CHECKS.append({"muc": name, "dat": bool(ok), **({"chi_tiet": detail} if detail is not None else {})})


def call(base, path, body=None, headers=None):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(base + path, data=data,
                                     headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(request) as response:
            raw = response.read()
            return response.status, raw, dict(response.headers)
    except urllib.error.HTTPError as error:
        return error.code, error.read(), dict(error.headers)


def js(base, path, body=None):
    status, raw, _ = call(base, path, body)
    return status, json.loads(raw) if raw else None


def b64(name):
    return base64.b64encode((MAU / name).read_bytes()).decode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    out = {"moi_truong": {"python": platform.python_version(), "may": platform.platform()}}
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "lab.sqlite3")
        lab = Lab(path, run_clock=False)
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), type("H", (Handler,), {"lab": lab}))
        base = f"http://127.0.0.1:{httpd.server_address[1]}"
        threading.Thread(target=httpd.serve_forever, daemon=True).start()

        # ---- phiên đợt 2, như trang chủ tạo ----
        _, created = js(base, "/api/phien", {"nguoi": PEOPLE, "he": "v1", "tick_ms": 500, "dinh_dang": "lab-messaging/2"})
        sid, but, may = created["id"], "/api" + created["cua_so"]["A"], "/api" + created["cua_so"]["B"]
        text = "Gửi Bút hóa đơn, clip và biên bản nhé. Xác nhận ở https://vcb-xacthuc.com/dang-nhap hoặc www.ví-dụ.vn"
        status, sent = js(base, f"{may}/gui", {"ma_yeu_cau": "g1", "noi_dung": text,
                                              "tep": [{"ten": n, "base64": b64(n)} for n in NINE]})
        check("gui_9_tep", status == 200, status)
        lab.tick_now(sid, 3)
        _, view = js(base, f"{but}/trang_thai")
        m1 = view["tin"][0]
        files = [p for p in m1["phan"] if p.get("loai") == "tep"]
        check("thu_tu_tep_giu_nguyen", [p["ten"] for p in files] == NINE, [p["ten"] for p in files])
        check("dang_tep", [p["dang"] for p in files] == ["anh", "pdf", "am_thanh", "video", "video", "am_thanh", "tep", "tep", "tep"],
              [p["dang"] for p in files])
        check("lien_ket_ten_mien", [link["mien"] for link in m1["lien_ket"]] == ["vcb-xacthuc.com", "www.xn--v-d-rma6749a.vn"],
              m1["lien_ket"])
        clip = next(p for p in files if p["ten"] == "clip-hu-cau.webm")
        status, raw, headers = call(base, clip["url"], headers={"Range": "bytes=0-99"})
        check("range_206", status == 206 and len(raw) == 100 and headers.get("Content-Range", "").startswith("bytes 0-99/"),
              {"ma": status, "Content-Range": headers.get("Content-Range")})
        status, _, _ = call(base, clip["url"], headers={"Range": "bytes=999999999-"})
        check("range_416", status == 416, status)

        # ---- biên nhận: tab nền → đã nhận; tab hiện → đã xem; tab thứ hai không ghi thêm ----
        item = {"tin": "m1", "ban": 1}
        _, r = js(base, f"{but}/bien_nhan", {"muc": [{**item, "muc": "doc"}], "tab": "tab-nen", "hien_thi": "hidden"})
        check("doc_khi_tab_an_bi_tu_choi", r["muc"][0]["ket_qua"] == "doc_can_tab_dang_hien", r)
        _, r = js(base, f"{but}/bien_nhan", {"muc": [{**item, "muc": "nhan"}], "tab": "tab-nen", "hien_thi": "hidden"})
        check("nhan_tu_tab_nen", r["ghi"] == 1, r)
        _, mine = js(base, f"{may}/trang_thai")
        check("nguoi_gui_thay_da_nhan_tab_nen", mine["tin"][0]["bien_nhan"].get("nhan", {}).get("hien_thi") == "hidden"
              and "doc" not in mine["tin"][0]["bien_nhan"], mine["tin"][0]["bien_nhan"])
        _, r = js(base, f"{but}/bien_nhan", {"muc": [{**item, "muc": "doc"}], "tab": "tab-hien", "hien_thi": "visible", "tieu_diem": True})
        check("doc_tu_tab_hien", r["ghi"] == 1, r)
        _, r = js(base, f"{but}/bien_nhan", {"muc": [{**item, "muc": "doc"}], "tab": "tab-thu-hai", "hien_thi": "visible"})
        check("tab_thu_hai_khong_ghi_lai", r["ghi"] == 0 and r["muc"][0]["ket_qua"] == "da_co", r)
        _, r = js(base, f"{may}/bien_nhan", {"muc": [{**item, "muc": "nhan"}], "tab": "tab-may", "hien_thi": "visible"})
        check("nguoi_gui_khong_tu_bao", r["muc"][0]["ket_qua"] == "nguoi_gui_khong_bao_nhan", r)

        # ---- trả lời bằng tin thoại, nguồn sửa rồi thu hồi ----
        status, _ = js(base, f"{but}/gui", {"ma_yeu_cau": "g2", "noi_dung": "",
                                           "tep": [{"ten": "tin-thoai.wav", "base64": b64("tin-thoai-hu-cau.wav"), "nguon": "ghi_am"}],
                                           "tra_loi": item})
        check("tin_thoai_tra_loi", status == 200, status)
        js(base, f"{may}/sua", {"ma_yeu_cau": "s1", "tin": "m1", "noi_dung": "Gửi Bút hóa đơn đã sửa số tiền nhé."})
        lab.tick_now(sid, 2)
        _, view = js(base, f"{may}/trang_thai")
        reply = view["tin"][1]
        check("tin_thoai_luu_dung", reply["phan"][0]["dang"] == "am_thanh" and reply["phan"][0].get("nguon") == "ghi_am",
              reply["phan"][0])
        check("trich_dan_dung_ban_da_sua", reply["tra_loi"]["ban"] == 1 and reply["tra_loi"]["trang_thai"] == "da_sua"
              and "vcb-xacthuc" in reply["tra_loi"]["noi_dung"], reply["tra_loi"])
        _, mine = js(base, f"{may}/trang_thai")
        check("bien_nhan_ban_cu_sau_sua", mine["tin"][0]["bien_nhan"].get("ban_cu", {}).get("muc") == "doc",
              mine["tin"][0]["bien_nhan"])
        js(base, f"{may}/thu_hoi", {"ma_yeu_cau": "t1", "tin": "m1"})
        lab.tick_now(sid, 2)
        _, view = js(base, f"{but}/trang_thai")
        gone = view["tin"][1]["tra_loi"]
        check("trich_dan_khi_nguon_thu_hoi", gone["trang_thai"] == "thu_hoi" and not gone.get("noi_dung"), gone)
        status, r = js(base, f"{but}/gui", {"ma_yeu_cau": "g3", "noi_dung": "Còn không?", "tra_loi": item})
        check("tra_loi_tin_thu_hoi_409", status == 409 and r.get("loi") == "tin_goc_da_thu_hoi", [status, r])
        status, r = js(base, f"{but}/gui", {"ma_yeu_cau": "g4", "noi_dung": "",
                                           "tep": [{"ten": f"f{i}.csv", "base64": b64("danh-sach-mau-ve.csv")} for i in range(11)]})
        check("qua_10_tep_bi_tu_choi", status == 400 and r.get("loi") == "qua_nhieu_tep", [status, r])
        lab.tick_now(sid, 2)

        # ---- V1 chỉ thấy chữ người viết; phát lại; xuất nền tảng rồi phát lại bằng dòng lệnh ----
        _, stream = js(base, f"/api/inspect/{sid}/luong")
        dumped = json.dumps(stream, ensure_ascii=False)
        check("v1_khong_thay_tep_bien_nhan_tra_loi", not any(w in dumped for w in ("hoa-don-hu-cau", "bien_nhan", "tra_loi", "ghi_am")))
        _, replay = js(base, f"/api/inspect/{sid}/phat_lai", {"he": "v1"})
        check("phat_lai_tuong_duong", replay["tuong_duong"]["khop"] is True and all(replay["nen_tang"].values()), replay["nen_tang"])
        status, raw, _ = call(base, f"/api/inspect/{sid}/nen_tang")
        exported = Path(folder, "nen-tang.json")
        exported.write_bytes(raw)
        check("xuat_dinh_dang_2", json.loads(raw)["schema"] == "lab-messaging/2")
        cli = subprocess.run([sys.executable, "-m", "simulator.messaging.replay", str(exported)], capture_output=True, text=True)
        check("phat_lai_dong_lenh", cli.returncode == 0, json.loads(cli.stdout) if cli.stdout else cli.stderr[-400:])

        # ---- phiên cũ và phiên đợt 1 trong cùng kho ----
        old = {}
        for fmt in ("safeguard-stream/1", "lab-messaging/1"):
            _, c = js(base, "/api/phien", {"nguoi": PEOPLE, "he": "v1", "dinh_dang": fmt})
            a = "/api" + c["cua_so"]["A"]
            js(base, f"{a}/gui", {"ma_yeu_cau": "x1", "noi_dung": "Chào, thử phiên " + fmt})
            lab.tick_now(c["id"], 2)
            status_reply, r_reply = js(base, f"{a}/gui", {"ma_yeu_cau": "x2", "noi_dung": "Trả lời", "tra_loi": {"tin": "m1", "ban": 1}})
            status_rcpt, r_rcpt = js(base, f"{a}/bien_nhan", {"muc": [{"tin": "m1", "ban": 1, "muc": "nhan"}], "tab": "t", "hien_thi": "visible"})
            _, rp = js(base, f"/api/inspect/{c['id']}/phat_lai", {"he": "v1"})
            old[fmt] = {"id": c["id"], "phat_lai_khop": rp["tuong_duong"]["khop"], "tra_loi": [status_reply, r_reply.get("loi")],
                        "bien_nhan": [status_rcpt, r_rcpt.get("loi")]}
            check(f"phien_{fmt}_van_chay", rp["tuong_duong"]["khop"] is True and status_reply >= 400 and status_rcpt >= 400, old[fmt])
        out["phien_cu"] = old
        httpd.shutdown()
        httpd.server_close()
        lab.close()

        # ---- đóng/mở lại SQLite ----
        store = Store(path)
        for one in [sid] + [v["id"] for v in old.values()]:
            restored = Session(store, one).restore
            check(f"mo_lai_{one}", restored.get("khop") is True and restored.get("chieu_khop", True) is True,
                  {k: restored.get(k) for k in ("khop", "chieu_khop")})
        store.close()
    out["kiem"] = CHECKS
    out["dat"] = f"{sum(c['dat'] for c in CHECKS)}/{len(CHECKS)}"
    text = json.dumps(out, ensure_ascii=False, indent=1)
    print(text)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    return 0 if all(c["dat"] for c in CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
