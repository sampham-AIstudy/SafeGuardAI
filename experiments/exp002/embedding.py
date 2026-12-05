"""Pinned multilingual E5 Small inference; model and runtime live outside Git."""

from hashlib import file_digest
from pathlib import Path


REVISION = "8d923955b027282ba975c0a4c825486c9ca4c490"
MODEL_FILES = {
    "model.onnx": "ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665",
    "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
}
MAX_TOKENS = 512
BATCH_SIZE = 8
CPU_THREADS = 4


def verify_assets(model_dir: Path) -> None:
    for name, expected in MODEL_FILES.items():
        with (model_dir / name).open("rb") as stream:
            actual = file_digest(stream, "sha256").hexdigest()
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {name} at revision {REVISION}")


class Encoder:
    def __init__(self, model_dir: Path):
        verify_assets(model_dir)
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer

        self.np = np
        self.tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=MAX_TOKENS)
        self.tokenizer.enable_padding(pad_id=self.tokenizer.token_to_id("<pad>"), pad_token="<pad>")
        options = ort.SessionOptions()
        options.intra_op_num_threads = CPU_THREADS
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(model_dir / "model.onnx"), sess_options=options,
                                            providers=["CPUExecutionProvider"])
        self.inputs = tuple(item.name for item in self.session.get_inputs())
        self.truncated = 0

    def encode(self, texts, *, query: bool):
        np = self.np
        prefix = "query: " if query else "passage: "
        vectors = []
        for start in range(0, len(texts), BATCH_SIZE):
            batch = self.tokenizer.encode_batch([prefix + text for text in texts[start:start + BATCH_SIZE]])
            self.truncated += sum(bool(item.overflowing) for item in batch)
            mask = np.asarray([item.attention_mask for item in batch], dtype=np.int64)
            values = {
                "input_ids": np.asarray([item.ids for item in batch], dtype=np.int64),
                "attention_mask": mask,
                "token_type_ids": np.asarray([item.type_ids for item in batch], dtype=np.int64),
            }
            hidden, = self.session.run(["last_hidden_state"], {name: values[name] for name in self.inputs})
            weights = mask.astype(np.float32)
            pooled = (hidden * weights[:, :, None]).sum(axis=1) / weights.sum(axis=1, keepdims=True)
            norms = np.linalg.norm(pooled, axis=1, keepdims=True)
            if not np.isfinite(pooled).all() or (norms == 0).any():
                raise ValueError("invalid E5 embedding")
            vectors.append(pooled / norms)
        return np.concatenate(vectors, axis=0) if vectors else np.empty((0, 384), dtype=np.float32)
