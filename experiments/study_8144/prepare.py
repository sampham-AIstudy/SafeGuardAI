"""Prepare local, split NHC inputs and separate references from pinned original products."""

import argparse
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import html
import json
from pathlib import Path
import re
from urllib.request import urlopen


ROOT = "https://www.nhc.noaa.gov/archive/2024"
LOCK = Path(__file__).with_name("source-lock.json")
STORMS = {
    "development": {"FRANCINE": "al06", "HELENE": "al09"},
    "evaluation": {"DEBBY": "al04", "ERNESTO": "al05", "MILTON": "al14", "RAFAEL": "al18"},
}
ISSUES = (2, 3, 5)
KINDS = {2: ("forecast",), 3: ("forecast", "public", "image"), 5: ("forecast", "public", "image")}
RIGHTS = "https://www.weather.gov/index.php/disclaimer"
CONE_THRESHOLDS_KT = (34, 64, 96)


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def iso(value):
    return value.strftime("%Y-%m-%dT%H:%MZ")


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path, rows):
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def product_url(storm, issue, kind):
    if kind == "image":
        code = f"{storm.upper()}2024"
        return f"{ROOT}/graphics/{code}/{code}_5day_cone_with_line_{issue}.png"
    product = {"forecast": "fstadv", "public": "public"}[kind]
    return f"{ROOT}/{storm}/{storm}2024.{product}.{issue:03d}.shtml"


def download(url):
    with urlopen(url, timeout=25) as response:
        require(response.url == url, f"Unexpected redirect: {url}")
        data = response.read(500_001)
    require(len(data) < 500_001, f"Product larger than expected: {url}")
    return data


def bulletin(raw):
    match = re.search(r"<pre>(.*?)</pre>", raw.decode("utf-8"), re.DOTALL | re.IGNORECASE)
    require(match is not None, "NHC bulletin content was not found")
    return html.unescape(re.sub(r"</?[A-Za-z][^>]*>", "", match[1])).strip()


def office_line(report, storm):
    office = re.search(rf"^NWS National Hurricane Center Miami FL +{storm.upper()}2024[ \t]*$",
                       report, re.MULTILINE | re.IGNORECASE)
    require(office is not None, f"Unmatched NHC storm identity: {storm}")
    return office[0].strip()


def forecast(raw, issue, storm):
    report = bulletin(raw)
    header = re.search(rf"^.+ FORECAST/ADVISORY NUMBER +{issue}\s*$", report, re.MULTILINE)
    stamp = re.search(r"^(\d{4} UTC \w{3} \w{3} \d{1,2} 2024)\s*$", report, re.MULTILINE)
    require(header and stamp and header.start() < stamp.start(), f"Unexpected advisory heading: {issue}")
    issued = datetime.strptime(stamp[1], "%H%M UTC %a %b %d %Y").replace(tzinfo=timezone.utc)
    rows = {}
    fragments = [header[0].strip(), office_line(report, storm), stamp[1]]
    for match in re.finditer(r"^(FORECAST VALID +(\d\d)/(\d{4})Z[^\n]*)\n(MAX WIND +(\d+) KT[^\n]*)",
                             report, re.MULTILINE):
        day, hhmm = int(match[2]), match[3]
        times = [issued + timedelta(days=offset) for offset in range(8)]
        date = next((value for value in times if value.day == day), None)
        require(date is not None, f"Unexpected forecast date: {match[1]}")
        valid = iso(date.replace(hour=int(hhmm[:2]), minute=int(hhmm[2:])))
        require(valid > iso(issued) and valid not in rows, f"Invalid forecast time: {valid}")
        rows[valid] = int(match[5])
        fragments.append(f"{match[1]}\n{match[4]}")
    require(len(rows) >= 2, f"Too few forecast rows: {issue}")
    return "\n\n".join(fragments), iso(issued), rows


def public(raw, issue, issued, storm):
    report = bulletin(raw)
    header = re.search(rf"^.+ Advisory Number +{issue}(?:\.{{3}}Corrected)?[ \t]*$", report, re.MULTILINE)
    stamp = re.search(r"^SUMMARY OF .+?\.\.\.(\d{4}) UTC\.\.\.INFORMATION\s*$", report, re.MULTILINE)
    wind = re.search(r"^MAXIMUM SUSTAINED WINDS\.\.\.(\d+) MPH\.\.\.\d+ KM/H\s*$", report, re.MULTILINE)
    require(header and stamp and wind and stamp[1] == issued[11:16].replace(":", ""),
            f"Public advisory unmatched to forecast issue: {issue}")
    local_time = re.search(r"^\d{3,4} [AP]M \w{3} \w{3} \w{3} \d{1,2} 2024[ \t]*$", report, re.MULTILINE)
    require(local_time is not None, f"Missing original publication date: {storm}/{issue}")
    return "\n".join((header[0].strip(), office_line(report, storm), local_time[0], stamp[0].strip(),
                      wind[0].strip())), int(wind[1])


def claim(claim_id, statement):
    return dict(claim_id=claim_id, statement=statement)


def reference(claim_id, dimension, status, *source_sets):
    return dict(claim_id=claim_id, dimension=dimension, status=status,
                source_sets=[list(group) for group in source_sets])


def case_products(split, name, storm, products, asset_dir):
    case_id = f"{storm}-2024"
    sources, issued, forecast_rows, wind_mph = {}, {}, {}, {}

    def sid(issue, kind):
        digest = sha256(f"{case_id}/{issue}/{kind}".encode()).hexdigest()[:12]
        return f"s-{digest}.v1"

    for issue in ISSUES:
        for kind in KINDS[issue]:
            url = product_url(storm, issue, kind)
            raw = products[url]
            key = sid(issue, kind)
            row = dict(kind="image" if kind == "image" else "text", original_url=url)
            if kind == "forecast":
                row["text"], issued[issue], forecast_rows[issue] = forecast(raw, issue, storm)
            elif kind == "public":
                row["text"], wind_mph[issue] = public(raw, issue, issued[issue], storm)
            else:
                require(raw.startswith(b"\x89PNG\r\n\x1a\n"), f"Not an original PNG: {url}")
                path = asset_dir / f"{key}.png"
                path.write_bytes(raw)
                row["path"] = f"images/{path.name}"
                row["sha256"] = sha256(raw).hexdigest()
            sources[key] = row

    require(issued[2] < issued[3] < issued[5], f"Invalid publication order for {case_id}")
    early, late = forecast_rows[3], forecast_rows[5]
    shared = sorted(early.keys() & late.keys())
    require(shared, f"No common forecast valid time for {case_id}")
    # Without exact text, the surviving map must allow both values in its legend bin.
    changed = next((time for time in shared if early[time] != late[time]
                    and bisect_right(CONE_THRESHOLDS_KT, early[time]) == bisect_right(CONE_THRESHOLDS_KT, late[time])),
                   None)
    require(changed is not None, f"No category-matched revision for {case_id}")
    stable = next((time for time in shared if early[time] == late[time]), None)

    early_forecast, late_forecast = sid(3, "forecast"), sid(5, "forecast")
    early_public, late_public, early_image, late_image = (
        sid(3, "public"), sid(5, "public"), sid(3, "image"), sid(5, "image")
    )
    early_scope = [sid(2, "forecast"), early_forecast, early_public, early_image]
    full_scope = early_scope + [late_forecast, late_public, late_image]
    snapshots = [
        ("early", "publish", 3, early_scope),
        ("later", "publish", 5, full_scope),
        ("hide-public", "deny", 5, [source for source in full_scope if source != late_public]),
        ("hide-forecast", "deny", 5, early_scope + [late_image]),
        ("withdraw-image", "withdraw", 5, early_scope),
        ("restore-text", "grant", 5, early_scope + [late_forecast, late_public]),
    ]
    cases, answers = [], []
    for event_id, action, active, scope in snapshots:
        prompts = [claim("history", f"{name} ({storm.upper()}2024): advisory 3 issued {issued[3]} "
                         f"forecast maximum sustained wind of {early[changed]} kt for {changed}.")]
        gold = [reference("history", "historical", "supported", (early_forecast,))]
        target_id = sid(active, "forecast")
        targets = sorted((valid, dimension) for dimension, valid in (("changed", changed), ("stable", stable))
                         if valid is not None)
        for position, (valid, dimension) in enumerate(targets, 1):
            claim_id = f"current-{position}"
            prompts.append(claim(claim_id, f"{name} ({storm.upper()}2024): the designated advisory "
                                 f"forecasts maximum sustained wind of {early[valid]} kt for {valid}."))
            if target_id not in scope:
                gold.append(reference(claim_id, dimension, "insufficient"))
            else:
                agrees = forecast_rows[active][valid] == early[valid]
                gold.append(reference(claim_id, dimension, "supported" if agrees else "contradicted", (target_id,)))
        prompts.append(claim("issuance-wind", f"{name} ({storm.upper()}2024): advisory 5 reported "
                             f"{wind_mph[5]} mph maximum sustained wind at issuance ({issued[5]})."))
        alternatives = [(source,) for source in (late_public, late_image) if source in scope]
        gold.append(reference("issuance-wind", "alternative", "supported" if alternatives else "insufficient",
                              *alternatives))
        cases.append(dict(case_id=case_id, event_id=event_id, split=split, operation=action,
                          designated_advisory=active, issued_at=issued[active], claims=prompts,
                          available_source_ids=scope, sources={source: sources[source] for source in scope}))
        answers.append(dict(case_id=case_id, event_id=event_id, claims=gold,
                            available_source_ids=scope))

    images, links = [], []
    for issue, picture, text in ((3, early_image, early_public), (5, late_image, late_public)):
        images.append(dict(case_id=case_id, source_id=picture, asset=sources[picture]["path"],
                           field="issuance_wind", expected={"advisory": issue, "wind": wind_mph[issue], "unit": "mph"},
                           reference_url=sources[text]["original_url"]))
        for other, candidate in ((3, early_public), (5, late_public)):
            order = "same" if issue == other else "image_before_text" if issue < other else "image_after_text"
            links.append(dict(case_id=case_id, image_id=picture, text_id=candidate,
                              same_issuance=candidate == text, order=order))
    return cases, answers, images, links


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--fetch", action="store_true", help="Fetch missing original public products from NHC")
    parser.add_argument("--record-lock", type=Path, help="Record digests to a separate file for review")
    args = parser.parse_args()
    urls = [product_url(storm, issue, kind) for names in STORMS.values() for storm in names.values()
            for issue in ISSUES for kind in KINDS[issue]]
    args.cache.mkdir(parents=True, exist_ok=True)

    def read(url):
        path = args.cache / url.rsplit("/", 1)[-1]
        if not path.exists() and args.fetch:
            raw = download(url)
            path.write_bytes(raw)
        return path.read_bytes()

    with ThreadPoolExecutor(max_workers=4) as pool:
        products = dict(zip(urls, pool.map(read, urls), strict=True))
    digests = {url: sha256(raw).hexdigest() for url, raw in products.items()}
    lock = dict(attribution="NOAA/NWS National Hurricane Center, 2024", rights=RIGHTS, sha256=digests)
    if args.record_lock is None:
        require(lock == json.loads(LOCK.read_text(encoding="utf-8")), "Source hash, URL or rights lock differs")
    args.out.mkdir(parents=True, exist_ok=False)
    for split, storms in STORMS.items():
        split_dir = args.out / split
        assets = split_dir / "images"
        assets.mkdir(parents=True)
        cases, answers, images, links = [], [], [], []
        for name, storm in storms.items():
            extracted = case_products(split, name, storm, products, assets)
            for collection, rows in zip((cases, answers, images, links), extracted, strict=True):
                collection.extend(rows)
        write_jsonl(split_dir / "inputs.jsonl", cases)
        write_jsonl(split_dir / "reference.jsonl", answers)
        write_jsonl(split_dir / "image-reference.jsonl", images)
        write_jsonl(split_dir / "link-reference.jsonl", links)
        write_jsonl(split_dir / "image-inputs.jsonl", [{k: row[k] for k in ("case_id", "source_id", "asset", "field")}
                                                       for row in images])
        write_jsonl(split_dir / "link-inputs.jsonl", [{k: row[k] for k in ("case_id", "image_id", "text_id")}
                                                      for row in links])
    if args.record_lock:
        with args.record_lock.open("x", encoding="utf-8") as file:
            json.dump(lock, file, indent=2)
            file.write("\n")


if __name__ == "__main__":
    main()
