"""Đối chiếu gói Chromium bằng CLI của ứng viên và V1 của thư mục đợt 1 truyền vào."""
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    candidate = Path.cwd()
    phase1 = Path(sys.argv[1]).resolve()
    here = Path(__file__).resolve().parent
    ref = json.loads((here / "doi-chieu.json").read_text())
    final = ref["moc"]["cap"]
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        (folder / "phien.json").write_bytes(gzip.decompress((here / "phien.json.gz").read_bytes()))
        p = subprocess.run([sys.executable, "-m", "simulator.messaging.replay", "phien.json", "--out", "cli"],
                           cwd=folder, env=dict(os.environ, PYTHONPATH=str(candidate)), check=True, capture_output=True)
        assert json.loads(p.stdout) == ref["cli"]
        out = folder / "cli"
        rows = [json.loads(line) for line in (out / "vet.jsonl").read_text().splitlines()]
        assert rows == final["vet"]
        sys.path.insert(0, str(phase1))
        from simulator.lab.engine import simulate
        result = simulate(json.loads((out / "luong_v1.json").read_text()), "v1")
        assert result["vet"] == rows
        assert result["dau_vao"] == [[r["nhip"], r["su_kien"]] for r in final["thuc_nhan"]]
        print(f"Khớp {len(rows)} lượt V1 và {len(ref['cli']['tep']['bam'])} băm tài sản.")


if __name__ == "__main__":
    main()
