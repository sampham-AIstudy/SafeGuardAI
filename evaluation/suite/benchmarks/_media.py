"""Stage selected media locally so a compressed source can be streamed once."""

from contextlib import contextmanager
from contextvars import ContextVar
import hashlib
from pathlib import Path
import tempfile

from ..contract import Attachment, ContractError

_active = ContextVar("benchmark_media", default=None)


@contextmanager
def stage(ctx, cid):
    ctx.cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ctx.cache, prefix="media-") as directory:
        batch = StagedMedia(Path(directory))
        token = _active.set((ctx.root, cid, batch))
        try:
            yield batch
        finally:
            _active.reset(token)


class StagedMedia:
    def __init__(self, directory):
        self.directory = directory
        self.files = {}
        self.aliases = {}

    def store(self, key, name, media_type, content):
        if key in self.files:
            raise ContractError("duplicate selected media in release")
        metadata = describe(name, media_type, content)
        path = self.directory / str(len(self.files))
        path.write_bytes(content)
        self.files[key] = (metadata, path)

    def alias(self, item_id, key):
        self.metadata(key)
        self.aliases[item_id] = key

    def metadata(self, key):
        if key not in self.files:
            raise ContractError("selected media is missing from release")
        return self.files[key][0]

    def get(self, key):
        data = self.metadata(key)
        content = self.files[key][1].read_bytes()
        if describe(data.name, data.media_type, content) != data:
            raise ContractError("staged media changed after reading the locked release")
        return content


def describe(name, media_type, content):
    return Attachment(name, media_type, hashlib.sha256(content).hexdigest(), len(content))


def staged_bytes(ctx, cid, key):
    active = _active.get()
    if active is not None and active[:2] == (ctx.root, cid):
        batch = active[2]
        key = batch.aliases.get(key, key)
        if key in batch.files:
            return batch.get(key)
    return None
