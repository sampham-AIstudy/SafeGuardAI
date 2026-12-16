"""From a clean candidate root, pass only the export to the CLI without opening the session database."""
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path.cwd()
HERE = Path(__file__).resolve().parent


def main():
    expected = json.loads((HERE / "doi-chieu.json").read_text())
    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder)
        source = temp / "nen-tang.json"
        source.write_bytes(gzip.decompress((HERE / "ban-cuoi.json.gz").read_bytes()))
        env = dict(os.environ, PYTHONPATH=str(ROOT))
        subprocess.run([sys.executable, "-m", "simulator.messaging.replay", str(source), "--out", "cli"],
                       check=True, cwd=temp, env=env, stdout=subprocess.DEVNULL)
        out = temp / "cli"
        summary = json.loads((out / "tom_tat.json").read_text())
        assert not summary["loi"] and not summary["tep"]["thieu"]
        files = summary["tep"]["bam"]
        assert len(files) == 11 and all(sha == value for sha, value in files.items())
        stream = json.loads((out / "luong_v1.json").read_text())
        assert stream == expected["luong_v1"]
        assert [json.loads(row) for row in (out / "vet.jsonl").read_text().splitlines()] == expected["vet"]
        messages = summary["nen_tang"]["tin"]
        assert messages["m2"]["tra_loi"] == {"tin": "m1", "ban": 1}
        assert len(messages) == 8 and messages["m1"]["thu_hoi"] is not None
        receipts = [(mid, person, version, level) for mid, m in messages.items()
                    for _, person, version, level, _ in m.get("bien_nhan", [])]
        assert len(receipts) == len(set(receipts)) == 18
        sys.path.insert(0, str(ROOT))
        from experiments.integrated.run import execute
        _, platform = execute(stream, "v1")
        assert list(platform.feed) == [(e["nhip"], e["su_kien"]) for e in expected["thuc_nhan"]]
        print("Đạt: 8 tin, 18 biên nhận, 1 trả lời, 11 băm, 11 đầu vào và 11 lượt xử lý khớp.")


if __name__ == "__main__":
    main()
