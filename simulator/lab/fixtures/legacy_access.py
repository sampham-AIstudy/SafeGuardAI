"""Build legacy logs for compatibility tests only. No server routes use this module."""

from unittest.mock import patch

from simulator.lab.session import CONV


def permission(session, who, tin, readable, request, phan=None):
    message = session.messages()[tin]
    event = {"loai": "quyen", "tin": tin, "hoi_thoai": message.get("hoi_thoai") or CONV, "doc_duoc": readable}
    events = [event]
    result = {"tin": tin, "doc_duoc": readable, "nhip": session.open_tick}
    if session.rich:
        codes = [phan] if phan else [part["ma"] for part in message["ban"][-1]["phan"]]
        events = [dict(event, phan=code) for code in codes if session.platform.allowed(tin, code) != readable]
        if phan:
            result["phan"] = phan
    if events:
        session._record("quyen", who, request, events, result, tick=session.open_tick)


def blocked_parts(session, blocked):
    """Historical sends stored denials before the message in the same operation."""
    record = session._record

    def prepend(kind, actor, key, events, result, **options):
        msg, = events
        prior = [{"loai": "quyen", "hoi_thoai": msg["hoi_thoai"], "tin": msg["tin"], "doc_duoc": False,
                  **({"phan": code} if session.rich else {})} for code in blocked]
        if session.rich:
            result["phan"] = {p["ma"]: p["ma"] not in blocked for p in msg["phan"]}
        return record(kind, actor, key, prior + events, result, **options)

    return patch.object(session, "_record", prepend)


def send(session, who, text, request, *, blocked=("c1",), **kwargs):
    with blocked_parts(session, blocked):
        return session.send(who, text, request, **kwargs)


def withdraw(session, who, tin, request):
    """A pre-#9503 withdrawal had no Lab retention marker."""
    event = {"loai": "thu_hoi_tin", "hoi_thoai": session.messages()[tin].get("hoi_thoai") or CONV, "tin": tin, "nguoi_gui": who}
    session._record("thu_hoi", who, request, [event], {"tin": tin, "nhip": session.open_tick}, tick=session.open_tick)
