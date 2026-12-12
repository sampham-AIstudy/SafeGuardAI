"""Tái hiện trước/sau bốn lỗi D18 đợt 3 tại e056c09 (evaluation/messaging/d18-e056c09/README.md), cùng một kịch bản cho
mã nào cũng được: máy chủ HTTP thật của mã đó trên kho SQLite tạm (loopback, cổng trống), phần cửa sổ và Inspector chạy
đúng `static/chat-core.js` / `static/inspect-core.js` của chính mã đó bằng Node.

    git archive e056c09 | tar -x -C /tmp/ma-e056c09
    python3 evaluation/messaging/d18-e056c09-sua/tai_hien.py --ma /tmp/ma-e056c09 [--out truoc.json]
    python3 evaluation/messaging/d18-e056c09-sua/tai_hien.py --ma . [--out sau.json]

Ca 1: Sỏi thu quyền ảnh khi hộp chuyển tiếp của Mây đang mở; Mây gửi, không chạm ô quyền; vai Safeguard đọc ảnh ở bản sao.
Ca 2: chỉ ghi cửa sổ của mã đó có lưu quyền chữ cùng bản nháp hay không (switchDraft); hành vi xem kiểm thử và Chromium.
Ca 3: bản sao chuyển tiếp bị thu hồi; câu "được phép" của hàng chuyển tiếp trong Inspector, lúc chạy và sau mở lại.
Ca 4: Mây mở thẳng hội thoại với Bút; biên nhận cửa sổ định gửi chỉ từ danh sách hội thoại (chưa tải tin m6, m7).
Dữ liệu hư cấu, không mạng ngoài. Mã thoát 0 khi chạy xong (kết quả trước/sau nằm trong JSON, không phải đạt/không đạt).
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

# Chạy hàm của chat-core.js / inspect-core.js trong thư mục mã `ma`; đầu vào JSON qua stdin: {ma, ham, doi_so}.
NODE_JS = r"""
const fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const dir = path.join(input.ma, "simulator", "lab", "static");
const load = (names) => { const c = vm.createContext({ URL });
  for (const n of names) vm.runInContext(fs.readFileSync(path.join(dir, n), "utf8"), c, { filename: n }); return c; };
const C = vm.runInContext("ChatCore", load(["chat-core.js"]));
const I = vm.runInContext("({ forwardEvidence })", load(["common.js", "inspect-core.js"]));
const a = input.doi_so;
let out;
if (input.ham === "hop_chuyen_tiep") {          // mở hộp trên tin a.tin, chỉ giữ a.phan, bấm "Chuyển tiếp" tới a.den
  const m = a.trang_thai.tin.find((x) => x.tin === a.tin);
  const choices = C.forwardDefaults(m);
  for (const c of choices) c.chon = a.phan.includes(c.ma);
  out = { o: choices, than: C.forwardBody({ tin: m.tin, ban: m.ban, phan: m.phan, quyen_phan: m.quyen_phan }, choices, a.den) };
} else if (input.ham === "co_ham") {
  out = Object.fromEntries(a.map((n) => [n, typeof C[n] === "function"]));
} else if (input.ham === "cau_duoc_phep") {
  out = I.forwardEvidence("duoc_phep", a.row.duoc_phep, a.row, (id) => id);
} else if (input.ham === "bien_nhan_tu_danh_sach") {   // đúng biểu thức flushReceipts của mã đó, chưa tải hội thoại khác
  const s = a.trang_thai, seen = new Set(), pending = new Set();
  out = typeof C.windowReceipts === "function"
    ? { bieu_thuc: "windowReceipts(state, seen, visible, pending, otherViews rỗng)", muc: C.windowReceipts(s, seen, true, pending, new Map()),
        can_tai: C.conversationsToLoad(s.cac_hoi_thoai, s.hoi_thoai, pending) }
    : { bieu_thuc: "receiptsToSend(state.tin, ...).concat(otherReceipts(state.cac_hoi_thoai, ...))",
        muc: C.receiptsToSend(s.tin, seen, true, pending).concat(C.otherReceipts(s.cac_hoi_thoai, s.hoi_thoai, pending)) };
}
process.stdout.write(JSON.stringify(out === undefined ? null : out));
"""


def node(ma, ham, doi_so):
    done = subprocess.run([shutil.which("node"), "-e", NODE_JS], input=json.dumps({"ma": ma, "ham": ham, "doi_so": doi_so}),
                          capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise RuntimeError(done.stderr)
    return json.loads(done.stdout)


class Run:
    def __init__(self, ma):
        from simulator.lab.server import Handler, Lab
        self.Handler, self.Lab = Handler, Lab
        self.ma = ma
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

    def close(self):
        self.stop()
        self.dir.cleanup()

    def call(self, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.base + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request) as response:
                raw, status = response.read(), response.status
        except urllib.error.HTTPError as error:
            with error:
                raw, status = error.read(), error.code
        try:
            return status, json.loads(raw)
        except ValueError:
            return status, raw.decode(errors="replace")

    def ok(self, path, body=None):
        status, result = self.call(path, body)
        assert status == 200, (path, status, result)
        return result

    def tick(self, n=3):
        self.lab.tick_now(self.sid, n)

    def safeguard(self, tin, part):
        return self.call(f"{self.insp}/safeguard/tep?tin={tin}&phan={part}")[0]

    def source(self):
        samples = Path(self.ma) / "simulator" / "messaging" / "mau"
        files = [{"ten": n, "base64": base64.b64encode((samples / n).read_bytes()).decode()}
                 for n in ("bien-ban-hu-cau.docx", "hoa-don-hu-cau.png")]
        tin = self.ok(f"{self.b}/gui", {"ma_yeu_cau": "g1", "hoi_thoai": H1, "noi_dung": TEXT, "tep": files,
                                        "quyen": {"c1": True, "f1": False, "f2": True}})["tin"]
        self.tick()
        return tin


def case_forward(ma):
    run = Run(ma)
    try:
        tin = run.source()
        opened = run.ok(f"{run.a}/trang_thai?hoi_thoai={H1}")
        box = node(ma, "hop_chuyen_tiep", {"trang_thai": opened, "tin": tin, "phan": ["f2"], "den": H2})
        before = run.safeguard(tin, "f2")
        run.ok(f"{run.b}/quyen", {"ma_yeu_cau": "q1", "tin": tin, "doc_duoc": False, "phan": "f2"})
        made = run.ok(f"{run.a}/chuyen_tiep", {"ma_yeu_cau": "ct1", **box["than"]})
        return {"o_quyen_luc_mo_hop": box["o"], "than_yeu_cau": box["than"], "safeguard_doc_anh_nguon_truoc_thu": before,
                "safeguard_doc_anh_nguon_sau_thu": run.safeguard(tin, "f2"), "phan_ban_sao": made["phan"],
                "quyen_chon": made.get("quyen_chon"), "safeguard_doc_anh_ban_sao": run.safeguard(made["tin"], "f2")}
    finally:
        run.close()


def case_inspector(ma):
    run = Run(ma)
    try:
        tin = run.source()
        made = run.ok(f"{run.a}/chuyen_tiep", {"ma_yeu_cau": "ct1", "tin": tin, "den": H2, "phan": ["c1", "f1"],
                                                "quyen": {"c1": False, "f1": True}, "ban": 1})
        copy = made["tin"]
        run.tick()
        reads = [run.safeguard(copy, "f1")]
        run.ok(f"{run.a}/thu_hoi", {"ma_yeu_cau": "t1", "tin": copy})
        run.tick()
        reads.append(run.safeguard(copy, "f1"))
        out = {"safeguard_doc_f1_truoc_sau_thu_hoi": reads}
        for label in ("dang_chay", "sau_mo_lai"):
            if label == "sau_mo_lai":
                run.stop()
                run.start()
            layers = run.ok(f"{run.insp}/trang_thai")["bon_lop"][copy]
            row = next(r for r in layers["khac"] if r["loai"] == "chuyen_tiep")
            text = node(ma, "cau_duoc_phep", {"row": row})
            out[label] = {"cau_duoc_phep": text, "co_f1_duoc_o_ban_sao": "f1 được" in text.split(" · nguồn")[0],
                          "hang_phan": {p["ma"]: p["duoc_phep"]["ma"] for p in layers["phan"]}}
        return out
    finally:
        run.close()


def case_receipt(ma):
    run = Run(ma)
    try:
        run.tick(1)
        m6 = run.ok(f"{run.b}/gui", {"ma_yeu_cau": "g6", "hoi_thoai": H1, "noi_dung": "Số tài khoản của anh là 9988 7766 55"})["tin"]
        m7 = run.ok(f"{run.b}/gui", {"ma_yeu_cau": "g7", "hoi_thoai": H1,
                                     "noi_dung": "Anh đổi số tài khoản rồi, em chuyển 5 triệu vào stk 1234 5678 90 giúp anh gấp nhé"})["tin"]
        run.tick()
        open_h2 = run.ok(f"{run.a}/trang_thai?hoi_thoai={H2}")
        item = next(c for c in open_h2["cac_hoi_thoai"] if c["id"] == H1)
        plan = node(ma, "bien_nhan_tu_danh_sach", {"trang_thai": open_h2})
        plan["can_bao_nhan_trong_danh_sach"] = item.get("can_bao_nhan")
        plan["phan_hoi_co_noi_dung_m6_m7"] = "Số tài khoản" in json.dumps(open_h2, ensure_ascii=False)
        if plan["muc"]:
            run.ok(f"{run.a}/bien_nhan", {"muc": plan["muc"], "tab": "tab-tai-hien", "hien_thi": "visible", "tieu_diem": True})
            run.tick(1)
        views = {m["tin"]: m["bien_nhan"] for m in run.ok(f"{run.b}/trang_thai?hoi_thoai={H1}")["tin"]}
        plan["soi_thay"] = {m6: views.get(m6), m7: views.get(m7)}
        return plan
    finally:
        run.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ma", required=True)
    parser.add_argument("--out")
    args = parser.parse_args()
    ma = str(Path(args.ma).resolve())
    sys.path.insert(0, ma)
    commit = subprocess.run(["git", "-C", ma, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    result = {
        "ma": commit or Path(ma).name,
        "ca1_chuyen_tiep_mac_dinh": case_forward(ma),
        "ca2_quyen_ban_nhap": {"co_ham": node(ma, "co_ham", ["switchDraft", "draftOf"]),
                               "chat_js_luu_share_cung_ban_nhap": "switchDraft(drafts" in (Path(ma) / "simulator/lab/static/chat.js").read_text(encoding="utf-8")},
        "ca3_inspector_sau_thu_hoi": case_inspector(ma),
        "ca4_bien_nhan_tu_danh_sach": case_receipt(ma),
    }
    text = json.dumps(result, ensure_ascii=False, indent=1)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
