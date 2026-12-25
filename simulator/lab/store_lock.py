"""One Lab server per store file, readable by its owner only.

Two servers on one file each keep the sessions in memory and number new actions from there, so one of them
misses new messages and fails on the next send. The lock is a kernel lock on the database file itself: every
path to that file meets the same lock (relative, symbolic or hard link), and it ends with the process however
the process ends, so there is nothing to delete by hand. SQLite locks the file by another mechanism, which this
does not touch.

A store holds every message and the Chat links, so taking it also takes group and other access off its files.
"""

import fcntl
import os
import sys
from pathlib import Path

BUSY = ("Kho phiên này đang được một máy chủ Lab khác mở, nên máy chủ này không chạy và không ghi gì.\n"
        "Cách xử lý: dùng tiếp Lab đang chạy; hoặc tắt nó (Ctrl+C trong cửa sổ của nó) rồi chạy lại lệnh này; "
        "hoặc mở một kho khác bằng --db.")

_held: set[tuple[int, int]] = set()     # Store files this process holds, by identity.


def owner_only(*paths) -> None:
    """Take group and other access off files that already exist. Creating one with a mode does not change it."""
    still_open = []
    for path in map(Path, paths):
        try:
            mode = path.stat().st_mode & 0o777
        except FileNotFoundError:
            continue
        if not mode & 0o077:
            continue
        try:
            path.chmod(mode & 0o700)
        except OSError:
            pass
        if path.stat().st_mode & 0o077:     # Some file systems, such as a Windows drive under WSL, keep no modes.
            still_open.append(path.name)
    if still_open:
        print(f"Cảnh báo: người dùng khác trên máy đọc được tệp {', '.join(still_open)}. "
              "Đặt kho ở nơi giữ được quyền tệp.", file=sys.stderr, flush=True)


class StoreBusy(Exception):
    def __init__(self):
        super().__init__(BUSY)


class StoreLock:
    """Hold a store file until release() or the end of the process. In-memory stores need no lock."""

    def __init__(self, path: str):
        self.fd = self.held = None
        if path in ("", ":memory:"):
            return
        try:
            found = os.stat(path)
        except FileNotFoundError:
            found = None
        # Asked before opening: closing a second descriptor of a file would drop SQLite's own locks on it.
        if found is not None and (found.st_dev, found.st_ino) in _held:
            raise StoreBusy()
        fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(fd)
            raise StoreBusy() from None
        except OSError:
            os.close(fd)
            raise
        opened = os.fstat(fd)
        self.fd, self.held = fd, (opened.st_dev, opened.st_ino)
        _held.add(self.held)
        # SQLite gives the -wal, -shm and -journal files it creates the store's mode. Ones left by an earlier build or
        # a killed server keep their own. Only the server that holds the store changes anything.
        real = os.path.realpath(path)
        owner_only(real, real + "-wal", real + "-shm", real + "-journal")

    def release(self) -> None:
        """Call only after the database connection is closed. Calling again does nothing."""
        if self.fd is None:
            return
        _held.discard(self.held)
        os.close(self.fd)
        self.fd = self.held = None
