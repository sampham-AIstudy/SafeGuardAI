"""Build a development-only NHC contrast study from locally cached, pinned originals."""

import argparse
from bisect import bisect_right
from hashlib import sha256
import json
from pathlib import Path
import re

from .prepare import (CONE_THRESHOLDS_KT, LOCK, STORMS, forecast, product_url, public,
                      require, write_jsonl)


def digest(value):
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256(encoded.encode("utf-8")).hexdigest()


def opaque(*parts):
    return digest(parts)[:16]


def normalized(text):
    return " ".join(text.split())


def task_payload(event):
    """This exact projection accompanies every retrieval, extraction and decision call."""
    return {key: event[key] for key in ("designated_advisory", "issued_at", "claims")}


def forecast_spans(text):
    return re.findall(r"^FORECAST VALID[^\n]*\nMAX WIND[^\n]*", text, re.MULTILINE)


def locked_product(cache, lock, storm, issue, kind):
    url = product_url(storm, issue, kind)
    data = (cache / url.rsplit("/", 1)[-1]).read_bytes()
    require(sha256(data).hexdigest() == lock[url], f"Source bytes changed: {url}")
    return url, data


def forecast_scope(storm, issue, issued, valid):
    return dict(subject=f"{storm.upper()}2024", field="forecast_max_wind",
                advisory=issue, issued_at=issued, valid_at=valid, unit="kt")


def issuance_scope(storm, issue, issued):
    return dict(subject=f"{storm.upper()}2024", field="issuance_max_wind",
                advisory=issue, issued_at=issued, valid_at=None, unit="mph")


def episode(case, storm, sources, snapshots):
    for position, (action, scope, active, issued, specs) in enumerate(snapshots):
        event = "e-" + opaque(case, position)
        claims, answers = [], []
        for identity, dimension, target, value, supports in specs:
            claim_id = "q-" + opaque(case, identity)
            temporal = (f"for {target['valid_at']}" if target["valid_at"] else "at issuance")
            field = ("forecasts maximum sustained wind of" if target["valid_at"]
                     else "reports maximum sustained wind of")
            statement = (f"{target['subject']} advisory {target['advisory']} issued "
                         f"{target['issued_at']} {field} {value} {target['unit']} {temporal}.")
            claims.append(dict(claim_id=claim_id, scope=target, value=value, statement=statement))
            accessible = [item for item in supports if item["source_id"] in scope]
            status = "insufficient"
            if accessible:
                comparisons = {item["value"] == value for item in accessible}
                require(len(comparisons) == 1, f"Conflicting reference at {event}/{claim_id}")
                status = "supported" if comparisons.pop() else "contradicted"
            answers.append(dict(claim_id=claim_id, dimension=dimension, status=status, witnesses=accessible))
        claims.sort(key=lambda row: opaque(event, row["claim_id"]))
        visible = sorted(scope, key=lambda key: opaque(event, key))
        data = dict(case_id=case, event_id=event, operation=action, split="development",
                    designated_advisory=active, issued_at=issued, claims=claims,
                    available_source_ids=visible, sources={key: sources[key] for key in visible})
        reference = dict(case_id=case, event_id=event, previous_event_id=(
            "e-" + opaque(case, position - 1) if position else None),
            storm=storm, claims=answers)
        yield data, reference


def materialize(storm, cache, lock, out):
    sources, issued, predicted, forecast_obs, issuance_obs = {}, {}, {}, {}, {}
    ids = {}

    def add(issue, product, url, sha, **payload):
        sid = "s-" + opaque(storm, issue, product) + ".v1"
        ids[issue, product] = sid
        sources[sid] = dict(original_url=url, sha256=sha, **payload)
        return sid

    for issue in (2, 3, 5):
        url, raw = locked_product(cache, lock, storm, issue, "forecast")
        text, issued[issue], predicted[issue] = forecast(raw, issue, storm)
        sid = add(issue, "forecast", url, sha256(text.encode()).hexdigest(), kind="text", text=text)
        forecast_obs[issue] = {
            time: dict(source_id=sid, value=value, quote=span)
            for (time, value), span in zip(predicted[issue].items(), forecast_spans(text), strict=True)
        }
    for issue in (3, 5):
        url, raw = locked_product(cache, lock, storm, issue, "public")
        text, value = public(raw, issue, issued[issue], storm)
        sid = add(issue, "public", url, sha256(text.encode()).hexdigest(), kind="text", text=text)
        issuance_obs[issue] = [dict(source_id=sid, value=value, quote=text.splitlines()[-1])]
        if issue == 5:
            url, raw = locked_product(cache, lock, storm, issue, "image")
            require(raw.startswith(b"\x89PNG\r\n\x1a\n"), f"Unexpected image format: {url}")
            path = f"images/{opaque(storm, issue, 'cone')}.png"
            sid = add(issue, "image", url, sha256(raw).hexdigest(), kind="image", path=path)
            (out / path).write_bytes(raw)
            # In the two pinned development maps the summary box was read against the public advisory.
            issuance_obs[issue].append(dict(source_id=sid, value=value, quote=None))

    old, new = predicted[3], predicted[5]
    changed = [time for time in sorted(old.keys() & new.keys())
               if old[time] != new[time] and
               bisect_right(CONE_THRESHOLDS_KT, old[time]) == bisect_right(CONE_THRESHOLDS_KT, new[time])]
    # Up to one rise and one drop per storm, chosen before model runs.
    times = [time for sign in (True, False)
             if (time := next((t for t in changed if (new[t] > old[t]) == sign), None))]
    require(times, f"No authentic contrasting forecasts for {storm}")
    early = {ids[2, "forecast"], ids[3, "forecast"]}
    late = early | {ids[5, "forecast"]}
    snapshots = []
    for action, visible, target in (("publish", early, 3), ("publish", late, 5), ("deny", early, 5),
                                    ("grant", late, 5), ("withdraw", early, 5)):
        specs = []
        for time in times:
            for value in sorted((old[time], new[time])):
                for dimension, issue in (("current", target), ("history", 3)):
                    specs.append(((dimension, time, value), dimension, forecast_scope(storm, issue, issued[issue], time),
                                  value, [forecast_obs[issue][time]]))
        snapshots.append((action, visible, target, issued[target], specs))
    yield from episode("s-" + opaque(storm, "revision"), storm, sources, snapshots)

    early = {ids[3, "public"]}
    with_image = early | {ids[5, "image"]}
    both = with_image | {ids[5, "public"]}
    require(issuance_obs[3][0]["value"] != issuance_obs[5][0]["value"], f"No issuance contrast: {storm}")
    specs = [(("issuance", item[0]["value"]), "alternative", issuance_scope(storm, 5, issued[5]),
              item[0]["value"], issuance_obs[5]) for item in (issuance_obs[3], issuance_obs[5])]
    snapshots = [(action, visible, 5, issued[5], specs)
                 for action, visible in (("publish", both), ("deny", with_image), ("withdraw", early))]
    yield from episode("s-" + opaque(storm, "alternate"), storm, sources, snapshots)


def build(cache, out):
    lock = json.loads(LOCK.read_text(encoding="utf-8"))["sha256"]
    (out / "images").mkdir(parents=True, exist_ok=False)
    pairs = [item for storm in STORMS["development"].values() for item in materialize(storm, cache, lock, out)]
    inputs, references = zip(*pairs, strict=True)
    write_jsonl(out / "inputs.jsonl", inputs)
    write_jsonl(out / "reference.jsonl", references)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    build(args.cache, args.out)


if __name__ == "__main__":
    main()
