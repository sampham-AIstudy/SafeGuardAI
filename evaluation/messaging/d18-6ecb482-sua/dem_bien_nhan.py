"""Count bien_nhan operations and receipts directly from read-only SQLite.
"""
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
