"""Prepare two sessions sharing a fictional PDF in fresh SQLite for browser checks."""
import argparse
import hashlib
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from simulator.lab.session import Session, Store


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db", type=Path)
    parser.add_argument("dong", choices=["hong", "thieu", "lanh"])
    args = parser.parse_args()
    # Create exclusively to avoid modifying an existing database.
    with args.db.open("xb"):
        pass
    path = Path("simulator/messaging/mau/hoa-don-hu-cau.pdf")
    pdf = path.read_bytes()
    sha = hashlib.sha256(pdf).hexdigest()
    people = [{"ten": name, "bao_ve": True} for name in ("Minh", "Lan")]
    store = Store(str(args.db))
    try:
        for name in ("Phiên gửi lại", "Phiên quan sát"):
            s = Session.create(store, people=people, name=name)
            s.send("B", "Hóa đơn hư cấu", "lan-dau", files=[{"ten": path.name, "du_lieu": pdf}],
                   permissions={"c1": True, "f1": False})
            s.tick()
            print(name, "/inspect/" + s.id)
            for key, role in s.windows.items():
                print(role, "/chat/" + key)
    finally:
        store.close()
    with sqlite3.connect(args.db) as db:
        assert db.execute("SELECT du_lieu FROM tep").fetchall() == [(pdf,)]
        if args.dong == "hong":
            db.execute("UPDATE tep SET du_lieu=? WHERE sha256=?", (b"%PDF-error", sha))
        elif args.dong == "thieu":
            db.execute("DELETE FROM tep WHERE sha256=?", (sha,))


if __name__ == "__main__":
    main()
