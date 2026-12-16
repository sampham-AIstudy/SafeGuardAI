"""Capture fictional session checkpoints without window identity paths."""
import hashlib
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request

base, sid, step, outdir = sys.argv[1:]
assert base.startswith("http://127.0.0.1:")
inspect = "/api/inspect/" + sid


def read(path):
    try:
        with urllib.request.urlopen(base + path) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def obj(path):
    status, body = read(path)
    assert status == 200, (path.split("/")[-1], status)
    return json.loads(body)


def access(path):
    status, body = read(path)
    return {"http": status, **({"bam": hashlib.sha256(body).hexdigest(), "byte": len(body)}
                               if status == 200 else json.loads(body))}


def without_urls(value):
    if isinstance(value, list):
        return [without_urls(v) for v in value]
    if isinstance(value, dict):
        return {k: without_urls(v) for k, v in value.items() if k != "url" or not str(v).startswith("/api/chat/")}
    return value


state = obj(inspect + "/trang_thai")
chat = {k: "/api" + v for k, v in state["phien"]["cua_so"].items()}
h1, h2 = "hoi-thoai-1", "hoi-thoai-2"
roles = {role + "/" + conv: without_urls(obj(chat[role] + "/trang_thai?hoi_thoai=" + conv))
         for role, conv in [("A", h1), ("B", h1), ("A", h2), ("C", h2)]}
file_checks = {}
for name, prefix in [("B", chat["B"]), ("C", chat["C"]), ("Safeguard", inspect + "/safeguard")]:
    for msg, part in [("m1", "f1"), ("m1", "f2"), ("m2", "f1"), ("m4", "f2")]:
        file_checks[f"{name}/{msg}/{part}"] = access(f"{prefix}/tep?tin={msg}&phan={part}")
denied = {role + "/" + route: read(f"{chat[role]}/{route}?hoi_thoai={conv}")[0]
          for role, conv in [("B", h2), ("C", h1)] for route in ("the", "trang_thai")}
state = obj(inspect + "/trang_thai")
sample = {"vai": roles, "tep": file_checks, "hoi_thoai_khac": denied, "bon_lop": state["bon_lop"],
          "truy_cap": state["truy_cap"], "thuc_nhan": obj(inspect + "/dau_vao")["luot"],
          "vet": [r["dong"] for r in state["dong"]], "the": state["man_hinh_hoi_thoai"],
          "khoi_phuc": state["phien"]["khoi_phuc"]}
out = Path(outdir)
out.mkdir(exist_ok=True)
(out / (step + ".json")).write_text(json.dumps(sample, ensure_ascii=False, indent=1))
(out / "nen-tang.json").write_text(json.dumps(obj(inspect + "/nen_tang"), ensure_ascii=False, indent=1))
print(step, len(sample["vet"]), {k:v["http"] for k,v in file_checks.items()})
