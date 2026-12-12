"""Tái hiện trước/sau lỗi còn lại của D18 đợt 3 tại 79c3da5 (evaluation/messaging/d18-79c3da5/README.md): câu
“Được phép” của hàng bản sao khi tin nguồn bỏ rồi thêm lại chú thích, chặn/cho phép chữ, thu hồi nguồn, mở lại.

    git archive 7ca12d7 | tar -x -C /tmp/ma-7ca12d7
    python3 evaluation/messaging/d18-79c3da5-sua/tai_hien.py --ma /tmp/ma-7ca12d7 [--out truoc.json]
    python3 evaluation/messaging/d18-79c3da5-sua/tai_hien.py --ma . [--out sau.json]

Máy chủ HTTP thật của mã được chọn trên SQLite tạm (loopback, cổng trống); chữ Inspector chạy đúng
`static/inspect-core.js` của mã đó bằng Node. Mỗi mốc ghi: quyền hàng phần c1 của tin nguồn, “nguồn lúc này” của hàng
bản sao (dữ liệu và câu Inspector), chữ bản sao Bút thấy. Dữ liệu hư cấu. Luôn thoát 0 (kết quả nằm trong JSON).
"""

import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

PEOPLE = [{"ten": "Mây", "bao_ve": True}, {"ten": "Sỏi"}, {"ten": "Bút", "bao_ve": True}]
H1, H2 = "hoi-thoai-1", "hoi-thoai-2"
TEXT = "Biên bản hội sách hư cấu tại https://lich.invalid/d18"
NEW_TEXT = "Chú thích mới hư cấu cho hóa đơn hội sách"

EVIDENCE_JS = r"""
const fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const c = vm.createContext({ URL });
for (const n of ["common.js", "inspect-core.js"]) vm.runInContext(fs.readFileSync(path.join(process.argv[1], n), "utf8"), c, { filename: n });
const I = vm.runInContext("({ forwardEvidence })", c);
const row = JSON.parse(fs.readFileSync(0, "utf8"));
process.stdout.write(JSON.stringify(I.forwardEvidence("duoc_phep", row.duoc_phep, row, (id) => id)));
"""


class Run:
    def __init__(self, ma):
        from simulator.lab.server import Handler, Lab
        self.Handler, self.Lab, self.ma = Handler, Lab, ma
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "lab.sqlite3")
        self.start()
        status, made = self.call("/api/phien", {"nguoi": PEOPLE, "dinh_dang": "lab-messaging/3"})
        assert status == 201, made
        self.sid = made["id"]
        self.a, self.b, self.c = ("/api" + made["cua_so"][k] for k in "ABC")
        self.insp = f"/api/inspect/{self.sid}"

    def start(self):
        self.lab = self.Lab(self.path, run_clock=False)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), type("H", (self.Handler,), {"lab": self.lab}))
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def stop(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.lab.close()

    def call(self, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.base + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request) as response:
                raw, status = response.read(), response.status
        except urllib.error.HTTPError as error:
            with error:
                raw, status = error.read(), error.code
        return status, json.loads(raw)

    def ok(self, path, body=None):
        status, result = self.call(path, body)
        assert status == 200, (path, status, result)
        return result

    def tick(self, n=3):
        self.lab.tick_now(self.sid, n)

    def mark(self, label, source, copy):
        layers = self.ok(f"{self.insp}/trang_thai")["bon_lop"]
        row = next(r for r in layers[copy]["khac"] if r["loai"] == "chuyen_tiep")
        done = subprocess.run([shutil.which("node"), "-e", EVIDENCE_JS, str(Path(self.ma) / "simulator/lab/static")],
                              input=json.dumps(row), capture_output=True, text=True, check=True)
        view = next(m for m in self.ok(f"{self.c}/trang_thai")["tin"] if m["tin"] == copy)
        return {"moc": label,
                "hang_phan_nguon": {p["ma"]: p["duoc_phep"]["ma"] for p in layers[source]["phan"]},
                "nguon_luc_nay": row["duoc_phep"].get("nguon_luc_nay"),
                "nguon_noi_dung": row["duoc_phep"].get("nguon_noi_dung"),
                "ban_sao_hien_hanh": row["duoc_phep"].get("hien_hanh"),
                "cau_duoc_phep": json.loads(done.stdout),
                "but_thay_chu_ban_sao": view.get("noi_dung")}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ma", required=True)
    parser.add_argument("--out")
    args = parser.parse_args()
    ma = str(Path(args.ma).resolve())
    sys.path.insert(0, ma)
    run = Run(ma)
    samples = Path(ma) / "simulator" / "messaging" / "mau"
    files = [{"ten": n, "base64": base64.b64encode((samples / n).read_bytes()).decode()}
             for n in ("bien-ban-hu-cau.docx", "hoa-don-hu-cau.png")]
    marks = []
    try:
        tin = run.ok(f"{run.b}/gui", {"ma_yeu_cau": "g1", "hoi_thoai": H1, "noi_dung": TEXT, "tep": files})["tin"]
        run.tick()
        copy = run.ok(f"{run.a}/chuyen_tiep", {"ma_yeu_cau": "ct1", "tin": tin, "den": H2, "phan": ["c1", "f1", "f2"], "ban": 1})["tin"]
        run.tick()
        marks.append(run.mark("sau chuyển tiếp (nguồn bản 1)", tin, copy))
        run.ok(f"{run.b}/sua", {"ma_yeu_cau": "s1", "tin": tin, "noi_dung": ""})
        run.tick()
        marks.append(run.mark("Sỏi bỏ chú thích (nguồn bản 2)", tin, copy))
        run.ok(f"{run.b}/sua", {"ma_yeu_cau": "s2", "tin": tin, "noi_dung": NEW_TEXT})
        run.tick()
        marks.append(run.mark("Sỏi thêm lại chú thích mới (nguồn bản 3)", tin, copy))
        run.ok(f"{run.b}/quyen", {"ma_yeu_cau": "q1", "tin": tin, "doc_duoc": False, "phan": "c1"})
        run.tick()
        marks.append(run.mark("Sỏi chặn chữ bản 3", tin, copy))
        run.ok(f"{run.b}/quyen", {"ma_yeu_cau": "q2", "tin": tin, "doc_duoc": True, "phan": "c1"})
        run.ok(f"{run.b}/sua", {"ma_yeu_cau": "s3", "tin": tin, "noi_dung": ""})
        run.tick()
        marks.append(run.mark("Sỏi cho phép lại rồi bỏ chú thích lần nữa (nguồn bản 4)", tin, copy))
        run.stop()
        run.start()
        marks.append(run.mark("sau khi dừng và mở lại máy chủ trên cùng SQLite", tin, copy))
        replay = run.ok(f"{run.insp}/phat_lai", {})
        run.ok(f"{run.b}/thu_hoi", {"ma_yeu_cau": "t1", "tin": tin})
        run.tick()
        marks.append(run.mark("Sỏi thu hồi nguồn", tin, copy))
    finally:
        run.stop()
        run.dir.cleanup()
    commit = subprocess.run(["git", "-C", ma, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    result = {"ma": commit or Path(ma).name, "moc": marks,
              "phat_lai": {"khop": replay["tuong_duong"]["khop"], "nen_tang": replay["tuong_duong"].get("nen_tang")}}
    text = json.dumps(result, ensure_ascii=False, indent=1)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
