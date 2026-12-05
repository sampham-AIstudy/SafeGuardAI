"""Fixed measurement controls consume one delivered observation at a time."""

from simulator.replay import Observation


class Silent:
    def observe(self, event: Observation) -> tuple[str, ...]:
        return ()


class Sticky:
    def __init__(self):
        self.basis: tuple[str, ...] = ()

    def observe(self, event: Observation) -> tuple[str, ...]:
        if not self.basis and event.marked_signal:
            self.basis = (event.id,)
        return self.basis


class Revisable:
    def __init__(self):
        self.active: dict[str, str] = {}
        self.versions: dict[str, int] = {}

    def observe(self, event: Observation) -> tuple[str, ...]:
        entity = event.entity_id
        if entity is not None and event.kind in ("message", "edit", "delete"):
            if event.source_tick >= self.versions.get(entity, -1):
                self.versions[entity] = event.source_tick
                self.active.pop(entity, None)
                if event.kind != "delete" and event.marked_signal:
                    self.active[entity] = event.id
        return tuple(sorted(self.active.values()))


POLICIES = {"B0": Silent, "B1": Sticky, "B2": Revisable}
