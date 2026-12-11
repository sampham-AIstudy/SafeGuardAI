"""Chạy từ gốc cây ứng viên. Mỗi lần dùng hai SQLite hư cấu mới trong thư mục tạm."""
import hashlib
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from simulator.lab.server import inspect_state
from simulator.lab.session import Refused, Session, Store

people = [{"ten": "Lan", "bao_ve": True}, {"ten": "Minh", "bao_ve": True}]
pdf = Path("simulator/messaging/mau/hoa-don-hu-cau.pdf").read_bytes()
sha = hashlib.sha256(pdf).hexdigest()


def send(session, request):
    result = session.send("A", "", request, files=[{"ten": "hoa-don-hu-cau.pdf", "du_lieu": pdf}])
    session.tick()
    return result["tin"]


def observe(session, tin):
    def existence():
        return inspect_state(session, 0)["bon_lop"][tin]["phan"][0]["ton_tai"]

    before = existence()
    try:
        _, data = session.fetch("B", "B", tin, "f1", "chat")
        opened = {"sha256": hashlib.sha256(data).hexdigest(), "byte": len(data)}
    except Refused as err:
        opened = {"HTTP": err.status, "ma": err.code}
    return {"tin": tin, "truoc_khi_mo": before, "mo_tu_vai_kia": opened, "sau_khi_mo": existence()}


def scenario(folder, problem):
    path = folder / (problem + ".sqlite3")
    store = Store(str(path))
    session = Session.create(store, people=people)
    sid = session.id
    first = send(session, "lan-dau")
    store.close()

    with sqlite3.connect(path) as db:
        if problem == "thieu":
            db.execute("DELETE FROM tep WHERE sha256=?", (sha,))
        else:
            db.execute("UPDATE tep SET du_lieu=? WHERE sha256=?", (b"%PDF-error", sha))

    store = Store(str(path))
    try:
        restored = Session(store, sid)
        initial = restored.byte_report()
        retry = send(restored, "gui-lai-ban-goc")
        resent = [observe(restored, tin) for tin in (first, retry)]
        fresh = Session.create(store, people=people)
        fresh_result = observe(fresh, send(fresh, "gui-trong-phien-moi"))
        stored = store.db.execute("SELECT du_lieu FROM tep WHERE sha256=?", (sha,)).fetchone()[0]
        return {"bao_khi_mo_lai": initial, "sau_gui_lai": resent, "phien_moi_cung_kho": fresh_result,
                "sha256_byte_trong_kho": hashlib.sha256(stored).hexdigest(), "so_byte_trong_kho": len(stored),
                "phat_lai_phien_cu": restored.replay("v1")["tuong_duong"]}
    finally:
        store.close()


with tempfile.TemporaryDirectory() as folder:
    result = {p: scenario(Path(folder), p) for p in ("thieu", "hong")}
print(json.dumps({"sha256_pdf_gui": sha, "so_byte_gui": len(pdf), **result}, ensure_ascii=False, indent=2))
