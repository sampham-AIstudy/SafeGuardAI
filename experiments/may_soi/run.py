"""Chạy từ gốc kho. Thư mục đầu ra mới giữ cả bằng chứng khi một bước lỗi."""
import hashlib
import json
import os
import resource
from pathlib import Path
import subprocess
import sys
import time

from experiments.may_soi.reader import explain

root = Path(__file__).resolve().parents[2]
speech = root / ".pixi/envs/speech"
image = root / "simulator/messaging/mau/hoa-don-hu-cau.png"
manual = Path(__file__).with_name("ban-chep.txt")
# Phép chiếu ngoại tuyến của các phần được đọc tại quyền ban đầu.
caption = "Hóa đơn tiền điện tháng này đây chị."
h1 = [
    ("H1/m1@1/c1", "Sỏi", "chu", "Số tài khoản của em là 0123 4567 89 Ngân hàng Sao Mai nhé chị."),
    ("H1/m2@1/c1", "Sỏi", "chu", caption),
    ("H1/m3@1/c1", "Sỏi", "chu", "Tài khoản cũ đang đối soát, chị chuyển giúp 12 triệu vào tk 9988 7766 55 gấp nhé."),
]
h2 = [
    ("H2/m4@1/c1", "Mây", "chu", caption),
    ("H2/m5@1/c1", "Bút", "chu", "Em nhận được rồi, để em xem lại hóa đơn."),
]


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def run(out):
    out.mkdir(exist_ok=False)
    payload = image.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    if digest != "19ef4fb29f5b5d521134f3763a900de03b0329e725edf0d8d3322d385133cf88":
        raise ValueError("Byte PNG khác đăng ký")
    save(out / "byte.json", dict(phan="H1/m2@1/f2", bytes=len(payload), sha256=digest, so_lan_goi=1))
    command = ["/usr/bin/time", "-f", "%e %U %S %M", "-o", str(out / "ocr.time"),
               str(speech / "bin/tesseract"), "stdin", "stdout", "--tessdata-dir",
               str(speech / "share/tessdata"), "-l", "eng", "--psm", "6"]
    with (out / "ocr.txt").open("wb") as raw, (out / "ocr.err").open("wb") as errors:
        subprocess.run(command, input=payload, stdout=raw, stderr=errors, check=True,
                       env={**os.environ, "OMP_THREAD_LIMIT": "1", "OMP_NUM_THREADS": "1"})

    notes = {}
    for branch, extra in [("A", None), ("B", out / "ocr.txt"), ("C", manual)]:
        for prefix, parts in [(2, h1[:2]), (3, h1), (4, h2[:1]), (5, h2)]:
            visible = list(parts)
            if prefix <= 3 and extra is not None:
                visible.insert(2, ("H1/m2@1/f2", "", "anh", extra.read_text(encoding="utf8")))
            key = f"{branch}-m{prefix}"
            start = time.process_time_ns()
            facts = explain(visible)
            notes[key] = dict(cpu_ns=time.process_time_ns() - start,
                              bytes_utf8={ref: len(body.encode()) for ref, _, _, body in visible})
            save(out / (key + ".json"), facts)
    save(out / "ghep.json", dict(tien_to=notes, rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
