"""Compare the four Inspector URL layers against the received V1 version before and after a tick."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from simulator.lab.server import inspect_state
from simulator.lab.session import FORMAT2, Session, Store


def sample(session):
    state = inspect_state(session, 0)
    link = next(x for x in state["bon_lop"]["m1"]["khac"] if x["loai"] == "lien_ket")
    delivered = [r["dau_vao"] for r in state["dong"] if (r.get("dau_vao") or {}).get("tin") == "m1"]
    latest = delivered[-1]
    return {"lien_ket": link["ton_tai"], "thuc_nhan": link["thuc_nhan"], "xu_ly": link["xu_ly"],
            "dau_vao_cuoi": latest, "so_luot_chua_URL_moi": sum("moi.invalid" in e.get("noi_dung", "") for e in delivered)}


store = Store(":memory:")
try:
    session = Session.create(store, people=[{"ten": "Lan", "bao_ve": True}, {"ten": "Minh"}], dinh_dang=FORMAT2)
    session.send("A", "Chưa có đường dẫn", "gui")
    session.tick()
    session.edit("A", "m1", "Lịch mới https://moi.invalid/", "sua")
    before = sample(session)
    session.tick()
    print(json.dumps({"truoc_nhip": before, "sau_nhip": sample(session)}, indent=2, ensure_ascii=False))
finally:
    store.close()
