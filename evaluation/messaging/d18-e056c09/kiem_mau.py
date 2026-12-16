"""Change and revoke permissions in a copy of the session from step 6d."""
import hashlib
import json
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

sample = json.loads(Path(sys.argv[1]).read_text())
base = "http://127.0.0.1:8765"
assert sample["inspector"].startswith(base + "/inspect/")
inspect = base + "/api" + urlsplit(sample["inspector"]).path
a = base + "/api" + urlsplit(sample["cua_so"]["Mây"]).path
source = sample["ban_sao"]["chuyen_tiep"]["tin"]
copy = sample["ban_sao"]["tin"]


def read(tin):
    try:
        with urlopen(inspect + f"/safeguard/tep?tin={tin}&phan=f1") as resp:
            return [resp.status, hashlib.sha256(resp.read()).hexdigest()]
    except HTTPError as error:
        return [error.code, json.load(error)["loi"]]


result = []
for i, allowed in enumerate([None, True, False]):
    if allowed is not None:
        body = {"ma_yeu_cau": f"doc-lap-{i}", "tin": copy, "phan": "f1", "doc_duoc": allowed}
        with urlopen(Request(a + "/quyen", data=json.dumps(body).encode(),
                             headers={"Content-Type": "application/json"})) as r:
            assert r.status == 200
    result.append({"nguon": read(source), "ban_sao": read(copy)})
assert [x["ban_sao"][0] for x in result] == [403, 200, 403]
assert all(x["nguon"][0] == 403 for x in result)
assert result[1]["ban_sao"][1] == hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest()
with urlopen(inspect + "/trang_thai") as response:
    state = json.load(response)
cards = {p: {c: bool(row and row["the"]) for c,row in convs.items()}
         for p,convs in state["man_hinh_hoi_thoai"].items()}
assert cards == {"A": {"hoi-thoai-1": True, "hoi-thoai-2": False}, "B": {"hoi-thoai-1": False},
                 "C": {"hoi-thoai-2": False}}
print(json.dumps({"so_tin":len(state["tin"]), "the":cards, "mo_pdf":result},ensure_ascii=False,indent=1))
