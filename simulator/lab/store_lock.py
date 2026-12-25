"""One Lab server per store file.

Two servers on one file each keep the sessions in memory and number new actions from there, so one of them
misses new messages and fails on the next send. The lock is a kernel lock on the database file itself: every
path to that file meets the same lock (relative, symbolic or hard link), and it ends with the process however
the process ends, so there is nothing to delete by hand. SQLite locks the file by another mechanism, which this
does not touch.
"""

import fcntl
import os

BUSY = ("Kho phiên này đang được một máy chủ Lab khác mở, nên máy chủ này không chạy và không ghi gì.\n"
        "Cách xử lý: dùng tiếp Lab đang chạy; hoặc tắt nó (Ctrl+C trong cửa sổ của nó) rồi chạy lại lệnh này; "
        "hoặc mở một kho khác bằng --db.")

_held: set[tuple[int, int]] = set()     # Store files this process holds, by identity.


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
        fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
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

    def release(self) -> None:
        """Call only after the database connection is closed. Calling again does nothing."""
        if self.fd is None:
            return
        _held.discard(self.held)
        os.close(self.fd)
        self.fd = self.held = None
