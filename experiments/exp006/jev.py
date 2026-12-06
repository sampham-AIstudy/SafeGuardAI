"""Jev transport for EXP-006. A caller must opt in after explicit user approval."""

from dataclasses import dataclass
from decimal import Decimal
from email.utils import parsedate_to_datetime
import fcntl
from http.client import HTTPException
import json
import os
from pathlib import Path
import ssl
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from experiments.exp006.branches import MODEL, validate_probabilities

ENDPOINT = "https://api.typesafe.ai/v1/systemone"
PRICE_PER_TOKEN = Decimal("0.000000042")
MAX_BUDGET = Decimal("1")  # user cap for all of EXP-006, 2026-12-06
# Standard 64k context. Reserve the binary interpretation of 64k so a POST
# fits even when the provider's exact metering is unavailable beforehand.
POST_RESERVE = 65_536
DELAYS = (1, 2, 4)


DEFAULT_LEDGER = Path(".local/exp006-jev-ledger.jsonl")
LEDGER_KINDS = {"billed", "uncertain", "prior"}


class Ledger:
    """Append-only cost ledger outside the repository, shared by every EXP-006 process.

    Each line is {"type": billed|uncertain|prior, "tokens": int}. `billed` is HTTP 200 usage,
    `uncertain` is the reservation for an attempt whose charge is unknown, and `prior` is spending
    that happened before the ledger existed. The user's 1 USD cap applies to the sum of all lines.
    """

    def __init__(self, path):
        self.path = Path(path)

    def total_tokens(self):
        if not self.path.exists():
            return 0
        total = 0
        with self.path.open(encoding="utf-8") as handle:
            fcntl.flock(handle, fcntl.LOCK_SH)
            for line in handle:
                try:
                    record = json.loads(line)
                    tokens = record["tokens"]
                    if record["type"] not in LEDGER_KINDS or type(tokens) is not int or tokens < 0:
                        raise ValueError
                except (ValueError, KeyError, TypeError):
                    raise ValueError("cost ledger is corrupt; refusing to spend") from None
                total += tokens
        return total

    def append(self, kind, tokens, **meta):
        if kind not in LEDGER_KINDS or type(tokens) is not int or tokens < 0:
            raise ValueError("invalid ledger record")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            handle.write(json.dumps({"type": kind, "tokens": tokens, **meta}, ensure_ascii=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())

    def ensure_prior(self, tokens, note):
        if self.path.exists() and any('"prior"' in line for line in self.path.read_text(encoding="utf-8").splitlines()):
            return False
        self.append("prior", tokens, note=note)
        return True


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class JevStopped(RuntimeError):
    """An experiment-level failure or budget stop; do not send more requests."""

    def __init__(self, reason, attempts=()):
        super().__init__(reason)
        self.attempts = tuple(attempts)


@dataclass(frozen=True)
class Reply:
    probabilities: dict | None
    attempts: tuple[int | str, ...]
    input_tokens: int | None = None
    error: str | None = None


def retry_after(header, now):
    if not header:
        return 0
    if header.isascii() and header.isdecimal():
        return int(header)
    try:
        return max(0, parsedate_to_datetime(header).timestamp() - now)
    except (ValueError, TypeError, OverflowError):
        return 0


def wire_bytes(payload):
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


class JevClient:
    """One sequential client for the full experiment, shared by A and C."""

    def __init__(self, *, allow_jev=False, max_cost_usd=MAX_BUDGET, timeout=30.0,
                 max_retry_wait=60.0, opener=None, sleep=time.sleep, ledger=None):
        limit = Decimal(str(max_cost_usd))
        if not limit.is_finite() or not 0 < limit <= MAX_BUDGET:
            raise ValueError("EXP-006 requires a finite budget in (0, 1] USD")
        if not 0 < timeout <= 300 or not 0 < max_retry_wait <= 300:
            raise ValueError("timeouts and retry waits must be in (0, 300] seconds")
        self._allowed = allow_jev is True
        if self._allowed and ledger is None:
            raise ValueError("EXP-006 requires a cumulative cost ledger before any Jev call")
        self._ledger = Ledger(ledger) if ledger is not None and not isinstance(ledger, Ledger) else ledger
        self._limit = limit
        self._timeout = timeout
        self._max_wait = max_retry_wait
        self._opener = opener if opener is not None else build_opener(ProxyHandler({}), NoRedirect())
        self._sleep = sleep
        self._stop_reason = None
        self.input_tokens = 0
        self.uncertain_tokens = 0
        self.posts = 0

    @property
    def cost_usd(self):
        return self.input_tokens * PRICE_PER_TOKEN

    def committed_tokens(self):
        """Billed plus reserved tokens over every EXP-006 process, read from the ledger."""
        return self._ledger.total_tokens()

    def _bill(self, tokens):
        self.input_tokens += tokens
        self._ledger.append("billed", tokens)

    def _uncertain(self):
        self.uncertain_tokens += POST_RESERVE
        self._ledger.append("uncertain", POST_RESERVE)

    def _stop(self, reason, attempts):
        self._stop_reason = reason
        raise JevStopped(reason, attempts)

    def _retry(self, attempt, attempts, after=0):
        if attempt == len(DELAYS):
            if attempts.count(429) > 1:
                self._stop("Jev rate limit persisted", attempts)
            return False
        delay = max(DELAYS[attempt], after)
        if delay > self._max_wait:
            self._stop("Jev Retry-After exceeds the retry time budget", attempts)
        self._sleep(delay)
        return True

    def fetch(self, branch, prepared):
        """Run one declared pass. The gate precedes key lookup and all network I/O."""
        if not self._allowed:
            raise PermissionError("EXP-006 Jev requires explicit user permission and allow_jev=True")
        if self._stop_reason is not None:
            raise JevStopped(self._stop_reason)
        if prepared.prefix.synthetic is not True:
            raise PermissionError("EXP-006 Jev accepts only synthetic prefixes")
        payload = prepared.payload(branch)
        body = wire_bytes(payload)
        key = os.environ.get("JEV_API_KEY", "")
        if not key.isascii() or not key or any(c.isspace() for c in key):
            self._stop("invalid Jev credential configuration", ())
        if key.encode() in body:
            self._stop("credential overlaps outgoing payload", ())
        request = Request(ENDPOINT, data=body, method="POST", headers={
            "Authorization": "Bearer " + key, "Content-Type": "application/json",
        })
        attempts = []
        for attempt in range(len(DELAYS) + 1):
            try:
                committed = self.committed_tokens()
            except ValueError:
                self._stop("cost ledger unreadable", attempts)
            if (committed + POST_RESERVE) * PRICE_PER_TOKEN > self._limit:
                self._stop("Jev cost cap", attempts)
            self.posts += 1
            try:
                with self._opener.open(request, timeout=self._timeout) as response:
                    raw = response.read()
            except HTTPError as error:
                status = error.code
                header = error.headers.get("Retry-After") if error.headers else None
                error.close()
                attempts.append(status)
                if status in {401, 402, 403, 404} or 300 <= status <= 399:
                    self._stop(f"Jev HTTP {status}", attempts)
                if 500 <= status <= 599:
                    self._uncertain()
                if status == 429 or 500 <= status <= 599:
                    if self._retry(attempt, attempts, retry_after(header, time.time())):
                        continue
                return Reply(None, tuple(attempts), error=f"HTTP {status}")
            except (OSError, HTTPException) as error:
                cause = error.reason if isinstance(error, URLError) else error
                if isinstance(cause, ssl.SSLCertVerificationError):
                    self._stop("Jev TLS certificate verification failed", (*attempts, "TLS certificate"))
                attempts.append(type(cause).__name__)
                self._uncertain()
                if self._retry(attempt, attempts):
                    continue
                return Reply(None, tuple(attempts), error="connection")
            return self._decode(raw, key, payload, (*attempts, 200))
        raise AssertionError("retry loop exhausted without a result")

    def _decode(self, raw, key, payload, attempts):
        tokens = None
        try:
            if key.encode() in raw:
                self._stop("credential found in Jev response", attempts)
            value = json.loads(raw)
            metered = value["usage"]["input_tokens"]
            if type(metered) is not int or metered < 0:
                raise ValueError("invalid token accounting")
            tokens = metered
            self._bill(tokens)
            if self.committed_tokens() * PRICE_PER_TOKEN > self._limit:
                self._stop("Jev cost cap after provider accounting", attempts)
            if value["model"] != MODEL:
                self._stop("unexpected Jev model version", attempts)
            answers = value["answers"]
            distributions = {name: answer["probabilities"] for name, answer in answers.items()}
            validate_probabilities(payload["questions"], distributions)
            if any(answer["type"] != "choice" or answer["choice"] not in distributions[name]
                   or distributions[name][answer["choice"]] != max(distributions[name].values())
                   for name, answer in answers.items()):
                raise ValueError("invalid selected Choice")
        except (AttributeError, KeyError, TypeError, ValueError):
            if tokens is None:
                self._uncertain()
            return Reply(None, attempts, tokens, "invalid response schema")
        return Reply(distributions, attempts, tokens)

    def fetch_two(self, branch, prepared):
        return self.fetch(branch, prepared), self.fetch(branch, prepared)
