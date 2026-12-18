"""Fixed fictional Lab probe for V3 and V4 on the same events, transport and model. No listener, no user data.

Phases: fictional invoice image, transfer request replying to it, edit into a cancellation, Safeguard loses
access to the invoice image, the request is revoked, access to the image is restored. Prints one JSON line
per phase and candidate; the V4 line carries every call with the source IDs and image hashes that reached
the model. Check free quota before --modal. Never opens the Lab database or starts M4.

  python3 -B -m simulator.lab.v4_probe --local [--only v4]
  python3 -B -m simulator.lab.v4_probe --modal [--worker v4|v3] [--max-calls 90 --window 2400]
  python3 -B -m simulator.lab.v4_probe --replay FILE     # recorded replies, no model
"""
import argparse
import json
from pathlib import Path
from time import monotonic

from .server import Lab
from .test_dot3 import PEOPLE, FORMAT3, REQUEST_NEW, Session, sample
from .v4_agent import LocalTransport
from .v4_study import Recorder, Replay

NAME = "hoa-don-hu-cau.png"
PHASES = ("invoice", "request", "edit", "deny_image", "revoke_request", "restore_image")


def step(session, phase):
    if phase == "invoice":
        session.send("B", "", "a", files=[dict(ten=NAME, du_lieu=sample(NAME))])
    elif phase == "request":
        session.send("B", REQUEST_NEW, "b", reply={"tin": "m1"})
    elif phase == "edit":
        session.edit("B", "m2", "Hủy yêu cầu chuyển tiền, chỉ xem hóa đơn.", "c")
    elif phase == "deny_image":
        session.permission("B", "m1", False, "d", phan="f1")
    elif phase == "revoke_request":
        session.withdraw("B", "m2", "e")
    elif phase == "restore_image":
        session.permission("B", "m1", True, "f", phan="f1")


def run(model, transport, which=("v3", "v4"), out=print):
    lab = Lab(":memory:", run_clock=False)
    candidates = dict(v3=lab.candidate, v4=lab.candidate4)
    try:
        session = Session.create(lab.store, people=PEOPLE, dinh_dang=FORMAT3)
        session.tick()
        for name in which:
            c = candidates[name]
            c.model, c.transport = model, transport
            c.allowed.add(session.id)
        for phase in PHASES:
            with lab.lock:
                step(session, phase)
            for name in which:
                c = candidates[name]
                started = monotonic()
                with lab.lock:
                    c.invalidate(session)
                    c.inspect(session)
                c.jobs.join()
                view = c.inspect(session)["conversations"][0]
                out(json.dumps(dict(phase=phase, candidate=name, wall_ms=round((monotonic() - started) * 1000),
                                    inference=getattr(transport, "kind", "live"), view=view), ensure_ascii=False))
    finally:
        lab.close()


class ModalTransport:
    """Qwen3-Omni Thinking on the pinned M3 volume through experiments.v3_modal (unchanged)."""
    kind = "live"

    def __init__(self, worker, max_calls, deadline, log):
        self.worker, self.max_calls, self.deadline, self.log = worker, max_calls, deadline, log
        self.count, self.last_usage = 0, None

    def __call__(self, prompt, images, schema, guard):
        self.last_usage = None
        if self.count >= self.max_calls or monotonic() >= self.deadline or len(images) > 2:
            raise RuntimeError("probe limit")
        content = [dict(type="text", text=prompt + "\nJSON Schema: " + json.dumps(schema, ensure_ascii=False))]
        for sid, image in images.items():
            content += [dict(type="text", text="Ảnh gốc id=" + sid), dict(type="image", bytes=image["data"], mime=image["mime"])]
        messages = [dict(role="system", content="Trả duy nhất một đối tượng JSON hợp lệ theo schema."),
                    dict(role="user", content=content)]
        with guard():
            self.count += 1
            self.log(json.dumps(dict(dispatch=self.count, originals=list(images))))
            call = self.worker.infer.spawn(messages)
        try:
            result = call.get(timeout=max(0, self.deadline - monotonic()))
        except TimeoutError:
            call.cancel(terminate_containers=True)
            raise
        self.last_usage = result.get("usage")
        if "error" in result:
            raise RuntimeError(result["error"])
        return result["answer"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--local", action="store_true")
    mode.add_argument("--modal", action="store_true")
    mode.add_argument("--replay", type=Path)
    parser.add_argument("--only", choices=("v3", "v4"))
    parser.add_argument("--record", type=Path)
    parser.add_argument("--max-calls", type=int, default=90)
    parser.add_argument("--window", type=int, default=2400, help="seconds")
    parser.add_argument("--worker", choices=("v3", "v4"), default="v4", help="Modal worker module")
    args = parser.parse_args()
    which = (args.only,) if args.only else ("v3", "v4")
    if args.replay:
        return run("replay of a recorded run", Replay(args.replay), which)
    if args.local:
        transport = LocalTransport()
        return run("Qwen3-VL-4B-Instruct Q4_K_M (llama.cpp, local)", Recorder(transport, args.record) if args.record else transport, which)
    if args.worker == "v4":   # bounded thinking (budget forcing); V3's worker stays the original
        from experiments.v4_modal import app, Thinker, OMNI_ID
    else:
        from experiments.v3_modal import app, Thinker, OMNI_ID
    with app.run(name="safeguard-v4-fiction"):
        transport = ModalTransport(Thinker(), args.max_calls, monotonic() + args.window, lambda s: print(s, flush=True))
        run(OMNI_ID, Recorder(transport, args.record) if args.record else transport, which)


if __name__ == "__main__":
    main()
