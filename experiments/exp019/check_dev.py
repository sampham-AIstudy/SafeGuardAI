"""Check the public artifacts produced by running the CLI on two development batches."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from experiments.exp019.run import evaluate


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(batch, baseline, result):
    assert result["schema"] == "d19-xac-nhan-out/1"
    assert len(batch["ca"]) == len(baseline["ca"]) == len(result["ca"])
    for case, old, new in zip(batch["ca"], baseline["ca"], result["ca"], strict=True):
        assert case["ca"] == old["ca"] == new["ca"]
        assert new["tai_s"] == old["tai_s"]
        assert new["nhanh"]["cu"]["tho"] == old["nhanh"]["giu_doan"]["ket_qua"]
        varied = deepcopy(case)
        varied["tin"][2]["chu"] = ""
        assert evaluate(varied)["tai_s"] == new["tai_s"]
        for branch in new["nhanh"].values():
            for initial, role in zip(new["tai_s"]["vai"], branch["tho"]["vai"], strict=True):
                if initial["id"] is not None:
                    assert role == {"id": initial["id"], "nguon": [new["tai_s"]["s"]]}
            excerpt = branch["tho"]["vet"]["doan_q"]
            if excerpt:
                start, end, text = excerpt
                assert case["tin"][2]["chu"][start:end] == text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("out_dev", type=Path)
    parser.add_argument("out_open", type=Path)
    args = parser.parse_args()
    archive = args.archive
    dev = read(Path(__file__).parents[1] / "exp018" / "dev.json")
    public = read(archive / "input.json")
    dev_result, public_result = read(args.out_dev), read(args.out_open)
    check(dev, read(archive / "dev-out.json"), dev_result)
    check(public, read(archive / "out.json"), public_result)
    by_id = {c["ca"]: c for c in dev_result["ca"]}
    for label in ("d1", "d6"):
        selected = by_id[label]["nhanh"]["luat"]
        assert selected["chon"] == {"o": 1, "id": "h"}
        assert selected["tho"]["vai"][1]["nguon"] == [
            {"tin": "s", "ban": 1}, {"tin": "q", "ban": 1}]
    for label in ("d2", "d8"):
        assert by_id[label]["nhanh"]["luat"]["chon"] is None
    assert by_id["d1"]["nhanh"]["luat"]["tho"]["vet"]["nham"]["tin"] == "s"
    assert by_id["d2"]["nhanh"]["luat"]["tho"]["vet"]["nham"]["tin"] == "i"
    rows = {c["ca"]: c for c in public_result["ca"]}
    gold = {c["ca"]: c for c in read(archive / "gold.json")["ca"]}
    recovered = 0
    for case in read(archive / "scores.json")["tung_ca"]:
        for item in case["vai"]:
            if item["loi_dau_o_sai_Q_giu"] != "cap_nhat_Q":
                continue
            n = item["o"]
            expected = gold[case["ca"]]["Q"][n]
            result = rows[case["ca"]]["nhanh"]["luat"]
            assert result["chon"] == {"o": n, "id": expected["gia_tri"]}
            assert result["tho"]["vai"][n]["nguon"] in expected["nguon_hop_le"]
            recovered += 1
    assert recovered == 6 and len(by_id) == 9 and len(rows) == 20
    print("Đối chứng trùng 29/29 ca. Sáu ca hồi quy đủ người, vai và nguồn.")
    for path in (args.out_dev, args.out_open):
        print(path.name, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
