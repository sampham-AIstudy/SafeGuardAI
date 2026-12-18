"""V4 probe worker: the pinned M3 Qwen3-Omni Thinking with a bounded thinking phase (budget forcing).

Why: on the V4 fiction probe (.local/v4/probe/omni-1.log) the unchanged V3 worker reached its 8,192-token
generation cap inside the thinking phase on a short factored check and a search round, so V4 published nothing.
Here thinking stops at THINK tokens or at </think>; if the cap is hit, "</think>" is appended and the answer is
generated separately (budget forcing as in s1, Muennighoff et al. 2025, https://arxiv.org/abs/2501.19393).
`forced` is reported per call so forced answers stay distinguishable. Same weights, image, GPU and seed as V3.
No listener, downloads or permanent deployment. experiments/v3_modal.py stays unchanged for V3.
"""
from io import BytesIO
from time import monotonic
import modal
from experiments.m3.adapters import OMNI_ID, OMNI_REVISION, final_json
from experiments.m3.modal_app import (
    GPU, MOUNT, READY, WEIGHTS, VOLUME_NAME, SCALEDOWN, STARTUP_TIMEOUT, vllm_image,
)

THINK, ANSWER = 6144, 3072

app = modal.App("safeguard-v4-fiction", include_source=False)
volume = modal.Volume.from_name(VOLUME_NAME)
gpu_image = vllm_image.add_local_python_source("experiments.m3", "experiments.v4_modal")


@app.cls(image=gpu_image, gpu=GPU, cpu=4, memory=65536, volumes={str(MOUNT): volume},
         timeout=180, startup_timeout=STARTUP_TIMEOUT,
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
        self.model = LLM(model=str(WEIGHTS), dtype="bfloat16", max_model_len=16384,
                         max_num_seqs=1, gpu_memory_utilization=0.85, seed=0,
                         limit_mm_per_prompt={"image": 2, "audio": 0, "video": 0},
                         disable_log_stats=True, generation_config="vllm")
        self.load_ms = round((monotonic() - started) * 1000)
        self.sent_startup = False

    @modal.method()
    def infer(self, messages):
        import torch
        from PIL import Image
        from vllm import SamplingParams

        started = monotonic()
        images, content = [], []
        for item in messages[1]["content"]:
            if item["type"] == "text":
                content.append(item)
                continue
            if item["type"] != "image" or len(images) >= 2 or len(item["bytes"]) > 1_000_000:
                raise ValueError("Images exceed the V4 probe limits.")
            with Image.open(BytesIO(item["bytes"])) as image:
                if image.width * image.height > 1_048_576:
                    raise ValueError("Image exceeds the M3 pixel limit.")
                images.append(image.convert("RGB"))
            content.append({"type": "image"})
        formatted = self.processor.apply_chat_template(
            [messages[0], {"role": "user", "content": content}], tokenize=False,
            add_generation_prompt=True, enable_thinking=True,
        )

        def generate(prompt, limit, stop=None):
            request = {"prompt": prompt}
            if images:
                request["multi_modal_data"] = {"image": images}
            params = SamplingParams(temperature=0, max_tokens=limit, seed=0, skip_special_tokens=False,
                                    stop=stop, include_stop_str_in_output=False)
            return self.model.generate([request], params, use_tqdm=False)[0]

        first = generate(formatted, THINK, stop=["</think>"])
        thought = first.outputs[0]
        forced = thought.finish_reason == "length"
        second = generate(formatted + thought.text + "\n</think>\n\n", ANSWER)
        tail = second.outputs[0]
        usage = {"input_tokens": len(first.prompt_token_ids), "thinking_tokens": len(thought.token_ids),
                 "answer_tokens": len(tail.token_ids), "output_tokens": len(thought.token_ids) + len(tail.token_ids),
                 "forced": forced, "generation_ms": round((monotonic() - started) * 1000)}
        if not self.sent_startup:
            usage.update(load_ms=self.load_ms, gpu=torch.cuda.get_device_name(),
                         gpu_bytes=torch.cuda.get_device_properties(0).total_memory)
            self.sent_startup = True
        if tail.finish_reason == "length":
            return {"error": "Omni chạm giới hạn sinh ở phần trả lời.", "usage": usage}
        try:
            answer = final_json(tail.text)
        except ValueError:
            return {"error": "Omni không trả JSON hoàn chỉnh.", "usage": usage}
        return {"answer": answer, "usage": usage}
