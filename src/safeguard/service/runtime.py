"""Compose an authorized decision provider with the application and worker runtime."""

from contextlib import contextmanager
from dataclasses import dataclass

from safeguard.engine.agent import DecisionAgent
from safeguard.processing import default_processors
from safeguard.service.application import AssessmentWorker, ConversationService, WorkerPool


@dataclass(frozen=True, slots=True)
class ServiceRuntime:
    service: ConversationService
    worker: AssessmentWorker
    agent: DecisionAgent


@contextmanager
def open_service(store, provider, *, cursor_key, workers=2, processors=None, policy=None, **agent_options):
    """The caller owns the provider, store, egress policy, and credentials."""
    if type(workers) is not int or not 0 <= workers <= 16:
        raise ValueError("invalid_workers")
    if processors is None:
        processors = default_processors()
    agent = DecisionAgent(provider, processors, **agent_options)
    worker = AssessmentWorker(store, agent, policy)
    pool = WorkerPool(worker, count=workers) if workers else None
    try:
        service = ConversationService(store, cursor_key=cursor_key, worker=pool, cache=agent.cache)
        yield ServiceRuntime(service, worker, agent)
    finally:
        if pool is not None and not pool.close(timeout=agent.limits.timeout + 1):
            raise RuntimeError("workers_did_not_stop")
