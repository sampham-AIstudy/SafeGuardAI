"""Run the preregistered BGE-M3 sensitivity check with the frozen scorer."""

import argparse
from functools import partial
from hashlib import file_digest
import json
import subprocess
import sys
from time import perf_counter
from unittest.mock import patch

from experiments.exp002 import run
from experiments.exp002.fixture_access import read_test


MODULE = "experiments.exp002.sensitivity.bge_m3"
REVISION = "5617a9f61b028005a4858fdac845db406aefb181"
MODEL_DIR = run.REPO / ".local/exp002-probe/bge-m3"
MODEL_FILES = {
    "onnx/model.onnx": "f84251230831afb359ab26d9fd37d5936d4d9bb5d1d5410e66442f630f24435b",
    "onnx/model.onnx_data": "1eebfb28493f67bba03ce0ef64bfdc7fc5a3bd9d7493f818bb1d78cd798416b4",
    "tokenizer.json": "21106b6d7dab2952c1d496fb21d5dc9db75c28ed361a05f5020bbba27810dd08",
}
MAX_TOKENS = 512
BATCH_SIZE = 8
DIMENSION = 1024


class Encoder:
    def __init__(self, model_dir):
        for name, expected in MODEL_FILES.items():
            with (model_dir / name).open("rb") as stream:
                if file_digest(stream, "sha256").hexdigest() != expected:
                    raise ValueError(f"SHA-256 mismatch for {name} at {REVISION}")

        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer

        self.np = np
        self.tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=MAX_TOKENS, direction="right")
        self.tokenizer.enable_padding(
            direction="right", pad_id=self.tokenizer.token_to_id("<pad>"), pad_token="<pad>",
        )
        options = ort.SessionOptions()
        options.intra_op_num_threads = run.embedding.CPU_THREADS
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(
            str(model_dir / "onnx/model.onnx"), sess_options=options, providers=["CPUExecutionProvider"],
        )
        self.inputs = tuple(item.name for item in self.session.get_inputs())
        self.truncated = 0

    def encode(self, texts, *, query):
        # BGE-M3 uses the same raw text encoding for queries and passages.
        np = self.np
        vectors = []
        for start in range(0, len(texts), BATCH_SIZE):
            batch = self.tokenizer.encode_batch(texts[start:start + BATCH_SIZE])
            self.truncated += sum(bool(item.overflowing) for item in batch)
            fields = {
                "input_ids": [item.ids for item in batch],
                "attention_mask": [item.attention_mask for item in batch],
                "token_type_ids": [item.type_ids for item in batch],
            }
            inputs = {name: np.asarray(fields[name], dtype=np.int64) for name in self.inputs}
            hidden, = self.session.run(["token_embeddings"], inputs)
            cls = hidden[:, 0, :]
            norms = np.linalg.norm(cls, axis=1, keepdims=True)
            if hidden.dtype != np.float32 or cls.shape[1] != DIMENSION:
                raise ValueError("unexpected BGE-M3 embedding format")
            if not np.isfinite(norms).all() or (norms == 0).any():
                raise ValueError("invalid BGE-M3 embedding")
            vectors.append(cls / norms)
        return np.concatenate(vectors, axis=0) if vectors else np.empty((0, DIMENSION), dtype=np.float32)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reviewed-plan")
    mode.add_argument("--worker", choices=run.BRANCHES, help=argparse.SUPPRESS)
    mode.add_argument("--probe", action="store_true")
    args = parser.parse_args()
    run.require_offline()
    if args.probe:
        encoder = Encoder(MODEL_DIR)
        result = encoder.encode(["Một câu tiếng Việt.", "Kiểm tra vector."], query=True)
        print(json.dumps({"shape": list(result.shape), "dtype": str(result.dtype),
                          "norms": encoder.np.linalg.norm(result, axis=1).tolist(),
                          "peak_rss_kib": run.resource.getrusage(run.resource.RUSAGE_SELF).ru_maxrss}))
        return
    if args.worker:
        with patch.object(run.embedding, "Encoder", partial(Encoder, MODEL_DIR)):
            print(json.dumps(run.worker(args.worker), ensure_ascii=False))
        return

    revision, data = read_test(
        run.REPO, run.FIXTURE_FILES, reviewed_plan=args.reviewed_plan,
        freeze_marker=f"SHA-256 tham số: `{run.parameter_digest()}`",
    )
    cases, labels = (run.map_cases(data[name]) for name in run.FIXTURE_FILES)
    serialized = json.dumps(list(cases.values()), ensure_ascii=False)
    workers = {}
    for branch in run.BRANCHES:
        started = perf_counter()
        process = subprocess.run(
            [sys.executable, "-B", "-m", MODULE, "--worker", branch],
            cwd=run.REPO, text=True, encoding="utf-8", input=serialized, stdout=subprocess.PIPE, check=True,
        )
        workers[branch] = {**json.loads(process.stdout), "worker_wall_ms": run.ms_since(started)}
    report = run.run_report(revision, "test", cases, labels, workers)
    report["sensitivity_encoder"] = {"id": "BAAI/bge-m3", "revision": REVISION, "sha256": MODEL_FILES}
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
