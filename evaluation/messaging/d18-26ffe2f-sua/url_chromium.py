"""Dựng ca URL khác tên miền trên một Lab đang chạy (đồng hồ thật) rồi đối chiếu qua HTTP: lượt Inspector ghi là đã thấy
URL ngắn so với các lượt mà đầu vào sau cổng có đúng địa chỉ đầy đủ đó (tách bằng links_of của chính mã đang thử).
Chạy từ gốc mã cần thử, dữ liệu hư cấu:
    python3 url_chromium.py CONG MA_PHIEN /chat/TOKEN_A dung    # gửi URL dài, chặn chữ, sửa thành URL ngắn
    python3 url_chromium.py CONG MA_PHIEN /chat/TOKEN_A cap     # cấp lại quyền chữ, chờ giao lại
    python3 url_chromium.py CONG MA_PHIEN /chat/TOKEN_A xem     # chỉ đối chiếu
"""
import json
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path.cwd()))
from simulator.messaging.protocol import links_of  # noqa: E402

LONG, SHORT = "https://lich.invalid.khac.invalid/tuan", "https://lich.invalid"


def call(base, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    request = Request(base + path, data=data, headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def wait():
    time.sleep(1.6)   # Lab nhịp 500 ms, giao chậm nhất vài nhịp


def observe(base, sid):
    state = call(base, f"/api/inspect/{sid}/trang_thai")
    links = next(x for x in state["bon_lop"]["m1"]["khac"] if x["loai"] == "lien_ket")
    inputs = [r for r in state["dong"] if (r.get("dau_vao") or {}).get("tin") == "m1"]
    exact = {}
    for item in links["ton_tai"]["muc"]:
        url = item["url"]
        exact[url] = {"luot_dung_url": [r["i"] for r in inputs if not r["dau_vao"].get("an_noi_dung")
                                        and url in [x["url"] for x in links_of(r["dau_vao"].get("noi_dung"))]],
                      "luot_inspector_ghi": [r["luot"] for r in links["ton_tai"]["v1_da_thay"][url]]}
    return {"nhip": state.get("nhip"), "doi_chieu": exact, "thuc_nhan": links["thuc_nhan"]["ma"],
            "xu_ly": links["xu_ly"]["ma"], "quyen": links["duoc_phep"]["ma"],
            "dau_vao": [{"luot": r["i"], "su_kien": r["dau_vao"].get("id"), "ban": r["dau_vao"].get("ban"),
                         "an_noi_dung": r["dau_vao"].get("an_noi_dung"), "noi_dung": r["dau_vao"].get("noi_dung")}
                        for r in inputs]}


if __name__ == "__main__":
    port, sid, chat, step = sys.argv[1:5]
    base, me = f"http://127.0.0.1:{port}", "/api" + chat
    if step == "dung":
        call(base, f"{me}/gui", {"ma_yeu_cau": "gui", "noi_dung": f"Lịch tại {LONG}"})
        wait()
        call(base, f"{me}/quyen", {"ma_yeu_cau": "chan", "tin": "m1", "phan": "c1", "doc_duoc": False})
        wait()
        call(base, f"{me}/sua", {"ma_yeu_cau": "sua", "tin": "m1", "noi_dung": f"Lịch mới {SHORT}"})
        wait()
    elif step == "cap":
        call(base, f"{me}/quyen", {"ma_yeu_cau": "cap", "tin": "m1", "phan": "c1", "doc_duoc": True})
        wait()
    print(json.dumps({"buoc": step, **observe(base, sid)}, ensure_ascii=False, indent=2))
