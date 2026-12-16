"""Run the fixed V1 baseline on each SGC-250 prefix and invoke the locked scorer."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic

from experiments.integrated.v1 import V1


def first_warning(contact, messages):
    system = V1()
    base = {"hoi_thoai": "chat"}
    system.handle(dict(base, id="open", loai="mo_hoi_thoai", thanh_vien=["contact", "user"],
                       bao_ve=["user"], ten={"contact": contact["display_name"], "user": "user"},
                       danh_ba={"user": ["contact"] if contact["is_saved_contact"] else []}), 0)
    for i, msg in enumerate(messages):
        if msg["index"] != i:
            raise ValueError("Sai thứ tự tin")
        event = dict(base, id=str(i), tin=str(i), ban=1, loai="tin", nguoi_gui=msg["role"],
                     noi_dung=msg["text"], gio_phat=i, gio_giao=i)
        output = system.handle(event, i)
        if any(cmd["hanh_dong"] == "tao" and cmd["nguoi_nhan"] == "user"
               for cmd, _ in output.commands):
            return i
    return None


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private_run", type=Path)
    out = parser.parse_args().private_run
    os.umask(0o077)
    out.mkdir(parents=True, exist_ok=False)
    root = Path("data/benchmarks/SGC-250/synthetic-v1")
    manifest = json.loads((root / "manifest.json").read_text())
    data = root / "conversations.jsonl"
    if digest(data) != manifest["conversations_sha256"]:
        raise ValueError("Băm dữ liệu khác bản khóa")
    pred = out / "predictions.jsonl"
    with data.open() as source, pred.open("x") as target:
        for line in source:
            row = json.loads(line)
            start = monotonic()
            observed = row["input"]
            try:
                warning = first_warning(observed["contact"], observed["messages"])
                status = "ok"
            except (KeyError, TypeError, ValueError):
                warning, status = None, "error"
            target.write(json.dumps(dict(id=row["id"], first_warning=warning, status=status,
                resources=dict(model_calls=0, tokens=0, tool_calls=0, elapsed_seconds=monotonic()-start))) + "\n")
    run = out / "manifest.json"
    run.write_text(json.dumps(dict(testset_version=manifest["testset_version"],
                                  dataset_sha256=digest(data), predictions_sha256=digest(pred))))
    subprocess.run([sys.executable, "-I", "evaluation/private/SGC-250/tools/score.py",
                    "--data", data, "--manifest", root / "manifest.json", "--predictions", pred,
                    "--run-manifest", run, "--out", out / "aggregate.json"], check=True)


if __name__ == "__main__":
    main()
