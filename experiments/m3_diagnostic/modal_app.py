"""Modal app for the M3 diagnostic run started by the Lead; reuses the Omni Volume, base image and contracts of M3.

Only the content of each request leaves the machine. The package, answer key, case ids, steps and file names
stay on the machine that runs the command. The serving engine is chosen with M3D_ENGINE=vllm|hf when the
command runs and is shared by all three models. Software pins live here, not in M3, so a change being tried
in M3 cannot silently change the measurement environment.

Fail closed: ``main`` and ``cache`` refuse unless a run_guard.Guard is open in the process, and each remote
request passes ``run_guard.checkpoint()``. No entry point opens a guard yet; wiring one needs approved limits.
Strings returned in result dicts and ServiceError messages land in trace rows and stay as recorded.
"""

from io import BytesIO
import json
import os
from pathlib import Path
from time import monotonic

import modal

from experiments.m3.adapters import MAX_CONTEXT, MAX_GENERATION, ServiceError
from experiments.m3.modal_app import MOUNT as OMNI_MOUNT, READY as OMNI_READY, WEIGHTS as OMNI_WEIGHTS
from experiments.m3.modal_app import base, volume as omni_volume
from experiments.m3_diagnostic.runner import (
    BACKENDS, DEFAULT_PHASE, MAX_IMAGE_BYTES, MAX_IMAGE_PIXELS, MAX_IMAGES, MODELS, PACKAGE, ClefCoverage, Runner,
    load_package,
)


ENGINE = os.environ.get("M3D_ENGINE", "vllm")
if ENGINE not in ("vllm", "hf"):
    raise ValueError("M3D_ENGINE must be vllm or hf.")
HF_PINS = ("torch==2.8.0", "torchvision==0.23.0", "torchaudio==2.8.0", "transformers==4.57.1",
           "accelerate==1.10.1", "huggingface_hub==0.35.3", "Pillow==11.3.0")
VLLM_PINS = ("vllm==0.14.1", "transformers==4.57.6", "Pillow==11.3.0")
PINS = VLLM_PINS if ENGINE == "vllm" else HF_PINS
CONTROL_VOLUME = "safeguard-m3d-control-weights"
CONTROL_MOUNT = Path("/controls")
OMNI = {"gpu": "H200", "cpu": 4, "memory": 65536, "startup": 900, "call": 300}
SMALL = {"gpu": "A10", "cpu": 2, "memory": 16384, "startup": 480, "call": 150}
SCALEDOWN = 30
CPU_TIMEOUT = 900
SOURCES = ("experiments.m3", "experiments.m3_diagnostic")
ENV = {"HF_HUB_OFFLINE": "1", "M3D_ENGINE": ENGINE}
if ENGINE == "vllm":
    ENV.update(VLLM_WORKER_MULTIPROC_METHOD="spawn", VLLM_NO_USAGE_STATS="1")

app = modal.App("safeguard-m3-diagnostic", include_source=False)
cache_app = modal.App("safeguard-m3-diagnostic-cache", include_source=False)
control_volume = modal.Volume.from_name(CONTROL_VOLUME, create_if_missing=True)
cpu_image = base.pip_install("huggingface_hub==0.35.3").add_local_python_source(*SOURCES)
gpu_image = (base.apt_install("libgl1", "libglib2.0-0", "libgomp1") if ENGINE == "vllm" else base) \
    .pip_install(*PINS).env(ENV).add_local_python_source(*SOURCES)


def control_dir(name):
    return CONTROL_MOUNT / MODELS[name]["revision"]


@cache_app.function(image=cpu_image, cpu=2, memory=8192, volumes={str(CONTROL_MOUNT): control_volume},
                    timeout=CPU_TIMEOUT, retries=0, max_containers=1, scaledown_window=2)
def download_controls():
    from huggingface_hub import snapshot_download

    done = []
    for name in ("qwen3_4b", "qwen3_vl_4b"):
        target, revision = control_dir(name), MODELS[name]["revision"]
        ready = target / ".ready"
        if not (ready.is_file() and ready.read_text() == revision):
            snapshot_download(MODELS[name]["id"], revision=revision, local_dir=target, max_workers=4,
                              allow_patterns=["*.safetensors", "*.json", "*.txt", "*.jinja", "README.md", "LICENSE"])
            ready.write_text(revision)
            control_volume.commit()
        done.append(f"{name}@{revision}")
    return "Control weights ready in the Volume: " + ", ".join(done)


@cache_app.local_entrypoint()
def cache():
    from experiments.m4 import run_guard

    run_guard.checkpoint(send=True)  # fail closed: a download is paid Modal CPU time, reserved like a request
    call = download_controls.spawn()
    try:
        print(call.get(timeout=CPU_TIMEOUT + 120))
    except (TimeoutError, modal.exception.TimeoutError, KeyboardInterrupt):
        call.cancel(terminate_containers=True)
        raise


# ---------------------------------------------------------------- input building, shared by both engines

def split_images(messages):
    """Decode at most three size-checked images; return the content with image placeholders in order."""
    from PIL import Image

    images, content = [], []
    for item in messages[1]["content"]:
        if item["type"] == "text":
            content.append({"type": "text", "text": item["text"]})
            continue
        if item["type"] != "image" or len(images) >= MAX_IMAGES or len(item["bytes"]) > MAX_IMAGE_BYTES:
            raise ValueError("Images exceed the M3 diagnostic limits.")
        with Image.open(BytesIO(item["bytes"])) as image:
            if image.width * image.height > MAX_IMAGE_PIXELS:
                raise ValueError("Image exceeds the pixel limit.")
            images.append(image.convert("RGB"))
        content.append({"type": "image"})
    return images, content


def render(kind, processor, messages):
    """Apply the model's own chat template. Omni and Qwen3-4B with thinking on; Qwen3-VL is the Instruct build."""
    if kind == "text":
        if any(item["type"] != "text" for item in messages[1]["content"]):
            raise ValueError("Qwen3-4B accepts text only.")
        user = "\n".join(item["text"] for item in messages[1]["content"])
        return processor.apply_chat_template([messages[0], {"role": "user", "content": user}], tokenize=False,
                                             add_generation_prompt=True, enable_thinking=True), []
    images, content = split_images(messages)
    if kind == "omni":
        text = processor.apply_chat_template([messages[0], {"role": "user", "content": content}], tokenize=False,
                                             add_generation_prompt=True, enable_thinking=True)
    else:
        system = {"role": "system", "content": [{"type": "text", "text": messages[0]["content"]}]}
        text = processor.apply_chat_template([system, {"role": "user", "content": content}], tokenize=False,
                                             add_generation_prompt=True)
    return text, images


def encode(kind, processor, messages):
    """Tensor inputs for transformers; also used to check the chat template and token counts locally."""
    text, images = render(kind, processor, messages)
    if kind == "text":
        return text, processor(text, return_tensors="pt")
    return text, processor(text=[text], images=images or None, return_tensors="pt", padding=True)


# ---------------------------------------------------------------- container side

def versions():
    import importlib.metadata as metadata

    found = {}
    for name in ("torch", "transformers", "vllm", "Pillow"):
        try:
            found[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            pass
    return found


def eos_ids(tokenizer, path):
    config_path = Path(path) / "generation_config.json"
    ids = json.loads(config_path.read_text()).get("eos_token_id") if config_path.is_file() else None
    ids = ids if isinstance(ids, list) else [ids if ids is not None else tokenizer.eos_token_id]
    return sorted({*ids, tokenizer.eos_token_id})


class Engine:
    """Load and generate one sample deterministically; return the raw generated text, thinking included."""

    kind = path = None

    def load(self):
        started = monotonic()
        from transformers import AutoProcessor, AutoTokenizer, Qwen3OmniMoeProcessor

        loader = {"omni": Qwen3OmniMoeProcessor, "text": AutoTokenizer, "vision": AutoProcessor}[self.kind]
        self.processor = loader.from_pretrained(self.path, local_files_only=True)
        self.tokenizer = self.processor if self.kind == "text" else self.processor.tokenizer
        self.eos = eos_ids(self.tokenizer, self.path)
        if ENGINE == "vllm":
            from vllm import LLM

            limits = {"omni": {"image": MAX_IMAGES, "audio": 0, "video": 0},
                      "vision": {"image": MAX_IMAGES, "video": 0}}.get(self.kind)
            options = {"limit_mm_per_prompt": limits} if limits else {}
            self.model = LLM(model=str(self.path), dtype="bfloat16", max_model_len=MAX_CONTEXT, max_num_seqs=1,
                             gpu_memory_utilization=0.85, seed=0, disable_log_stats=True,
                             generation_config="vllm", **options)
        else:
            import torch
            from transformers import AutoModelForCausalLM, Qwen3OmniMoeConfig, Qwen3OmniMoeForConditionalGeneration
            from transformers import Qwen3VLForConditionalGeneration

            common = {"dtype": torch.bfloat16, "device_map": {"": 0}, "attn_implementation": "sdpa",
                      "local_files_only": True}
            if self.kind == "omni":
                config = Qwen3OmniMoeConfig.from_pretrained(self.path, local_files_only=True)
                config.enable_audio_output = False
                model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(self.path, config=config, **common)
            elif self.kind == "text":
                model = AutoModelForCausalLM.from_pretrained(self.path, **common)
            else:
                model = Qwen3VLForConditionalGeneration.from_pretrained(self.path, **common)
            self.model = model.eval()
        self.load_ms, self.sent_startup = round((monotonic() - started) * 1000), False

    def infer(self, messages):
        started = monotonic()
        usage = {}
        if not self.sent_startup:
            import torch

            usage.update(load_ms=self.load_ms, engine=ENGINE, versions=versions(), gpu=torch.cuda.get_device_name(),
                         gpu_bytes=torch.cuda.get_device_properties(0).total_memory)
            self.sent_startup = True
        if ENGINE == "vllm":
            return self._vllm(messages, usage, started)
        return self._hf(messages, usage, started)

    def _vllm(self, messages, usage, started):
        from vllm import SamplingParams

        text, images = render(self.kind, self.processor, messages)
        request = {"prompt": text}
        if images:
            request["multi_modal_data"] = {"image": images}
        params = SamplingParams(temperature=0, max_tokens=MAX_GENERATION, seed=0, skip_special_tokens=False)
        try:
            result = self.model.generate([request], params, use_tqdm=False)[0]
        except ValueError as error:
            return {"error": "vLLM từ chối yêu cầu: " + str(error)[:300], "usage": usage}
        output = result.outputs[0]
        usage.update(input_tokens=len(result.prompt_token_ids), output_tokens=len(output.token_ids),
                     generation_ms=round((monotonic() - started) * 1000), finish_reason=output.finish_reason)
        if output.finish_reason == "length":
            return {"raw": output.text, "error": "Chạm giới hạn sinh.", "usage": usage}
        return {"raw": output.text, "usage": usage}

    def _hf(self, messages, usage, started):
        import torch

        _, inputs = encode(self.kind, self.processor, messages)
        prompt_tokens = inputs["input_ids"].shape[-1]
        usage["input_tokens"] = prompt_tokens
        if prompt_tokens + MAX_GENERATION > MAX_CONTEXT:
            return {"error": "Vượt ngữ cảnh đã đặt.", "usage": usage}
        if self.kind == "omni":
            inputs, generate = inputs.to(self.model.device, dtype=self.model.dtype), self.model.thinker.generate
        else:
            inputs, generate = inputs.to(self.model.device), self.model.generate
        with torch.inference_mode():
            output = generate(**inputs, max_new_tokens=MAX_GENERATION, do_sample=False, temperature=None,
                              top_p=None, top_k=None, eos_token_id=self.eos, pad_token_id=self.tokenizer.pad_token_id)
        tail = output[0, prompt_tokens:]
        raw = self.tokenizer.decode(tail, skip_special_tokens=False)
        usage.update(output_tokens=len(tail), generation_ms=round((monotonic() - started) * 1000),
                     gpu_peak_bytes=torch.cuda.max_memory_allocated())
        if len(tail) >= MAX_GENERATION and tail[-1].item() not in self.eos:
            return {"raw": raw, "error": "Chạm giới hạn sinh.", "usage": usage}
        return {"raw": raw, "usage": usage}


def ready(path, revision):
    marker = Path(path) / ".ready"
    if not marker.is_file() or marker.read_text() != revision:
        raise RuntimeError("The Volume lacks the pinned weights. Run the CPU download step first.")


@app.cls(image=gpu_image, gpu=OMNI["gpu"], cpu=OMNI["cpu"], memory=OMNI["memory"],
         volumes={str(OMNI_MOUNT): omni_volume}, timeout=OMNI["call"], startup_timeout=OMNI["startup"],
         min_containers=0, max_containers=1, scaledown_window=SCALEDOWN, retries=0)
class OmniDiagnostic(Engine):
    kind, path = "omni", OMNI_WEIGHTS

    @modal.enter()
    def start(self):
        if not OMNI_READY.is_file() or OMNI_READY.read_text() != MODELS["omni"]["revision"]:
            raise RuntimeError("The Volume lacks the pinned Qwen Omni. Run the M3 CPU download step first.")
        self.load()

    @modal.method()
    def run(self, messages):
        return self.infer(messages)


@app.cls(image=gpu_image, gpu=SMALL["gpu"], cpu=SMALL["cpu"], memory=SMALL["memory"],
         volumes={str(CONTROL_MOUNT): control_volume}, timeout=SMALL["call"], startup_timeout=SMALL["startup"],
         min_containers=0, max_containers=1, scaledown_window=SCALEDOWN, retries=0)
class TextControl(Engine):
    kind, path = "text", control_dir("qwen3_4b")

    @modal.enter()
    def start(self):
        ready(self.path, MODELS["qwen3_4b"]["revision"])
        self.load()

    @modal.method()
    def run(self, messages):
        return self.infer(messages)


@app.cls(image=gpu_image, gpu=SMALL["gpu"], cpu=SMALL["cpu"], memory=SMALL["memory"],
         volumes={str(CONTROL_MOUNT): control_volume}, timeout=SMALL["call"], startup_timeout=SMALL["startup"],
         min_containers=0, max_containers=1, scaledown_window=SCALEDOWN, retries=0)
class VisionControl(Engine):
    kind, path = "vision", control_dir("qwen3_vl_4b")

    @modal.enter()
    def start(self):
        ready(self.path, MODELS["qwen3_vl_4b"]["revision"])
        self.load()

    @modal.method()
    def run(self, messages):
        return self.infer(messages)


# ---------------------------------------------------------------- command side

def remote(handle, spec):
    """Send one request, wait with a deadline, cancel and terminate the container when late. Never retry."""
    def call(messages, remaining):
        from experiments.m4 import run_guard  # local side only; the container image does not ship it
        if remaining <= 0:
            raise ServiceError("Hết thời gian pha.")
        run_guard.checkpoint(send=True)  # refuses without an open guard and an unused reservation; uses it
        function_call = None
        try:
            function_call = handle.run.spawn(messages)
            return function_call.get(timeout=min(spec["startup"] + spec["call"] + 60, remaining))
        except (TimeoutError, modal.exception.TimeoutError, KeyboardInterrupt) as error:
            if function_call is not None:
                try:
                    function_call.cancel(terminate_containers=True)
                except modal.exception.Error:
                    raise ServiceError("Không xác nhận được đã hủy lượt Modal đang chờ.") from None
            if isinstance(error, KeyboardInterrupt):
                raise
            raise ServiceError("Quá hạn chờ, đã yêu cầu hủy lượt.") from None
        except (modal.exception.Error, RuntimeError, ValueError) as error:
            raise ServiceError(f"Lượt Modal thất bại ({type(error).__name__}). Kiểm nhật ký container.") from None
    return call


@app.local_entrypoint()
def main(output: str, package: str = str(PACKAGE), only: str = ",".join(BACKENDS), resume: bool = False,
         omni_seconds: int = DEFAULT_PHASE["omni"], control_seconds: int = DEFAULT_PHASE["qwen3_4b"]):
    from experiments.m4 import run_guard

    # Fail closed: this entry point has no approved cumulative budget yet. It refuses before reading
    # credentials or calling Modal or Cloudflare until it is wired to a run_guard.Guard with approved limits.
    run_guard.require_active()
    selected = [name.strip() for name in only.split(",") if name.strip()]
    if not selected or any(name not in BACKENDS for name in selected):
        raise ValueError("--only accepts: " + ", ".join(BACKENDS))
    backends = {"omni": remote(OmniDiagnostic(), OMNI), "qwen3_4b": remote(TextControl(), SMALL),
                "qwen3_vl_4b": remote(VisionControl(), SMALL)}
    if "clef" in selected:
        backends["clef"] = ClefCoverage(os.environ["CLOUDFLARE_ACCOUNT_ID"].strip(),
                                        os.environ["CLOUDFLARE_API_TOKEN"].strip())
    runtime = {"engine": ENGINE, "packages": PINS, "omni": OMNI, "controls": SMALL, "scaledown_seconds": SCALEDOWN,
               "precision": "bfloat16", "sampling": "greedy, seed 0",
               "image_processing": "bộ xử lý mặc định của từng mô hình, RGB",
               "omni_volume": str(OMNI_WEIGHTS), "control_volume": CONTROL_VOLUME}
    summary = Runner(Path(output), load_package(package), backends, simulated=False, runtime=runtime,
                     resume=resume, only=selected,
                     phase_seconds={"omni": omni_seconds, "qwen3_4b": control_seconds,
                                    "qwen3_vl_4b": control_seconds}).run()
    print(json.dumps(summary, ensure_ascii=False, indent=2))
