"""Check two Git revisions in independent Python processes from a repository with history."""
import io
import json
from collections import defaultdict
from dataclasses import asdict
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
LAB = "8818b370afb62d8db5ccab556233b346a7093b6f"
REF = "a67b8a560c963d8ccc939ef0175c35b510e677da"


def clean_row(row):
    # Verify application separately against the log and card at each tick.
    trace = {k: v for k, v in row.items() if k != "do"}
    if "gui" in trace:
        skip = {"giao_den_nen_tang_ms", "giao_den_hien_ms", "thuc", "hien_thi"}
        trace["gui"] = [{k: v for k, v in send.items() if k not in skip}
                        for send in row["gui"]]
    return trace


def observe(mode, source, stream, name):
    sys.path.insert(0, source)
    from simulator import feed

    problems = feed.validate(stream)
    assert not problems, problems
    events = stream["su_kien"]
    opening = events[0]
    members = opening["thanh_vien"]
    end = stream["ket_thuc"]
    screens = []
    if mode == "ref":
        from experiments.integrated.run import execute

        rows, plat = execute(stream, name)
        deliveries = iter(plat.feed)
        inputs = [None if r["loai"] == "hen_gio" else next(deliveries)[1] for r in rows]
        assert next(deliveries, None) is None
        for tick in range(end):
            visible = []
            for person in members:
                card = plat.screen(opening["hoi_thoai"], person, tick)
                value = asdict(card) if card else None
                if value:
                    value.pop("hien_tu")
                visible.append(value)
            screens.append(visible)
    else:
        from simulator.lab.engine import Engine

        live = Engine(name, stream["nen_tang"])
        schedule = defaultdict(list)
        known = set()
        for event in events:
            when = event["gio_giao"] if event["id"] in known else event["gio_phat"]
            schedule[when].append(event)
            known.add(event["id"])
        for tick in range(end):
            for event in schedule[tick]:
                live.add(event)
            live.step()
            visible = []
            for person in members:
                entry = live.screen_entry(person)
                visible.append(entry["the"] if entry else None)
            screens.append(visible)
        rows, plat, inputs = live.rows, live.plat, live.inputs

    records = []
    for command in plat.log:
        record = {k: v for k, v in command.items() if k not in {"dong_ho_ns", "ap_dung_ns"}}
        record.setdefault("phien_ban", None)
        record["da_ap_dung"] = command["ap_dung_ns"] is not None
        records.append(record)
    assert len(inputs) == len(rows)
    return {"dau_vao_va_vet": list(zip(inputs, map(clean_row, rows))),
            "lenh": records, "man_hinh": screens}


def snapshot(work, revision):
    source = work / revision
    source.mkdir()
    raw = subprocess.check_output(["git", "archive", revision, "simulator", "experiments/integrated"], cwd=HERE.parents[2])
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        archive.extractall(source, filter="data")
    return source


def equal(left, right, name):
    assert len(left) == len(right), (name, len(left), len(right))
    for i, (a, b) in enumerate(zip(left, right)):
        assert a == b, (name, i, a, b)


def check():
    fixture = json.loads((HERE.parent / "phong-ve.json").read_text())
    evidence = json.loads((HERE / "phien-ui.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        sources = {m: snapshot(Path(tmp), r) for m, r in [("ref", REF), ("lab", LAB)]}
        for title, stream in [("Phòng vẽ", fixture), ("Hai tab và Inspector", evidence["luong"])]:
            for system in ("v1", "im_lang"):
                result = {}
                for mode, source in sources.items():
                    raw = subprocess.check_output(
                        [sys.executable, "-I", __file__, mode, str(source), system],
                        text=True, input=json.dumps(stream))
                    result[mode] = json.loads(raw)
                oracle = result["ref"]
                for key, expected in oracle.items():
                    equal(result["lab"][key], expected, (title, system, key))
                if title == "Hai tab và Inspector" and system == "v1":
                    equal(evidence["dau_vao_va_vet"], oracle["dau_vao_va_vet"], "vết lưu từ trình duyệt")
                    commands = [{k: v for k, v in c.items() if k != "xac_nhan_ve"} for c in evidence["lenh"]]
                    equal(commands, oracle["lenh"], "lệnh lưu từ phiên trình duyệt")
                    assert [c["so"] for c in evidence["lenh"] if c["xac_nhan_ve"]] == [1, 3, 4]
                print(f"{title} / {system}: khớp {len(oracle['dau_vao_va_vet'])} lượt, "
                      f"{len(oracle['lenh'])} lệnh, thẻ cả hai vai ở {len(oracle['man_hinh'])} nhịp.")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        check()
    else:
        mode, path, system = sys.argv[1:]
        print(json.dumps(observe(mode, path, json.load(sys.stdin), system), ensure_ascii=False))
