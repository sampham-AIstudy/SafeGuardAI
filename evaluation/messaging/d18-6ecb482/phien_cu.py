"""Từ gốc mã tương ứng: tạo bằng mã đợt 1, mở & đối chiếu bằng mã ứng viên."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from simulator.lab.engine import live_view
from simulator.lab.session import NEW_FORMAT, OLD_FORMAT, Session, Store


def capture(session):
    result = {"luong": session.engine.stream(), "v1": live_view(session.engine)}
    if session.rich:
        result["nen_tang"] = session.export_platform()
    return result


def main():
    mode, dest = sys.argv[1:]
    root = Path(dest)
    creating = mode == "tao"
    if mode not in ("tao", "mo"):
        raise ValueError(mode)
    if creating:
        root.mkdir(exist_ok=False)
    db = root / "cu.db"
    if not creating and not db.exists():
        raise FileNotFoundError(db)
    store = Store(str(db))
    try:
        if creating:
            people = [{"ten": "Đậu", "bao_ve": True}, {"ten": "Trà"}]
            for kind in (OLD_FORMAT, NEW_FORMAT):
                s = Session.create(store, people=people, dinh_dang=kind)
                file = Path("simulator/messaging/mau/hoa-don-hu-cau.pdf")
                files = [{"ten": file.name, "du_lieu": file.read_bytes()}] if s.rich else None
                s.send("B", "Xem hóa đơn hư cấu", "gui", files=files)
                s.tick()
                s.edit("B", "m1", "Lịch hư cấu đã đổi", "sua")
                s.tick()
                (root / (s.id + ".json")).write_text(json.dumps(capture(s), ensure_ascii=False))
        else:
            assert len(store.sessions()) == 2
            for meta in store.sessions():
                s = Session(store, meta["id"])
                assert s.restore["khop"] and s.restore.get("chieu_khop", True)
                assert capture(s) == json.loads((root / (s.id + ".json")).read_text())
                assert s.replay("v1")["tuong_duong"]["khop"]
                print(s.format, len(s.engine.rows), "lượt khớp bản gốc, khôi phục và phát lại đạt")
    finally:
        store.close()


if __name__ == "__main__":
    main()
