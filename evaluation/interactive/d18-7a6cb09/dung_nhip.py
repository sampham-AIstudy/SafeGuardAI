"""Replay the start of the D18 session through the Lab pages and HTTP, pausing after each tick."""
import json
from pathlib import Path
import sys

# Use the saved check without modifying it or the Lab clock.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "d18-dc7d10c"))
import phien_kiem

old_steps = phien_kiem.checkpoints


def each_tick(session):
    original = old_steps(session)
    yield next(original)  # Open and close the tab for Bút before any card exists.
    next(original)        # Process turn 5 at tick 7 and apply command 1 at tick 10.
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
