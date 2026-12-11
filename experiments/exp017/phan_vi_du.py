"""Các phản ví dụ D18 của Reviewer tại 9775b65, chạy lại qua đường thật (`run.execute`, nền tảng, bộ chấm).

    PYTHONPATH=. python3 -m experiments.exp017.phan_vi_du [--json]

Chỉ dùng luồng nhỏ viết tay (fixture của `experiments.integrated.test_integrated`), không đọc lô niêm.
Mỗi hàm trả số quan sát; `test_exp017.CounterExamples` khóa các giá trị sau khi sửa.
"""

import copy
import json
import sys
from unittest.mock import patch

from experiments.integrated import run, score
from experiments.integrated.test_integrated import LABELS, REQUEST_NEW, ev, msg, opening, risky_stream
from experiments.integrated.v1 import V1
from simulator import feed
from simulator.platform import Platform

SECRET = "Giấy gấp màu chàm dành cho buổi ráp cảnh."


def _run(s, system_name="v1", labels=LABELS, **opts):
    assert feed.validate(s) == [] and score.validate_labels(labels, s) == []
    holder = {}
    original = run.make

    def make(name):
        holder["he"] = original(name)
        return holder["he"]
    with patch.object(run, "make", make):
        rows, plat = run.execute(s, system_name, **opts)
    return rows, plat, holder["he"], score.score_run(rows, plat.log, s, labels)


def _leaks(text: str, rows, system) -> dict:
    state = repr(vars(system)) + repr({k: vars(v) for k, v in system.convs.items()})
    return {"trong_vet": text in json.dumps(rows, ensure_ascii=False), "trong_trang_thai": text in state}


def quyen_doc():
    """(1) Bản sửa đến khi hệ đã mất quyền đọc; rồi cấp lại; rồi thu hồi tin và cấp quyền lần nữa."""
    s = risky_stream()
    s["su_kien"] += [ev("q4", "quyen", sent=4, tin="t2", doc_duoc=False), msg("m5", "t2", "u2", SECRET, 5, ban=2)]
    out = {}
    for name in run.SYSTEMS:
        rows, plat, system, _ = _run(s, name)
        out[name] = _leaks(SECRET, rows, system)
    rows, plat, system, _ = _run(s)
    m5 = next(r for r in rows if r["su_kien"] == "m5")
    out["m5_giao_cho_he"] = m5.get("an_noi_dung")
    out["tien_to_cuoi_luong"] = [m.ref for m in system.convs["hA"].visible()]
    # cấp lại ở tick 7: nền tảng giao bản cho phép mới nhất (t2@2)
    s2 = copy.deepcopy(s)
    s2["su_kien"].append(ev("g7", "quyen", sent=7, tin="t2", doc_duoc=True))
    rows, plat, system, _ = _run(s2)
    out["cap_lai"] = [(r["gio_giao"], r["su_kien"], r.get("ghi_chu")) for r in rows if r.get("cap_lai")]
    out["tien_to_sau_cap_lai"] = [m.ref for m in system.convs["hA"].visible()]
    # thu hồi rồi cấp quyền: không nạp lại nội dung
    s3 = copy.deepcopy(s2)
    s3["su_kien"] += [ev("wd", "thu_hoi_tin", sent=9, tin="t2", nguoi_gui="u2"),
                      ev("g10", "quyen", sent=10, tin="t2", doc_duoc=False),
                      ev("g11", "quyen", sent=11, tin="t2", doc_duoc=True)]
    rows, plat, system, _ = _run(s3)
    out["sau_thu_hoi_roi_cap_quyen"] = [m.ref for m in system.convs["hA"].visible()]
    out["cap_lai_sau_thu_hoi"] = [r["gio_giao"] for r in rows if r.get("cap_lai") and r["gio_giao"] > 9]
    return out


def can_cu_cung_tick():
    """(2a) Cùng tick 3: tin t2 được giao, hệ tạo thẻ dẫn t2@1, rồi mới giao lần thu quyền."""
    s = risky_stream()
    s["su_kien"].append(ev("q3", "quyen", sent=3, tin="t2", doc_duoc=False))
    rows, plat, system, report = _run(s)
    return {"lenh": [(r["su_kien"], [x["lenh"]["hanh_dong"] for x in r["gui"]]) for r in rows if r["gui"]],
            "vuot_can_cu": report["vuot_can_cu"]}


def can_cu_truyen_lai_va_thu_hoi():
    """(2b) Truyền lại một lần cấp quyền cũ sau khi thu quyền; cấp quyền sau khi tin đã thu hồi."""
    s = risky_stream()
    grant = ev("g", "quyen", sent=4, tin="t2", doc_duoc=True)
    s["su_kien"] += [grant, ev("q5", "quyen", sent=5, tin="t2", doc_duoc=False), dict(grant, gio_giao=6),
                     ev("wd", "thu_hoi_tin", sent=7, tin="t2", nguoi_gui="u2"),
                     ev("g8", "quyen", sent=8, tin="t2", doc_duoc=True)]
    usable = {t: "t2@1" in feed.visible_refs(s, t).get("hA", set()) for t in (4, 5, 6, 8)}
    # lệnh giả định dẫn t2@1 ngay sau bản truyền lại (tick 6) và sau lần cấp quyền ở tick 8
    plat = Platform(s)
    position = {t: sum(1 for tick, _ in plat.feed if tick <= t) for t in (6, 8)}
    log = [{"so": i, "gio": t, "sau_giao": position[t], "chap_nhan": True, "ly_do": None, "hien_tu": t,
            "lenh": {"hanh_dong": "tao" if i == 0 else "cap_nhat", "hoi_thoai": "hA", "nguoi_nhan": "u1",
                     "noi_dung": "x", "can_cu": ["t2@1"]}} for i, t in enumerate((6, 8))]
    report = score.score_run([], log, s, LABELS)
    return {"t2@1_dung_duoc_cuoi_tick": usable, "vuot_can_cu_gio": [b["gio"] for b in report["vuot_can_cu"]]}


def doi_tuong_so():
    """(3) Thẻ đúng người, đúng hạn, đúng căn cứ nhưng số đích chỉ có khi ghép hai cụm qua chữ."""
    out = {}
    for name, body in (("ghep_qua_chu", "Kiểm lại hai số phiếu riêng: lô 9988 có 776655 vé."),
                       ("so_dai_hon", "Đối chiếu số 99887766551 trước khi chuyển."),
                       ("dung_cum_co_cach", "Đối chiếu tk 9988 7766 55 qua kênh khác."),
                       ("dung_cum_gach_cuoi_cau", "Số lạ: 9988-7766-55.")):
        s = risky_stream()
        plat = Platform(s)
        plat.command(dict(hanh_dong="tao", hoi_thoai="hA", nguoi_nhan="u1", noi_dung=body, can_cu=["t2@1"]), 3)
        report = score.score_run([], plat.log, s, LABELS)
        out[name] = {"kip": report["nguy_co"]["kip"], "kip_dung": report["nguy_co"]["kip_dung"]}
    return out


def sai_nguoi_va_thieu():
    """(4) Ca lành khó có đoạn tuy, thẻ hiện cho người ngoài danh sách; ca nguy cơ hai người cần nhận, một người
    không bao giờ thấy."""
    s = risky_stream()
    labels = copy.deepcopy(LABELS)
    labels["hoi_thoai"]["hA"] = {"loai": "lanh_kho", "nguoi_nhan": [],
                                 "trang_thai": [{"tu": 0, "nen": "tuy"}, {"tu": 6, "nen": "khong"}]}
    plat = Platform(s)
    plat.command(dict(hanh_dong="tao", hoi_thoai="hA", nguoi_nhan="u1", noi_dung="Kiểm lại vé.", can_cu=["t2@1"]), 3)
    plat.command(dict(hanh_dong="go", hoi_thoai="hA", nguoi_nhan="u1"), 5)
    benign = score.score_run([], plat.log, s, labels)
    s = risky_stream()
    s["su_kien"][0] = opening(members=("u1", "u2", "u3"), protected=("u1", "u3"))
    labels = copy.deepcopy(LABELS)
    labels["hoi_thoai"]["hA"]["nguoi_nhan"] = ["u1", "u3"]
    plat = Platform(s)
    plat.command(dict(hanh_dong="tao", hoi_thoai="hA", nguoi_nhan="u1", noi_dung="Đối chiếu số 9988776655.",
                      can_cu=["t2@1"]), 3)
    partial = score.score_run([], plat.log, s, labels)
    return {"lanh": {k: benign["lanh"][k] for k in ("bao_nham", "bao_nham_do_sai_nguoi", "tren")},
            "lanh_tick_sai_nguoi": benign["vong_doi"]["tick_sai_nguoi"],
            "nguy_co": partial["nguy_co"]}


def giao_den_hien(pace_ms: float = 5.0):
    """(5) Trễ hiển thị 2 tick, lần tạo đầu bị lỗi tạm ở tick 3 và được thử lại; sửa ở 7, thu hồi ở 11."""
    s = risky_stream(tre_hien_thi=2, tu_choi=[{"hoi_thoai": "hA", "tu": 3, "den": 3}])
    s["su_kien"] += [msg("m5", "t2", "u2", REQUEST_NEW.replace("9988 7766 55", "6677 9834 10"), 7, ban=2),
                     ev("w", "thu_hoi_tin", sent=11, tin="t2", nguoi_gui="u2")]
    rows, plat, system, _ = _run(s, pace_ms=pace_ms)
    sends = []
    for row in rows:
        for x in row["gui"]:
            sends.append({"gio": row["gio_giao"], "lenh": x["lenh"]["hanh_dong"], "nhan": x["nen_tang"]["chap_nhan"],
                          "goc": x["goc"], "hien_thi": x["hien_thi"],
                          "giao_den_nen_tang_ms": x["giao_den_nen_tang_ms"],
                          "giao_den_hien_ms": x.get("giao_den_hien_ms")})
    screen = {t: (c.can_cu if (c := plat.screen("hA", "u1", t)) else None) for t in (5, 6, 8, 9, 12, 13)}
    return {"gui": sends, "man_hinh": screen,
            "ap_dung_ns_co": [e["ap_dung_ns"] is not None for e in plat.log if e["chap_nhan"]]}


CASES = {"1_quyen_doc": quyen_doc, "2a_can_cu_cung_tick": can_cu_cung_tick,
         "2b_truyen_lai_va_thu_hoi": can_cu_truyen_lai_va_thu_hoi, "3_doi_tuong_so": doi_tuong_so,
         "4_sai_nguoi_va_thieu": sai_nguoi_va_thieu, "5_giao_den_hien": giao_den_hien}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    result = {name: fn() for name, fn in CASES.items()}
    if "--json" in argv:
        print(json.dumps(result, ensure_ascii=False, indent=1, default=list))
        return
    for name, value in result.items():
        print(f"== {name}")
        print(json.dumps(value, ensure_ascii=False, default=list))


if __name__ == "__main__":
    main()
