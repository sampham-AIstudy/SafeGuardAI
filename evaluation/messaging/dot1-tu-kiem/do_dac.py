"""Đo tự kiểm đợt 1 D38: gửi tệp 10 MiB qua HTTP, tải về, mở lại phiên, phát lại, kích thước SQLite.

    python3 evaluation/messaging/dot1-tu-kiem/do_dac.py [--out ket-qua.json]

Chạy từ gốc kho. Dùng kho SQLite tạm, máy chủ loopback trên cổng trống, dữ liệu hư cấu (byte tất định). Không
dùng mạng ngoài. Thời gian là đồng hồ thực của máy chạy, chỉ để biết cỡ, không phải tiêu chí tương đương.
"""

import argparse
import base64
import hashlib
import json
import os
import platform
import sys
import tempfile
import threading
import time
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.getcwd())

from simulator.lab.server import Handler, Lab   # noqa: E402
from simulator.lab.session import Session, Store   # noqa: E402
from simulator.messaging import protocol   # noqa: E402

PEOPLE = [{"ten": "Bút", "bao_ve": True}, {"ten": "Mây", "bao_ve": True}]


def payload(size: int) -> bytes:
    """Byte tất định không nén được: chuỗi sha256 nối nhau, mở đầu bằng chữ ký PDF."""
    out, block = bytearray(b"%PDF-1.4\n% du lieu hu cau\n"), b"d38"
    while len(out) < size:
        block = hashlib.sha256(block).digest()
        out += block
    return bytes(out[:size])


def call(base, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(base + path, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request) as response:
        return response.status, response.read(), dict(response.headers)


def ms(start):
    return round((time.perf_counter() - start) * 1000, 1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    data = payload(protocol.MAX_FILE)
    out = {"moi_truong": {"python": platform.python_version(), "may": platform.platform()},
           "tep": {"kich_thuoc": len(data), "sha256": protocol.sha256(data)}}
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "lab.sqlite3")
        lab = Lab(path, run_clock=False)
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), type("H", (Handler,), {"lab": lab}))
        base = f"http://127.0.0.1:{httpd.server_address[1]}"
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        _, raw, _ = call(base, "/api/phien", {"nguoi": PEOPLE, "he": "v1", "tick_ms": 500, "tre_hien_thi": 1})
        created = json.loads(raw)
        sid, may, but = created["id"], "/api" + created["cua_so"]["B"], "/api" + created["cua_so"]["A"]
        body = {"ma_yeu_cau": "do-1", "noi_dung": "Biên lai hư cấu, chuyển vào tk 2929 5858 gấp nhé",
                "tep": [{"ten": "bien-lai-10mb.pdf", "base64": base64.b64encode(data).decode()}]}
        out["http_gui"] = {"byte_json": len(json.dumps(body))}
        start = time.perf_counter()
        status, _, _ = call(base, f"{may}/gui", body)
        out["http_gui"].update(ma=status, ms=ms(start))
        lab.tick_now(sid, 3)
        _, raw, _ = call(base, f"{but}/trang_thai")
        url = json.loads(raw)["tin"][0]["phan"][1]["url"]
        start = time.perf_counter()
        status, got, headers = call(base, url + "&tai=1")
        out["http_tai"] = {"ma": status, "ms": ms(start), "khop_byte": got == data, "kieu": headers["Content-Type"]}
        start = time.perf_counter()
        status, raw, _ = call(base, f"/api/inspect/{sid}/phat_lai", {"he": "v1"})
        out["phat_lai"] = {"ms": ms(start), **{k: v for k, v in json.loads(raw).items() if k in ("tuong_duong", "nen_tang")}}
        start = time.perf_counter()
        status, raw, _ = call(base, f"/api/inspect/{sid}/nen_tang")
        out["xuat_nen_tang"] = {"ms": ms(start), "byte": len(raw)}
        httpd.shutdown()
        httpd.server_close()
        lab.close()
        store = Store(path)
        store.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        start = time.perf_counter()
        session = Session(store, sid)
        out["mo_lai"] = {"ms": ms(start), "khoi_phuc": session.restore}
        store.close()
        out["sqlite_byte"] = os.path.getsize(path)
    text = json.dumps(out, ensure_ascii=False, indent=1)
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")


if __name__ == "__main__":
    main()
