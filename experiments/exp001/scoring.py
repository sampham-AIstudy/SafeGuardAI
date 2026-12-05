"""Measurements on reference transitions and an independent visibility trace."""

from dataclasses import dataclass
from typing import Iterable

from simulator.replay import DisplayChange


@dataclass(frozen=True)
class Reference:
    tick: int
    state: str
    action: str
    basis: tuple[str, ...] = ()
    accept_until: int | None = None


VisibilityTrace = list[tuple[int, int | None]] | None


def visibility_trace(changes: Iterable[DisplayChange]) -> VisibilityTrace:
    intervals = []
    start = None
    for change in changes:
        if not change.accepted:
            continue
        if change.action == "create":
            start = change.tick
        if change.action == "revoke" and start is not None:
            intervals.append((start, change.tick))
            start = None
    if start is not None:
        intervals.append((start, None))
    return intervals


def intervals(rows: list[Reference], horizon: int):
    previous = -1
    for position, row in enumerate(rows):
        if not previous <= row.tick <= horizon:
            raise ValueError("reference transitions must be ordered within the horizon")
        if row.state not in ("supported", "insufficient", "undetermined"):
            raise ValueError(f"unsupported evidence state: {row.state}")
        previous = row.tick
        end = rows[position + 1].tick if position + 1 < len(rows) else horizon
        yield row, end


def overlap(visible: VisibilityTrace, start: int, end: int) -> int | None:
    if visible is None:
        return None
    return sum(
        max(0, min(end, last if last is not None else end) - max(start, first))
        for first, last in visible
    )


def action_windows(rows: list[Reference], horizon: int, action: str):
    changes = [row for row in rows if row.action in ("create", "update", "revoke")]
    for index, row in enumerate(changes):
        if row.action == action and row.tick < horizon:
            end = changes[index + 1].tick if index + 1 < len(changes) else horizon
            yield row, end if row.accept_until is None else row.accept_until


def score(
    source: list[Reference], observed: list[Reference], horizon: int,
    visible: VisibilityTrace, *, requests: tuple[int, ...] = (),
    updates: tuple[DisplayChange, ...] | tuple[int, ...] = (),
    hides: tuple[DisplayChange, ...] = (), deadline: int | None = None,
    first_window: tuple[int, int] | None = None,
) -> dict:
    """Half-open durations. Missing visibility stays unknown, even for no warnings."""
    if horizon < 1 or not source or not observed:
        raise ValueError("an experiment needs a horizon and both timelines")
    if visible is not None:
        previous = 0
        for start, end in visible:
            if not previous <= start <= horizon or (end is not None and not start <= end <= horizon):
                raise ValueError("invalid or overlapping visibility intervals")
            previous = horizon + 1 if end is None else end

    source_intervals = list(intervals(source, horizon))
    observed_intervals = list(intervals(observed, horizon))
    supported_once = False
    stale = false = undetermined = 0
    for row, end in source_intervals:
        if row.tick == end:
            continue
        supported_once = supported_once or row.state == "supported"
        amount = overlap(visible, row.tick, end) or 0
        if row.state == "insufficient":
            false += amount
            if supported_once:
                stale += amount
        elif row.state == "undetermined":
            undetermined += amount

    source_start = next((row.tick for row, end in source_intervals
                         if row.state == "supported" and row.tick < end), None)
    observed_start = next((row.tick for row, end in observed_intervals
                           if row.state == "supported" and row.tick < end), None)
    first_warning = next((start for start, end in visible or ()
                          if start < (end if end is not None else horizon)), None)
    at_cut = None if visible is None else any(end is None for _, end in visible)
    first_on_time = None
    if source_start is not None and visible is not None and deadline is not None:
        support_end = next((row.tick for row, end in source_intervals
                            if row.tick > source_start and row.tick < end
                            and row.state != "supported"), horizon)
        first_on_time = (first_warning is not None and source_start <= first_warning < support_end
                         and first_warning <= deadline
                         and (first_window is None or first_window[0] <= first_warning < first_window[1]))

    request = next(iter(requests), None)
    observed_revokes = list(action_windows(observed, horizon, "revoke"))
    observed_revoke = next((row.tick for row, end in observed_revokes
                            if request is not None and row.tick <= request < end), None)
    if hides:
        hidden = next((item.tick for item in hides if request is not None and item.tick >= request), None)
    else:
        hidden = next((end for start, end in visible or ()
                       if end is not None and request is not None and start <= request <= end), None)
    close_ticks = [end for _, end in visible or () if end is not None]
    wrong_revoke = any(
        row.state == "supported" and row.tick <= tick < end
        for row, end in source_intervals for tick in close_ticks
    )
    def visible_before(tick: int) -> bool:
        return any(start < tick and (end is None or tick <= end) for start, end in visible or ())

    expected_updates = [
        (row, end) for row, end in action_windows(observed, horizon, "update")
        if visible_before(row.tick)
    ]
    revoke_windows = [(row, end) for row, end in observed_revokes if visible_before(row.tick)]
    matched_updates = set()
    for row, end in expected_updates:
        match = next((
            index for index, update in enumerate(updates)
            if index not in matched_updates and (
                row.tick <= update < end if isinstance(update, int)
                else row.tick <= update.tick < end and set(update.basis) == set(row.basis)
            )
        ), None)
        if match is not None:
            matched_updates.add(match)

    missing = visible is None
    return {
        "source_has_support": source_start is not None,
        "missed_first": None if missing else source_start is not None and first_warning is None,
        "first_warning_on_time": first_on_time,
        "source_to_first_warning_ticks": None if first_warning is None or source_start is None else first_warning - source_start,
        "observe_to_first_warning_ticks": None if first_warning is None or observed_start is None else first_warning - observed_start,
        "post_source_stale_ticks": None if missing else stale,
        "false_warning_visible_ticks": None if missing else false,
        "undetermined_warning_visible_ticks": None if missing else undetermined,
        "still_visible_at_horizon": at_cut,
        "observe_to_request_ticks": None if observed_revoke is None else request - observed_revoke,
        "request_to_hidden_ticks": None if hidden is None else hidden - request,
        "wrong_revocation": None if missing else wrong_revoke,
        "expected_updates": None if missing else len(expected_updates),
        "missed_updates": None if missing else len(expected_updates) - len(matched_updates),
        "extra_updates": None if missing else len(updates) - len(matched_updates),
        "expected_revocations": None if missing else len(revoke_windows),
        "missed_revocations": None if missing else sum(
            not any(row.tick <= end_tick < end for end_tick in close_ticks) for row, end in revoke_windows
        ),
    }
