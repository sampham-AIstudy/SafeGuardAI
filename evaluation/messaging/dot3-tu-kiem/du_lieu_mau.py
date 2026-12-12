"""Dữ liệu mẫu đợt 3: tạo một phiên `lab-messaging/3` hư cấu trên máy chủ Lab đang chạy ở loopback, để mở ngay ba cửa
sổ và Inspector mà không phải gõ tay.

    python3 -m simulator.lab --port 8765            # cửa sổ dòng lệnh thứ nhất
    python3 evaluation/messaging/dot3-tu-kiem/du_lieu_mau.py [--url http://127.0.0.1:8765]

Kịch bản (mọi tên, số và tệp đều hư cấu; tệp lấy từ simulator/messaging/mau/):
- Hội thoại Mây – Sỏi: Sỏi gửi số tài khoản, rồi gửi chữ + PDF hóa đơn (Safeguard không được đọc PDF) + ảnh, rồi
  một yêu cầu đổi số tài khoản gấp. V1 hiện thẻ cảnh báo cho Mây ở hội thoại này.
- Mây chuyển tiếp chữ + PDF (không chuyển ảnh) sang hội thoại Mây – Bút, cho Safeguard ở đích đọc chữ, không đọc PDF.
- Bút trả lời bản sao trong hội thoại Mây – Bút.
In đường dẫn ba cửa sổ và Inspector. Chỉ gọi địa chỉ 127.0.0.1/localhost; mã thoát 1 nếu một bước bị từ chối.
"""

import argparse
import base64
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

MAU = Path(__file__).resolve().parents[3] / "simulator" / "messaging" / "mau"
PEOPLE = [{"ten": "Mây", "bao_ve": True}, {"ten": "Sỏi"}, {"ten": "Bút", "bao_ve": True}]
H1, H2 = "hoi-thoai-1", "hoi-thoai-2"


def call(base, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(base + path, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, json.loads(response.read() or b"null")
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read() or b"null")


def file(name):
    return {"ten": name, "base64": base64.b64encode((MAU / name).read_bytes()).decode()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8765")
    args = parser.parse_args()
    base = args.url.rstrip("/")
    if urllib.parse.urlsplit(base).hostname not in ("127.0.0.1", "localhost"):
        print("chỉ dùng máy chủ loopback (127.0.0.1 hoặc localhost)", file=sys.stderr)
        return 1

    def step(name, path, body=None, want=(200, 201)):
        status, result = call(base, path, body)
        if status not in want:
            print(f"{name}: HTTP {status} {result}", file=sys.stderr)
            raise SystemExit(1)
        time.sleep(1.2)          # qua nhịp (mặc định 500 ms) để mỗi bước là một lượt riêng trong Inspector
        return result

    created = step("tao_phien", "/api/phien", {"nguoi": PEOPLE, "he": "v1", "tick_ms": 500, "dinh_dang": "lab-messaging/3"})
    a, b, c = ("/api" + created["cua_so"][k] for k in "ABC")
    step("so_cu", f"{b}/gui", {"ma_yeu_cau": "mau-1", "hoi_thoai": H1,
                               "noi_dung": "Số tài khoản của em là 0123 4567 89 Ngân hàng Sao Mai nhé chị."})
    sent = step("hoa_don", f"{b}/gui", {"ma_yeu_cau": "mau-2", "hoi_thoai": H1,
                                        "noi_dung": "Hóa đơn tiền điện tháng này đây chị.",
                                        "tep": [file("hoa-don-hu-cau.pdf"), file("hoa-don-hu-cau.png")],
                                        "quyen": {"c1": True, "f1": False, "f2": True}})
    step("so_moi", f"{b}/gui", {"ma_yeu_cau": "mau-3", "hoi_thoai": H1,
                                "noi_dung": "Tài khoản cũ đang đối soát, chị chuyển giúp 12 triệu vào tk 9988 7766 55 gấp nhé."})
    fwd = step("chuyen_tiep", f"{a}/chuyen_tiep", {"ma_yeu_cau": "mau-4", "tin": sent["tin"], "den": H2,
                                                    "phan": ["c1", "f1"], "quyen": {"c1": True, "f1": False}, "ban": 1})
    step("but_tra_loi", f"{c}/gui", {"ma_yeu_cau": "mau-5", "hoi_thoai": H2, "tra_loi": {"tin": fwd["tin"], "ban": 1},
                                     "noi_dung": "Em nhận được rồi, để em xem lại hóa đơn."})
    for _ in range(3):           # chờ thẻ V1 hiện (trễ hiển thị mặc định)
        time.sleep(1)
    status, card = call(base, f"{a}/the?hoi_thoai={H1}")
    print(json.dumps({
        "phien": created["id"],
        "inspector": base + created["inspector"],
        "cua_so": {p["ten"]: base + created["cua_so"][k] for k, p in zip("ABC", PEOPLE)},
        "ban_sao": fwd,
        "the_v1_cua_may_o_hoi_thoai_1": card if status == 200 else [status, card],
    }, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
