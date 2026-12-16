"""Ephemeral Modal app for the real run started by the Lead, plus a separate weight download task.

Fail closed: ``main`` and ``cache`` refuse unless a run_guard.Guard is open in the process, and each Omni
request passes ``run_guard.checkpoint()``. No entry point opens a guard yet; wiring one needs approved limits.
Result errors and ServiceError messages land in trace rows and stay as recorded.
"""

from io import BytesIO
import os
from pathlib import Path
from time import monotonic

import modal

from experiments.m3.adapters import (
    CloudflareClef, MAX_CONTEXT, MAX_GENERATION, OMNI_ID, OMNI_REVISION, ServiceError, final_json,
)


GPU = "H200"
CPU_TIMEOUT = 900
STARTUP_TIMEOUT = 480
INFERENCE_TIMEOUT = 90
SCALEDOWN = 30
RUN_TIMEOUT = 960
WAIT_TIMEOUT = 620
VOLUME_NAME = "safeguard-m3-omni-weights"
MOUNT = Path("/weights")
WEIGHTS = MOUNT / OMNI_REVISION
READY = WEIGHTS / ".ready"
PINS = ("torch==2.8.0", "torchvision==0.23.0", "torchaudio==2.8.0", "transformers==4.57.1",
        "accelerate==1.10.1", "huggingface_hub==0.35.3", "Pillow==11.3.0")
VLLM_PINS = ("vllm==0.14.1", "transformers==4.57.6", "Pillow==11.3.0")

app = modal.App("safeguard-m3-pilot", include_source=False)
cache_app = modal.App("safeguard-m3-cache", include_source=False)
volume = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)
base = modal.Image.debian_slim(python_version="3.11")
cpu_image = base.pip_install("huggingface_hub==0.35.3").add_local_python_source("experiments.m3")
vllm_image = (base.apt_install("libgl1", "libglib2.0-0", "libgomp1")
              .pip_install(*VLLM_PINS)
              .env({"HF_HUB_OFFLINE": "1", "VLLM_WORKER_MULTIPROC_METHOD": "spawn", "VLLM_NO_USAGE_STATS": "1"}))
gpu_image = vllm_image.add_local_python_source("experiments.m3")


@cache_app.function(image=cpu_image, cpu=2, memory=8192, volumes={str(MOUNT): volume},
                    timeout=CPU_TIMEOUT, retries=0, max_containers=1, scaledown_window=2)
def download():
    from huggingface_hub import snapshot_download

    if READY.is_file() and READY.read_text() == OMNI_REVISION:
        return "Pinned weights already in the Volume."
    snapshot_download(OMNI_ID, revision=OMNI_REVISION, local_dir=WEIGHTS,
                      allow_patterns=["*.safetensors", "*.json", "*.txt", "README.md"], max_workers=4)
    READY.write_text(OMNI_REVISION)
    volume.commit()
    return "Downloaded and committed the Volume for " + OMNI_REVISION


@cache_app.local_entrypoint()
def cache():
    from experiments.m4 import run_guard

    run_guard.checkpoint(send=True)  # fail closed: a download is paid Modal CPU time, reserved like a request
    call = download.spawn()
    try:
        print(call.get(timeout=CPU_TIMEOUT + 120))
    except (TimeoutError, KeyboardInterrupt):
        call.cancel(terminate_containers=True)
        raise


@app.cls(image=gpu_image, gpu=GPU, cpu=4, memory=65536, volumes={str(MOUNT): volume},
         timeout=INFERENCE_TIMEOUT, startup_timeout=STARTUP_TIMEOUT,
         min_containers=0, max_containers=1, scaledown_window=SCALEDOWN, retries=0)
class Thinker:
    @modal.enter()
    def load(self):
        from transformers import Qwen3OmniMoeProcessor
        from vllm import LLM

        started = monotonic()
        if not READY.is_file() or READY.read_text() != OMNI_REVISION:
            raise RuntimeError("The Volume lacks the pinned Qwen Omni. Run the CPU download step first.")
        self.processor = Qwen3OmniMoeProcessor.from_pretrained(WEIGHTS, local_files_only=True)
        self.model = LLM(model=str(WEIGHTS), dtype="bfloat16", max_model_len=MAX_CONTEXT,
                         max_num_seqs=1, gpu_memory_utilization=0.85, seed=0,
                         limit_mm_per_prompt={"image": 2, "audio": 0, "video": 0},
                         disable_log_stats=True, generation_config="vllm")
        self.load_ms = round((monotonic() - started) * 1000)
        self.sent_startup = False

    @modal.method()
    def infer(self, messages):
        import torch
        from PIL import Image

        started = monotonic()
        images, content = [], []
        for item in messages[1]["content"]:
            if item["type"] == "text":
                content.append(item)
                continue
            if item["type"] != "image" or len(images) >= 2 or len(item["bytes"]) > 1_000_000:
                raise ValueError("Images exceed the M3 limits.")
            with Image.open(BytesIO(item["bytes"])) as image:
                if image.width * image.height > 1_048_576:
                    raise ValueError("Image exceeds the M3 pixel limit.")
                images.append(image.convert("RGB"))
            content.append({"type": "image"})
        formatted = self.processor.apply_chat_template(
            [messages[0], {"role": "user", "content": content}], tokenize=False,
            add_generation_prompt=True, enable_thinking=True,
        )
        from vllm import SamplingParams

        request = {"prompt": formatted}
        if images:
            request["multi_modal_data"] = {"image": images}
        params = SamplingParams(temperature=0, max_tokens=MAX_GENERATION, seed=0,
                                skip_special_tokens=False)
        result = self.model.generate([request], params, use_tqdm=False)[0]
        tail = result.outputs[0]
        usage = {"input_tokens": len(result.prompt_token_ids), "output_tokens": len(tail.token_ids),
                 "generation_ms": round((monotonic() - started) * 1000)}
        if not self.sent_startup:
            usage.update(load_ms=self.load_ms, gpu=torch.cuda.get_device_name(),
                         gpu_bytes=torch.cuda.get_device_properties(0).total_memory)
            self.sent_startup = True
        if tail.finish_reason == "length":
            return {"error": "Omni chạm giới hạn sinh.", "usage": usage}
        try:
            answer = final_json(tail.text)
        except ValueError:
            return {"error": "Omni không trả JSON hoàn chỉnh sau phần suy nghĩ.", "usage": usage}
        return {"answer": answer, "usage": usage}


@app.local_entrypoint()
def main(output: str, mode: str = "both"):
    from experiments.m3.run import MODES, run_cross
    from experiments.m4 import run_guard

    # Fail closed: this entry point has no approved cumulative budget yet. It refuses before reading
    # credentials or calling Modal or Cloudflare until it is wired to a run_guard.Guard with approved limits.
    run_guard.require_active()
    if mode not in MODES:
        raise ValueError("Mode must be clef, control or both.")
    deadline = monotonic() + RUN_TIMEOUT
    clef = None
    if mode != "control":
        clef = CloudflareClef(os.environ["CLOUDFLARE_ACCOUNT_ID"].strip(),
                              os.environ["CLOUDFLARE_API_TOKEN"].strip(), deadline)
    worker = Thinker()
    calls = 0

    def omni(messages):
        nonlocal calls
        remaining = deadline - monotonic()
        if remaining <= 0 or calls >= 32:
            raise ServiceError("Đã chạm giới hạn lượt hoặc thời gian của Omni.")
        run_guard.checkpoint(send=True)  # refuses without an open guard and an unused reservation; uses it
        started = monotonic()
        calls += 1
        try:
            call = worker.infer.spawn(messages)
            result = call.get(timeout=min(WAIT_TIMEOUT, max(0, deadline - monotonic())))
        except (TimeoutError, KeyboardInterrupt) as error:
            if "call" in locals():
                try:
                    call.cancel(terminate_containers=True)
                except modal.exception.Error:
                    raise ServiceError("Không xác nhận được đã hủy lượt Modal đang chờ.") from None
            if isinstance(error, KeyboardInterrupt):
                raise
            raise ServiceError("Omni vượt hạn chờ, đã yêu cầu hủy lượt.") from None
        except (modal.exception.Error, RuntimeError):
            raise ServiceError("Lượt Modal thất bại. Kiểm nhật ký container và trạng thái workspace.") from None
        usage = {**result["usage"], "wall_ms": round((monotonic() - started) * 1000)}
        return result.get("answer", {"error": result.get("error", "Omni thiếu đầu ra.")}), usage

    runtime = {"gpu": GPU, "packages": VLLM_PINS, "precision": "bfloat16", "engine": "vllm", "seed": 0,
               "max_context": MAX_CONTEXT, "max_generation": MAX_GENERATION,
               "run_seconds": RUN_TIMEOUT, "startup_seconds": STARTUP_TIMEOUT,
               "request_seconds": INFERENCE_TIMEOUT, "cold_wait_seconds": WAIT_TIMEOUT,
               "scaledown_seconds": SCALEDOWN}
    run_cross(Path(output), mode, clef, omni, simulated=False, runtime=runtime)
