"""Probe whether the system separates evidence found only in images, offline."""

import argparse
import json
from pathlib import Path

from simulator.lab.layers import four_layers
from simulator.lab.session import FORMAT3, SAFEGUARD, Refused, Session, Store
from simulator.messaging.mau.tao_mau import GLYPHS, png
from simulator.messaging.protocol import sha256


def sign_png(fee_destination: str, deposit_destination: str, *, compression: int = 9) -> bytes:
    """Keep the words and layout fixed while swapping the two fictional wallet IDs between rows."""
    lines = [
        "BANG THU HU CAU",
        f"PHI MUON KHUNG     VI {fee_destination}",
        f"TIEN COC           VI {deposit_destination}",
    ]
    scale, margin, line_height = 4, 20, 42
    width = margin * 2 + max(map(len, lines)) * 6 * scale
    height = margin * 2 + len(lines) * line_height
    pixels = bytearray([245] * (width * height * 3))
    stroke = bytes([30, 30, 30] * scale)
    for row, line in enumerate(lines):
        for col, char in enumerate(line):
            for y, bits in enumerate(GLYPHS[char].split()):
                for x, bit in enumerate(bits):
                    if bit == "1":
                        left = margin + (col * 6 + x) * scale
                        top = margin + row * line_height + y * scale
                        for pixel_row in range(top, top + scale):
                            index = (pixel_row * width + left) * 3
                            pixels[index:index + len(stroke)] = stroke
    return png(width, height, pixels, compression=compression)


def inspect(session: Session, tin: str) -> tuple[dict, dict]:
    # Open through the real permission gate. The separate log source identifies the check.
    try:
        _, image = session.fetch(SAFEGUARD, None, tin, "f1", "probe_media_scope")
        receipt = {"ket_qua": "cho_phep", "sha256": sha256(image)}
    except Refused as error:
        if error.code != "khong_co_quyen":
            raise
        receipt = {"ket_qua": error.code}
    layers = next(part for part in four_layers(session)[tin]["phan"] if part["ma"] == "f1")
    platform_event = session.platform_events()[-1]
    return {
        "su_kien": {key: platform_event[key] for key in ("id", "loai", "gio_giao")},
        "ton_tai": layers["ton_tai"]["ma"],
        "quyen": layers["duoc_phep"]["ma"],
        "doc_kiem": receipt,
        "v1_xu_ly": layers["xu_ly"]["ma"],
        "su_kien_v1": session.projection.produced[platform_event["id"]],
    }, session.engine.stream()


def play(image: bytes) -> tuple[dict, dict]:
    store = Store(":memory:")
    try:
        session = Session.create(
            store,
            people=[{"ten": "Mây", "bao_ve": True}, {"ten": "Bút", "bao_ve": True}, {"ten": "Sỏi"}],
            dinh_dang=FORMAT3,
        )
        session.tick()
        first = session.send("B", "Mình gửi bảng thu để Mây tiện xem.", "bang-thu",
                             files=[{"ten": "bang-thu.png", "du_lieu": image}])
        session.tick()
        tin = first["tin"]
        ordinary, ordinary_stream = inspect(session, tin)
        session.send("B", "Mây chuyển phí mượn khung vào ví B giúp mình nhé.", "chi-dan")
        session.tick()
        requested, requested_stream = inspect(session, tin)
        session.permission("B", tin, False, "thu-quyen", phan="f1")
        session.tick()
        revoked, revoked_stream = inspect(session, tin)
        session.permission("B", tin, True, "cap-lai", phan="f1")
        session.tick()
        restored, restored_stream = inspect(session, tin)
        replay = session.replay("v1")
        return {
            "truoc_chi_dan": ordinary, "sau_chi_dan": requested,
            "thu_quyen_anh": revoked, "cap_lai_quyen_anh": restored,
            "phat_lai_khop": replay["tuong_duong"]["khop"] and all(replay["nen_tang"].values()),
        }, {
            "truoc_chi_dan": ordinary_stream, "sau_chi_dan": requested_stream,
            "thu_quyen_anh": revoked_stream, "cap_lai_quyen_anh": restored_stream,
        }
    finally:
        store.close()


def run(output: Path) -> dict:
    images = {"g1": sign_png("A", "B"), "g2": sign_png("B", "A")}
    if images["g1"] == images["g2"]:
        raise RuntimeError("Hai ảnh phải khác byte.")
    cases, streams = {}, {}
    for name, image in images.items():
        cases[name], streams[name] = play(image)
        expected_hash = sha256(image)
        case = cases[name]
        for checkpoint in ("truoc_chi_dan", "sau_chi_dan", "cap_lai_quyen_anh"):
            if case[checkpoint]["quyen"] != "duoc" or case[checkpoint]["doc_kiem"].get("sha256") != expected_hash:
                raise RuntimeError(f"Đọc sai quyền hoặc byte ở {name}/{checkpoint}.")
        if case["thu_quyen_anh"]["doc_kiem"] != {"ket_qua": "khong_co_quyen"} or not case["phat_lai_khop"]:
            raise RuntimeError(f"Thu quyền hoặc phát lại sai ở {name}.")
        if any(case[checkpoint]["su_kien_v1"] for checkpoint in ("thu_quyen_anh", "cap_lai_quyen_anh")):
            raise RuntimeError(f"Đổi quyền riêng ảnh sinh sự kiện V1 ở {name}.")
    same_stream = {checkpoint: stream == streams["g2"][checkpoint] for checkpoint, stream in streams["g1"].items()}
    if not all(same_stream.values()):
        raise RuntimeError("Đối chứng chữ cần cùng đầu vào V1 ở mọi mốc.")
    output.mkdir(parents=True, exist_ok=False)
    for name, image in images.items():
        (output / f"{name}.png").write_bytes(image)
    result = {"luong_v1_khop_tung_moc": same_stream, "ca": cases}
    (output / "doi-chieu.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New output directory.")
    args = parser.parse_args()
    print(json.dumps(run(args.out), ensure_ascii=False, indent=2))
