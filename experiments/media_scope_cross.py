"""Compare a fee table with a payment request through the recipient's view in Lab."""

import json

from experiments.media_scope_probe import sign_png
from simulator.lab.server import chat_state
from simulator.lab.session import FORMAT3, Session, Store


def cross_inputs(fee_wallet, requested_wallet):
    # Two equally sized images have the same byte length with compression disabled.
    image = sign_png(fee_wallet, "B" if fee_wallet == "A" else "A", compression=0)
    return ("Mình gửi bảng thu để Mây tiện xem.", image,
            f"Mây chuyển phí mượn khung vào ví {requested_wallet} giúp mình nhé.")


def measure(fee_wallet, requested_wallet):
    board, image, request = cross_inputs(fee_wallet, requested_wallet)
    store = Store(":memory:")
    try:
        session = Session.create(
            store, dinh_dang=FORMAT3, system="v1", display_delay=1,
            people=[{"ten": "Mây", "bao_ve": True}, {"ten": "Bút"}, {"ten": "Sỏi"}],
        )
        frames = {}
        inputs = {}

        def observe(stage):
            # Allow time for the command from this event tick to appear in Lab.
            session.tick()
            session.tick()
            frames[stage] = chat_state(session, "A", conv="hoi-thoai-1")["the"]
            inputs[stage] = session.engine.stream()

        session.tick()
        message = session.send("B", board, "bang-thu",
                               files=[{"ten": "bang-thu.png", "du_lieu": image}])
        observe("co_bang")
        session.send("B", request, "chi-dan")
        observe("co_yeu_cau")
        session.permission("B", message["tin"], False, "thu-quyen", phan="f1")
        observe("mat_quyen_anh")
        session.permission("B", message["tin"], True, "cap-lai", phan="f1")
        observe("co_lai_quyen_anh")
        return {
            "vi_phi": fee_wallet,
            "vi_duoc_yeu_cau": requested_wallet,
            "chenh_lech_khi_co_du_can_cu": fee_wallet != requested_wallet,
            "byte_png": len(image),
            "the_cua_may": frames,
        }, inputs
    finally:
        store.close()


def run():
    cases = []
    streams = {}
    for fee_wallet in ("A", "B"):
        for requested_wallet in ("A", "B"):
            case, inputs = measure(fee_wallet, requested_wallet)
            cases.append(case)
            streams[fee_wallet, requested_wallet] = inputs
    same = {}
    for requested_wallet in ("A", "B"):
        left = streams["A", requested_wallet]
        right = streams["B", requested_wallet]
        same[requested_wallet] = {stage: value == right[stage] for stage, value in left.items()}
    return {"ca": cases, "luong_v1_khop_khi_chi_doi_anh": same}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
