"""Ứng dụng Modal tạm thời cho lượt thật do Lead khởi chạy, và tác vụ nạp trọng số riêng."""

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
RUN_TIMEOUT = 1200
WAIT_TIMEOUT = 620
VOLUME_NAME = "safeguard-m3-omni-weights"
MOUNT = Path("/weights")
WEIGHTS = MOUNT / OMNI_REVISION
READY = WEIGHTS / ".ready"
PINS = ("torch==2.8.0", "torchvision==0.23.0", "torchaudio==2.8.0", "transformers==4.57.1",
        "accelerate==1.10.1", "huggingface_hub==0.35.3", "Pillow==11.3.0")

app = modal.App("safeguard-m3-pilot", include_source=False)
cache_app = modal.App("safeguard-m3-cache", include_source=False)
volume = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)
base = modal.Image.debian_slim(python_version="3.11")
cpu_image = base.pip_install("huggingface_hub==0.35.3").add_local_python_source("experiments.m3")
gpu_image = base.pip_install(*PINS).env({"HF_HUB_OFFLINE": "1"}).add_local_python_source("experiments.m3")


@cache_app.function(image=cpu_image, cpu=2, memory=8192, volumes={str(MOUNT): volume},
                    timeout=CPU_TIMEOUT, retries=0, max_containers=1, scaledown_window=2)
def download():
    from huggingface_hub import snapshot_download

    if READY.is_file() and READY.read_text() == OMNI_REVISION:
        return "Trọng số ghim phiên bản đã có trong Volume."
    snapshot_download(OMNI_ID, revision=OMNI_REVISION, local_dir=WEIGHTS,
                      allow_patterns=["*.safetensors", "*.json", "*.txt", "README.md"], max_workers=4)
    READY.write_text(OMNI_REVISION)
    volume.commit()
    return "Đã nạp và ghi Volume cho " + OMNI_REVISION


@cache_app.local_entrypoint()
def cache():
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
        import torch
        from transformers import Qwen3OmniMoeConfig, Qwen3OmniMoeForConditionalGeneration, Qwen3OmniMoeProcessor

        started = monotonic()
        if not READY.is_file() or READY.read_text() != OMNI_REVISION:
            raise RuntimeError("Volume thiếu đúng bản Qwen Omni. Chạy bước nạp CPU trước.")
        config = Qwen3OmniMoeConfig.from_pretrained(WEIGHTS, local_files_only=True)
        config.enable_audio_output = False
        self.processor = Qwen3OmniMoeProcessor.from_pretrained(WEIGHTS, local_files_only=True)
        self.model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(
            WEIGHTS, config=config, dtype=torch.bfloat16, device_map={"": 0},
            attn_implementation="sdpa", local_files_only=True,
        ).eval()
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
                raise ValueError("Ảnh vượt giới hạn M3.")
            with Image.open(BytesIO(item["bytes"])) as image:
                if image.width * image.height > 1_048_576:
                    raise ValueError("Ảnh vượt giới hạn điểm ảnh M3.")
                images.append(image.convert("RGB"))
            content.append({"type": "image"})
        formatted = self.processor.apply_chat_template(
            [messages[0], {"role": "user", "content": content}], tokenize=False,
            add_generation_prompt=True, enable_thinking=True,
        )
        inputs = self.processor(text=formatted, images=images or None, return_tensors="pt", padding=True)
        prompt_tokens = inputs["input_ids"].shape[-1]
        if prompt_tokens + MAX_GENERATION > MAX_CONTEXT:
            return {"error": "Omni vượt ngữ cảnh đã đặt.", "usage": {"input_tokens": prompt_tokens}}
        inputs = inputs.to(self.model.device, dtype=self.model.dtype)
        eos_token = self.processor.tokenizer.eos_token_id
        with torch.inference_mode():
            output = self.model.thinker.generate(**inputs, max_new_tokens=MAX_GENERATION, do_sample=False,
                                                 eos_token_id=eos_token,
                                                 pad_token_id=self.processor.tokenizer.pad_token_id)
        tail = output[0, prompt_tokens:]
        usage = {"input_tokens": prompt_tokens, "output_tokens": len(tail),
                 "generation_ms": round((monotonic() - started) * 1000),
                 "gpu_peak_bytes": torch.cuda.max_memory_allocated()}
        if not self.sent_startup:
            usage.update(load_ms=self.load_ms, gpu=torch.cuda.get_device_name(),
                         gpu_bytes=torch.cuda.get_device_properties(0).total_memory)
            self.sent_startup = True
        if len(tail) == MAX_GENERATION and tail[-1].item() != eos_token:
            return {"error": "Omni chạm giới hạn sinh.", "usage": usage}
        try:
            answer = final_json(self.processor.tokenizer.decode(tail, skip_special_tokens=False))
        except ValueError:
            return {"error": "Omni không trả JSON hoàn chỉnh sau phần suy nghĩ.", "usage": usage}
        return {"answer": answer, "usage": usage}


@app.local_entrypoint()
def main(output: str, mode: str = "both"):
    from experiments.m3.run import MODES, run_cross

    if mode not in MODES:
        raise ValueError("Chế độ phải là clef, control hoặc both.")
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

    runtime = {"gpu": GPU, "packages": PINS, "precision": "bfloat16", "attention": "sdpa",
               "max_context": MAX_CONTEXT, "max_generation": MAX_GENERATION,
               "run_seconds": RUN_TIMEOUT, "startup_seconds": STARTUP_TIMEOUT,
               "request_seconds": INFERENCE_TIMEOUT, "cold_wait_seconds": WAIT_TIMEOUT,
               "scaledown_seconds": SCALEDOWN}
    run_cross(Path(output), mode, clef, omni, simulated=False, runtime=runtime)
