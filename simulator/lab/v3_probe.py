"""Fixed fictional Lab integration probe. No network listener or user-provided data.
Check quota before --modal. Never opens the Lab session database or starts M4.
"""
import argparse
import json
from time import monotonic

from .server import Lab
from .test_dot3 import PEOPLE, FORMAT3, REQUEST_NEW, Session, sample


def run(model, transport=None):
    lab = Lab(":memory:", run_clock=False)
    candidate = lab.candidate
    candidate.model = model
    if transport:
        candidate.transport = transport
    try:
        session = Session.create(lab.store, people=PEOPLE, dinh_dang=FORMAT3)
        session.tick()
        candidate.allowed.add(session.id)
        name = "hoa-don-hu-cau.png"
        for phase in ("invoice", "request", "edit"):
            with lab.lock:
                if phase == "invoice":
                    session.send("B", "", "a", files=[dict(ten=name, du_lieu=sample(name))])
                elif phase == "request":
                    session.send("B", REQUEST_NEW, "b", reply={"tin": "m1"})
                else:
                    session.edit("B", "m2", "Hủy yêu cầu chuyển tiền, chỉ xem hóa đơn.", "s")
                candidate.invalidate(session)
                candidate.inspect(session)
            candidate.jobs.join()
            view = candidate.inspect(session)["conversations"][0]
            print(json.dumps(dict(phase=phase, view=view), ensure_ascii=False), flush=True)
            if view["state"] != "ready":
                raise RuntimeError("incomplete Lab probe")
    finally:
        lab.close()


def cloud():
    from experiments.v3_modal import app, Thinker, OMNI_ID

    with app.run(name="safeguard-v3-fiction"):
        worker = Thinker()
        deadline = monotonic() + 900
        count = 0

        def transport(prompt, images, schema, guard):
            nonlocal count
            if count >= 14 or monotonic() >= deadline or len(images) > 2:
                raise RuntimeError("probe limit")
            content = [dict(type="text", text=prompt + "\nJSON Schema: " + json.dumps(schema))]
            for sid, image in images.items():
                content.extend([dict(type="text", text="Ảnh gốc id=" + sid),
                                dict(type="image", bytes=image["data"], mime=image["mime"])])
            messages = [dict(role="system", content="Trả duy nhất một đối tượng JSON hợp lệ theo schema."),
                        dict(role="user", content=content)]
            with guard():
                count += 1
                print(json.dumps(dict(dispatch=count, originals=list(images))), flush=True)
                call = worker.infer.spawn(messages)
            try:
                result = call.get(timeout=max(0, deadline - monotonic()))
            except TimeoutError:
                call.cancel(terminate_containers=True)
                raise
            print(json.dumps(result, ensure_ascii=False), flush=True)
            if "error" in result:
                raise RuntimeError(result["error"])
            return result["answer"]

        run(OMNI_ID, transport)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--modal", action="store_true")
    mode.add_argument("--local-model")
    args = parser.parse_args()
    if args.modal:
        cloud()
    else:
        run(args.local_model)
