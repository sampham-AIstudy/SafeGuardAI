"""Khởi chạy nền tảng nhắn tin nghiên cứu và Safeguard Inspector (chỉ dữ liệu hư cấu, chỉ máy này).

    python3 -m simulator.lab [--port 8765] [--db .local/lab/lab.sqlite3]
"""

import argparse
import signal
from pathlib import Path
import sys

from simulator.lab.server import serve


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=8765, help="cổng loopback; bận thì tự chọn cổng trống")
    parser.add_argument("--db", default=".local/lab/lab.sqlite3", help="tệp SQLite lưu phiên (ngoài Git)")
    args = parser.parse_args(argv)
    Path(args.db).parent.mkdir(parents=True, exist_ok=True)
    lab, httpd = serve(args.db, port=args.port)
    address = f"http://127.0.0.1:{httpd.server_address[1]}/"
    print(f"Safeguard Lab đang chạy: {address}", flush=True)
    print(f"Kho phiên: {Path(args.db).resolve()}", flush=True)
    print("Dừng: Ctrl+C. Phiên được lưu; mở lại máy chủ rồi chọn phiên để tiếp tục.", flush=True)
    def stop(signum, frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        httpd.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        print("\nĐang dừng…", file=sys.stderr)
    finally:
        httpd.server_close()
        lab.close()


if __name__ == "__main__":
    main()
