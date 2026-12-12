"""Phát lại gói hư cấu ở thư mục rỗng, đối chiếu với Chromium và bộ máy V1 cũ."""
import argparse
import base64
import copy
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def normalized(row):
    row = {k: copy.deepcopy(v) for k, v in row.items() if k != "do"}
    for order in row.get("gui", []):
        for key in ("thuc", "giao_den_nen_tang_ms", "giao_den_hien_ms", "hien_thi"):
            order.pop(key, None)
    return row


def check_snapshots(data):
    stages = data["phien_chromium"]
    first, edited, closed = (stages[k] for k in ("sao", "sua", "mo-lai"))
    assert all(code == 403 for stage in stages.values() for code in stage["hoi_thoai_khac"].values())
    f1 = first["bon_lop"]["m2"]["phan"][1]
    assert (f1["ton_tai"]["ma"], f1["duoc_phep"]["ma"], f1["thuc_nhan"]["ma"], f1["xu_ly"]["ma"]) == (
        "co", "duoc", "khong_giao", "chua_ho_tro")
    t = first["bon_lop"]["m2"]["phan"][0]
    masked = first["thuc_nhan"][t["thuc_nhan"]["luot"]]["su_kien"]
    assert masked["id"] == first["vet"][t["xu_ly"]["luot"]]["su_kien"]
    assert masked["an_noi_dung"] and "noi_dung" not in masked and masked["hoi_thoai"] == "hoi-thoai-2"
    assert first["vai"]["C/hoi-thoai-2"]["tin"][0]["chuyen_tiep"] == {"tac_gia": "B","tac_gia_ten":"Sỏi","ban":1}
    assert [x["ma"] for x in first["vai"]["C/hoi-thoai-2"]["tin"][0]["phan"]] == ["c1","f1"]
    assert "Bản 2 chỉ gửi" not in json.dumps(edited["vai"]["C/hoi-thoai-2"],ensure_ascii=False)
    assert "Bản 2 chỉ gửi" in json.dumps(edited["vai"]["B/hoi-thoai-1"],ensure_ascii=False)
    assert stages["thu-nguon"]["tep"]["C/m2/f1"]["http"] == 200
    assert closed["tep"]["C/m2/f1"]["http"] == 410 and closed["tep"]["C/m4/f2"]["http"] == 200
    assert closed["khoi_phuc"]["khop"] and closed["khoi_phuc"]["chieu_khop"] and closed["khoi_phuc"]["tep"]["khop"]
    assert [x["so_tin_truoc_va_sau"] for x in data["gui_lai"]] == [[7,7],[7,7]]
    assert data["phat_lai_live"]["tuong_duong"]["khop"] and all(data["phat_lai_live"]["nen_tang"].values())

    # Các khẳng định sau là dấu vết của lỗi trên ứng viên, dùng để kiểm hồ sơ đã ghi.
    assert edited["tep"]["Safeguard/m1/f2"]["http"] == 403 and edited["tep"]["Safeguard/m4/f2"]["http"] == 200
    assert any(x["su_kien"].get("noi_dung") == "Bản nháp riêng Mây và Bút" for x in closed["thuc_nhan"])
    forward = next(x for x in closed["bon_lop"]["m2"]["khac"] if x["loai"] == "chuyen_tiep")
    assert forward["duoc_phep"]["ban_sao"]["f1"] and closed["tep"]["Safeguard/m2/f1"]["http"] == 410
    before = stages["truoc-mo-may"]["vai"]["A/hoi-thoai-2"]
    assert "Số tài khoản của anh là" not in json.dumps(before, ensure_ascii=False)
    assert before["cac_hoi_thoai"][0]["can_bao_nhan"] == [{"tin":"m6","ban":1},{"tin":"m7","ban":1}]
    later = stages["sau-mo-may"]["vai"]["B/hoi-thoai-1"]["tin"][-2:]
    assert all("nhan" in m["bien_nhan"] and "doc" not in m["bien_nhan"] for m in later)
    assert all("doc" in m["bien_nhan"] for m in closed["vai"]["B/hoi-thoai-1"]["tin"][-2:])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ung-vien", required=True, type=Path)
    parser.add_argument("--v1-cu", required=True, type=Path)
    opts = parser.parse_args()
    root = opts.ung_vien.resolve()
    with gzip.open(Path(__file__).with_name("chung-cu.json.gz"),"rt") as handle:
        data = json.load(handle)
    check_snapshots(data)
    before, after = data["xuat_truoc"], data["xuat_sau"]
    assert {k:v for k,v in before.items() if k!="ket_thuc"} == {k:v for k,v in after.items() if k!="ket_thuc"}
    assets = {}
    for name in ("bien-ban-hu-cau.docx", "hoa-don-hu-cau.png"):
        raw = (root/"simulator/messaging/mau"/name).read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        asset = before["tai_san"][sha]
        assert base64.b64decode(asset["base64"],validate=True) == raw and asset["kich_thuoc"] == len(raw)
        assets[sha] = sha
    assert set(assets) == set(before["tai_san"])
    env = {**os.environ, "PYTHONPATH": str(root)}
    live = data["phien_chromium"]["truoc-dung"]
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        path = work/"goi.json"
        path.write_text(json.dumps(before))
        cli = [sys.executable,"-m","simulator.messaging.replay",str(path),"--out","ket-qua"]
        subprocess.run(cli,cwd=work,env=env,check=True,capture_output=True)
        out = work/"ket-qua"
        result = json.loads((out/"tom_tat.json").read_text())
        assert result["tep"] == {"tong":2,"thieu":[],"bam":assets} and result["loi"] == []
        projected = json.loads((out/"luong_v1.json").read_text())
        rows = [json.loads(line) for line in (out/"vet.jsonl").read_text().splitlines()]
        assert [normalized(r) for r in rows] == [normalized(r) for r in live["vet"]]
        assert all(r["hoi_thoai"] == x["su_kien"]["hoi_thoai"] for r,x in zip(rows,live["thuc_nhan"],strict=True))
        sys.path.insert(0,str(opts.v1_cu.resolve()))
        from simulator.lab.engine import simulate
        old = simulate(projected,"v1")
        assert rows == old["vet"]
        assert old["dau_vao"] == [[x["nhip"],x["su_kien"]] for x in live["thuc_nhan"]]
        assert all(k not in json.dumps(projected) for k in ["chuyen_tiep","bien-ban-hu-cau.docx","hoa-don-hu-cau.png",*assets])
        # Đối chứng âm chỉ trên bản sao của gói dữ liệu trong thư mục tạm.
        damaged = copy.deepcopy(before)
        damaged["tai_san"][next(iter(assets))]["base64"] = base64.b64encode(b"tep hu cau sai").decode()
        path.write_text(json.dumps(damaged))
        bad = subprocess.run(cli[:4],cwd=work,env=env,capture_output=True,text=True)
        assert bad.returncode != 0 and json.loads(bad.stdout)["loi"]
    print(f"Khớp {len(rows)} đầu vào/vết V1, {len(assets)} tệp, các mốc Chromium và bốn sai lệch đã ghi. CLI phát hiện gói sai byte.")


if __name__ == "__main__":
    main()
