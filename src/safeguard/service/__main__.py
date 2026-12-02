"""Run the local synthetic integration testbed."""

import argparse
from contextlib import closing
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
from secrets import token_bytes
from threading import BoundedSemaphore

from safeguard.processing import default_processors, fixture_media_processors
from safeguard.service.application import Principal
from safeguard.service.fixture import FixtureDecisions
from safeguard.service.http import IntegrationRouter, handler_for
from safeguard.service.runtime import open_service
from safeguard.storage.conversations import SQLiteConversationStore


class _Server(ThreadingHTTPServer):
    daemon_threads = False

    def __init__(self, address, handler):
        self._connections = BoundedSemaphore(16)
        super().__init__(address, handler)

    def process_request(self, request, client_address):
        if self._connections.acquire(blocking=False):
            try:
                super().process_request(request, client_address)
                return
            except BaseException:
                self._connections.release()
                raise
        self.shutdown_request(request)

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._connections.release()


def _load_cursor_key(directory):
    path = directory / "fixture-cursor-key"
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    except FileExistsError:
        pass
    else:
        with os.fdopen(descriptor, "wb") as file:
            file.write(token_bytes(32))
            file.flush()
            os.fsync(file.fileno())
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor, "rb") as file:
        key = file.read(33)
    if len(key) != 32:
        raise ValueError("invalid_fixture_cursor_key")
    return key


def run(state_dir, port, media_tools=False, isolated_media=False, speech_model=None, speech_language="en",
        managed_media=False):
    if isolated_media or managed_media:
        from safeguard.processing_isolation import isolated_media_processors

        processors = isolated_media_processors(private_paths=(state_dir, state_dir / "conversation-db"),
                                               aggregate_resources=managed_media)
    elif media_tools:
        processors = fixture_media_processors(speech_model=speech_model, speech_language=speech_language)
    else:
        processors = default_processors(trusted_fixtures=True)
    state_dir.mkdir(mode=0o700, parents=False, exist_ok=True)
    stat = state_dir.stat(follow_symlinks=False)
    if state_dir.is_symlink() or stat.st_uid != os.getuid() or stat.st_mode & 0o077:
        raise ValueError("unsafe_fixture_directory")
    principal = Principal("demo", "fixture-tenant", "fixture-source", "fixture-account",
                          frozenset({"alpha", "beta"}), frozenset({"submit", "read", "ack"}))
    with (
        closing(SQLiteConversationStore(state_dir / "conversation-db")) as store,
        open_service(store, FixtureDecisions(), cursor_key=_load_cursor_key(state_dir),
                     processors=processors) as runtime,
    ):
        router = IntegrationRouter(
            runtime.service, lambda auth: principal if auth == "Bearer safeguard-local-fixture" else None
        )
        try:
            with _Server(("127.0.0.1", port), handler_for(router)) as server:
                print(json.dumps({"port": server.server_port, "profile": "synthetic-fixtures"}), flush=True)
                server.serve_forever()
        except KeyboardInterrupt:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--synthetic-fixtures", action="store_true", required=True)
    media = parser.add_mutually_exclusive_group()
    media.add_argument("--media-tools", action="store_true", help="Run optional Pixi readers on authored fixtures.")
    media.add_argument("--isolated-media", action="store_true", help="Run supported Pixi readers in Linux namespaces.")
    media.add_argument("--managed-media", action="store_true", help="Add aggregate systemd limits to isolated readers.")
    parser.add_argument("--speech-model", type=Path, help="Use the pinned local Whisper Tiny model on authored media.")
    parser.add_argument("--speech-language", choices=("en", "vi", "auto"), default="en")
    parser.add_argument("--state-dir", type=Path, required=True)
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("invalid port")
    if args.speech_model is not None and not args.media_tools:
        parser.error("--speech-model requires --media-tools")
    run(args.state_dir, args.port, args.media_tools, args.isolated_media, args.speech_model, args.speech_language,
        args.managed_media)


if __name__ == "__main__":
    main()
