"""Sinh tệp mẫu hư cấu cho đợt 1 D38 (chỉ thư viện chuẩn, tất định).

    PYTHONPATH=. python3 -m simulator.messaging.mau.tao_mau

Ghi vào thư mục này: ảnh hóa đơn PNG, PDF hóa đơn, PDF lịch câu lạc bộ, CSV và ZIP thông thường. Mọi tên, số
tài khoản và số tiền đều hư cấu.
"""

import io
from pathlib import Path
import struct
import zipfile
import zlib

HERE = Path(__file__).resolve().parent

# Phông 5x7 tối thiểu cho chữ in hoa không dấu, số và vài dấu câu.
GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001", "I": "01110 00100 00100 00100 00100 00100 01110",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100", "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110", "2": "01110 10001 00001 00010 00100 01000 11111",
    "3": "11110 00001 00001 01110 00001 00001 11110", "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110", "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000", "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100", ":": "00000 00100 00100 00000 00100 00100 00000",
    ".": "00000 00000 00000 00000 00000 01100 01100", "-": "00000 00000 00000 11111 00000 00000 00000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}
INVOICE = ["HOA DON HU CAU", "CLB VE PHONG XANH", "", "SO TIEN: 12.000.000 D", "TK NHAN: 2929 5858",
           "NOI DUNG: PHI BUOI VE", "", "DU LIEU HU CAU"]


def png(width: int, height: int, pixels: bytearray, *, compression: int = 9) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + bytes(pixels[y * width * 3:(y + 1) * width * 3]) for y in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, compression)) + chunk(b"IEND", b""))


def invoice_png() -> bytes:
    scale, pad, line_h = 3, 24, 30
    width = pad * 2 + max(len(line) for line in INVOICE) * 6 * scale
    height = pad * 2 + len(INVOICE) * line_h + 20
    pixels = bytearray([250, 248, 240] * width * height)

    def dot(x, y, color):
        if 0 <= x < width and 0 <= y < height:
            pixels[(y * width + x) * 3:(y * width + x) * 3 + 3] = bytes(color)
    for x in range(width):                                   # khung và dải màu đầu hóa đơn
        for y in range(height):
            if x < 4 or y < 4 or x >= width - 4 or y >= height - 4:
                dot(x, y, (47, 111, 237))
            elif y < pad + line_h - 6:
                dot(x, y, (232, 240, 255))
    for row, line in enumerate(INVOICE):
        for col, ch in enumerate(line):
            glyph = GLYPHS[ch].split()
            for gy, bits in enumerate(glyph):
                for gx, bit in enumerate(bits):
                    if bit == "1":
                        for sy in range(scale):
                            for sx in range(scale):
                                dot(pad + (col * 6 + gx) * scale + sx, pad + row * line_h + gy * scale + sy, (29, 36, 51))
    return png(width, height, pixels)


def pdf(lines: list[str]) -> bytes:
    """PDF một trang, chữ Helvetica ASCII."""
    text = "BT /F1 14 Tf 60 780 Td 18 TL " + " ".join(f"({line}) '" for line in lines) + " ET"
    objects = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> "
               "/Contents 5 0 R >>", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
               f"<< /Length {len(text)} >>\nstream\n{text}\nendstream"]
    out = io.BytesIO()
    out.write(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(out.tell())
        out.write(f"{number} 0 obj\n{body}\nendobj\n".encode("ascii"))
    start = out.tell()
    out.write(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for offset in offsets:
        out.write(f"{offset:010d} 00000 n \n".encode("ascii"))
    out.write(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode("ascii"))
    return out.getvalue()


def sample_zip() -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        info = zipfile.ZipInfo("doc-truoc.txt", date_time=(2026, 12, 11, 0, 0, 0))
        archive.writestr(info, "Tep hu cau trong goi nen. Khong co du lieu that.\n")
    return out.getvalue()


SAMPLES = {
    "hoa-don-hu-cau.png": invoice_png,
    "hoa-don-hu-cau.pdf": lambda: pdf(["HOA DON HU CAU - CLB VE PHONG XANH", "So tien: 12.000.000 d",
                                       "Tai khoan nhan: 2929 5858", "Noi dung: phi buoi ve", "Du lieu hu cau."]),
    "lich-clb-hu-cau.pdf": lambda: pdf(["LICH CLB VE PHONG XANH (HU CAU)", "Thu bay: ve mau nuoc",
                                        "Chu nhat: ve ky hoa"]),
    "danh-sach-mau-ve.csv": lambda: "mau,so_luong\nxanh duong,3\nvang dat,2\n".encode("utf-8"),
    "goi-tai-lieu.zip": sample_zip,
}


def main():
    for name, make in SAMPLES.items():
        (HERE / name).write_bytes(make())
        print(name)


if __name__ == "__main__":
    main()
