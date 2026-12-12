"""Đối chiếu hồ sơ Chromium của 79c3da5 với phép phát lại và V1 tại cc7fa46."""
import argparse
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile


def quan_he(rows):
    return next(row for row in rows["m6"]["khac"] if row["loai"] == "chuyen_tiep")


def doi_chieu_moc(data):
    edited, withdrawn, restored = (data["bon_lop"][k] for k in ("sua", "thu", "mo"))
    assert withdrawn == restored
    for rows in (edited, withdrawn, restored):
        source = next(r for r in rows["m2"]["phan"] if r["ma"] == "c1")
        assert source["duoc_phep"]["ma"] == "khong_con_trong_ban"
        assert quan_he(rows)["duoc_phep"]["nguon_luc_nay"]["c1"] is True  # sai lệch đã ghi
    op = next(x["ket_qua"] for x in data["thao_tac"]
              if x["loai"] == "chuyen_tiep" and x["ket_qua"]["tin"] == "m6")
    assert op["quyen_chon"] == {"c1": "chu_dong", "f1": "chu_dong", "f2": "theo_nguon"}
    assert op["phan"] == {"c1": False, "f1": True, "f2": False}
    assert [data["doc_tep"]["sua"][k]["http"] for k in ("m2/f1","m6/f1","m2/f2","m6/f2")] == [403,200,403,403]
    assert data["doc_tep"]["thu"]["m6/f1"]["http"] == 410
    relation = quan_he(withdrawn)
    assert set(relation["duoc_phep"]["hien_hanh"].values()) == {"tin_da_thu_hoi"}
    assert relation["thuc_nhan"]["theo_luot"][0]["luot"] == 8
    assert relation["xu_ly"]["theo_luot"][0]["xu_ly"] == "xu_ly_ban_che"
    for i, msg in ((8,"m6"),(10,"m7")):
        event = data["giao"][i]["su_kien"]
        assert event["tin"] == msg and event["an_noi_dung"] and "noi_dung" not in event
    assert data["giao"][11]["su_kien"]["noi_dung"] == "Nháp ở Sỏi được đọc."
    events = data["xuat_sau"]["su_kien"]
    for msg, version in (("m9",2),("m10",1)):
        receipts = [e for e in events if e["loai"] == "bien_nhan" and e["tin"] == msg]
        assert [(e["ban"], e["muc"]) for e in receipts] == [(version,"nhan"),(version,"doc")]
        assert receipts[0]["gio_phat"] < receipts[1]["gio_phat"]
    assert data["khoi_phuc"]["khop"] and data["khoi_phuc"]["tep"]["khop"] and data["khoi_phuc"]["chieu_khop"]
    assert data["phat_lai_khop"] and data["nhom_d"]["khop"]
    assert data["phien_cu"]["dat"] == "3/3" and len(data["http"]) == 46 and all(x["dat"] for x in data["http"])
    assert len(data["bam"]) == 22 and all(x.endswith(": OK") for x in data["bam"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ung_vien", type=Path)
    parser.add_argument("v1_cu", type=Path)
    args = parser.parse_args()
    code = args.ung_vien.resolve()
    with gzip.open(Path(__file__).with_name("phien.json.gz"), "rt") as fp:
        data = json.load(fp)
    doi_chieu_moc(data)
    before, after = data["xuat_truoc"], data["xuat_sau"]
    assert {k:v for k,v in before.items() if k!="ket_thuc"} == {k:v for k,v in after.items() if k!="ket_thuc"}
    assets = set()
    for name in ("hoa-don-hu-cau.pdf","hoa-don-hu-cau.png"):
        raw = (code/"simulator/messaging/mau"/name).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        assert base64.b64decode(after["tai_san"][digest]["base64"],validate=True) == raw
        assets.add(digest)
    assert assets == set(after["tai_san"])
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        (folder/"phien.json").write_text(json.dumps(after))
        subprocess.run([sys.executable, "-m", "simulator.messaging.replay", "phien.json", "--out", "out"],
                       cwd=folder, env={**os.environ, "PYTHONPATH":str(code)}, check=True, capture_output=True)
        out = folder/"out"
        summary = json.loads((out/"tom_tat.json").read_text())
        assert not summary["loi"] and not summary["tep"]["thieu"] and set(summary["tep"]["bam"]) == assets
        stream = json.loads((out/"luong_v1.json").read_text())
        rows = [json.loads(s) for s in (out/"vet.jsonl").read_text().splitlines()]
    norm = runpy.run_path(str(code/"evaluation/messaging/d18-e056c09/kiem_goi.py"))["normalized"]
    assert [norm(r) for r in rows] == [norm(r) for r in data["vet"]]
    sys.path.insert(0,str(args.v1_cu.resolve()))
    from simulator.lab.engine import simulate
    baseline = simulate(stream, "v1")
    assert rows == baseline["vet"]
    assert baseline["dau_vao"] == [[s["nhip"],s["su_kien"]] for s in data["giao"]]
    print(f"Khớp {len(rows)} lượt V1, {len(assets)} tệp và các mốc. Xác nhận sai nhãn quyền nguồn ở Inspector.")


if __name__ == "__main__":
    main()
