"""Dùng với SQLite thử riêng, chạy tiếp ca ton_dong.py từ đầu. Mọi lần ghi đi qua HTTP."""
import json
import sqlite3
import sys
from collections import Counter
from urllib.request import Request, urlopen

mode, port, db_path, sid = sys.argv[1:]
base = "http://127.0.0.1:" + str(int(port))
with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as db:
    tokens = {role: token for token, role in json.loads(
        db.execute("SELECT cua_so FROM phien WHERE id=?", (sid,)).fetchone()[0]).items()}
    events = []
    for (body,) in db.execute("SELECT du_lieu FROM thao_tac WHERE phien=? ORDER BY so", (sid,)):
        events.extend(json.loads(body).get("nen_tang", []))


def post(role, action, data):
    url = f"{base}/api/chat/{tokens[role]}/{action}"
    req = Request(url, json.dumps(data).encode(), {"Content-Type": "application/json"})
    with urlopen(req, timeout=10) as reply:
        return json.load(reply)


if mode == "gui":
    assert sum(e["loai"] == "tin" for e in events) == 201
    for i in range(202, 404):
        assert post("A", "gui", {"noi_dung": f"Tin hư cấu {i}", "ma_yeu_cau": f"them-{i}"})["tin"] == f"m{i}"
elif mode == "lap":
    items = [{"tin": "m100", "ban": 1, "muc": "doc"}, {"tin": "m403", "ban": 1, "muc": "nhan"}]
    result = post("B", "bien_nhan", {"muc": items, "tab": "doi-chieu", "hien_thi": "visible"})
    assert result["ghi"] == 0 and all(x["ket_qua"] == "da_co" for x in result["muc"])
    print(json.dumps(result, ensure_ascii=False))
elif mode == "dem":
    receipts = [e for e in events if e["loai"] == "bien_nhan"]
    keys = [(e["tin"], e["ban"], e["nguoi"], e["muc"]) for e in receipts]
    print(json.dumps({"so_tin": sum(e["loai"] == "tin" for e in events),
                      "muc": dict(Counter(e["muc"] for e in receipts)), "trung": len(keys) - len(set(keys)),
                      "theo_tab": dict(Counter(e["tab"] for e in receipts)),
                      "da_vao_vung_nhin": [e["tin"] for e in receipts if e["muc"] == "doc"]}, ensure_ascii=False))
else:
    raise ValueError(mode)
