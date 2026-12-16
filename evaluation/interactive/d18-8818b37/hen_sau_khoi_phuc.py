"""Reproduce clock drift after restore using PYTHONPATH to select the Lab build."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from simulator.lab.session import Session, Store


def run(reopen):
    with TemporaryDirectory() as folder, patch("time.time_ns") as clock:
        clock.return_value = 1_000_000_000
        path = str(Path(folder) / "phien.sqlite3")
        store = Store(path)
        people = [{"ten": "Bút", "bao_ve": True}, {"ten": "Mây", "bao_ve": True}]
        session = Session.create(store, people=people)
        session.tick()
        session.send("B", "Sổ câu lạc bộ ghi tài khoản 4141 9090 cho buổi vẽ.", "tin1")
        session.tick()
        session.outage(True, "tam-loi")
        session.send("B", "Tài khoản cũ đang đối soát, chuyển giúp 12 triệu vào tk 2929 5858 gấp nhé.", "tin2")
        session.tick()
        clock.return_value = 101_000_000_000
        if reopen:
            sid = session.id
            store.close()
            store = Store(path)
            session = Session(store, sid)
        session.outage(False, "het-loi")
        session.tick()
        session.tick()
        sends = [s for r in session.engine.rows for s in r["gui"]]
        assert [s["nen_tang"]["chap_nhan"] for s in sends] == [False, True]
        assert [s["goc"]["lan_gui"] for s in sends] == [1, 2]
        assert sends[0]["goc"]["su_kien"] == sends[1]["goc"]["su_kien"]
        assert session.engine.screen_entry("A")["the"] is not None
        a, b = (session.engine.stamps[i]["giao"] for i in (0, 1))
        store.close()
        return a, b


if __name__ == "__main__":
    normal, restored = run(False), run(True)
    print("Mốc giao gốc (ns), hai lần gửi cùng sự kiện")
    print("Chạy liên tục:", normal)
    print("Đóng/mở SQLite giữa hai lần gửi:", restored)
    if restored != normal:
        raise SystemExit("Mismatch: retry uses reconstruction time instead of original delivery time.")
