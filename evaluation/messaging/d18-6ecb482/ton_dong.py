"""Tạo đúng 201 tin hư cấu chưa có biên nhận khi cửa sổ người nhận đang đóng."""
import json
import sys
from urllib.request import Request, urlopen

base = "http://127.0.0.1:" + str(int(sys.argv[1]))

def post(path, data):
    req = Request(base + path, json.dumps(data).encode(), {"Content-Type": "application/json"})
    with urlopen(req, timeout=30) as res:
        return json.load(res)

s = post("/api/phien", {"nguoi": [{"ten": "Trà", "bao_ve": True}, {"ten": "Mực"}],
                        "he": "v1", "dinh_dang": "lab-messaging/2", "tick_ms": 10000})
for i in range(1, 202):
    sent = post("/api" + s["cua_so"]["A"] + "/gui", {"ma_yeu_cau": str(i), "noi_dung": f"Dòng hư cấu {i}"})
    assert sent["tin"] == f"m{i}"
print(s["id"], base + s["cua_so"]["B"], flush=True)
