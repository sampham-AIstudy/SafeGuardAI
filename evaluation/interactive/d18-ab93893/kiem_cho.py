"""Dừng đúng nhịp trước khi áp dụng bản cập nhật, dùng SQLite tạm và bộ dựng chữ của Lab."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from simulator.lab import server
from simulator.lab.session import Session, Store


def run(folder):
    store = Store(str(folder / "phien.db"))
    try:
        session = Session.create(store, people=[{"ten": who, "bao_ve": True} for who in ("Bút", "Mây")],
                                 display_delay=2)
        session.tick()
        session.send("B", "Sổ câu lạc bộ ghi tài khoản 4141 9090 cho buổi vẽ.", "so")
        session.tick()
        text = "Tài khoản cũ đang đối soát, chuyển giúp 12 triệu vào tk 2929 5858 gấp nhé."
        session.send("B", text, "de-nghi")
        for _ in range(3):
            session.tick()
        session.edit("B", "m2", text.replace("5858", "5757"), "sua")
        session.tick()
        state = server.inspect_state(session, 0)
        first, update = state["lenh"]
        assert first["ket_qua"]["ma"] == "da_ap_dung_chua_xac_nhan"
        assert update["ket_qua"]["ma"] == "cho_ap_dung"
        assert update["ket_qua"]["van_thay"]["phien_ban"] == 1
        assert all("trinh_duyet" not in c["moc"] for c in (first, update))
        data = folder / "trang-thai.json"
        data.write_text(json.dumps(state, ensure_ascii=False))
        driver = Path(server.__file__).with_name("inspect_core_run.js")
        view = json.loads(subprocess.check_output(["node", str(driver), str(data)]))
        print("Lệnh tạo:", first["ket_qua"], "| lệnh cập nhật:", update["ket_qua"]["ma"])
        print("Thẻ phía máy chủ: bản 1. Số xác nhận vẽ: 0.")
        print("Nhãn của Inspector:", view["ket_qua"][1]["seen"]["label"])
    finally:
        store.close()


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        run(Path(folder))
