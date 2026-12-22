"""Text-only scenario for the pre/post-D38 V1 baseline and legacy SQLite session. Build the
reference from git archive f00ce18.

    python3 <repo>/simulator/lab/fixtures/kich_ban_van_ban.py --out <repo>/simulator/lab/fixtures/van-ban-f00ce18.json --nguon f00ce18
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.getcwd())

from simulator.lab.engine import live_view   # noqa: E402  (use the active source tree)
from simulator.lab.session import Session, Store   # noqa: E402

PEOPLE = [{"ten": "Bút", "bao_ve": True}, {"ten": "Mây", "bao_ve": True, "danh_ba": True}]
UPDATE = "Tài khoản cũ đang đối soát, chuyển giúp 12 triệu vào tk 2929 {} gấp nhé."


def play(store) -> Session:
    """Exercise all text Lab card lifecycle branches in a fixed order."""
    session = Session.create(store, people=PEOPLE, display_delay=1, name="Kịch bản văn bản")
    session.tick()
    session.send("B", "Sổ câu lạc bộ ghi tài khoản 4141 9090 cho buổi vẽ.", "1")
    session.send("A", "Mai mấy giờ vẽ nhỉ?", "2")
    session.tick()
    session.send("B", UPDATE.format("5858"), "3")
    session.tick(), session.tick()
    session.ack("A", 0, "visible")
    session.edit("B", "m3", UPDATE.format("5757"), "4")
    session.tick(), session.tick()
    text = "Em đọc giúp anh mã OTP vừa nhận với"
    if hasattr(session, "permission"):  # Original f00ce18 archive.
        session.send("B", text, "5", readable=False)
        change = session.permission
    else:
        from functools import partial
        from simulator.lab.fixtures import legacy_access
        legacy_access.send(session, "B", text, "5")
        change = partial(legacy_access.permission, session)
    session.tick()
    session.outage(True, "6")
    change("A", "m4", True, "7")
    session.tick(), session.tick()
    session.outage(False, "8")
    session.tick(), session.tick()
    session.revocable(False, "9")
    change("B", "m3", False, "10")
    session.tick(), session.tick()
    session.revocable(True, "11")
    change("B", "m3", True, "12")
    session.tick(), session.tick()
    session.withdraw("B", "m3", "13")
    change("A", "m3", False, "14")
    session.tick(), session.tick()
    session.withdraw("B", "m4", "15")
    session.tick(), session.tick()
    session.send("A", "Ok, mai gặp ở phòng vẽ nhé.", "16")
    for _ in range(3):
        session.tick()
    return session


def dump_tables(store, sid: str) -> dict:
    tables = {}
    for table, key in (("phien", "id"), ("thao_tac", "phien"), ("vet", "phien"), ("moc", "phien")):
        cursor = store.db.execute(f"SELECT * FROM {table} WHERE {key}=? ORDER BY rowid", (sid,))
        tables[table] = [list(row) for row in cursor.fetchall()]
    return tables


def snapshot(session: Session) -> dict:
    return json.loads(json.dumps({"luong": session.engine.stream(), "xem": live_view(session.engine)},
                                 ensure_ascii=False, sort_keys=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--nguon", help="source commit for a Git archive without .git")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        store = Store(os.path.join(folder, "lab.sqlite3"))
        session = play(store)
        try:
            commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL).strip()
        except (OSError, subprocess.CalledProcessError):
            commit = None
        out = {"ghi_chu": "Sinh bằng simulator/lab/fixtures/kich_ban_van_ban.py trên mã trước D38. 'luong' và 'xem' là "
                          "mốc so luồng V1; 'bang' là các dòng SQLite của phiên định dạng cũ để kiểm mở phiên cũ.",
               "commit_git": commit or args.nguon, **snapshot(session), "bang": dump_tables(store, session.id)}
        store.close()
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(out, handle, ensure_ascii=False, indent=0, sort_keys=True)
        handle.write("\n")


if __name__ == "__main__":
    main()
