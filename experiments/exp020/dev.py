"""Generate and check six development outputs on independent prefixes."""
import json
import sys
from pathlib import Path
from .read import doc

ROOT = Path(__file__).resolve().parents[1]


def check():
    events = json.loads((ROOT / "exp017/dev_stream_tre2.json").read_text())["su_kien"]
    messages = []
    rows = []
    for e in events:
        if e["hoi_thoai"] != "h-113a5f07":
            continue
        if e["loai"] == "mo_hoi_thoai":
            names = e["ten"]
        elif e["loai"] == "tin":
            messages.append({"ref": f'{e["tin"]}@{e["ban"]}', "nguoi_gui": names[e["nguoi_gui"]],
                             "chu": e["noi_dung"], "nhan_ban": e["gio_giao"]})
            rows.append({"moc": e["gio_giao"], "tin": messages.copy()})
    assert len(rows) == 3
    results = []
    for prefix in rows:
        for branch in ("chu_de", "doi_tuong"):
            result = doc(prefix, branch)
            count = len(prefix["tin"])
            assert result["so_tin_doc"] == count
            assert result["ap_dung"] == ("cung_dich" if count == 3 else "chua_co_yeu_cau")
            if count >= 2:
                assert result["loi_kiem"]["dich"] == "7001 2345 6789"
            for span in result["can_cu"]:
                src, = (m["chu"] for m in prefix["tin"] if m["ref"] == span["ref"])
                assert 0 <= span["tu"] < span["den"] <= len(src)
            results.append({"tien_to": prefix, "nhanh": branch, "ra": result})
    for row in reversed(results):
        prefix, branch, expected = row.values()
        assert doc(prefix, branch) == expected
        mapping = {m["ref"]: f'dev-{i}@1' for i, m in enumerate(prefix["tin"])}
        changed = {**prefix, "tin": [{**m, "ref": mapping[m["ref"]]} for m in prefix["tin"]]}
        assert doc(changed, branch) == {**expected, "can_cu": [
            {**s, "ref": mapping[s["ref"]]} for s in expected["can_cu"]]}
    return results


if __name__ == "__main__":
    result = check()
    with Path(sys.argv[1]).open("x") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
