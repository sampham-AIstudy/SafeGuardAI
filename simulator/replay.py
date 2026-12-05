"""Open-loop delivery and immediate display for fictional experiment events."""

from dataclasses import dataclass, replace
from typing import Iterable, Literal


Visibility = Literal["full", "metadata", "reported_only"]


@dataclass(frozen=True)
class Observation:
    id: str
    kind: str
    source_tick: int
    available_tick: int
    delivery_tick: int
    entity_id: str | None = None
    sender: str | None = None
    text: str | None = None
    marked_signal: bool | None = None
    can_revoke: bool | None = None


def deliveries(
    events: Iterable[dict], horizon: int, *,
    omitted_ids: frozenset[str] = frozenset(), visibility: Visibility = "full",
) -> tuple[Observation, ...]:
    """Project events before delivery and deduplicate identical retransmissions."""
    if visibility not in ("full", "metadata", "reported_only"):
        raise ValueError(f"unsupported visibility: {visibility}")
    seen: dict[str, Observation] = {}
    result = []
    for raw in sorted(events, key=lambda event: event["delivery_tick"]):
        event = Observation(**{key: value for key, value in raw.items() if key != "reported"})
        if not 0 <= event.source_tick <= event.available_tick <= event.delivery_tick:
            raise ValueError(f"invalid clocks for event {event.id}")
        if event.delivery_tick >= horizon or event.id in omitted_ids:
            continue
        if visibility == "metadata" or (visibility == "reported_only" and not raw.get("reported")):
            event = replace(event, text=None, marked_signal=None)
        first = seen.get(event.id)
        if first is not None:
            if first != replace(event, delivery_tick=first.delivery_tick):
                raise ValueError(f"conflicting retransmission of event {event.id}")
            continue
        seen[event.id] = event
        result.append(event)
    return tuple(result)


@dataclass(frozen=True)
class DisplayChange:
    tick: int
    action: Literal["create", "update", "revoke"]
    basis: tuple[str, ...]
    accepted: bool


class Display:
    """One warning target per case; accepted changes are immediately visible."""

    def __init__(self):
        self.basis: tuple[str, ...] = ()
        self.can_revoke = True
        self.changes: list[DisplayChange] = []

    def accept(self, observation: Observation, desired: tuple[str, ...]) -> None:
        if observation.can_revoke is not None:
            self.can_revoke = observation.can_revoke
        if desired == self.basis:
            return
        if not desired:
            action = "revoke"
        elif not self.basis:
            action = "create"
        else:
            action = "update"
        accepted = action != "revoke" or self.can_revoke
        self.changes.append(DisplayChange(observation.delivery_tick, action, desired, accepted))
        if accepted:
            self.basis = desired
