"""Phát lại đầu phiên D18 cũ và dừng sau từng nhịp, dùng nguyên HTTP và trang của Lab."""
import json
from pathlib import Path
import sys

# Dùng chương trình kiểm đã lưu, không sửa nó hoặc đồng hồ của Lab trong kho.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "d18-dc7d10c"))
import phien_kiem

old_steps = phien_kiem.checkpoints


def each_tick(session):
    original = old_steps(session)
    yield next(original)  # Mở và đóng tab Bút khi chưa có thẻ.
    next(original)        # Lượt #5 xử lý ở nhịp 7, lệnh #1 sẽ áp ở nhịp 10.
    for done in range(7, 13):
        if done == 11:
            session.revocable(False, "cam-go")
        if done == 12:
            session.permission("B", "m3", False, "thu")
        if done > 7:
            session.tick()
        assert session.open_tick == done + 1
        entry = session.engine.screen_entry("A")
        cmd = session.engine.plat.log[1]
        print(json.dumps({
            "nhip_da_xu_ly": done, "nhip_hen": cmd["hien_tu"],
            "lenh_1_da_ap": cmd["ap_dung_ns"] is not None,
            "lenh_giu_the_cho_But": entry["so"], "ban_the": entry["the"]["phien_ban"],
            "dich_trong_the": entry["the"]["noi_dung"], "the_May": session.engine.screen_entry("B"),
            "tab_But_da_xac_nhan": "trinh_duyet" in session.engine.stamps.get(entry["so"], {}),
        }, ensure_ascii=False))
        yield f"Quan sát lượt #5 sau nhịp {done}."


if __name__ == "__main__":
    phien_kiem.checkpoints = each_tick
    phien_kiem.main(sys.argv[1])
