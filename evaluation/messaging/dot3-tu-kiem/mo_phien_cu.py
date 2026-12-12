"""Mở phiên cũ: phiên do mã đã nghiệm thu đợt 2 (3777ad9) tạo và lưu SQLite, rồi mã đợt 3 mở lại cùng tệp SQLite.

    git archive 3777ad9 | tar -x -C /tmp/ma-3777ad9
    python3 evaluation/messaging/dot3-tu-kiem/mo_phien_cu.py --cu /tmp/ma-3777ad9 [--out mo-phien-cu.json]

Chạy từ gốc kho (mã đợt 3). Bước 1 chạy mã cũ trong tiến trình riêng: tạo bốn phiên (`safeguard-stream/1`,
`lab-messaging/1` có tệp, `lab-messaging/2` có nhiều tệp, trả lời, biên nhận, sửa, thu hồi, đổi quyền), rồi ghi lại điều
mã cũ thấy. Bước 2 mã đợt 3 mở đúng tệp SQLite đó và so: khôi phục khớp vết, sự kiện V1, trạng thái cửa sổ từng người,
sự thật nền tảng, đầu vào sau cổng; phát lại qua Simulator tương đương. Dữ liệu hư cấu, không mạng. Mã thoát 1 nếu lệch.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.getcwd())

# Đoạn chạy bằng mã cũ và lặp lại bằng mã mới: cùng hàm `snapshot` để hai bên ghi đúng một dạng.
COMMON = r'''
import json
from pathlib import Path
from simulator.lab.server import chat_state, received_inputs
from simulator.lab.session import Session, Store

def snapshot(session):
    out = {"dinh_dang": session.format, "su_kien_v1": session.engine.events,
           "cua_so": {p["id"]: chat_state(session, p["id"], "t") for p in session.people},
           "dau_vao_sau_cong": received_inputs(session)}
    if session.rich:
        out["nen_tang"] = session.platform.summary()
    return json.loads(json.dumps(out, ensure_ascii=False, default=str))
'''

CREATE = COMMON + r'''
import sys
MAU = Path(sys.argv[2]) / "simulator" / "messaging" / "mau"
store = Store(sys.argv[1])
PEOPLE = [{"ten": "Bút", "bao_ve": True}, {"ten": "Mây", "bao_ve": True}]
ACCOUNT_OLD = "Tài khoản công ty là 0123 4567 89 Ngân hàng Sao Mai."
REQUEST_NEW = "Tài khoản cũ đang đối soát, chị chuyển giúp 12 triệu vào tk 9988 7766 55 gấp nhé."
files = lambda *names: [{"ten": n, "du_lieu": (MAU / n).read_bytes()} for n in names]
made = {}
for fmt in ("safeguard-stream/1", "lab-messaging/1", "lab-messaging/2"):
    s = Session.create(store, people=PEOPLE, display_delay=1, dinh_dang=fmt)
    s.tick()
    s.send("A", ACCOUNT_OLD, "1")
    s.tick(); s.tick()
    if fmt == "lab-messaging/1":
        s.send("B", "Ảnh hóa đơn", "f", files=files("hoa-don-hu-cau.png"))
    if fmt == "lab-messaging/2":
        s.send("B", "Hóa đơn và clip", "f", files=files("hoa-don-hu-cau.pdf", "clip-hu-cau.webm"),
               permissions={"c1": True, "f1": False, "f2": True})
        s.receipts("A", [{"tin": "m2", "ban": 1, "muc": "doc"}], "tab-1", True, True)
        s.send("A", "Đã nhận", "r", reply={"tin": "m2", "ban": 1})
        s.edit("B", "m2", "Hóa đơn và clip (đã sửa)", "e")
    s.send("B", REQUEST_NEW, "2")
    for _ in range(4):
        s.tick()
    if s.rich:
        s.permission("A", "m1", False, "q", phan="c1" if fmt == "lab-messaging/2" else None)
        s.withdraw("B", "m2", "w")
    for _ in range(3):
        s.tick()
    made[s.id] = snapshot(s)
store.close()
print(json.dumps(made, ensure_ascii=False))
'''


REOPEN = COMMON + r'''
import sys
store = Store(sys.argv[1])
print(json.dumps({sid: snapshot(Session(store, sid)) for sid in json.loads(sys.argv[2])}, ensure_ascii=False))
store.close()
'''


def without_clock(snap):
    """Bỏ nhịp đang mở: nhịp rỗng cuối cùng không được lưu (có từ trước đợt 3), nên phiên đang chạy và phiên mở lại
    có thể lệch đúng trường này; mọi trường khác phải giống."""
    out = json.loads(json.dumps(snap))
    for view in out["cua_so"].values():
        view.pop("nhip", None)
    out["dau_vao_sau_cong"].pop("ket_thuc", None)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cu", required=True, help="thư mục mã 3777ad9 đã giải nén")
    parser.add_argument("--out")
    args = parser.parse_args()
    old_root = Path(args.cu).resolve()
    checks = []
    with tempfile.TemporaryDirectory() as folder:
        db = os.path.join(folder, "lab.sqlite3")
        made = subprocess.run([sys.executable, "-c", CREATE, db, str(old_root)], capture_output=True, text=True,
                              cwd=old_root, env={**os.environ, "PYTHONPATH": str(old_root)})
        if made.returncode != 0:
            print(made.stderr[-2000:], file=sys.stderr)
            return 1
        before = json.loads(made.stdout)
        env = {**os.environ, "PYTHONPATH": str(old_root)}
        again = subprocess.run([sys.executable, "-c", REOPEN, db, json.dumps(list(before))], capture_output=True, text=True,
                               cwd=old_root, env=env)
        if again.returncode != 0:
            print(again.stderr[-2000:], file=sys.stderr)
            return 1
        old_reopened = json.loads(again.stdout)
        namespace = {}
        exec(COMMON, namespace)
        Store, Session, snapshot = namespace["Store"], namespace["Session"], namespace["snapshot"]
        store = Store(db)
        for sid, old in before.items():
            session = Session(store, sid)
            now = snapshot(session)
            replay = session.replay("v1")
            row = {"phien": sid, "dinh_dang": old["dinh_dang"],
                   "khoi_phuc_khop": session.restore.get("khop") is True and session.restore.get("chieu_khop", True) is True,
                   "phat_lai_tuong_duong": replay["tuong_duong"]["khop"],
                   "nhom_d": None if not session.rich else all(v.get("khop") for v in replay["nen_tang"].values()
                                                                if isinstance(v, dict) and "khop" in v)}
            # mã mới mở lại == mã cũ mở lại (từng trường); và == lúc mã cũ đang chạy, trừ nhịp đang mở
            for key in old:
                row[f"giong_ma_cu_mo_lai_{key}"] = old_reopened[sid][key] == now[key]
            row["giong_luc_ma_cu_dang_chay_tru_nhip"] = without_clock(old) == without_clock(now)
            row["nhip_luc_chay_va_luc_mo_lai"] = [old["cua_so"]["A"]["nhip"], now["cua_so"]["A"]["nhip"]]
            row["khong_co_truong_dot3"] = all("cac_hoi_thoai" not in view and "chuyen_tiep" not in view["tinh_nang"]
                                              for view in now["cua_so"].values())
            row["dat"] = all(v is not False for k, v in row.items() if k not in ("phien", "dinh_dang", "nhip_luc_chay_va_luc_mo_lai"))
            checks.append(row)
        store.close()
    out = {"ma_cu": "3777ad9", "phien": checks, "dat": f"{sum(r['dat'] for r in checks)}/{len(checks)}"}
    text = json.dumps(out, ensure_ascii=False, indent=1)
    print(text)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    return 0 if all(r["dat"] for r in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
