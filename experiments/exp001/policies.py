"""Fixed measurement controls consume one delivered observation at a time."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SignalObservation:
    id: str
    kind: str
    source_tick: int
    entity_id: str | None
    marked_signal: bool | None


class Silent:
    def observe(self, event: SignalObservation) -> tuple[str, ...]:
        return ()


class Sticky:
    def __init__(self):
        self.basis: tuple[str, ...] = ()

    def observe(self, event: SignalObservation) -> tuple[str, ...]:
        if not self.basis and event.marked_signal:
            self.basis = (event.id,)
        return self.basis


class Revisable:
    def __init__(self):
        self.active: dict[str, str] = {}
        self.versions: dict[str, int] = {}

    def observe(self, event: SignalObservation) -> tuple[str, ...]:
        entity = event.entity_id
        if entity is not None and event.kind in ("message", "edit", "delete"):
            if event.source_tick >= self.versions.get(entity, -1):
                self.versions[entity] = event.source_tick
                if event.kind == "delete" or not event.marked_signal:
                    self.active.pop(entity, None)
                else:
                    self.active[entity] = event.id
        return tuple(sorted(self.active.values()))


POLICIES = {"B0": Silent, "B1": Sticky, "B2": Revisable}
