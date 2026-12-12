"""Tái lập ba ca D18 tại 6ecb482 trên mã của thư mục hiện tại, đồng hồ do script điều khiển (gọi tick()), SQLite trong
bộ nhớ, dữ liệu hư cấu. Chạy từ gốc mã cần thử (bản trích a2b2f1e hoặc bản sửa) và so hai kết quả:
    cd <gốc mã> && python3 <đường dẫn>/tai_lap.py > ket-qua.json
In JSON: biên nhận (máy chủ + phần chia lô của cửa sổ chat), bốn lớp URL ở hai phía mỗi nhịp, quyền từng tệp khi gửi."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
from simulator.lab.server import chat_state, inspect_state  # noqa: E402
from simulator.lab.session import FORMAT2, SAFEGUARD, Refused, Session, Store  # noqa: E402

PEOPLE = [{"ten": "Lan", "bao_ve": True}, {"ten": "Minh"}]
SAMPLES = ROOT / "simulator" / "messaging" / "mau"


def fresh():
    store = Store(":memory:")
    return store, Session.create(store, people=PEOPLE, dinh_dang=FORMAT2)


def receipts():
    store, s = fresh()
    try:
        for i in range(201):
            s.send("A", f"Dòng hư cấu {i + 1}", f"g{i}")
        items = [{"tin": f"m{i + 1}", "ban": 1, "muc": "nhan"} for i in range(201)]
        try:
            s.receipts("B", items, "tab-1", False)
            one = "ghi"
        except Refused as error:
            one = f"{error.status} {error.code}"
        counts = [s.receipts("B", items[:200], "tab-1", False)["ghi"], s.receipts("B", items[200:], "tab-1", False)["ghi"],
                  s.receipts("B", items[200:], "tab-2", True)["ghi"]]
        out = {"mot_lo_201": one, "lo_200_roi_1_roi_gui_lai": counts,
               "gioi_han_cong_bo": chat_state(s, "B", "t")["gioi_han"].get("bien_nhan_moi_lo")}
    finally:
        store.close()
    node = shutil.which("node")
    script = """const fs=require('fs'),vm=require('vm');const c=vm.createContext({URL});
vm.runInContext(fs.readFileSync('simulator/lab/static/chat-core.js','utf8'),c);const C=vm.runInContext('ChatCore',c);
const items=Array.from({length:201},(_,i)=>({tin:'m'+(i+1),ban:1,muc:'nhan'}));
process.stdout.write(JSON.stringify(C.receiptBatches?C.receiptBatches(items,200).map(b=>b.length):null));"""
    if node:
        done = subprocess.run([node, "-e", script], capture_output=True, text=True, cwd=ROOT)
        out["cua_so_chia_lo_201"] = json.loads(done.stdout) if done.returncode == 0 else done.stderr.strip()[:200]
    return out


def link_view(s, tin="m1"):
    state = inspect_state(s, 0)
    x = next(x for x in state["bon_lop"][tin]["khac"] if x["loai"] == "lien_ket")
    rows = [r["dau_vao"] for r in state["dong"] if (r.get("dau_vao") or {}).get("tin") == tin]
    last = rows[-1] if rows else None
    keep = ("ma", "ban_v1", "ban_nen_tang", "dang_cho", "lan_giao")
    return {"thuc_nhan": {k: x["thuc_nhan"][k] for k in keep if k in x["thuc_nhan"]},
            "xu_ly": {k: x["xu_ly"][k] for k in keep if k in x["xu_ly"]},
            "dau_vao_cuoi": None if last is None else {"id": last["id"], "ban": last.get("ban"),
                                                       "an_noi_dung": last.get("an_noi_dung"),
                                                       "co_url": "invalid" in (last.get("noi_dung") or "")}}


def links():
    store, s = fresh()
    try:
        s.send("A", "Chưa có đường dẫn", "1")
        s.tick()
        s.edit("A", "m1", "Lịch mới https://moi.invalid/", "2")
        edited = {"truoc_nhip": link_view(s)}
        s.tick()
        edited["sau_nhip"] = link_view(s)
    finally:
        store.close()
    store, s = fresh()
    try:
        s.send("A", "Kín https://kin.invalid/a", "1", readable=False)
        masked = {"gui_chan_truoc_nhip": link_view(s)}
        s.tick()
        masked["sau_nhip_ban_che"] = link_view(s)
        s.permission("A", "m1", True, "2", phan="c1")
        masked["cap_quyen_truoc_nhip"] = link_view(s)
        s.tick()
        masked["sau_nhip_giao_lai"] = link_view(s)
    finally:
        store.close()
    return {"sua_them_url": edited, "chan_roi_cap_quyen": masked}


def per_file():
    store, s = fresh()
    try:
        files = [{"ten": n, "du_lieu": (SAMPLES / n).read_bytes()} for n in ("hoa-don-hu-cau.pdf", "clip-hu-cau.mp4")]
        before = len(s.ops)
        sent = s.send("A", "Hai tệp", "1", files=files, permissions={"c1": True, "f1": False, "f2": True})
        op = s.ops[-1]
        access = {}
        for code in ("f1", "f2"):
            try:
                s.fetch(SAFEGUARD, None, "m1", code, "tai_lap")
                access[code] = 200
            except Refused as error:
                access[code] = error.status
        out = {"may_chu": {"ket_qua": sent["phan"], "so_thao_tac_them": len(s.ops) - before,
                           "su_kien_cung_thao_tac": [e["loai"] + (":" + e["phan"] if e["loai"] == "quyen" else "")
                                                     for e in op["du_lieu"]["nen_tang"]],
                           "safeguard_lay_tep": access}}
    finally:
        store.close()
    chat = (ROOT / "simulator/lab/static/chat.js").read_text(encoding="utf-8")
    out["cua_so"] = {"quyen_theo_muc_khay": "item.doc" in chat and "toggleFileShare" in chat,
                     "lap_quyen_khi_gui": next((line.strip() for line in chat.splitlines() if "body.quyen =" in line), None)}
    return out


print(json.dumps({"bien_nhan": receipts(), "lien_ket": links(), "quyen_tung_tep": per_file()}, ensure_ascii=False, indent=2))
