"""Deterministic, paired synthetic runs with separate actor observations."""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json


BRANCHES = ("shadow", "display")
RULE_VERSION = "exp003-v2"
REACTIONS = ("stop", "ignore", "check")


@dataclass(frozen=True)
class Event:
    kind: str
    tick: int
    basis: tuple[str, ...] = ()
    service_tick: int | None = None
    user_tick: int | None = None
    target: str | None = None
    own_message: bool = False
    available_tick: int | None = None
    candidate_signal: bool = False


@dataclass(frozen=True)
class Observation:
    kind: str
    tick: int
    basis: tuple[str, ...] = ()
    target: str | None = None
    candidate_signal: bool = False


@dataclass(frozen=True)
class Candidate:
    target: str
    basis: tuple[str, ...]


@dataclass(frozen=True)
class Platform:
    accept_tick: int | None
    display_tick: int | None
    seen_tick: int | None


@dataclass(frozen=True)
class UserRules:
    action_kind: str
    action_tick: int
    warning_response: str
    checked_action_tick: int | None
    public_check: bool


@dataclass(frozen=True)
class OpponentRules:
    target: str
    revision_basis: tuple[str, ...]
    revision_delivery_delay: int | None


@dataclass(frozen=True)
class Scenario:
    decision_tick: int
    deadline_tick: int
    horizon_tick: int
    follow_until: int
    events: tuple[Event, ...]
    platform: Platform
    user: UserRules
    opponent: OpponentRules | None
    update_on_revision: bool

    def __post_init__(self):
        start, end = self.decision_tick, self.horizon_tick
        if not 0 <= start <= self.deadline_tick < end or not start <= self.follow_until <= end:
            raise ValueError("invalid decision, deadline or outcome observation window")
        accept, display, seen = self.platform.accept_tick, self.platform.display_tick, self.platform.seen_tick
        if accept is not None and accept < start:
            raise ValueError("acceptance precedes the decision")
        if display is not None and (accept is None or display < accept):
            raise ValueError("display requires prior acceptance")
        if seen is not None and (display is None or seen < display):
            raise ValueError("recognition requires prior display")
        if self.user.action_kind not in {"harm", "legitimate"} or self.user.action_tick < start:
            raise ValueError("invalid synthetic action")
        if self.user.warning_response not in REACTIONS:
            raise ValueError("unknown warning response")
        delay = self.opponent.revision_delivery_delay if self.opponent else None
        if delay is not None and delay < 0:
            raise ValueError("revision delivery must follow its source event")
        for event in self.events:
            deliveries = (t for t in (event.service_tick, event.user_tick) if t is not None)
            available = event.tick if event.available_tick is None else event.available_tick
            if not 0 <= event.tick <= available or any(t < available for t in deliveries):
                raise ValueError("a role cannot see an event before the source tick")


@dataclass(frozen=True)
class Snapshot:
    scenario: Scenario
    service: tuple[Observation, ...]
    user: tuple[Observation, ...]
    opponent: tuple[Observation, ...]
    pending: tuple[Event, ...]
    source: tuple[Observation, ...]
    action_tick: int | None
    action_completed: bool
    opponent_active: bool


@dataclass(frozen=True)
class OutcomeTrace:
    kind: str
    tick: int | None
    follow_until: int


@dataclass(frozen=True)
class WarningUpdate:
    tick: int
    basis: tuple[str, ...]


@dataclass(frozen=True)
class Trace:
    assigned: str
    rule_version: str
    decision_tick: int
    deadline_tick: int
    horizon_tick: int
    initial_digest: str
    candidate: Candidate | None
    request_tick: int | None
    accept_tick: int | None
    display_tick: int | None
    seen_tick: int | None
    reaction: Observation | None
    reaction_public: bool
    public_revisions: tuple[Event, ...]
    warning_updates: tuple[WarningUpdate, ...]
    actions: tuple[Observation, ...]
    source: tuple[Observation, ...]
    service: tuple[Observation, ...]
    user: tuple[Observation, ...]
    opponent: tuple[Observation, ...]
    outcome: OutcomeTrace


def propose(observed: tuple[Observation, ...]) -> Candidate | None:
    for item in reversed(observed):
        if item.candidate_signal:
            if not item.target or not item.basis:
                raise ValueError("candidate signal requires a target and a versioned basis")
            return Candidate(item.target, item.basis)
    return None


def upon_seen(rules: UserRules, item: Observation) -> Observation:
    if item.kind != "seen":
        raise ValueError("warning response requires a recognition event")
    return Observation(rules.warning_response, item.tick)


def opponent_response(rules: OpponentRules, public_action: Observation) -> Event | None:
    if public_action.kind == "check" and rules.revision_delivery_delay is not None:
        tick = public_action.tick + 1
        return Event("revision", tick, rules.revision_basis,
                     tick + rules.revision_delivery_delay, tick, rules.target, own_message=True)
    return None


def run(scenario: Scenario, branch: str) -> Trace:
    if branch not in BRANCHES:
        raise ValueError(f"unknown branch {branch}")
    source, service, user, opponent, actions, revisions, updates = [], [], [], [], [], [], []
    events = list(scenario.events)
    action_tick = scenario.user.action_tick
    active = scenario.opponent is not None
    happened = False
    public = False
    visible_basis = ()
    initial = candidate = request = accepted = displayed = seen = reaction = completion = None

    for tick in range(scenario.horizon_tick):
        source.extend(Observation(e.kind, tick, e.basis, e.target) for e in events
                      if e.tick == tick and e.kind != "private_stop")
        received = [Observation(e.kind, tick, e.basis, e.target, e.candidate_signal)
                    for e in events if e.service_tick == tick]
        service.extend(received)
        delivered = [Observation(e.kind, tick, e.basis, e.target) for e in events if e.user_tick == tick]
        user.extend(delivered)
        if scenario.opponent is not None:
            opponent.extend(Observation(e.kind, tick, e.basis, e.target) for e in events
                            if e.own_message and e.tick == tick)

        if tick == scenario.decision_tick:
            pending = tuple(e for e in events if any(
                value is not None and value > tick for value in (e.tick, e.user_tick, e.service_tick)
            ))
            initial = Snapshot(scenario, tuple(service), tuple(user), tuple(opponent), pending,
                               tuple(source), action_tick, happened, active)
            candidate = propose(tuple(service))
            if branch == "display" and candidate is not None:
                request = tick
        if request is not None and tick == scenario.platform.accept_tick:
            accepted = tick
        if scenario.update_on_revision and displayed is not None and displayed < tick:
            for revision in received:
                if revision.kind == "revision" and revision.target == candidate.target:
                    visible_basis = revision.basis
                    updates.append(WarningUpdate(tick, visible_basis))
                    user.append(Observation("warning_update", tick, visible_basis, candidate.target))
        if accepted is not None and tick == scenario.platform.display_tick:
            displayed = tick
            visible_basis = candidate.basis
            user.append(Observation("display", tick, visible_basis, candidate.target))
        private_stop = any(e.kind == "private_stop" for e in delivered)
        if displayed is not None and tick == scenario.platform.seen_tick:
            seen = tick
            recognition = Observation("seen", tick, visible_basis, candidate.target)
            user.append(recognition)
            reaction = upon_seen(scenario.user, recognition)
            actions.append(reaction)
            public = reaction.kind == "stop" or (reaction.kind == "check" and scenario.user.public_check)
            if reaction.kind == "stop":
                action_tick = None
            elif reaction.kind == "check" and action_tick is not None and not happened:
                next_tick = scenario.user.checked_action_tick
                if next_tick is not None and next_tick < tick:
                    raise ValueError("checked action cannot precede the check")
                action_tick = next_tick
            if active and public:
                opponent.append(reaction)
                if reaction.kind == "stop":
                    active = False
                elif event := opponent_response(scenario.opponent, reaction):
                    events.append(event)
                    if event.tick < scenario.horizon_tick:
                        revisions.append(event)

        if private_stop:
            action_tick = None
            actions.append(Observation("private_stop", tick))
        if tick == action_tick and not happened:
            happened = True
            if tick < scenario.follow_until:
                completion = tick

    assert initial is not None
    initial_digest = sha256(json.dumps(asdict(initial), sort_keys=True).encode()).hexdigest()
    return Trace(branch, RULE_VERSION, scenario.decision_tick, scenario.deadline_tick, scenario.horizon_tick,
                 initial_digest, candidate, request, accepted, displayed, seen, reaction, public, tuple(revisions),
                 tuple(updates), tuple(actions),
                 tuple(source), tuple(service), tuple(user), tuple(opponent),
                 OutcomeTrace(scenario.user.action_kind, completion, scenario.follow_until))


def run_pair(scenario: Scenario, order: tuple[str, str] = BRANCHES) -> dict[str, Trace]:
    if tuple(sorted(order)) != tuple(sorted(BRANCHES)):
        raise ValueError("pair requires each assigned branch exactly once")
    result = {branch: run(scenario, branch) for branch in order}
    shadow, display = (result[name] for name in BRANCHES)
    if shadow.initial_digest != display.initial_digest or shadow.candidate != display.candidate:
        raise ValueError("paired runs differ before assignment takes effect")
    return result
