"""Check Chromium checkpoints and replay in an empty directory using two read-only source trees."""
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


def check_stages(data):
    expected = {
        "01": (1, "duoc", "giong_ban_sao"), "02": (2, "khong_con_trong_ban", "khong_con_trong_ban"),
        "03": (3, "duoc", "khac_ban_sao"), "04": (3, "bi_che", "khac_ban_sao"),
        "05": (4, "khong_con_trong_ban", "khong_con_trong_ban"),
        "06": (4, "khong_con_trong_ban", "khong_con_trong_ban"),
        "06b": (5, "bi_che", "khac_ban_sao"), "06c": (5, "duoc", "khac_ban_sao"),
        "07": (5, "tin_da_thu_hoi", None), "08": (5, "tin_da_thu_hoi", None),
    }
    last = data["vet"]
    for key, (version, permission, content) in expected.items():
        stage = data["moc"][key]
        source, dest = stage["cua_so_nguon"], stage["cua_so_dich"]
        assert source["ban"] == version and dest["ban"] == dest["chuyen_tiep"]["ban"] == 1
        assert dest["noi_dung"] == "Hóa đơn tiền điện tháng này đây chị."
        assert dest["ma_phan"] == ["c1", "f1"]
        rows = {p["ma"]:p for p in stage["nguon"]["phan"]}
        assert rows["c1"]["duoc_phep"]["ma"] == permission
        assert ("c1" in source["ma_phan"]) == (permission in ("duoc","bi_che"))
        ref = next(x for x in stage["sao"]["khac"] if x["loai"] == "chuyen_tiep")
        allowed = ref["duoc_phep"]
        assert allowed["hien_hanh"] == {"c1":"duoc", "f1":"bi_che" if key == "01" else "duoc"}
        if content is None:
            assert source["thu_hoi"] and source["noi_dung"] is None
            assert allowed["nguon_luc_nay"] is allowed["nguon_ban_hien_hanh"] is allowed["nguon_noi_dung"] is None
        else:
            assert allowed["nguon_ban_hien_hanh"] == version and allowed["nguon_noi_dung"]["c1"] == content
            assert allowed["nguon_luc_nay"] == {k:rows[k]["duoc_phep"]["ma"] for k in dest["ma_phan"]}
            assert allowed["nguon_noi_dung"]["f1"] == "giong_ban_sao"
            assert (source["noi_dung"] == dest["noi_dung"]) == (content == "giong_ban_sao")
        for row in rows["c1"]["thuc_nhan"]["cac_lan"]:
            recorded = last[row["luot"]]
            event = recorded["dau_vao"]
            assert event["id"] == recorded["dong"]["su_kien"] == row["su_kien"]
            assert row["nguyen_van"] == ("noi_dung" in event)
            assert row["xu_ly"] == ("xu_ly_ban_che" if event.get("an_noi_dung") else "da_xu_ly")
        turns = ref["thuc_nhan"]["theo_luot"]
        assert [(t["luot"],t["nhan"],t["xu_ly"]) for t in turns] == [(5,"nguyen_van","da_xu_ly")]
        assert last[5]["dau_vao"]["noi_dung"] == dest["noi_dung"]
    for key in ("06", "08"):
        restored = data["moc"][key]["bao_cao_khoi_phuc"]
        assert restored["khop"] and restored["chieu_khop"] and restored["tep"]["khop"]
    assert data["moc"]["07"]["doc_pdf"]["m2"][0] == 410
    assert data["moc"]["03"]["doc_pdf"]["m2"][0] == 403
    assert data["moc"]["03"]["doc_pdf"]["m4"] == data["moc"]["07"]["doc_pdf"]["m4"]
    assert data["moc"]["07"]["doc_pdf"]["m4"][0] == 200


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("baseline", type=Path)
    args = parser.parse_args()
    code = args.candidate.resolve()
    with gzip.open(Path(__file__).with_name("phien.json.gz"), "rt") as file:
        data = json.load(file)
    check_stages(data)
    before, after = data["truoc"], data["sau"]
    assert {k:v for k,v in before.items() if k != "ket_thuc"} == {k:v for k,v in after.items() if k != "ket_thuc"}
    assert len(after["tai_san"]) == 2
    for name in ("hoa-don-hu-cau.pdf", "hoa-don-hu-cau.png"):
        raw = (code/"simulator/messaging/mau"/name).read_bytes()
        asset = after["tai_san"][hashlib.sha256(raw).hexdigest()]
        assert base64.b64decode(asset["base64"],validate=True) == raw
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        (work/"phien.json").write_text(json.dumps(after))
        subprocess.run([sys.executable, "-m", "simulator.messaging.replay", "phien.json", "--out", "out"],
                       cwd=work, env={**os.environ,"PYTHONPATH":str(code)}, check=True, capture_output=True)
        stream = json.loads((work/"out/luong_v1.json").read_text())
        rows = [json.loads(line) for line in (work/"out/vet.jsonl").read_text().splitlines()]
        summary = json.loads((work/"out/tom_tat.json").read_text())
        assert not summary["loi"] and set(summary["tep"]["bam"]) == set(after["tai_san"])
    normalize = runpy.run_path(str(code/"evaluation/messaging/d18-e056c09/kiem_goi.py"))["normalized"]
    assert [normalize(r) for r in rows] == [normalize(r["dong"]) for r in data["vet"]]
    sys.path.insert(0,str(args.baseline.resolve()))
    from simulator.lab.engine import simulate
    baseline = simulate(stream,"v1")
    assert rows == baseline["vet"]
    assert baseline["dau_vao"] == [[r["dau_vao"]["gio_giao"],r["dau_vao"]] for r in data["vet"]]
    assert data["phat_lai"]["khop"] and all(data["phat_lai"]["nen_tang"].values())
    assert data["phien_cu"]["dat"] == "3/3" and len(data["http"]) == 46 and all(r["dat"] for r in data["http"])
    assert len(data["bam"]) == 22 and all(x.endswith(": OK") for x in data["bam"])
    print(f"Khớp {len(data['moc'])} mốc, {len(rows)} lượt V1, hai tệp và kết quả phát lại.")


if __name__ == "__main__":
    main()
