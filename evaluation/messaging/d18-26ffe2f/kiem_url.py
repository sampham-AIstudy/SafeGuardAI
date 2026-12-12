"""Xuất đối chiếu từng URL với đầu vào thật ở mỗi nhịp. Chạy từ gốc ứng viên."""
import json
import sys
import tempfile
from pathlib import Path
import subprocess

sys.path.insert(0, str(Path.cwd()))
from simulator.lab.server import inspect_state
from simulator.lab.session import Session, Store, FORMAT2
from simulator.messaging.protocol import links_of


def observe(s):
    state = inspect_state(s, 0)
    layers = next(x for x in state["bon_lop"]["m1"]["khac"] if x["loai"] == "lien_ket")
    url = layers["ton_tai"]["muc"][0]["url"]
    inputs = [r for r in state["dong"] if (r.get("dau_vao") or {}).get("tin") == "m1"]
    seen = [r["i"] for r in inputs
            if url in [x["url"] for x in links_of(r["dau_vao"].get("noi_dung"))]]
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "etat.json"
        path.write_text(json.dumps({"bon_lop": {"m1": state["bon_lop"]["m1"]}}))
        rendered = json.loads(subprocess.check_output(["node", "simulator/lab/link_evidence_run.js", str(path)]))["m1"]
    return {"url": url, "luot_dung_url": seen, "luot_inspector_ghi": [r["luot"] for r in layers["ton_tai"]["v1_da_thay"][url]],
            "giao": layers["thuc_nhan"], "xu_ly": layers["xu_ly"]["ma"], "quyen": layers["duoc_phep"]["ma"],
            "dau_vao": [r["dau_vao"] for r in inputs], "inspector": rendered}


def run(store):
    out = {}
    for name, first, new in [
        ("them_moi", "Lịch hư cấu", "https://cho.invalid/moi"),
        ("khac_mien", "Lịch tại https://lich.invalid.khac.invalid/tuan", "https://lich.invalid"),
    ]:
        s = Session.create(store, people=[{"ten": "Mây", "bao_ve": True}, {"ten": "Sỏi"}],
                           dinh_dang=FORMAT2, name=name)
        s.send("A", first, "gui")
        s.tick()
        s.permission("A", "m1", False, "chan", phan="c1")
        s.tick()
        s.edit("A", "m1", "Lịch mới " + new, "sua")
        row = {"cho": observe(s)}
        s.tick()
        row["che"] = observe(s)
        s.permission("A", "m1", True, "cap", phan="c1")
        row["cap_cho"] = observe(s)
        s.tick()
        row["cap_da_giao"] = observe(s)
        s.edit("A", "m1", "Lịch mới https://khac.invalid/moi", "sua-co-quyen")
        row["cho_co_quyen"] = observe(s)
        s.tick()
        row["giao_co_quyen"] = observe(s)
        assert [v["giao"]["ma"] for v in row.values()] == [
            "chua_toi_nhip", "nhan_ban_che", "nhan_ban_che", "nhan_nguyen_van", "chua_toi_nhip", "nhan_nguyen_van"]
        assert [v["xu_ly"] for v in row.values()] == [
            "khong_co_dau_vao", "xu_ly_ban_che", "xu_ly_ban_che", "da_xu_ly", "khong_co_dau_vao", "da_xu_ly"]
        out[name] = row
    return out


if __name__ == "__main__":
    store = Store(":memory:")
    try:
        print(json.dumps(run(store), indent=2, ensure_ascii=False))
    finally:
        store.close()
