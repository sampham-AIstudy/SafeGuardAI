"""Run the M3 control models from the local, pinned GGUF weights. Loopback only.

Every model load and every request passes ``run_guard.checkpoint()``. Without an open
``experiments.m4.run_guard.Guard`` the engine refuses before it starts llama.cpp or sends anything.
``main`` opens that guard on the shared local stop file, so one stop file and one lock cover every local
llama.cpp run (DeReLab and these controls).
"""

import argparse
from base64 import b64encode
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

from experiments.m1.run import MODELS as GGUF, RUNTIME, digest as file_sha
from experiments.m3_diagnostic import runner
from experiments.m4 import run_guard


CONTROLS = {"qwen3_4b": "text", "qwen3_vl_4b": "vision"}
SEED = 0
MAX_CALL_SECONDS = 150
MAX_STARTUP_SECONDS = 45
OPENER = build_opener(ProxyHandler({}), runner.NoRedirect())
# Shared with DeReLab: same GPU and llama.cpp runtime, so one stop file and one lock for both.
STOP_FILE = Path(".local/m4/dere.STOP")


def command(kind, port):
    _, _, model, projector = GGUF[kind]
    args = [str(RUNTIME), "-m", str(model[0]), "--host", "127.0.0.1", "--port", str(port),
            "-ngl", "999", "-c", str(runner.MAX_CONTEXT), "-np", "1", "-t", "8", "-fa", "on",
            "--jinja", "--reasoning-format", "none", "--reasoning-budget", "-1" if kind == "text" else "0",
            "--no-context-shift", "--offline", "--no-webui", "--log-colors", "off"]
    if projector:
        args.extend(["--mmproj", str(projector[0])])
    return args


def setup_manifest():
    version = subprocess.check_output([RUNTIME, "--version"], stderr=subprocess.STDOUT, text=True)
    if "(c7b7db0)" not in version:
        raise ValueError("Wrong llama.cpp version; the pinned build is c7b7db0.")
    runtime_files = [RUNTIME, *sorted(p for p in RUNTIME.parent.glob("*.so.*") if not p.is_symlink())]
    models = {}
    for name, kind in CONTROLS.items():
        _, revision, model, projector = GGUF[kind]
        weights = {}
        for path, expected in (item for item in (model, projector) if item):
            if file_sha(path) != expected:
                raise ValueError(f"Wrong SHA-256 for weights {path.name}.")
            weights[str(path)] = expected
        models[name] = {
            **runner.MODELS[name], "revision": revision, "bf16_planned_revision": runner.MODELS[name]["revision"],
            "runtime": "llama.cpp", "model_precision": "Q4_K_M",
            "projector_precision": "Q8_0" if projector else None, "weights": weights,
            "server_command": command(kind, "<loopback-port>"),
        }
    return {"engine": "llama.cpp CUDA", "runtime_version": version, "runtime_hashes": {
        str(path): file_sha(path) for path in runtime_files}, "controls": models, "temperature": 0, "seed": SEED,
        "max_call_seconds": MAX_CALL_SECONDS, "max_startup_seconds": MAX_STARTUP_SECONDS,
        "reasoning_format": "none", "grammar": None, "cache_prompt": False, "transport": "loopback"}


def payload(kind, messages):
    content = []
    for item in messages[1]["content"]:
        if item["type"] == "text":
            content.append(item)
        else:
            uri = f"data:{item['mime']};base64," + b64encode(item["bytes"]).decode("ascii")
            content.append({"type": "image_url", "image_url": {"url": uri}})
    user = "\n".join(item["text"] for item in content) if kind == "text" else content
    return {"messages": [messages[0], {"role": "user", "content": user}],
            "temperature": 0, "seed": SEED, "max_tokens": runner.MAX_GENERATION, "cache_prompt": False,
            "chat_template_kwargs": {"enable_thinking": kind == "text"}}


class LocalEngine:
    """Keep at most one model process on the GPU. Loads and requests need an active run guard."""

    process = None
    kind = None

    def __init__(self, output):
        self.output = output

    def api(self, path, data=None, timeout=2):
        request = Request(f"http://127.0.0.1:{self.port}{path}",
                          data=json.dumps(data).encode() if data is not None else None,
                          headers={"Content-Type": "application/json"})
        if path != "/health":
            run_guard.checkpoint(send=True)  # last step before anything but a health probe leaves the process
        with OPENER.open(request, timeout=timeout) as response:
            return json.load(response)

    def close(self):
        if self.process is not None:
            self.process.terminate()
            try:
                self.process.wait(timeout=6)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.process, self.kind = None, None

    def start(self, kind):
        self.close()  # stopping the old server can take seconds: check only after it
        started = monotonic()
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            self.port = listener.getsockname()[1]
        with (self.output / f"llama-{kind}.log").open("a", encoding="utf-8") as log:
            args = command(kind, self.port)
            print(json.dumps(args), file=log, flush=True)
            # Ignore llama.cpp options from the environment; only the pinned configuration applies.
            env = {k: v for k, v in os.environ.items() if not k.startswith("LLAMA_ARG_")}
            run_guard.checkpoint()  # never load weights outside a guarded, reserved request
            self.process = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, env=env)
        guard = run_guard.active()
        if guard is not None:
            guard.note_child(self.process.pid, str(args[0]))  # lets the guard detect an orphaned server
        deadline = started + MAX_STARTUP_SECONDS
        while monotonic() < deadline and self.process.poll() is None:
            try:
                if self.api("/health", timeout=1)["status"] == "ok":
                    self.kind = kind
                    return round((monotonic() - started) * 1000)
            except OSError:
                sleep(0.2)
        self.close()
        raise runner.ServiceError(f"llama.cpp is not ready. See llama-{kind}.log.")

    def generate(self, kind, messages, remaining):
        started = monotonic()
        usage = {}
        if self.kind != kind or self.process.poll() is not None:
            run_guard.checkpoint()  # stop file, deadline or missing guard: do not load the model
            usage["load_ms"] = self.start(kind)
        timeout = min(MAX_CALL_SECONDS, remaining - (monotonic() - started))
        if timeout <= 0:
            raise runner.ServiceError("Hết giờ trước khi gửi yêu cầu cho mô hình.")
        run_guard.checkpoint()  # the model may have loaded for minutes; api() checks once more as its last step
        try:
            result = self.api(run_guard.CHAT_PATH, payload(kind, messages), timeout)
        except HTTPError as error:
            detail = error.read(1000).decode(errors="replace")
            raise runner.ServiceError(f"llama.cpp HTTP {error.code}: {detail}") from error
        except (OSError, ValueError) as error:
            raise runner.ServiceError(f"Lỗi trao đổi với tiến trình llama.cpp: {error}") from error
        choice = result["choices"][0]
        meter = result["usage"]
        finish = choice["finish_reason"]
        timings = result.get("timings", {})
        usage.update(input_tokens=meter["prompt_tokens"], output_tokens=meter["completion_tokens"],
                     generation_ms=round((monotonic() - started) * 1000) - usage.get("load_ms", 0),
                     finish_reason=finish, timings=timings,
                     reasoning_tokens=meter.get("completion_tokens_details", {}).get("reasoning_tokens"))
        raw = choice["message"]["content"]
        if meter["prompt_tokens"] + runner.MAX_GENERATION > runner.MAX_CONTEXT:
            return {"raw": raw, "usage": usage, "error": "Vượt ngữ cảnh đã đặt."}
        if finish == "length":
            return {"raw": raw, "usage": usage, "error": "Chạm giới hạn sinh."}
        if finish != "stop":
            return {"raw": raw, "usage": usage, "error": f"llama.cpp dừng bất thường: {finish}."}
        return {"raw": raw, "usage": usage}


class LocalRun(runner.Runner):
    def _manifest(self):
        manifest = super()._manifest()
        manifest["models"] = {**manifest["models"], **self.runtime["controls"]}
        manifest["planned"] = {name: runner.LIMITS[name] for name in CONTROLS}
        return manifest

    def _base_row(self, call):
        row = super()._base_row(call)
        row["revision"] = self.runtime["controls"][call["backend"]]["revision"]
        return row


def limits():
    """Cumulative limits of the guard, from the protocol: control requests and the default phase time."""
    return {"seconds": sum(runner.DEFAULT_PHASE[name] for name in CONTROLS),
            "requests": sum(runner.LIMITS[name] for name in CONTROLS),
            "cost_usd": 0.0, "call_seconds": MAX_CALL_SECONDS, "call_cost_usd": 0.0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--package", type=Path, default=runner.PACKAGE)
    parser.add_argument("--stop-file", type=Path, default=STOP_FILE)
    parser.add_argument("--resume", action="store_true",
                        help="Continue a run directory that has progress. Never clears a stop: use run_guard clear")
    args = parser.parse_args()
    package = runner.load_package(args.package)
    runtime = setup_manifest()
    try:
        with run_guard.Guard(args.output, limits(), args.stop_file, resume=args.resume) as guard:
            engine = LocalEngine(args.output)

            def backend(kind):
                return lambda messages, remaining: engine.generate(kind, messages, remaining)

            run = LocalRun(args.output, package, {name: backend(kind) for name, kind in CONTROLS.items()},
                           simulated=False, runtime=runtime, only=CONTROLS, resume=args.resume, guard=guard)
            try:
                summary = run.run()
            finally:
                engine.close()
            summary["guard"] = guard.summary()
    except (run_guard.Refused, run_guard.Stopped) as error:
        label = "REFUSED TO START" if isinstance(error, run_guard.Refused) else "STOPPED"
        print(f"{label}: {error} Not restarting automatically.", file=sys.stderr)
        sys.exit(error.exit_code)
    summary["planned"] = {name: runner.LIMITS[name] for name in CONTROLS}
    summary["backends"] = {name: values for name, values in summary["backends"].items() if name in CONTROLS}
    for values in summary["backends"].values():
        values.pop("usd_list_price_for_wall_time", None)
    (args.output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
