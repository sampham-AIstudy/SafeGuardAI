"""Đối chiếu các phiên của phien_mau.py sau khi Minh gửi lại PDF với quyền mặc định."""
import hashlib
import json
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def run(port):
    base = f"http://127.0.0.1:{port}"
    pdf = Path("simulator/messaging/mau/hoa-don-hu-cau.pdf").read_bytes()
    sha = hashlib.sha256(pdf).hexdigest()

    def read(path, data=None):
        body = json.dumps(data).encode() if data is not None else None
        req = Request(base + path, body, {"Content-Type": "application/json"})
        try:
            with urlopen(req, timeout=15) as res:
                return res.status, res.read()
        except HTTPError as err:
            with err:
                return err.code, err.read()

    def document(path, data=None):
        code, body = read(path, data)
        assert code == 200, (path, code)
        return json.loads(body)

    result = {}
    sessions = document("/api/phien")
    assert sorted(s["ten"] for s in sessions) == ["Phiên gửi lại", "Phiên quan sát"]
    for s in sessions:
        name = s["ten"]
        root = "/api/inspect/" + s["id"]
        state = document(root + "/trang_thai")
        expected = ["m1", "m2"] if name == "Phiên gửi lại" else ["m1"]
        assert [m["tin"] for m in state["tin"]] == expected
        assert state["byte"]["hong"] == state["byte"]["thieu"] == []
        assert state["gioi_han"]["da_dung"] == len(pdf)
        layers = {}
        for tin in expected:
            part = next(p for p in state["bon_lop"][tin]["phan"] if p["ma"] == "f1")
            view = [part["ton_tai"]["byte"], part["duoc_phep"]["ma"],
                    part["thuc_nhan"]["ma"], part["xu_ly"]["ma"]]
            allowed = tin == "m2"
            assert view == ["du", "duoc" if allowed else "bi_che", "khong_giao", "chua_ho_tro"]
            status, data = read(f"{root}/safeguard/tep?tin={tin}&phan=f1")
            if allowed:
                assert status == 200 and data == pdf
            else:
                assert status == 403 and json.loads(data)["loi"] == "khong_co_quyen"
            layers[tin] = {"bon_lop": view, "http_safeguard": status}
        opened = []
        windows = state["phien"]["cua_so"]
        assert set(windows) == {"A", "B"}
        for role, window in sorted(windows.items()):
            chat = document("/api" + window + "/trang_thai")
            assert [m["tin"] for m in chat["tin"]] == expected
            for msg in chat["tin"]:
                p = next(p for p in msg["phan"] if p["ma"] == "f1")
                assert "byte_loi" not in p
                status, data = read(p["url"])
                assert status == 200 and data == pdf
                opened.append([role, msg["tin"], status, len(data), hashlib.sha256(data).hexdigest()])
        replay = document(root + "/phat_lai", {"he": "v1", "ma_yeu_cau": "doi-chieu"})
        same = replay["tuong_duong"]
        assert same["khop"] and same["nen_tang"]["byte_tep"] and same["nen_tang"]["chieu_v1"]
        restore = state["phien"]["khoi_phuc"]
        assert restore["khop"] and restore["chieu_khop"]
        result[name] = {"bon_lop_va_quyen": layers, "mo_tu_chat": opened, "byte_luc_mo_phien": restore["tep"],
                        "kiem_byte_hien_tai": state["byte"], "phat_lai": same}
    return {"sha256_mau": sha, "phien": result}


if __name__ == "__main__":
    print(json.dumps(run(int(sys.argv[1])), indent=2, ensure_ascii=False))
