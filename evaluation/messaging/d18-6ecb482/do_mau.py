"""Đo một mẫu cố định trong tiến trình Python, dùng SQLite tạm và đồng hồ thực."""
import json
from pathlib import Path
import sys
import tempfile
import time

sys.path.insert(0, str(Path.cwd()))
from simulator.lab.session import FORMAT2, Session, Store


def timed(action):
    start = time.perf_counter_ns()
    result = action()
    return result, round((time.perf_counter_ns() - start) / 1e6, 3)


def main():
    names = ["clip-hu-cau.mp4", "tin-thoai-hu-cau.wav", "bien-ban-hu-cau.docx", "clip-hu-cau.avi"]
    files = [{"ten": n, "du_lieu": (Path("simulator/messaging/mau") / n).read_bytes()} for n in names]
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "mau.db"
        store = Store(str(path))
        try:
            people = [{"ten": "Trà", "bao_ve": True}, {"ten": "Đậu"}]
            session = Session.create(store, people=people, dinh_dang=FORMAT2)
            _, send_ms = timed(lambda: session.send("B", "Tệp cho Lan", "gui", files=files))
            session.tick()
            sid = session.id
        finally:
            store.close()
        size = path.stat().st_size
        store = Store(str(path))
        try:
            restored, open_ms = timed(lambda: Session(store, sid))
            assert restored.restore["khop"] and restored.restore["tep"]["khop"]
            replay, replay_ms = timed(lambda: restored.replay("v1"))
            assert replay["tuong_duong"]["khop"]
        finally:
            store.close()
    print(json.dumps({"tong_byte_tep": sum(len(f["du_lieu"]) for f in files), "byte_sqlite_truoc_phat_lai": size,
                      "gui_ms": send_ms, "dung_lai_phien_ms": open_ms, "phat_lai_va_luu_ms": replay_ms}))


if __name__ == "__main__":
    main()
