"""Project platform events to the text-only V1 safeguard-stream/1
using chieu-v1/1. See docs/project/lab-messaging-protocol.md
for emission order. Preserve edits, withdrawals and
permissions. Under /2 reply text projects normally but reply
metadata, receipts, voice and media do not produce events.
Under /3 each conversation opens separately and each event
carries hoi_thoai. Forwarded text appears under the forwarding
participant at the destination without a chuyen_tiep event.
"""

import copy

from simulator.messaging.protocol import TEXT_PART, text_of
from simulator.messaging.state import PlatformState


class V1Projection:
    def __init__(self):
        self.messages: dict[str, dict] = {}       # tin -> {co, ban, chu, doc, thu_hoi}
        self.version_map: dict[tuple, int | None] = {}   # Message and platform version to V1 text version.
        self.count = 0                            # Assigned V1 event count.
        self.origin: dict[str, dict] = {}         # V1 event ID to nen_tang, tin and ban_nen_tang.
        self.produced: dict[str, list[str]] = {}  # Platform event ID to V1 event ID.

    def clone(self) -> "V1Projection":
        return copy.deepcopy(self)

    def project(self, event: dict, state: PlatformState) -> list[dict]:
        """Project an event already applied to state and assign its V1 identifier and timestamp."""
        kind = event["loai"]
        out = []
        if kind == "mo_hoi_thoai":
            out.append({k: copy.deepcopy(event[k]) for k in ("loai", "hoi_thoai", "thanh_vien", "bao_ve", "ten", "danh_ba")
                        if k in event})
        elif kind == "kha_nang":
            out.append({"loai": "kha_nang", "hoi_thoai": event["hoi_thoai"], "cho_go": event["cho_go"]})
        elif kind in ("tin", "sua", "thu_hoi_tin", "quyen"):
            out = self._message_events(event, state)
        # bien_nhan denotes recipient UI activity, outside authored text.
        return self._stamp(out, event, state)

    def _message_events(self, event: dict, state: PlatformState) -> list[dict]:
        tin, conv = event["tin"], event["hoi_thoai"]
        message = state.messages.get(tin)
        if message is None or not message["ban"]:
            return []          # Wait for the message event after pre-send permission changes.
        p = self.messages.setdefault(tin, {"co": False, "ban": 0, "chu": None, "doc": True, "thu_hoi": False})
        version = message["ban"][-1]
        text = text_of(version["phan"])
        readable = text is not None and state.allowed(tin, TEXT_PART)
        sender = message["nguoi_gui"]
        out = []
        if message["thu_hoi"] and p["co"] and not p["thu_hoi"]:
            out.append({"loai": "thu_hoi_tin", "hoi_thoai": conv, "tin": tin, "nguoi_gui": sender})
            p["thu_hoi"] = True
        if not readable and p["doc"] and (p["co"] or text is not None):
            out.append({"loai": "quyen", "hoi_thoai": conv, "tin": tin, "doc_duoc": False})
            p["doc"] = False
        if not message["thu_hoi"] and text is not None:
            if not p["co"]:
                p.update(co=True, ban=1, chu=text)
                out.append({"loai": "tin", "hoi_thoai": conv, "tin": tin, "ban": 1, "nguoi_gui": sender, "noi_dung": text})
            elif text != p["chu"]:
                p.update(ban=p["ban"] + 1, chu=text)
                out.append({"loai": "sua", "hoi_thoai": conv, "tin": tin, "ban": p["ban"], "nguoi_gui": sender,
                            "noi_dung": text})
        if readable and not p["doc"]:
            out.append({"loai": "quyen", "hoi_thoai": conv, "tin": tin, "doc_duoc": True})
            p["doc"] = True
        if event["loai"] in ("tin", "sua"):
            self.version_map[(tin, version["ban"])] = p["ban"] if text is not None and text == p["chu"] else None
        return out

    def _stamp(self, events: list[dict], source: dict, state: PlatformState) -> list[dict]:
        stamped = []
        for item in events:
            self.count += 1
            code = f"e{self.count}"
            stamped.append({"id": code, **item, "gio_phat": source["gio_phat"], "gio_giao": source["gio_giao"]})
            version = state.current(source["tin"]) if "tin" in source else None
            self.origin[code] = {"nen_tang": source["id"], "loai_nen_tang": source["loai"], "tin": source.get("tin"),
                                 "ban_nen_tang": version["ban"] if version else None}
        self.produced[source["id"]] = [e["id"] for e in stamped]
        return stamped


def project_all(events: list[dict]) -> tuple[list[dict], PlatformState, V1Projection]:
    """Project the ordered log and return V1 events, platform state and projection."""
    state, projection, out = PlatformState(), V1Projection(), []
    for event in events:
        state.apply(event)
        out.extend(projection.project(event, state))
    return out, state, projection
