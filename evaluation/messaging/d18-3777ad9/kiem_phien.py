"""Chạy ở gốc ứng viên trên SQLite của phiên Chromium hư cấu đã dựng theo README."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path.cwd()))
from simulator.lab.engine import normalize_row

OLD_LINKS = ["https://lich.invalid.khac.invalid/tuan", "https://lich.invalid/xy"]
NEW_LINKS = ["https://lich.invalid", "https://lich.invalid/x"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def get(url):
    with urlopen(url, timeout=20) as reply:
        return json.load(reply)


def post(url, body):
    req = Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urlopen(req, timeout=20) as reply:
        return json.load(reply)


def report(db, root, sid, stage):
    # Gắn bằng chứng với giao dịch gửi đầu tiên của mỗi tin, kể cả thứ tự đặt quyền.
    operations = list(db.execute("SELECT du_lieu,ket_qua FROM thao_tac WHERE phien=? AND loai='gui' ORDER BY so", (sid,)))
    assert len(operations) == 3
    state = get(root + "trang_thai")
    messages = []
    for i, (raw, result) in enumerate(operations, 1):
        tin = f"m{i}"
        events = json.loads(raw)["nen_tang"]
        perms = json.loads(result)["phan"]
        assert [e["loai"] for e in events] == (["quyen", "tin"] if i == 2 else ["tin"])
        if i == 2:
            assert events[0]["doc_duoc"] is False and events[0]["phan"] == "f1"
        assert events[-1]["tin"] == tin and perms["f1"] is (i != 2)
        asset = next(p for p in events[-1]["phan"] if p["ma"] == "f1")
        assert (asset.get("nguon") == "ghi_am") is (i < 3)
        layer = next(p for p in state["bon_lop"][tin]["phan"] if p["ma"] == "f1")
        assert layer["duoc_phep"]["ma"] == ("bi_che" if i == 2 else "duoc")
        assert layer["ton_tai"]["byte"] == "du" and layer["xu_ly"]["ma"] == "chua_ho_tro"
        try:
            with urlopen(root + f"safeguard/tep?tin={tin}&phan=f1") as reply:
                status, content = reply.status, reply.read()
                assert sha(content) == asset["tai_san"] and len(content) == asset["kich_thuoc"]
        except HTTPError as err:
            status = err.code
        assert status == (403 if i == 2 else 200)
        messages.append({"tin": tin, "thu_tu_su_kien": [e["loai"] for e in events], "quyen_khi_gui": perms,
                         "tai_san": asset, "quyen_inspector": layer["duoc_phep"]["ma"],
                         "byte_inspector": layer["ton_tai"]["byte"], "xu_ly": layer["xu_ly"]["ma"],
                         "vao_v1_qua_luong": layer["thuc_nhan"]["ma"], "http_byte": status})
    stream = get(root + "dau_vao")["luot"]
    assert all((r["su_kien"] or {}).get("tin") not in ("m1", "m2") for r in stream)
    link = next(x for x in state["bon_lop"]["m3"]["khac"] if x["loai"] == "lien_ket")
    urls = OLD_LINKS if stage == "goc" else NEW_LINKS
    assert [x["url"] for x in link["ton_tai"]["muc"]] == urls
    # Các fixture dùng khoảng trắng phân cách URL. So khớp từ nguyên vẹn, độc lập với links_of của ứng viên.
    expected = {u: [] for u in urls}
    for r in stream:
        event = r["su_kien"] or {}
        if event.get("tin") == "m3" and event.get("loai") in ("tin", "sua"):
            for url in urls:
                if url in event.get("noi_dung", "").split():
                    expected[url].append({"luot": r["luot"], "su_kien": event["id"], "ban_v1": event["ban"]})
    assert link["ton_tai"]["v1_da_thay"] == expected
    assert all(len(v) == (0 if stage == "che" else 1) for v in expected.values())
    delivery = link["thuc_nhan"]["lan_giao"]
    actual = stream[delivery["luot"]]["su_kien"]
    assert actual["id"] == delivery["su_kien"] and actual["ban"] == delivery["ban_v1"]
    if stage == "che":
        assert actual["an_noi_dung"] == "khong_co_quyen" and "noi_dung" not in actual
        assert link["xu_ly"]["ma"] == "xu_ly_ban_che" and link["duoc_phep"]["ma"] == "bi_che"
    else:
        assert all(url in actual["noi_dung"].split() for url in urls)
        assert link["xu_ly"]["ma"] == "da_xu_ly" and link["duoc_phep"]["ma"] == "duoc"
        assert bool(actual.get("cap_lai")) is (stage == "cap")
    return {"tin": messages, "bon_lop_url": link, "thuc_nhan": stream,
            "vet": [normalize_row(row["dong"]) for row in state["dong"]]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["goc", "che", "cap", "sua-chan", "cap-quyen"])
    p.add_argument("db", type=Path)
    p.add_argument("port", type=int)
    p.add_argument("sid")
    p.add_argument("--goi", type=Path, help="Lưu một bản xuất có byte trong tệp gzip mới")
    args = p.parse_args()
    base = f"http://127.0.0.1:{args.port}"
    root = base + "/api/inspect/" + args.sid + "/"
    with sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True) as db:
        if args.stage in ("sua-chan", "cap-quyen"):
            tokens = json.loads(db.execute("SELECT cua_so FROM phien WHERE id=?", (args.sid,)).fetchone()[0])
            path = base + "/api/chat/" + next(k for k, v in tokens.items() if v == "A") + "/"
            grant = args.stage == "cap-quyen"
            perm = post(path + "quyen", {"tin": "m3", "phan": "c1", "doc_duoc": grant, "ma_yeu_cau": args.stage})
            for _ in range(100):
                if get(root + "trang_thai")["phien"]["nhip"] > perm["nhip"]:
                    break
                time.sleep(.05)
            else:
                raise RuntimeError("Máy chủ chưa giao sự kiện quyền")
            if not grant:
                post(path + "sua", {"tin": "m3", "noi_dung": "Lịch mới " + " và ".join(NEW_LINKS),
                                    "ma_yeu_cau": "sua-url"})
            return
        output = report(db, root, args.sid, args.stage)
        if args.goi:
            bundle = get(root + "nen_tang")
            with args.goi.open("xb") as f:
                f.write(gzip.compress(json.dumps(bundle, ensure_ascii=False, separators=(",", ":")).encode(), mtime=0))
        print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
