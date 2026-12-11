"""Đối chiếu lại hai phiên D18 trước và phiên mới trên đúng bản sửa."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "d18-8818b37"))
import doi_chieu as prior


def run():
    prior.LAB = "ab93893478383eaf7f4864dcb21165495fcc3d9d"
    prior.check()
    saved = json.loads((HERE / "phien-moi.json").read_text())
    stream = saved["luong"]
    with tempfile.TemporaryDirectory() as tmp:
        sources = {k: prior.snapshot(Path(tmp), revision)
                   for k, revision in [("ref", prior.REF), ("lab", prior.LAB)]}
        for system in ("v1", "im_lang"):
            views = {}
            for mode, source in sources.items():
                data = subprocess.check_output(
                    [sys.executable, "-I", prior.__file__, mode, str(source), system],
                    input=json.dumps(stream), text=True)
                views[mode] = json.loads(data)
            oracle = views["ref"]
            for key in oracle:
                prior.equal(views["lab"][key], oracle[key], key)
            if system == "v1":
                prior.equal(saved["dau_vao_va_vet"], oracle["dau_vao_va_vet"], "vết gốc")
                commands = [{k: v for k, v in c.items() if k != "xac_nhan_ve"} for c in saved["lenh"]]
                prior.equal(commands, oracle["lenh"], "nhật ký lệnh")
                assert [c["so"] for c in saved["lenh"] if c["xac_nhan_ve"]] == [3, 5, 6]
                rejected = saved["ket_qua_inspector"][2]
                assert rejected["ma"] == "tu_choi" and rejected["nhip"] == 204
                assert rejected["van_thay"] == oracle["man_hinh"][204][0]
                assert rejected["van_thay"]["phien_ban"] == 2
                assert not saved["lenh"][1]["xac_nhan_ve"]
            print(f"Phiên mới / {system}: khớp {len(oracle['dau_vao_va_vet'])} lượt, "
                  f"{len(oracle['lenh'])} lệnh, hai màn hình qua {len(oracle['man_hinh'])} nhịp.")


if __name__ == "__main__":
    run()
