"""Process memory and timing summaries for Lab sessions."""

import resource


def _rss_kb() -> int:
    """Read the process high-water mark on Linux, falling back to getrusage."""
    try:
        with open("/proc/self/status", encoding="ascii") as handle:
            for line in handle:
                if line.startswith("VmHWM:"):
                    return int(line.split()[1])
    except OSError:
        pass
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def percentiles(values: list) -> dict | None:
    if not values:
        return None
    ordered = sorted(values)

    def pick(q):
        return ordered[min(len(ordered) - 1, max(0, round(q * (len(ordered) - 1))))]
    return {"n": len(ordered), "p50": pick(0.5), "p95": pick(0.95), "max": ordered[-1],
            "tong": sum(ordered), "tb": round(sum(ordered) / len(ordered), 3)}
