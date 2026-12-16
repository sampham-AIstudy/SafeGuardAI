"""Compare inputs, decisions, commands and cards per tick across two Git trees."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from importlib.util import module_from_spec, spec_from_file_location

HERE = Path(__file__).resolve().parent
previous = HERE.parent / "d18-8818b37" / "doi_chieu.py"
spec = spec_from_file_location("kiem_truoc", previous)
prior = module_from_spec(spec)
spec.loader.exec_module(prior)
prior.LAB = "dc7d10c227086d00ce1b25228f24677e531fdcef"


def run():
    prior.check()
    with TemporaryDirectory() as work:
        sources = {mode: prior.snapshot(Path(work), rev)
                   for mode, rev in [("lab", prior.LAB), ("ref", prior.REF)]}
        for path in [HERE.parent / "d18-ab93893" / "phien-moi.json", HERE / "phien.json"]:
            saved = json.loads(path.read_text())
            for system in ("v1", "im_lang"):
                result = {}
                for mode, tree in sources.items():
                    raw = subprocess.check_output(
                        [sys.executable, "-I", str(previous), mode, str(tree), system],
                        input=json.dumps(saved["luong"]), text=True)
                    result[mode] = json.loads(raw)
                expected = result["ref"]
                for key in expected:
                    prior.equal(result["lab"][key], expected[key], (path.name, system, key))
                if system == "v1":
                    prior.equal(saved["dau_vao_va_vet"], expected["dau_vao_va_vet"], "vết quan sát")
                    commands = [{k: v for k, v in c.items() if k != "xac_nhan_ve"} for c in saved["lenh"]]
                    prior.equal(commands, expected["lenh"], "lệnh quan sát")
                print(path.name, system, "· lượt", len(expected["dau_vao_va_vet"]),
                      "· lệnh", len(expected["lenh"]), "· nhịp", len(expected["man_hinh"]))


if __name__ == "__main__":
    run()
