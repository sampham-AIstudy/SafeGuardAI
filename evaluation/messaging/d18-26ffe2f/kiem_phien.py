"""Capture an HTTP checkpoint, stop the server and replay that point independently in SQLite."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.request import urlopen

sys.path.insert(0, str(Path.cwd()))
from simulator.lab.engine import normalize_row
from simulator.lab.session import Session, Store
from simulator.messaging.replay import run


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def snap(port, sid):
    root = f"http://127.0.0.1:{port}/api/inspect/{sid}/"
    def get(path):
        with urlopen(root + path, timeout=60) as response:
            return json.load(response)
    stream = get("nen_tang")
    before = get("luong")
    rows = get("trang_thai")["dong"]
    inputs = get("dau_vao")["luot"]
    result = {"phien": sid, "ket_thuc": stream["ket_thuc"], "bam_goi_day_du": digest(stream),
              "bam_su_kien_v1": digest(before["su_kien"]), "so_luot": len(rows),
              "bam_vet": digest([normalize_row(r["dong"]) for r in rows]),
              "bam_dau_vao": digest([[x["nhip"], x["su_kien"]] for x in inputs]),
              "so_tai_san": len(stream["tai_san"])}
    if stream["tai_san"]:
        result["ten_va_quyen"] = []
        for part in ("f1", "f2"):
            try:
                with urlopen(root + "safeguard/tep?tin=m1&phan=" + part) as response:
                    data = response.read()
                    result["ten_va_quyen"].append([part, response.status, hashlib.sha256(data).hexdigest()])
            except HTTPError as err:
                result["ten_va_quyen"].append([part, err.code, None])
        expected = hashlib.sha256(Path("simulator/messaging/mau/clip-hu-cau.mp4").read_bytes()).hexdigest()
        assert result["ten_va_quyen"] == [["f1", 403, None], ["f2", 200, expected]]
        result["bon_lop"] = get("trang_thai")["bon_lop"]["m1"]["phan"]
    return result


def reopen(path, snaps):
    store = Store(path)
    out = []
    try:
        for old in snaps:
            sid = old["phien"]
            s = Session(store, sid)
            assert s.restore["khop"] and s.restore["chieu_khop"]
            bundle = s.export_platform(end=old["ket_thuc"])
            assert digest(bundle) == old["bam_goi_day_du"]
            replay = run(bundle)
            assert not replay["loi"] and not replay["tep"]["thieu"]
            assert all(k == v for k, v in replay["tep"]["bam"].items())
            assert digest(replay["luong_v1"]["su_kien"]) == old["bam_su_kien_v1"]
            assert digest(replay["mo_phong"]["vet"]) == old["bam_vet"]
            assert digest(replay["mo_phong"]["dau_vao"]) == old["bam_dau_vao"]
            assert s.replay("v1")["tuong_duong"]["khop"]
            entry = {**old, "khoi_phuc": s.restore, "bam_tai_san": replay["tep"]["bam"], "phat_lai_khop": True}
            if old["so_tai_san"]:
                op, = [op for op in s.ops if op["loai"] == "gui"]
                events = op["du_lieu"]["nen_tang"]
                assert [e["loai"] for e in events] == ["quyen", "tin"]
                assert events[0]["phan"] == "f1" and events[0]["doc_duoc"] is False
                names = [p["ten"] for p in events[1]["phan"] if p["loai"] == "tep"]
                assert names == ["hoa-don-hu-cau.pdf", "clip-hu-cau.mp4"]
                entry["thao_tac_gui"] = events
            out.append(entry)
    finally:
        store.close()
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="mode", required=True)
    p = subs.add_parser("chup")
    p.add_argument("port", type=int)
    p.add_argument("sessions", nargs="+")
    p = subs.add_parser("mo")
    p.add_argument("db")
    p.add_argument("snapshots", type=Path)
    args = parser.parse_args()
    result = ([snap(args.port, sid) for sid in args.sessions] if args.mode == "chup" else
              reopen(args.db, json.loads(args.snapshots.read_text())))
    print(json.dumps(result, ensure_ascii=False, indent=2))
