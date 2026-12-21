"""Lab-only test helpers. Check exports and exercise saved platform commands without a Core."""

import json
from pathlib import Path

from simulator.lab.lab_systems import RecordedSystem
from simulator.lab.session import Refused, _brief_platform
from simulator.messaging.replay import run

FIXTURE = json.loads(Path(__file__).with_name("van-ban-f00ce18.json").read_text(encoding="utf-8"))


def assert_retired(case, session, system="v1"):
    with case.assertRaises(Refused) as blocked:
        session.replay(system)
    case.assertEqual((blocked.exception.status, blocked.exception.code), (410, "core_cu_da_tat"))


def check_platform(case, session):
    """Keep the original platform comparisons independent of the disabled Core replay."""
    assert_retired(case, session)
    if not session.rich:
        with case.assertRaises(Refused) as blocked:
            session.export_platform()
        case.assertEqual(blocked.exception.code, "phien_cu_chi_van_ban")
        return None
    stream = session.engine.stream()
    exported = session.export_platform(stream["ket_thuc"])
    result = run(exported)
    case.assertIsNone(result["mo_phong"])
    report = session._platform_check(exported, result, stream)
    case.assertTrue(report["khop"], report)
    return _brief_platform(report), report


def use_recording(session, rows):
    """Mark a private test session as legacy so reopening consumes only its saved rows."""
    session.store.db.execute("UPDATE phien SET he='v1' WHERE id=?", (session.id,))
    session.legacy = True
    session.system = session.engine.system_name = "v1"
    session.engine.system = RecordedSystem("v1", rows)
    return session


def recorded_command(session, action, *, recipient="A", state="da_ap_dung", timer=False, text=None):
    """Adapt one f00ce18 command to a test event. No inference or production policy."""
    event = session.engine.events[-1]
    command = next(s["lenh"] for row in FIXTURE["xem"]["vet"] for s in row["gui"]
                   if s["lenh"]["hanh_dong"] == action)
    command = dict(command, hoi_thoai=event["hoi_thoai"], nguoi_nhan=recipient, can_cu=[])
    if text is not None:
        command["noi_dung"] = text
    if timer:
        session.engine.wake_at.add(session.open_tick)
    use_recording(session, [{"he": "v1", "su_kien": None if timer else event["id"], "gio_giao": session.open_tick,
                             "loai": "hen_gio" if timer else event["loai"], "hoi_thoai": event["hoi_thoai"],
                             "quyet_dinh": [], "gui": [{"lenh": command, "he_ghi": {"trang_thai": state}}]}])
