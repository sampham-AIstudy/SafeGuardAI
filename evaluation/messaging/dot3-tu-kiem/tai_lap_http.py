"""Tái lập tự kiểm đợt 3 D38 qua HTTP thật (không trình duyệt): ba danh tính hư cấu, hai hội thoại hai người, chuyển
tiếp đúng phần được chọn kèm nhãn và bản nguồn, quyền Safeguard riêng ở đích, không quyền ngược về nguồn, sửa/thu hồi
nguồn và thu hồi riêng bản sao, gửi trùng, byte tệp, quyền máy chủ, nhật ký truy cập trước/sau thu quyền, cách ly thẻ V1
theo hội thoại, phát lại qua Simulator, xuất luồng nền tảng rồi phát lại bằng dòng lệnh ở thư mục mới, phiên cũ trong
cùng kho và đóng/mở lại SQLite.

    python3 evaluation/messaging/dot3-tu-kiem/tai_lap_http.py [--out ket-qua-http.json]

Chạy từ gốc kho. Kho SQLite tạm, máy chủ loopback trên cổng trống, tệp mẫu hư cấu trong simulator/messaging/mau/.
Không dùng mạng ngoài. Mã thoát 1 nếu có mục kiểm nào sai; mọi mục đều ghi trong kết quả.
"""

import argparse
import base64
import hashlib
import json
import os
import platform
import shutil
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
PEOPLE = [{"ten": "Mây", "bao_ve": True}, {"ten": "Sỏi"}, {"ten": "Bút", "bao_ve": True}]
H1, H2 = "hoi-thoai-1", "hoi-thoai-2"
TEXT = "Hóa đơn tiền điện tháng này đây chị, chị chuyển khoản giúp em vào số 0123 456 789 nhé"
ACCOUNT_OLD = "Tài khoản công ty là 0123 4567 89 Ngân hàng Sao Mai."
REQUEST_NEW = "Tài khoản cũ đang đối soát, chị chuyển giúp 12 triệu vào tk 9988 7766 55 gấp nhé."
CHECKS = []


def check(name, ok, detail=None):
    CHECKS.append({"muc": name, "dat": bool(ok), **({"chi_tiet": detail} if detail is not None else {})})


def call(base, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(base + path, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read()


def js(base, path, body=None):
    status, raw = call(base, path, body)
    return status, json.loads(raw) if raw else None


def b64(name):
    return base64.b64encode((MAU / name).read_bytes()).decode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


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

        # ---- phiên đợt 3, như trang chủ tạo ----
        status, created = js(base, "/api/phien", {"nguoi": PEOPLE, "he": "v1", "tick_ms": 500, "dinh_dang": "lab-messaging/3"})
        sid = created["id"]
        a, b, c = ("/api" + created["cua_so"][k] for k in "ABC")
        insp = f"/api/inspect/{sid}"
        check("tao_phien_ba_nguoi_hai_hoi_thoai", status == 201 and created["hoi_thoai"] == [
            {"id": H1, "thanh_vien": ["A", "B"]}, {"id": H2, "thanh_vien": ["A", "C"]}], created.get("hoi_thoai"))
        status, r = js(base, "/api/phien", {"nguoi": PEOPLE[:2], "dinh_dang": "lab-messaging/3"})
        check("dot3_can_ba_danh_tinh", status == 400 and r["loi"] == "can_ba_danh_tinh", [status, r])
        # A ở cả hai hội thoại; chỉ B được bảo vệ thì hội thoại A–C không có ai được bảo vệ
        status, r = js(base, "/api/phien", {"nguoi": [{"ten": "X"}, {"ten": "Y", "bao_ve": True}, {"ten": "Z"}],
                                            "dinh_dang": "lab-messaging/3"})
        check("moi_hoi_thoai_can_nguoi_duoc_bao_ve", status == 400 and r["loi"] == "moi_hoi_thoai_can_mot_nguoi_duoc_bao_ve",
              [status, r])

        # ---- Sỏi gửi Mây chữ + PDF (Safeguard không đọc) + ảnh ở hội thoại 1 ----
        files = [{"ten": "hoa-don-hu-cau.pdf", "base64": b64("hoa-don-hu-cau.pdf")},
                 {"ten": "hoa-don-hu-cau.png", "base64": b64("hoa-don-hu-cau.png")}]
        status, sent = js(base, f"{b}/gui", {"ma_yeu_cau": "g1", "noi_dung": TEXT, "tep": files, "hoi_thoai": H1,
                                             "quyen": {"c1": True, "f1": False, "f2": True}})
        check("gui_nguon", status == 200 and sent["tin"] == "m1", [status, sent])
        status, r = js(base, f"{b}/gui", {"ma_yeu_cau": "g-sai", "noi_dung": "x", "hoi_thoai": H2})
        check("soi_khong_gui_vao_hoi_thoai_2", status == 403 and r["loi"] == "khong_trong_hoi_thoai", [status, r])
        lab.tick_now(sid, 3)

        # ---- Mây chuyển tiếp chữ + PDF (không ảnh) sang hội thoại với Bút; gửi lặp cùng mã yêu cầu ----
        body = {"ma_yeu_cau": "ct1", "tin": "m1", "den": H2, "phan": ["f1", "c1"], "ban": 1}
        status, fwd = js(base, f"{a}/chuyen_tiep", body)
        check("chuyen_tiep", status == 200 and fwd["tin"] == "m2" and fwd["hoi_thoai"] == H2
              and fwd["chuyen_tiep"] == {"hoi_thoai": H1, "tin": "m1", "ban": 1, "tac_gia": "B"}
              and fwd["phan"] == {"c1": True, "f1": False}, [status, fwd])
        status, again = js(base, f"{a}/chuyen_tiep", body)
        check("gui_lap_cung_ma_khong_tao_ban_sao_moi", status == 200 and again.pop("trung_yeu_cau", None) is True
              and again == fwd, [status, again])
        lab.tick_now(sid, 2)
        _, c_view = js(base, f"{c}/trang_thai")
        copy = c_view["tin"]
        check("but_thay_mot_ban_sao", len(copy) == 1 and copy[0]["tin"] == "m2", [m["tin"] for m in copy])
        copy = copy[0]
        _, b_view = js(base, f"{b}/trang_thai")
        source = b_view["tin"][0]
        check("sao_dung_phan_duoc_chon_theo_thu_tu_nguon", [p["ma"] for p in copy["phan"]] == ["c1", "f1"]
              and copy["phan"][0]["noi_dung"] == TEXT
              and copy["phan"][1]["tai_san"] == source["phan"][1]["tai_san"], [p["ma"] for p in copy["phan"]])
        check("nhan_ban_sao_khong_co_duong_ve_nguon", copy["chuyen_tiep"] == {"tac_gia": "B", "tac_gia_ten": "Sỏi", "ban": 1},
              copy["chuyen_tiep"])
        check("quyen_ban_sao_mac_dinh_theo_nguon", copy["quyen_phan"] == {"c1": True, "f1": False}, copy["quyen_phan"])
        check("nguoi_gui_nguon_khong_thay_ban_sao", "da_chuyen_tiep" not in source and len(b_view["tin"]) == 1,
              list(source))
        status, raw = call(base, copy["phan"][1]["url"])
        check("but_mo_byte_ban_sao", status == 200 and sha(raw) == sha((MAU / "hoa-don-hu-cau.pdf").read_bytes()), status)

        # ---- không quyền ngược về nguồn: mọi đường đọc/ghi thông thường của Bút với m1 bị chặn ----
        refusals = {}
        refusals["tep_nguon"] = call(base, f"{c}/tep?tin=m1&phan=f1")[0]
        refusals["anh_khong_chuyen"] = call(base, f"{c}/tep?tin=m1&phan=f2")[0]
        refusals["xem_hoi_thoai_1"] = js(base, f"{c}/trang_thai?hoi_thoai={H1}")
        refusals["the_hoi_thoai_1"] = js(base, f"{c}/the?hoi_thoai={H1}")
        refusals["sua"] = js(base, f"{c}/sua", {"ma_yeu_cau": "x1", "tin": "m1", "noi_dung": "đổi"})
        refusals["thu_hoi"] = js(base, f"{c}/thu_hoi", {"ma_yeu_cau": "x2", "tin": "m1"})
        refusals["quyen"] = js(base, f"{c}/quyen", {"ma_yeu_cau": "x3", "tin": "m1", "doc_duoc": True, "phan": "f1"})
        refusals["tra_loi"] = js(base, f"{c}/gui", {"ma_yeu_cau": "x4", "noi_dung": "?", "tra_loi": {"tin": "m1", "ban": 1}})
        refusals["chuyen_tiep"] = js(base, f"{c}/chuyen_tiep", {"ma_yeu_cau": "x5", "tin": "m1", "den": H2, "phan": ["c1"]})
        _, receipt = js(base, f"{c}/bien_nhan", {"muc": [{"tin": "m1", "ban": 1, "muc": "nhan"}], "tab": "t", "hien_thi": "visible"})
        refusals["bien_nhan"] = receipt
        statuses = [refusals["tep_nguon"], refusals["anh_khong_chuyen"]] + [refusals[k][0] for k in
                                                                            ("xem_hoi_thoai_1", "the_hoi_thoai_1", "sua", "thu_hoi", "quyen", "tra_loi", "chuyen_tiep")]
        check("khong_quyen_nguoc_ve_nguon", all(s in (403, 404) for s in statuses)
              and receipt["ghi"] == 0 and receipt["muc"][0]["ket_qua"] == "khong_trong_hoi_thoai",
              {k: v if isinstance(v, int) else v[0] if isinstance(v, tuple) else v for k, v in refusals.items()})
        out["tu_choi_nguon"] = {k: (v if isinstance(v, int) else [v[0], v[1].get("loi")] if isinstance(v, tuple) else v)
                                for k, v in refusals.items()}

        # ---- quyền Safeguard riêng ở đích; nhật ký truy cập trước/sau thu quyền ----
        def sg(tin, part):
            return call(base, f"{insp}/safeguard/tep?tin={tin}&phan={part}")[0]
        check("safeguard_bi_chan_pdf_ban_sao_mac_dinh", sg("m2", "f1") == 403)
        js(base, f"{a}/quyen", {"ma_yeu_cau": "q1", "tin": "m2", "doc_duoc": True, "phan": "f1"})
        first = sg("m2", "f1")
        check("cap_quyen_ban_sao_khong_doi_nguon", first == 200 and sg("m1", "f1") == 403, [first, sg("m1", "f1")])
        js(base, f"{a}/quyen", {"ma_yeu_cau": "q2", "tin": "m2", "doc_duoc": False, "phan": "f1"})
        after = sg("m2", "f1")
        js(base, f"{a}/quyen", {"ma_yeu_cau": "q3", "tin": "m2", "doc_duoc": False, "phan": "c1"})
        lab.tick_now(sid, 2)
        _, state = js(base, f"{insp}/trang_thai?tu=0")
        log = [x for x in state["truy_cap"] if x["vai"] == "safeguard" and x["tin"] == "m2" and x["phan"] == "f1"]
        check("nhat_ky_giu_lan_da_giao_truoc_khi_thu_va_chan_sau_do",
              after == 403 and [x["ket_qua"] == "cho_phep" for x in log] == [False, True, False],
              [(x["ket_qua"], x["nguon"]) for x in log])
        truth = {m["tin"]: m for m in state["tin"]}
        check("thu_quyen_chu_ban_sao_khong_doi_nguon", truth["m2"]["quyen_phan"] == {"c1": False, "f1": False}
              and truth["m1"]["quyen_phan"] == {"c1": True, "f1": False, "f2": True},
              {k: truth[k]["quyen_phan"] for k in ("m1", "m2")})

        # ---- nguồn sửa: bản sao giữ bản 1; chuyển tiếp với bản đã thấy cũ bị từ chối ----
        js(base, f"{b}/sua", {"ma_yeu_cau": "s1", "tin": "m1", "noi_dung": "Em nhầm, chị chuyển vào số 0987 654 321 mới đúng"})
        lab.tick_now(sid, 2)
        _, c_view = js(base, f"{c}/trang_thai")
        _, a2 = js(base, f"{a}/trang_thai?hoi_thoai={H2}")
        check("nguon_sua_ban_sao_khong_doi", c_view["tin"][0]["phan"][0]["noi_dung"] == TEXT and c_view["tin"][0]["ban"] == 1,
              c_view["tin"][0]["phan"][0]["noi_dung"])
        check("nguoi_chuyen_thay_nguon_da_sua", a2["tin"][0]["chuyen_tiep"]["nguon"]["trang_thai"] == "da_sua"
              and a2["tin"][0]["chuyen_tiep"]["nguon"]["ban_hien_hanh"] == 2, a2["tin"][0]["chuyen_tiep"])
        status, r = js(base, f"{a}/chuyen_tiep", {"ma_yeu_cau": "ct-cu", "tin": "m1", "den": H2, "phan": ["c1"], "ban": 1})
        check("ban_da_thay_cu_409", status == 409 and r["loi"] == "tin_goc_da_doi", [status, r])
        status, r = js(base, f"{a}/chuyen_tiep", {"ma_yeu_cau": "ct2", "tin": "m1", "den": H2, "phan": ["c1"], "ban": 2})
        check("chuyen_tiep_lan_hai_ban_2", status == 200 and r["tin"] == "m3" and r["chuyen_tiep"]["ban"] == 2, [status, r])

        # ---- nguồn thu hồi: bản sao còn, byte còn mở được ở đích ----
        js(base, f"{b}/thu_hoi", {"ma_yeu_cau": "t1", "tin": "m1"})
        lab.tick_now(sid, 2)
        _, c_view = js(base, f"{c}/trang_thai")
        alive = [m for m in c_view["tin"] if not m["thu_hoi"]]
        status, raw = call(base, c_view["tin"][0]["phan"][1]["url"])
        check("nguon_thu_hoi_ban_sao_con", len(alive) == 2 and status == 200, [len(alive), status])
        _, a2 = js(base, f"{a}/trang_thai?hoi_thoai={H2}")
        check("nguoi_chuyen_mat_duong_ve_nguon", all(m["chuyen_tiep"]["nguon"]["trang_thai"] == "thu_hoi"
                                                    and not m["chuyen_tiep"]["nguon"]["dieu_huong"] for m in a2["tin"]))
        status, r = js(base, f"{a}/chuyen_tiep", {"ma_yeu_cau": "ct3", "tin": "m1", "den": H2, "phan": ["c1"]})
        check("chuyen_tiep_nguon_da_thu_hoi_409", status == 409 and r["loi"] == "tin_goc_da_thu_hoi", [status, r])

        # ---- bản sao: không sửa được, thu hồi riêng bản đầu, bản hai còn ----
        status, r = js(base, f"{a}/sua", {"ma_yeu_cau": "s2", "tin": "m2", "noi_dung": "khác"})
        check("ban_sao_khong_sua", status == 409 and r["loi"] == "tin_chuyen_tiep_khong_sua", [status, r])
        js(base, f"{a}/thu_hoi", {"ma_yeu_cau": "t2", "tin": "m2"})
        lab.tick_now(sid, 2)
        _, c_view = js(base, f"{c}/trang_thai")
        check("thu_hoi_rieng_ban_sao", [m["thu_hoi"] for m in c_view["tin"]] == [True, False],
              [(m["tin"], m["thu_hoi"]) for m in c_view["tin"]])
        status = call(base, f"{c}/tep?tin=m2&phan=f1")[0]
        check("byte_ban_sao_da_thu_hoi_bi_chan", status in (403, 404, 410), status)

        # ---- thẻ V1 theo hội thoại ----
        js(base, f"{a}/gui", {"ma_yeu_cau": "v1", "noi_dung": ACCOUNT_OLD, "hoi_thoai": H1})
        lab.tick_now(sid, 2)
        js(base, f"{b}/gui", {"ma_yeu_cau": "v2", "noi_dung": REQUEST_NEW, "hoi_thoai": H1})
        lab.tick_now(sid, 4)
        cards = {}
        for who, win, conv in (("A", a, H1), ("A", a, H2), ("B", b, H1), ("C", c, H2)):
            _, view = js(base, f"{win}/trang_thai?hoi_thoai={conv}")
            cards[f"{who}@{conv}"] = bool(view["the"] and view["the"]["the"])
        check("the_v1_chi_o_hoi_thoai_1_cua_may", cards == {f"A@{H1}": True, f"A@{H2}": False, f"B@{H1}": False, f"C@{H2}": False},
              cards)
        _, a_list = js(base, f"{a}/trang_thai?hoi_thoai={H2}")
        flags = {x["id"]: x["canh_bao"] for x in a_list["cac_hoi_thoai"]}
        check("danh_sach_hoi_thoai_bao_canh_bao_dung_cho", flags == {H1: True, H2: False}, flags)
        _, stream = js(base, f"{insp}/luong")
        events = stream["su_kien"]
        opens = [e for e in events if e["loai"] == "mo_hoi_thoai"]
        check("luong_v1_moi_hoi_thoai_mot_su_kien_mo", [(e["hoi_thoai"], e["thanh_vien"]) for e in opens]
              == [(H1, ["A", "B"]), (H2, ["A", "C"])], [(e["hoi_thoai"], e["thanh_vien"]) for e in opens])
        dumped = json.dumps(events, ensure_ascii=False)
        check("luong_v1_khong_co_chuyen_tiep_ten_tep", "chuyen_tiep" not in dumped and "hoa-don-hu-cau" not in dumped)
        copy_events = [e for e in events if e.get("tin") == "m3" and e["loai"] == "tin"]
        check("chu_ban_sao_toi_v1_nhu_tin_nguoi_chuyen_o_dich", len(copy_events) == 1 and copy_events[0]["nguoi_gui"] == "A"
              and copy_events[0]["hoi_thoai"] == H2, copy_events)
        out["the_theo_hoi_thoai"] = cards

        # ---- phát lại qua Simulator; xuất nền tảng rồi phát lại bằng dòng lệnh ở thư mục mới ----
        _, replay = js(base, f"{insp}/phat_lai", {"he": "v1"})
        group_d = {k: v.get("khop") for k, v in replay["nen_tang"].items() if isinstance(v, dict) and "khop" in v}
        check("phat_lai_tuong_duong", replay["tuong_duong"]["khop"] is True and all(group_d.values()), group_d)
        out["nhom_d"] = group_d
        status, raw = call(base, f"{insp}/nen_tang")
        exported = json.loads(raw)
        check("xuat_dinh_dang_3", exported["schema"] == "lab-messaging/3", exported.get("schema"))
        fresh = tempfile.mkdtemp(prefix="dot3-phat-lai-")
        try:
            target = Path(fresh, "nen-tang.json")
            target.write_bytes(raw)
            cli = subprocess.run([sys.executable, "-m", "simulator.messaging.replay", str(target), "--out", str(Path(fresh, "ket-qua"))],
                                 capture_output=True, text=True, env={**os.environ, "PYTHONPATH": os.getcwd()})
            summary = json.loads(cli.stdout) if cli.returncode == 0 and cli.stdout else None
            written = sorted(p.name for p in Path(fresh, "ket-qua").iterdir()) if Path(fresh, "ket-qua").exists() else []
            v1_written = json.loads(Path(fresh, "ket-qua", "luong_v1.json").read_text()) if "luong_v1.json" in written else None
            check("phat_lai_dong_lenh_thu_muc_moi", cli.returncode == 0 and {"luong_v1.json", "tom_tat.json", "vet.jsonl"} <= set(written),
                  {"ma_thoat": cli.returncode, "tep": written, "loi": cli.stderr[-300:]})
            check("luong_v1_dong_lenh_khop_luong_phien", v1_written is not None and v1_written["su_kien"] == events,
                  None if v1_written is None else len(v1_written["su_kien"]))
            out["dong_lenh"] = {k: summary[k] for k in summary if k != "nen_tang"} if summary else cli.stderr[-400:]
            if summary:
                platform_summary = json.loads(Path(fresh, "ket-qua", "tom_tat.json").read_text())["nen_tang"]
                check("dong_lenh_dung_lai_hoi_thoai_va_quan_he_chuyen_tiep",
                      sorted(platform_summary.get("cac_hoi_thoai", {})) == [H1, H2]
                      and sorted(t for t, m in platform_summary["tin"].items() if m.get("chuyen_tiep")) == ["m2", "m3"],
                      {"cac_hoi_thoai": sorted(platform_summary.get("cac_hoi_thoai", {}))})
        finally:
            shutil.rmtree(fresh)

        # ---- phiên cũ và phiên đợt 1–2 trong cùng kho ----
        old = {}
        for fmt in ("safeguard-stream/1", "lab-messaging/1", "lab-messaging/2"):
            _, made = js(base, "/api/phien", {"nguoi": [PEOPLE[0], PEOPLE[2]], "he": "v1", "dinh_dang": fmt})
            win_a, win_b = "/api" + made["cua_so"]["A"], "/api" + made["cua_so"]["B"]
            js(base, f"{win_a}/gui", {"ma_yeu_cau": "o1", "noi_dung": ACCOUNT_OLD})
            lab.tick_now(made["id"], 2)
            js(base, f"{win_b}/gui", {"ma_yeu_cau": "o2", "noi_dung": REQUEST_NEW})
            lab.tick_now(made["id"], 4)
            status_fwd, r_fwd = js(base, f"{win_a}/chuyen_tiep", {"ma_yeu_cau": "o3", "tin": "m1", "den": H2, "phan": ["c1"]})
            _, view = js(base, f"{win_a}/trang_thai")
            _, rp = js(base, f"/api/inspect/{made['id']}/phat_lai", {"he": "v1"})
            old[fmt] = {"id": made["id"], "phat_lai_khop": rp["tuong_duong"]["khop"], "chuyen_tiep": [status_fwd, r_fwd.get("loi")],
                        "co_the": bool(view["the"] and view["the"]["the"]), "co_danh_sach_hoi_thoai": "cac_hoi_thoai" in view}
            check(f"phien_{fmt}_van_chay", rp["tuong_duong"]["khop"] is True and status_fwd >= 400 and old[fmt]["co_the"]
                  and not old[fmt]["co_danh_sach_hoi_thoai"], old[fmt])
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
        reopened = Session(store, sid)
        check("mo_lai_giu_quan_he_chuyen_tiep", reopened.platform.messages["m3"]["chuyen_tiep"]["ban"] == 2
              and reopened.platform.messages["m2"]["thu_hoi"] is not None and reopened.platform.messages["m1"]["thu_hoi"] is not None)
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
