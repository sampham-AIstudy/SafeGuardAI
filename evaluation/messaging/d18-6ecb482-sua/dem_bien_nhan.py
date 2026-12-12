"""Đếm biên nhận đã ghi của một phiên trực tiếp trong SQLite (chỉ đọc): số thao tác `bien_nhan`, số bản ghi nhận/xem
theo người và tab, số tin. Dùng khi Lab đang chạy:  python3 dem_bien_nhan.py <lab.sqlite3> <mã phiên>"""
import json
import sqlite3
import sys
from collections import Counter

db, sid = sys.argv[1:3]
con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
ops = con.execute("SELECT loai, du_lieu FROM thao_tac WHERE phien=? ORDER BY so", (sid,)).fetchall()
levels, tabs, messages = Counter(), Counter(), 0
for kind, data in ops:
    events = json.loads(data).get("nen_tang", [])
    messages += sum(e["loai"] == "tin" for e in events)
    for e in events:
        if e["loai"] == "bien_nhan":
            levels[e["muc"]] += 1
            tabs[e.get("tab")] += 1
print(json.dumps({"phien": sid, "tin": messages, "thao_tac_bien_nhan": sum(k == "bien_nhan" for k, _ in ops),
                  "bien_nhan": dict(levels), "theo_tab": dict(tabs)}, ensure_ascii=False))
