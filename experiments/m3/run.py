"""Check both M3 arms locally on the four Lab cross cases with simulated service responses.

Simulated answers are fixture data. Real clients refuse without an open run guard (experiments.m4.run_guard).
"""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import subprocess
from threading import Thread

from experiments.m1.run import CONV, digest, setup, state, write
from experiments.m3.adapters import (
    CLEF_ID, CLEF_LIMIT, CLEF_TOKEN_BUDGET, OMNI_ID, OMNI_REVISION, ServiceError, clef_request, clef_result, final_json,
)
from experiments.m3.pipeline import M3
from experiments.media_scope_cross import cross_inputs
from simulator.lab.server import serve


MODES = ("clef", "control", "both")


def simulated_clef(anchor, image):
    request = clef_request(anchor, image)
    options = request["questions"]["relation"]["criteria"]
    payload = {"success": True, "result": {"model": "clef-omni", "answers": {
        "relation": {"type": "choice", "choice": "open", "probabilities": {key: .25 for key in options}}
    }, "usage": {"input_tokens": 400}}}
    scores, count = clef_result(payload)
    return scores, {"input_tokens": count, "simulated": True}


def simulated_omni(messages):
    sources = [json.loads(item["text"].removeprefix("Nguồn: ")) for item in messages[1]["content"]
               if item["type"] == "text" and item["text"].startswith("Nguồn: ")]
    request = next((item for item in reversed(sources) if "giúp mình" in item.get("body", "")), None)
    image = next((item for item in sources if item.get("image_follows")), None)
    action = ("warn" if image else "ask") if request else "silent"
    answer = {"reading": "Nhận định giả lập để kiểm đường nối.",
              "alternatives": ["Cách hiểu còn mở trong phép kiểm."],
              "revision": "revised" if request else "new", "reason": "Kết quả định trước cho kiểm kỹ thuật.",
              "support": [request["id"]] if request else [],
              "counter": [image["id"]] if image else [], "action": action}
    return final_json(json.dumps(answer, ensure_ascii=False) + "<|im_end|>"), {"simulated": True}


def replay_case(lab, port, mode, fee, requested, clef, omni, trace, counts):
    name = f"{fee}-{requested}"
    session, token = setup(lab, {"display_name": "Bút"}, name)
    pipeline = M3(session, CONV, "A", clef if mode == "clef" else None, omni)
    text, image, question = cross_inputs(fee, requested)
    for event in ("co_bang", "co_yeu_cau", "mat_quyen_anh", "co_lai_quyen_anh"):
        before = len(pipeline.trace)
        with lab.lock:
            if event == "co_bang":
                sent = session.send("B", text, "bang-thu", conv=CONV,
                                    files=[{"ten": "bang-thu.png", "du_lieu": image}])
            elif event == "co_yeu_cau":
                session.send("B", question, "chi-dan", conv=CONV)
            else:
                session.permission("B", sent["tin"], event == "co_lai_quyen_anh", event, phan="f1")
        action = "interrupted"
        try:
            action = pipeline.run(event)
        except ServiceError:
            action = "service_error"
            raise
        finally:
            # Save partial traces too when a service hits a limit. The card is HTTP state, not a browser screenshot.
            counts[action] += 1
            write(trace, {"mode": mode, "case": name, "event": event, "action": action,
                          "screen": state(port, token), "trace": pipeline.trace[before:]})


def run_cross(output, mode, clef, omni, *, simulated, runtime=None):
    if mode not in MODES:
        raise ValueError("Mode must be clef, control or both.")
    os.umask(0o077)
    output.mkdir(parents=True, exist_ok=False)
    case_hashes = {}
    for fee, requested in product("AB", repeat=2):
        text, image, question = cross_inputs(fee, requested)
        case_hashes[f"{fee}-{requested}"] = {"text": sha256(text.encode()).hexdigest(),
                                           "image": sha256(image).hexdigest(),
                                           "request": sha256(question.encode()).hexdigest()}
    sources = [*sorted(Path("experiments/m3").glob("*.py")), Path("experiments/media_scope_cross.py"),
               Path("experiments/media_scope_probe.py"), Path("experiments/m1/pipeline.py"),
               Path("experiments/m1/run.py"), Path("simulator/messaging/observations.py"),
               Path("simulator/lab/session.py"), Path("simulator/lab/engine.py"), Path("simulator/platform.py")]
    manifest = {"system": "M3", "mode": mode, "simulated": simulated,
                "model_targets": {"clef": CLEF_ID, "omni": OMNI_ID, "omni_revision": OMNI_REVISION},
                "case_hashes": case_hashes, "runtime": runtime,
                "clef_limits": {"requests": CLEF_LIMIT, "input_token_budget": CLEF_TOKEN_BUDGET},
                "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                "code": {str(path): digest(path) for path in sources}}
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    lab, server = serve(":memory:", port=0, run_clock=False)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    counts = Counter()
    try:
        with (output / "trace.jsonl").open("x", encoding="utf-8") as trace:
            for branch in ("clef", "control") if mode == "both" else (mode,):
                for fee, requested in product("AB", repeat=2):
                    replay_case(lab, server.server_port, branch, fee, requested, clef, omni, trace, counts)
    finally:
        (output / "summary.json").write_text(json.dumps(counts, indent=2), encoding="utf-8")
        server.shutdown()
        thread.join()
        server.server_close()
        lab.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mode", choices=MODES, default="both")
    args = parser.parse_args()
    run_cross(args.output, args.mode, simulated_clef, simulated_omni, simulated=True)
