"""Repeat the exact operation by Mây in a manually controlled fictional session."""
import json
import sqlite3
import sys
import urllib.request

base, db, sid = sys.argv[1:]
assert base.startswith('http://127.0.0.1:')
with sqlite3.connect(f"file:{db}?mode=ro", uri=True) as con:
    rid = con.execute("SELECT ma_yeu_cau FROM thao_tac WHERE phien=? AND nguoi='A' AND loai='chuyen_tiep' ORDER BY so LIMIT 1", (sid,)).fetchone()[0]
url = base + "/api/inspect/" + sid + "/trang_thai"


def state():
    with urllib.request.urlopen(url) as r:
        return json.load(r)


before = state()
target = base + "/api" + before["phien"]["cua_so"]["A"] + "/chuyen_tiep"
body = {"ma_yeu_cau": rid, "tin": "m1", "den": "hoi-thoai-2", "phan": ["c1", "f1"],
        "quyen": {"c1": False, "f1": True}, "ban": 1}
req = urllib.request.Request(target, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req) as response:
    result = json.load(response)
after = state()
assert result["trung_yeu_cau"] and result["tin"] == "m2"
assert before["thao_tac"] == after["thao_tac"] and before["tin"] == after["tin"]
print(json.dumps({"tra_ve": result, "so_tin_truoc_va_sau": [len(d["tin"]) for d in (before, after)],
                  "so_thao_tac_truoc_va_sau": [len(d["thao_tac"]) for d in (before, after)]},ensure_ascii=False))
