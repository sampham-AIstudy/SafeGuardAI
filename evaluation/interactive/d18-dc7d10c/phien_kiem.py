"""Mở giao diện Lab thật với đồng hồ nhịp điều khiển bằng phím Enter."""
from http.server import ThreadingHTTPServer
from pathlib import Path
import sys
from threading import Thread

from simulator.lab.server import Handler, Lab, inspect_state
from simulator.lab.session import Session


def checkpoints(session):
    risk = "Tài khoản cũ đang đối soát, chuyển giúp 12 triệu vào tk 2929 5858 gấp nhé."
    yield "Mở Inspector, mở tab Bút rồi đóng hẳn tab Bút."
    session.tick()
    session.send("B", "Giấy tím để bên cửa sổ.", "an", readable=False)
    session.tick()
    session.send("B", "Sổ câu lạc bộ ghi tài khoản 4141 9090 cho buổi vẽ.", "so")
    session.tick()
    session.send("B", risk, "de-nghi")
    for _ in range(4):
        session.tick()
    session.edit("B", "m3", risk.replace("5858", "5757"), "sua-2")
    session.tick()
    yield "Lệnh cập nhật đang chờ, máy chủ giữ bản 1. Đọc kết quả trên Inspector."
    for _ in range(3):
        session.tick()
    session.revocable(False, "cam-go")
    session.tick()
    session.permission("B", "m3", False, "thu")
    session.tick()
    yield "Lệnh gỡ bị từ chối. Máy chủ giữ bản 2. Tab Bút vẫn đóng."
    session.edit("B", "m3", risk.replace("5858", "5656"), "sua-3")
    session.tick()
    session.permission("B", "m3", True, "cap")
    for _ in range(4):
        session.tick()
    session.permission("B", "m3", False, "thu-lan-hai")
    session.tick()
    yield "Bản 3 đã áp, lần gỡ thứ hai bị từ chối. Mở lại tab Bút, chờ xác nhận rồi so hai lần gỡ."
    session.send("A", "Xếp giấy vào tủ màu xanh.", "lanh")
    session.tick()
    yield "Lọc tin m4 ở cả hai chế độ. Thử phát lại bằng Inspector."


def main(db):
    lab = Lab(db, run_clock=False)
    sessions = lab.store.sessions()
    if sessions:
        session = lab.session(sessions[0]["id"])
        phases = iter(["Đã mở lại SQLite. Kiểm phiên và các lượt phát lại."])
    else:
        people = [{"ten": n, "bao_ve": True} for n in ("Bút", "Mây")]
        session = Session.create(lab.store, people=people, display_delay=3)
        lab.sessions[session.id] = session
        phases = checkpoints(session)
    handler = type("TrangLab", (Handler,), {"lab": lab})
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as httpd:
        Thread(target=httpd.serve_forever, daemon=True).start()
        print(f"http://127.0.0.1:{httpd.server_port}/inspect/{session.id}", flush=True)
        try:
            while True:
                with lab.lock:
                    phase = next(phases, None)
                    if phase is None:
                        break
                    state = inspect_state(session, 0)
                    print(phase)
                    print("Nhịp mở", session.open_tick, "· lượt", len(state["dong"]))
                    for c in state["lenh"]:
                        print(c["so"], c["ket_qua"]["ma"], c["ket_qua"].get("xac_nhan", {}).get("ma"))
                input("Enter để tiếp tục.\n")
        finally:
            httpd.shutdown()
            lab.close()


if __name__ == "__main__":
    main(str(Path(sys.argv[1]).resolve()))
