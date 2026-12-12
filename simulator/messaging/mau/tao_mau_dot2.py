"""Sinh tệp mẫu hư cấu cho đợt 2 D38: âm thanh, tin thoại, video, định dạng không phát được, tài liệu.

    PYTHONPATH=. python3 -m simulator.messaging.mau.tao_mau_dot2 [--ffmpeg ĐƯỜNG_DẪN]

Phần chỉ dùng thư viện chuẩn (luôn sinh, tất định):
- `tin-thoai-hu-cau.wav`: PCM 16 bit, 16 kHz, 2,4 giây, chuỗi tiếng bíp tổng hợp (không phải giọng người).
- `am-thanh-adpcm-hu-cau.wav`: vỏ WAV mã MS-ADPCM (thẻ định dạng 2); máy chủ nhận là âm thanh, Chromium không giải mã
  được, dùng để thử thẻ tệp dự phòng khi trình duyệt không phát được.
- `bien-ban-hu-cau.docx`: tài liệu Word tối thiểu (ZIP + XML), một biên bản họp câu lạc bộ hư cấu.

Phần cần `ffmpeg` (chỉ khi truyền `--ffmpeg`; tệp đã sinh được commit kèm băm, kiểm thử không cần ffmpeg):
- `clip-hu-cau.webm`: VP8 + Vorbis, 160×120, 2 giây, khuôn hình thử `testsrc2` và tiếng sin 440 Hz.
- `chuong-hu-cau.ogg`: Opus, 1,5 giây, hai tiếng sin.
- `clip-hu-cau.mp4`: H.264 + AAC; trình duyệt thiếu bộ giải mã H.264 sẽ hiện thẻ tệp dự phòng.
- `clip-hu-cau.avi`: MJPEG trong AVI; máy chủ coi là tệp thông thường (thẻ tải về).

Lệnh ffmpeg dùng cờ bitexact và một luồng xử lý; đã sinh bằng ffmpeg 9.1 (conda-forge, môi trường pixi cục bộ trong
`.local/tools/media`). Mọi tên, số và nội dung đều hư cấu.
"""

import argparse
import io
import math
from pathlib import Path
import struct
import subprocess
import wave
import zipfile

HERE = Path(__file__).resolve().parent
QUIET = ["-hide_banner", "-loglevel", "error", "-y"]
EXACT = ["-threads", "1", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact", "-map_metadata", "-1"]


def voice_wav() -> bytes:
    """2,4 giây tiếng bíp: ba nhịp cao thấp xen khoảng lặng, kèm rung nhẹ để nghe được trên loa."""
    rate, frames = 16000, []
    pattern = [(523.25, 0.30), (0, 0.10), (659.25, 0.30), (0, 0.10), (783.99, 0.45), (0, 0.15),
               (659.25, 0.25), (0, 0.10), (523.25, 0.45), (0, 0.20)]
    for freq, seconds in pattern:
        count = int(rate * seconds)
        for i in range(count):
            fade = min(1.0, i / 400, (count - i) / 400)
            value = 0.0 if not freq else math.sin(2 * math.pi * freq * i / rate) * (0.55 + 0.1 * math.sin(i / 300)) * fade
            frames.append(struct.pack("<h", int(value * 32767)))
    out = io.BytesIO()
    with wave.open(out, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(b"".join(frames))
    return out.getvalue()


def adpcm_wav() -> bytes:
    """Vỏ RIFF/WAVE với thẻ định dạng 2 (MS-ADPCM) và khối dữ liệu tất định."""
    channels, rate, block = 1, 8000, 256
    samples_per_block = (block - 7 * channels) * 2 // channels + 2
    coefs = [(256, 0), (512, -256), (0, 0), (192, 64), (240, 0), (460, -208), (392, -232)]
    extra = struct.pack("<HH", samples_per_block, len(coefs)) + b"".join(struct.pack("<hh", a, b) for a, b in coefs)
    fmt = struct.pack("<HHIIHH", 2, channels, rate, rate * block // samples_per_block, block, 4)
    fmt += struct.pack("<H", len(extra)) + extra
    data = bytes((i * 37 + 11) % 256 for i in range(block * 24))
    body = b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(data)) + data
    return b"RIFF" + struct.pack("<I", len(body)) + body


def docx() -> bytes:
    lines = ["BIÊN BẢN HỌP CÂU LẠC BỘ VẼ PHỐ XANH (HƯ CẤU)", "Thời gian: tối thứ Năm, phòng sinh hoạt.",
             "Nội dung: chốt lịch vẽ ngoài trời và phí dụng cụ 150.000 đồng mỗi người.",
             "Thủ quỹ nhắc: chỉ nộp phí tại buổi họp, không chuyển khoản theo tin nhắn lạ.", "Dữ liệu hư cấu."]
    body = "".join(f"<w:p><w:r><w:t xml:space=\"preserve\">{line}</w:t></w:r></w:p>" for line in lines)
    files = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.'
        'openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxml'
        'formats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartNam'
        'e="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.m'
        'ain+xml"/></Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.op'
        'enxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
        'officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>',
        "word/document.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schem'
        f'as.openxmlformats.org/wordprocessingml/2006/main"><w:body>{body}</w:body></w:document>',
    }
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, text in files.items():
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 12, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, text.encode("utf-8"))
    return out.getvalue()


def with_ffmpeg(ffmpeg: str) -> None:
    video = ["-f", "lavfi", "-i", "testsrc2=size=160x120:rate=12:duration=2"]
    tone = ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=2"]
    jobs = {
        "clip-hu-cau.webm": video + tone + ["-c:v", "libvpx", "-b:v", "120k", "-deadline", "good", "-cpu-used", "4",
                                            "-c:a", "libvorbis", "-q:a", "1", "-ac", "1", "-shortest"],
        "chuong-hu-cau.ogg": ["-f", "lavfi", "-i", "sine=frequency=660:sample_rate=48000:duration=1.5", "-f", "lavfi",
                              "-i", "sine=frequency=880:sample_rate=48000:duration=1.5", "-filter_complex",
                              "amix=inputs=2:duration=shortest", "-c:a", "libopus", "-b:a", "24k", "-ac", "1"],
        "clip-hu-cau.mp4": video + tone + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "34", "-pix_fmt", "yuv420p",
                                           "-c:a", "aac", "-b:a", "48k", "-ac", "1", "-shortest", "-movflags", "+faststart"],
        "clip-hu-cau.avi": video + ["-c:v", "mjpeg", "-q:v", "12"],
    }
    for name, args in jobs.items():
        subprocess.run([ffmpeg, *QUIET, *args, *EXACT, str(HERE / name)], check=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ffmpeg", help="đường dẫn ffmpeg để sinh lại video/ogg/mp4/avi")
    args = parser.parse_args(argv)
    for name, data in (("tin-thoai-hu-cau.wav", voice_wav()), ("am-thanh-adpcm-hu-cau.wav", adpcm_wav()),
                       ("bien-ban-hu-cau.docx", docx())):
        (HERE / name).write_bytes(data)
    if args.ffmpeg:
        with_ffmpeg(args.ffmpeg)


if __name__ == "__main__":
    main()
