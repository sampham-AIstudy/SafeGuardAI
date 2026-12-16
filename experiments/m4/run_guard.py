"""Gate every local model load and every model or service request behind one run guard.

- **Gate.** ``checkpoint()`` must pass before a model is loaded, and ``checkpoint(send=True)`` right before a
  request leaves the process. Both refuse when no guard is active in the process, so a direct call to an engine
  or service client cannot bypass the stop file or the cumulative limits. ``send=True`` uses up the reservation:
  one ``before_send`` allows exactly one request, and a second reservation is refused while one is pending.
- **Shared lock.** The directory ``<stop-file>.guard/`` holds a lock and a shared ledger. Every run holds the
  lock while it runs, so only one run per stop file is active at a time, across all run directories. A free
  lock whose ledger still records an active run means that run died uncleanly: write the stop file and block
  every run directory.
- **Stop file.** While it exists, even empty, ``{}`` or unreadable, nothing starts. A running process stops at
  the checkpoint closest to the send. Signals, two consecutive service errors, an abnormal exit or an
  unfinished request at exit, and an unclean death all write it.
- **Clearing is a separate command.** The run command never clears a stop, so replaying an old run command
  cannot resume. ``clear`` needs the id of the stop file that exists now, so replaying an old clear command
  cannot clear a newer stop. It also needs non-blank evidence, no active run and no surviving child process.
  It first renames the stop file to ``<stop-file>.clearing``, so a stop written meanwhile is kept, and that
  file still counts as a stop: an interrupted clear leaves the experiment stopped.
- **Run ledger.** ``guard.json`` keeps time, requests and cost across all runs of a directory. Each request is
  checked one last time and reserved right before it is sent, together with the maximum cost of one request.
  The reservation is replaced by a measured cost only after the trace row is written. A key that was sent
  without a recorded result is never sent again.

Commands, from the repository root:
  python3 -B -m experiments.m4.run_guard stop <stop-file> "reason"
  python3 -B -m experiments.m4.run_guard check <stop-file>          # stop id, active run, clearances
  python3 -B -m experiments.m4.run_guard clear <stop-file> <stop-id> "authorizing evidence"
  python3 -B -m experiments.m4.run_guard status <run-directory>
"""

import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import secrets
import signal
import sys
import time

from experiments.exp008.budget import atomic_json, exclusive

SCHEMA = 2
SIGNALS = (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)
LIMIT_KEYS = ("seconds", "requests", "cost_usd", "call_seconds", "call_cost_usd")
CHAT_PATH = "/v1/chat/completions"
CLEAR_HINT = "python3 -B -m experiments.m4.run_guard check|clear <stop-file>"
_ACTIVE = []  # guards open in this process, innermost last


class Refused(Exception):
    """Did not start, send or clear. No request was sent by this call."""
    exit_code = 4


class Stopped(BaseException):
    """Stopped by a signal or the stop file. A BaseException so ordinary error handling cannot swallow it."""
    exit_code = 3


class Exhausted(Exception):
    """The next request may not be sent: a limit is reached or the key was sent before. Nothing was sent."""


def iso(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat(timespec="seconds")


def number(value, minimum=0):
    return (isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
            and value >= minimum)


def shared_dir(stop_path):
    stop_path = Path(stop_path)
    return stop_path.with_name(stop_path.name + ".guard")


def clearing_path(stop_path):
    """Where ``clear`` moves the stop file while it records the clearance. It still counts as a stop."""
    stop_path = Path(stop_path)
    return stop_path.with_name(stop_path.name + ".clearing")


def stopped(path):
    return os.path.lexists(path) or os.path.lexists(clearing_path(path))


def read_stop(path):
    """Stop file content for display, or None when there is no stop file. An odd file still means stopped."""
    path = Path(path)
    if not stopped(path):
        return None
    if not os.path.lexists(path):
        return {"reason": f"An interrupted clear left {clearing_path(path)}; still treated as stopped. "
                          f"Run clear again to restore and review it."}
    return _read_stop_file(path)


def _read_stop_file(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        value = None
    if not isinstance(value, dict) or not str(value.get("reason") or "").strip():
        return {"reason": "The stop file has no readable reason; still treated as stopped.", "content": value}
    return value


def stop_id(path):
    """Id of the stop file that exists now: the first 16 hex digits of the SHA-256 of its bytes."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def write_stop(path, reason, clock=time.time):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_json(path, {"at": iso(clock()), "reason": reason, "pid": os.getpid(), "nonce": secrets.token_hex(4)})


def alive(child):
    try:
        return Path(f"/proc/{child['pid']}/cmdline").read_bytes().split(b"\0")[0].decode() == child["cmd"]
    except OSError:
        return False


def flush(stream):
    stream.flush()
    os.fsync(stream.fileno())


def active():
    """The innermost guard open in this process, or None."""
    return _ACTIVE[-1] if _ACTIVE else None


def require_active():
    """Refuse unless a guard is open in this process. Entry points call it before touching a service."""
    guard = active()
    if guard is None:
        raise Refused("No run guard is active in this process. Model loads and requests must run inside "
                      "experiments.m4.run_guard.Guard.")
    return guard


def checkpoint(send=False):
    """Call before loading a model, and with ``send=True`` as the last step before a request leaves the process.

    Refuses without an active guard. With one, the request must already be reserved with ``before_send`` and the
    reservation must not be used yet; ``send=True`` uses it up. A stop file or an expired time budget releases
    the reservation and raises ``Stopped`` or ``Exhausted``.
    """
    require_active().confirm_send(send=send)


# ---------------------------------------------------------------- shared, experiment-wide ledger

def _load_shared(path):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"schema": SCHEMA, "active": None, "runs": [], "clears": [], "clears_seen": 0}


def _close_unclean(state, call_seconds):
    """Close the last run still marked 'running' in a guard.json: its in-flight request counts as unrecorded."""
    last = state["runs"][-1] if state["runs"] else None
    if not last or last["end"] != "running":
        return None
    flight = state["in_flight"]
    last["ended_at"] = last["last_seen"] + (call_seconds if flight else 0)
    last["end"] = "unclean"
    if flight:
        state["unrecorded"].append(flight)
        state["in_flight"] = None
    return last


def _recover(shared, shared_path, stop_path, clock):
    """Call only while holding the shared lock. Returns a refusal reason, or None."""
    entry = shared["active"]
    if entry is not None:
        shared["runs"].append({**entry, "end": "unclean"})
        shared["active"] = None
        atomic_json(shared_path, shared)
        try:
            if not (Path(entry["output"]) / "guard.json").is_file():
                raise FileNotFoundError(entry["output"])  # never recreate a deleted run directory
            with exclusive(Path(entry["output"])):
                path = Path(entry["output"]) / "guard.json"
                state = json.loads(path.read_text(encoding="utf-8"))
                if _close_unclean(state, state["limits"]["call_seconds"]):
                    atomic_json(path, state)
        except (OSError, ValueError, KeyError):
            pass  # the next open of that directory closes the unfinished run itself
        if not stopped(stop_path):
            write_stop(stop_path, f"Previous run (pid {entry['pid']}, {entry['output']}) ended uncleanly.", clock)
    last = shared["runs"][-1] if shared["runs"] else None
    survivors = [child for child in (last or {}).get("children", []) if alive(child)]
    if survivors:
        return f"Child processes of the previous run are still alive: {survivors}. Stop and verify them first."
    return None


def _restore_stop(pending, stop_path):
    """Publish without replacing a concurrent stop. Either name blocks runs."""
    try:
        os.link(pending, stop_path, follow_symlinks=False)
    except FileExistsError:
        raise Refused("A newer stop arrived during recovery. Both stop files are retained.") from None
    pending.unlink()


def clear(stop_path, expected_id, evidence, clock=time.time):
    """Remove the stop file. A separate command, never part of a run. Returns the entry saved in the ledger."""
    stop_path, pending = Path(stop_path), clearing_path(stop_path)
    evidence = str(evidence or "").strip()
    if not evidence:
        raise Refused("Missing evidence authorizing the removal of the stop.")
    if not stopped(stop_path):
        raise Refused("There is no stop file to clear.")
    with ExitStack() as stack:
        try:
            shared_path = stack.enter_context(exclusive(shared_dir(stop_path)))
        except BlockingIOError:
            raise Refused("A guarded run is active. A stop is never cleared while a run is active.") from None
        shared = _load_shared(shared_path)
        if os.path.lexists(pending):
            if os.path.lexists(stop_path):
                raise Refused(f"An interrupted clear left {pending} next to a newer stop file. Both still stop "
                              "the experiment. Inspect both, then remove the older one by hand.")
            _restore_stop(pending, stop_path)
            raise Refused(f"An earlier clear was interrupted. Its stop file is restored at {stop_path} "
                          f"(id {stop_id(stop_path)}). Read it again with check, then decide.")
        reason = _recover(shared, shared_path, stop_path, clock)
        if reason:
            raise Refused(reason)
        try:
            current = stop_id(stop_path)
        except OSError as error:
            raise Refused(f"Cannot read the stop file to compute its id: {error}") from None
        if expected_id != current:
            raise Refused(f"Stop id {expected_id!r} does not match the current stop file ({current}). "
                          "An old clear command cannot be reused. Read it again with check, then decide.")
        os.rename(stop_path, pending)  # from here on, a newly written stop lands at stop_path and is kept
        committed = False
        try:
            moved = stop_id(pending)
            if moved != expected_id:
                raise Refused(f"The stop file changed during clear (now {moved}). It stays in place. "
                              "Read it again with check, then decide.")
            entry = {"at": iso(clock()), "stop_id": moved, "stop": _read_stop_file(pending),
                     "evidence": evidence, "pid": os.getpid()}
            shared["clears"].append(entry)
            atomic_json(shared_path, shared)
            committed = True
        finally:
            if not committed and not os.path.lexists(stop_path):
                _restore_stop(pending, stop_path)  # not recorded: put the stop back
        pending.unlink()  # an interruption before this line leaves the experiment stopped
        return entry


# ---------------------------------------------------------------- guard of one run directory

class Guard:
    def __init__(self, output, limits, stop_path, *, resume=False, clear_stop=None, legacy=None, clock=time.time):
        missing = set(LIMIT_KEYS) - set(limits)
        if missing:
            raise ValueError(f"Missing limits: {sorted(missing)}")
        bad = [key for key in LIMIT_KEYS if not number(limits[key])]
        if bad or not isinstance(limits["requests"], int):
            raise ValueError(f"Limits must be finite and non-negative, requests an integer: {bad}")
        self.output, self.stop_path, self.clock = Path(output), Path(stop_path), clock
        self.limits = {key: limits[key] for key in LIMIT_KEYS}
        self.resume, self.clear_stop, self.legacy = resume, clear_stop, legacy
        self.path = self.output / "guard.json"
        self.state, self.shared, self.shared_path, self.run, self.end = None, None, None, None, None
        self._stack, self._handlers = ExitStack(), {}

    # ------------------------------------------------------------ start

    def __enter__(self):
        try:
            self._open()
        except BaseException:
            self._stack.close()
            raise
        _ACTIVE.append(self)
        return self

    def _refuse_if_stopped(self):
        stop = read_stop(self.stop_path)
        if stop is not None:
            raise Refused(f"The experiment is stopped since {stop.get('at')}: {str(stop.get('reason')).rstrip('.')}. "
                          f"The run command never clears a stop. An authorized person uses: {CLEAR_HINT}.")

    def _open(self):
        if self.clear_stop is not None:
            raise Refused(f"The run command does not clear stops, even with evidence. Use: {CLEAR_HINT}.")
        self._refuse_if_stopped()  # nothing touched yet
        try:
            self.shared_path = self._stack.enter_context(exclusive(shared_dir(self.stop_path)))
        except BlockingIOError:
            raise Refused("Another guarded run is active (shared lock of this stop file).") from None
        self.shared = _load_shared(self.shared_path)
        reason = _recover(self.shared, self.shared_path, self.stop_path, self.clock)
        if reason:
            raise Refused(reason)
        self._refuse_if_stopped()  # recovery or someone else may have just written it
        try:
            self._stack.enter_context(exclusive(self.output))
        except BlockingIOError:
            raise Refused("Another runner holds this run directory.") from None
        trace = self.output / "trace.jsonl"
        if self.path.exists():
            self.state = json.loads(self.path.read_text(encoding="utf-8"))
            if self.state.get("schema") != SCHEMA:
                raise Refused(f"guard.json uses schema {self.state.get('schema')}, not {SCHEMA}. "
                              "No automatic conversion.")
            if self.state["limits"] != self.limits:
                raise Refused(f"Limits differ from the recorded {self.state['limits']}. "
                              "Limits cannot be raised on resume.")
            last = _close_unclean(self.state, self.limits["call_seconds"])
            if last:
                self._save()
                write_stop(self.stop_path, f"Previous run (pid {last['pid']}) ended uncleanly.", self.clock)
                raise Refused(f"Previous run (pid {last['pid']}) ended uncleanly. The stop file was written.")
        elif trace.exists():
            rows = sum(1 for line in trace.read_text(encoding="utf-8").splitlines() if line.strip())
            self.state = self._import_legacy(rows)
        else:
            self.state = self._new_state()
        if (self.state["sent"] or trace.exists()) and not self.resume:
            raise Refused("The run directory already has progress. Resume only with resume, after checking "
                          "authorization.")
        reason = self.blocked()
        if reason:
            raise Refused(reason)
        now = self.clock()
        clears = self.shared["clears"][self.shared["clears_seen"]:]
        self.run = {"started_at": now, "last_seen": now, "ended_at": None, "end": "running", "pid": os.getpid(),
                    "children": [], "after_clears": clears}
        self.state["runs"].append(self.run)
        self.shared["clears_seen"] = len(self.shared["clears"])
        self.shared["active"] = {"output": str(self.output.resolve()), "run": len(self.state["runs"]) - 1,
                                 "pid": os.getpid(), "started_at": iso(now), "children": []}
        atomic_json(self.shared_path, self.shared)  # shared ledger first: a death right after is still detected
        self._save()
        for sig in SIGNALS:
            self._handlers[sig] = signal.signal(sig, self._on_signal)

    def _new_state(self):
        return {"schema": SCHEMA, "limits": self.limits, "runs": [], "sent": 0, "unrecorded": [],
                "in_flight": None, "cost_usd": 0.0, "service_errors": 0, "legacy": None}

    def _import_legacy(self, rows):
        """A trace without guard.json: accept only reconciled usage with complete evidence."""
        legacy = self.legacy or {}
        source = str(legacy.get("source") or "").strip()
        requests, seconds, cost = legacy.get("requests"), legacy.get("seconds"), legacy.get("cost_usd")
        problems = []
        if not source:
            problems.append("missing reconciliation source")
        if not (isinstance(requests, int) and number(requests, max(rows, 1))):
            problems.append(f"sent requests must be an integer of at least {max(rows, 1)} and the trace row count")
        if not (number(seconds) and seconds > 0):
            problems.append("elapsed time must be greater than 0")
        if not number(cost):
            problems.append("reconciled cost must be a non-negative number")
        if problems:
            raise Refused("The directory has a trace but no guard.json. Missing evidence of usage: "
                          + "; ".join(problems) + ".")
        state = self._new_state()
        state["legacy"] = {"seconds": seconds, "requests": requests, "cost_usd": cost, "source": source,
                           "trace_rows": rows, "unrecorded_requests": requests - rows}
        state["sent"], state["cost_usd"] = requests, float(cost)
        return state

    # ------------------------------------------------------------ while running

    def elapsed(self):
        legacy = float((self.state.get("legacy") or {}).get("seconds", 0))
        now = self.clock()
        return legacy + sum((run["ended_at"] if run["ended_at"] is not None else now) - run["started_at"]
                            for run in self.state["runs"])

    def blocked(self):
        """Reason the next request may not be sent, or None. Raises Stopped when running and stopped."""
        if stopped(self.stop_path):
            reason = read_stop(self.stop_path)["reason"]
            if self.run is not None:
                self.end = f"stopped: {reason}"
                raise Stopped(reason)
            return f"The experiment is stopped: {reason}"
        if self.elapsed() >= self.limits["seconds"]:
            return "Cumulative time budget exhausted."
        if self.state["sent"] >= self.limits["requests"]:
            return "Cumulative request cap reached, including unrecorded requests."
        if self.state["cost_usd"] + self.limits["call_cost_usd"] > self.limits["cost_usd"]:
            return "Not enough cost budget for the next request."
        return None

    def remaining(self):
        return min(self.limits["call_seconds"], self.limits["seconds"] - self.elapsed())

    def lost_keys(self):
        """Keys sent without a recorded result. Never resent, so the real request count is not exceeded."""
        flights = self.state["unrecorded"] + ([self.state["in_flight"]] if self.state["in_flight"] else [])
        return {flight["key"] for flight in flights if flight.get("key") is not None}

    def before_send(self, key):
        """Check one last time, then reserve one request and its maximum cost. Call right before sending."""
        pending = self.state["in_flight"]
        if pending is not None:
            raise Refused(f"Cannot reserve {key}: {pending['key']} is still reserved. "
                          "Record its result with after_result first.")
        reason = self.blocked()
        if reason:
            raise Exhausted(reason)
        if key in self.lost_keys():
            raise Exhausted(f"Key {key} was sent without a recorded result. Not resending.")
        reserved = self.limits["call_cost_usd"]
        self.state["sent"] += 1
        self.state["cost_usd"] += reserved
        self.state["in_flight"] = {"key": key, "at": iso(self.clock()), "run": len(self.state["runs"]),
                                   "reserved_cost_usd": reserved}
        self._touch()
        return self.state["sent"]

    def confirm_send(self, send=False):
        """Check again before a model load and, with ``send=True``, right before the request leaves the process.

        ``send=True`` uses up the reservation, so it allows exactly one request. When blocked, release the
        reservation, because nothing was sent.
        """
        flight = self.state["in_flight"]
        if flight is None:
            raise Refused("A model load or request without a reservation in the guard. Call before_send first.")
        if flight.get("sent_at"):
            raise Refused(f"The reservation of {flight['key']} was already used for a request. "
                          "Record its result with after_result, then reserve the next request.")
        if stopped(self.stop_path) or self.elapsed() >= self.limits["seconds"]:
            self.state["sent"] -= 1
            self.state["cost_usd"] -= flight["reserved_cost_usd"]
            self.state["in_flight"] = None
            self._touch()
            reason = self.blocked()  # raises Stopped when the stop file exists
            raise Exhausted(f"{reason} Detected before the request left the process; nothing was sent.")
        flight["sent_at" if send else "confirmed_at"] = iso(self.clock())
        self._touch()

    def after_result(self, cost_usd=None, service_error=False):
        """Call after the trace row is written. Without a measured cost the reserved maximum stays charged.

        Returns the number of consecutive service errors, kept across runs.
        """
        flight = self.state["in_flight"]
        if flight is not None:
            if number(cost_usd):
                self.state["cost_usd"] += float(cost_usd) - flight["reserved_cost_usd"]
            self.state["in_flight"] = None
        self.state["service_errors"] = self.state["service_errors"] + 1 if service_error else 0
        self._touch()
        return self.state["service_errors"]

    def note_child(self, pid, cmd):
        child = {"pid": pid, "cmd": cmd}
        if self.run is not None and child not in self.run["children"]:
            self.run["children"].append(child)
            self.shared["active"]["children"].append(child)
            atomic_json(self.shared_path, self.shared)
            self._touch()

    def stop(self, reason):
        """A protocol stop condition: write the stop file so the next run does not resume by itself."""
        write_stop(self.stop_path, reason, self.clock)
        self.end = f"stopped: {reason}"

    def _on_signal(self, number_, _frame):
        for sig, previous in self._handlers.items():
            signal.signal(sig, previous)  # a second signal exits at once with the default handler
        self._handlers = {}
        name = signal.Signals(number_).name
        write_stop(self.stop_path, f"Received {name} while running.", self.clock)
        self.end = f"stopped: {name}"
        raise Stopped(name)

    # ------------------------------------------------------------ exit

    def __exit__(self, kind, error, _trace):
        try:
            if self in _ACTIVE:
                _ACTIVE.remove(self)
            for sig, previous in self._handlers.items():
                signal.signal(sig, previous)
            self._handlers = {}
            if self.run is not None:
                lost = self.state["in_flight"]
                if lost:
                    self.state["unrecorded"].append(lost)  # the reserved maximum cost stays charged
                    self.state["in_flight"] = None
                if kind is not None and not self.end:
                    self.end = f"error: {kind.__name__}: {error}"
                if (kind is not None or lost) and not stopped(self.stop_path):
                    write_stop(self.stop_path, f"Run ended abnormally ({self.end or 'unfinished request'}). "
                               "Check the trace before clearing.", self.clock)
                self.run["ended_at"] = self.clock()
                self.run["end"] = self.end or "completed"
                self._save()
                entry = self.shared["active"]
                self.shared["runs"].append({**entry, "end": self.run["end"], "ended_at": iso(self.run["ended_at"])})
                self.shared["active"] = None
                atomic_json(self.shared_path, self.shared)
        finally:
            self._stack.close()
        return False

    def _touch(self):
        self.run["last_seen"] = self.clock()
        self._save()

    def _save(self):
        atomic_json(self.path, self.state)

    def summary(self):
        return {"sent": self.state["sent"], "unrecorded": len(self.state["unrecorded"]) + bool(self.state["in_flight"]),
                "legacy_unrecorded": (self.state.get("legacy") or {}).get("unrecorded_requests", 0),
                "elapsed_seconds": round(self.elapsed(), 1), "cost_usd": round(self.state["cost_usd"], 6),
                "service_errors": self.state["service_errors"], "limits": self.limits,
                "end": self.end or "completed", "runs": len(self.state["runs"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    stop = sub.add_parser("stop", help="Write the stop file. Runs stop at the next checkpoint and never restart.")
    stop.add_argument("stop_file", type=Path)
    stop.add_argument("reason")
    check = sub.add_parser("check", help="Print the stop file, its id and the shared ledger")
    check.add_argument("stop_file", type=Path)
    remove = sub.add_parser("clear", help="Remove exactly the current stop file while no run is active")
    remove.add_argument("stop_file", type=Path)
    remove.add_argument("stop_id")
    remove.add_argument("evidence")
    status = sub.add_parser("status", help="Print guard.json of a run directory")
    status.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "stop":
        write_stop(args.stop_file, args.reason)
        print(json.dumps({"stop": read_stop(args.stop_file), "stop_id": stop_id(args.stop_file)}, ensure_ascii=False))
    elif args.command == "check":
        path = shared_dir(args.stop_file) / "state.json"
        shared = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        print(json.dumps({"stop": read_stop(args.stop_file),
                          "stop_id": stop_id(args.stop_file) if os.path.lexists(args.stop_file) else None,
                          "interrupted_clear": str(clearing_path(args.stop_file))
                          if os.path.lexists(clearing_path(args.stop_file)) else None,
                          "active": shared.get("active"), "last_run": (shared.get("runs") or [None])[-1],
                          "clears": shared.get("clears", [])}, ensure_ascii=False, indent=1))
    elif args.command == "clear":
        try:
            entry = clear(args.stop_file, args.stop_id, args.evidence)
        except Refused as error:
            print(f"CLEAR REFUSED: {error}", file=sys.stderr)
            sys.exit(Refused.exit_code)
        print(json.dumps(entry, ensure_ascii=False))
    else:
        path = args.output / "guard.json"
        if not path.exists():
            sys.exit("No guard.json yet.")
        print(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
