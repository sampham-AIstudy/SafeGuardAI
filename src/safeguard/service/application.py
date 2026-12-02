"""Partner authorization, use cases, cursor binding, and worker coordination."""

from dataclasses import dataclass
from hashlib import sha256
import hmac
import json
from threading import Event as Signal, Lock, Thread
from time import monotonic

from safeguard.domain import Assessment, Scope, StoreError, validate_id
from safeguard.engine.policy import EvidenceWarningPolicy


@dataclass(frozen=True, slots=True)
class Principal:
    consumer: str
    tenant: str
    source: str
    account: str
    conversations: frozenset[str]
    operations: frozenset[str]
    subscription_generation: int = 1

    def __post_init__(self):
        validate_id(self.consumer)
        for value in (self.tenant, self.source, self.account, *self.conversations):
            validate_id(value)
        if type(self.subscription_generation) is not int or not 0 < self.subscription_generation < 2**63:
            raise ValueError("invalid_subscription_generation")

    def scope(self, conversation, operation):
        if operation not in self.operations or conversation not in self.conversations:
            raise StoreError("forbidden")
        return Scope(self.tenant, self.source, self.account, conversation)


class ConversationService:
    def __init__(self, store, *, cursor_key, worker=None, cache=None):
        if type(cursor_key) is not bytes or len(cursor_key) < 32:
            raise ValueError("invalid_cursor_key")
        self.store = store
        self._cursor_key = cursor_key
        self.worker = worker
        self.cache = cache

    def submit(self, principal, conversation, event):
        scope = principal.scope(conversation, "submit")
        receipt = self.store.admit(scope, event)
        if event.kind in ("upsert", "delete") and self.cache is not None:
            self.cache.invalidate(scope, event.message_id)
        if receipt.job_id is not None and self.worker is not None:
            self.worker.wake()
        return receipt

    def status(self, principal, conversation, job_id):
        scope = principal.scope(conversation, "read")
        validate_id(job_id)
        return self.store.job_status(scope, job_id)

    def progress(self, principal, conversation):
        return self.store.watermarks(principal.scope(conversation, "read"))

    def withdraw(self, principal, conversation, *, egress_only=False):
        scope = principal.scope(conversation, "withdraw")
        self.store.withdraw(scope, egress_only=egress_only)
        if not egress_only and self.cache is not None:
            self.cache.invalidate(scope)

    def _cursor(self, principal, scope, position):
        payload = json.dumps(
            [scope.tenant, scope.source, scope.account, scope.conversation,
             principal.consumer, principal.subscription_generation, position],
            separators=(",", ":"),
        ).encode()
        return f"{position}.{hmac.new(self._cursor_key, payload, sha256).hexdigest()}"

    def _position(self, principal, scope, cursor):
        if type(cursor) is not str or len(cursor) > 84:
            raise StoreError("invalid_cursor")
        position, separator, _ = cursor.partition(".")
        if not separator or not position.isascii() or not position.isdecimal() or len(position) > 19:
            raise StoreError("invalid_cursor")
        position = int(position)
        if not hmac.compare_digest(self._cursor(principal, scope, position), cursor):
            raise StoreError("invalid_cursor")
        return position

    def warnings(self, principal, conversation, cursor=None, *, limit=64):
        scope = principal.scope(conversation, "read")
        position = 0 if cursor is None else self._position(principal, scope, cursor)
        feed = self.store.feed(scope, self._consumer_key(principal), position, limit=limit)
        return feed, self._cursor(principal, scope, feed.next_position)

    def acknowledge(self, principal, conversation, cursor):
        scope = principal.scope(conversation, "ack")
        position = self._position(principal, scope, cursor)
        ack = self.store.ack(scope, self._consumer_key(principal), position)
        return self._cursor(principal, scope, ack)

    @staticmethod
    def _consumer_key(principal):
        return f"{principal.consumer}:{principal.subscription_generation}"


class AssessmentWorker:
    """Claim, execute and propose policy outside transactional storage."""

    def __init__(self, store, agent, policy=None, *, timeout=None):
        self.store = store
        self.agent = agent
        self.policy = policy or EvidenceWarningPolicy()
        self.timeout = timeout if timeout is not None else agent.limits.timeout
        if not 0 < self.timeout <= 120:
            raise ValueError("invalid_worker_timeout")
        self._running = {}
        self._running_lock = Lock()

    def expire_overdue(self):
        now = monotonic()
        with self._running_lock:
            expired = tuple(job for job, deadline in self._running.items() if now >= deadline)
        for job in expired:
            self.store.expire(job)

    def process_one(self):
        job = self.store.claim_next()
        if job is None:
            return None
        deadline = monotonic() + self.timeout
        with self._running_lock:
            self._running[job] = deadline
        try:
            prior = self.store.active(job.scope)
            assessment = self.agent.run(self.store, job, prior)
            if monotonic() >= deadline:
                self.store.expire(job)
                return job
            proposal = self.policy.evaluate(job, assessment, prior, self.store.defeated(job.scope))
            if not self.store.finish(job, assessment, proposal):
                # A stale claim may already be superseded. If still owned, settle without an assertion.
                self.store.finish(job, Assessment("unavailable", "publication_fenced"))
        except StoreError as error:
            self.store.finish(job, Assessment("unavailable", error.code))
        except Exception:
            self.store.finish(job, Assessment("unavailable", "execution_failed"))
        finally:
            with self._running_lock:
                self._running.pop(job, None)
        return job


class WorkerPool:
    def __init__(self, worker, *, count=2, poll_interval=0.1):
        if type(count) is not int or not 0 < count <= 16 or not 0 < poll_interval <= 1:
            raise ValueError("invalid_workers")
        self._worker = worker
        self._poll_interval = poll_interval
        self._stopped = Signal()
        self._work = Signal()
        self._threads = tuple(Thread(target=self._run, name=f"safeguard-worker-{index + 1}", daemon=True)
                              for index in range(count))
        self._watchdog = Thread(target=self._monitor, name="safeguard-deadline-monitor", daemon=True)
        for thread in (*self._threads, self._watchdog):
            thread.start()

    def wake(self):
        self._work.set()

    def _run(self):
        while not self._stopped.is_set():
            try:
                if self._worker.process_one() is not None:
                    continue
            except StoreError:
                pass
            self._work.wait(self._poll_interval)
            self._work.clear()

    def _monitor(self):
        while not self._stopped.wait(self._poll_interval):
            try:
                self._worker.expire_overdue()
            except StoreError:
                pass

    def close(self, *, timeout=15):
        self._stopped.set()
        self._work.set()
        deadline = monotonic() + timeout
        threads = (*self._threads, self._watchdog)
        for thread in threads:
            thread.join(max(0, deadline - monotonic()))
        return not any(thread.is_alive() for thread in threads)
