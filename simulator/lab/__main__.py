"""Launch the local messaging Lab and Safeguard Inspector with fictional data only.

    python3 -m simulator.lab [--port 8765] [--db .local/lab/lab.sqlite3] [--kiem-thu]

Open the printed operator link once per browser: it sets the operator cookie needed for the session list,
session pages and Inspector. Chat links work without it and grant only their own role.
--kiem-thu registers two labelled test processors (not a Core) for technical checks only.
"""

import argparse
import os
import secrets
import signal
from pathlib import Path
import sys

from simulator.lab.core_runs import NORMAL, TEST
from simulator.lab.server import serve
from simulator.lab.store_lock import StoreBusy, StoreLock


def owner_only(path: Path) -> None:
    """Take group and other access off a file that already exists. Creating one with a mode does not change it."""
    mode = path.stat().st_mode & 0o777
    if not mode & 0o077:
        return
    try:
        path.chmod(mode & 0o700)
    except OSError:
        pass
    if path.stat().st_mode & 0o077:     # Some file systems, such as a Windows drive under WSL, keep no modes.
        print(f"Cảnh báo: người dùng khác trên máy đọc được tệp khóa điều khiển {path.name}. "
              "Đặt kho ở nơi giữ được quyền tệp.", file=sys.stderr, flush=True)


def operator_key(db: Path) -> str:
    """Keep one operator key per store so the cookie survives restarts. Readable by the owner only."""
    path = db.with_name(db.name + ".dk")
    if path.is_file():
        owner_only(path)
        key = path.read_text().strip()
        if key:
            return key
    key = secrets.token_urlsafe(24)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as handle:
        handle.write(key)
    return key


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=8765, help="loopback port with automatic fallback if busy")
    parser.add_argument("--db", default=".local/lab/lab.sqlite3", help="SQLite session database outside Git")
    parser.add_argument("--kiem-thu", action="store_true",
                        help="technical check mode with two labelled test processors; never a real Core")
    args = parser.parse_args(argv)
    Path(args.db).parent.mkdir(parents=True, exist_ok=True)
    try:
        lock = StoreLock(args.db)       # Before the key file and the database are written.
    except StoreBusy as exc:
        print(exc, file=sys.stderr, flush=True)
        return 1
    key = operator_key(Path(args.db))
    lab, httpd = serve(args.db, port=args.port, mode=TEST if args.kiem_thu else NORMAL, operator_key=key,
                       store_lock=lock)
    address = f"http://127.0.0.1:{httpd.server_address[1]}/"
    print(f"Safeguard Lab đang chạy: {address}", flush=True)
    print(f"Mở đường dẫn điều khiển một lần trên trình duyệt: {address}?dk={key}", flush=True)
    print("Chế độ: " + ("kiểm kỹ thuật với hai bộ thử có nhãn, không phải Core" if args.kiem_thu
                        else "thường, chưa có Core khả dụng"), flush=True)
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
    sys.exit(main())
