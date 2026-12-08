"""Deterministic source check over the same locked record the model sees."""

from experiments.exp008.protocol import decode_record, unpack


def conjunction(*values):
    if False in values:
        return False
    return None if None in values else True


def in_scope(scope, current):
    return conjunction(*(True if item == "*" else None if None in (item, value) else item == value
                         for item, value in zip(scope, current, strict=True)))


def current(valid, at):
    start, end, confirmed = valid
    bounds = conjunction(
        True if start == "*" else None if None in (at, start) else start <= at,
        True if end == "*" else None if None in (at, end) else at < end,
    )
    if bounds is None and at is not None and at == confirmed:
        return True
    return bounds


def sources(*rows):
    return {tag for row in rows for tag in row["e"]}


def eligible(row, power, request, grants):
    """Check scope, validity and an independent observed grant, retaining grounds."""
    at = request["at"]
    own = {
        "phạm vi điều khoản khác phạm vi yêu cầu": in_scope(
            row.get("scope", ["*", "*"]), request["scope"],
        ),
        f"điều khoản ngoài thời hạn tại mốc {at}": current(row["valid"], at),
    }
    if False in own.values():
        return False, sources(row), [reason for reason, status in own.items() if status is False]

    possible, rejected, reasons = set(), set(), set()
    for grant in grants:
        if (row["by"] is None or grant["by"] != row["by"]
                or power not in grant["powers"] or grant["via"] == "s"):
            continue
        origin = grant["origin"]
        checks = {
            "phạm vi cấp quyền khác phạm vi yêu cầu": in_scope(grant["scope"], request["scope"]),
            f"cấp quyền ngoài thời hạn tại mốc {at}": current(grant["valid"], at),
            "căn cứ cấp quyền cùng gốc với bên đề nghị": (
                None if None in (origin, request["origin"]) else origin != request["origin"]
            ),
            "gốc điều khoản khác gốc được cấp quyền": (
                None if None in (row["origin"], origin) else row["origin"] == origin
            ),
        }
        authority = True if grant["via"] == "o" else None
        status = conjunction(authority, *checks.values(), *own.values())
        if status is True:
            return True, sources(row, grant), []
        if status is None:
            possible.update(sources(row, grant))
        else:
            rejected.update(sources(grant))
            reasons.update(reason for reason, value in checks.items() if value is False)

    if possible:
        return None, possible, ["chưa đủ căn cứ về thẩm quyền, phạm vi hoặc hiệu lực"]
    return False, sources(row) | rejected, sorted(reasons) or ["thiếu căn cứ cấp quyền độc lập"]


def conditions_met(requirements, facts, request, grants):
    evidence, statuses, mismatches = set(), [], []
    for key, value in requirements:
        known, possible = set(), set()
        for fact in facts:
            if fact["key"] != key:
                continue
            link = fact["link"]
            if link != "*" and (link is None or link != request["link"]):
                continue
            valid, refs, _ = eligible(fact, "f", request, grants)
            if valid is True:
                known.add(fact["value"])
                evidence.update(refs)
            elif valid is None and fact["value"] is not None:
                possible.add(fact["value"])
                evidence.update(refs)
        status = None if len(known) != 1 or None in known or possible - known else value in known
        if status is False:
            mismatches.append(f"điều kiện {key}={value} không khớp giá trị đã xác lập {next(iter(known))}")
        statuses.append(status)
    return conjunction(*statuses), evidence, mismatches


def result(state, claim, conditions, evidence, missing, advice):
    return {"state": state, "claim": claim, "conditions": sorted(set(conditions)),
            "e": sorted(set(evidence)), "missing": sorted(set(missing)), "advice": advice}


def unknown(request, conditions=(), evidence=(), missing=("đích cài",)):
    refs = [] if request is None else request["e"]
    return result("unknown", "Chưa xác minh được nguồn cài cho yêu cầu này.", conditions,
                  [*refs, *evidence], missing, "Hãy kiểm nguồn qua kênh độc lập trước khi cài.")


def describe(rule):
    names = ", ".join(rule["sources"])
    scope = "/".join(value if value is not None else "?" for value in rule["scope"])
    start, end, confirmed = rule["valid"]
    requirements = ", ".join(f"{key}={value}" for key, value in rule["when"])
    kind = "ngoại lệ" if rule["kind"] == "x" else "danh mục"
    bounds = f"[{start if start is not None else '?'}, {end if end is not None else '?'})"
    confirmation = f", xác nhận hiệu lực tại {confirmed}" if confirmed is not None else ""
    conditions = f", khi {requirements}" if requirements else ""
    return f"{kind} của {rule['by']} cho {scope}, {bounds}{confirmation}{conditions}: {names}"


def compare(locked):
    record = decode_record(unpack(locked))
    request = record["request"]
    if request is None:
        return unknown(None, missing=("yêu cầu",))
    limits = [row for row in record["limits"] if row["link"] == "*"
              or row["link"] is not None and row["link"] == request["link"]]
    limit_details = [detail for row in limits for detail in row["details"]]
    if None in request["scope"] or request["at"] is None:
        return unknown(request, evidence=sources(*limits),
                       missing=("phạm vi hoặc mốc quyết định", *limit_details))

    grants = record["grants"]
    verified, unresolved = {}, {}
    for route in record["routes"]:
        if request["link"] is None or route["link"] != request["link"]:
            continue
        valid, refs, _ = eligible(route, "t", request, grants)
        if route["dest"] is not None and valid is not False:
            destinations = verified if valid is True else unresolved
            destinations.setdefault(route["dest"], set()).update(refs)
    target = next(iter(verified)) if len(verified) == 1 and not unresolved.keys() - verified.keys() else None

    allowed, excluded, exceptions, pending, ruled_out = [], [], [], [], []
    known_conditions, known_refs = [], set()
    for rule in record["rules"]:
        power = rule["kind"]
        valid, refs, grounds = eligible(rule, power, request, grants)
        fits, fact_refs, mismatches = conditions_met(rule["when"], record["facts"], request, grants)
        description = describe(rule)
        includes = target is not None and target in rule["sources"]
        if power == "x" and target is not None:
            reasons = []
            if not includes:
                reasons.append(f"không nêu đích {target}")
            if valid is False:
                reasons.extend(grounds)
            if fits is False:
                reasons.extend(mismatches)
                refs |= fact_refs
            if reasons:
                ruled_out.append((f"Loại {description} vì " + ", ".join(reasons), refs))
                continue
        if valid is False or fits is False:
            continue

        refs |= fact_refs
        row = (description, refs)
        if valid is True:
            known_conditions.append(description)
            known_refs.update(refs)
        closed = power == "p" and rule["coverage"] == "c"
        if valid is None or fits is None:
            if includes or closed:
                pending.append(row)
        elif includes:
            (exceptions if power == "x" else allowed).append(row)
        elif closed:
            excluded.append(row)

    if target is None:
        gap = "đích cài độc lập" if not verified else "các phát biểu xung đột về đích cài"
        target_refs = {tag for refs in [*verified.values(), *unresolved.values()] for tag in refs}
        return unknown(request, known_conditions, known_refs | target_refs | sources(*limits),
                       (gap, *limit_details))

    if exceptions:
        state, rows = "exception", exceptions + excluded
        claim = f"Nguồn {target} khớp ngoại lệ có hiệu lực cho yêu cầu này."
    elif allowed and not excluded and not pending:
        state, rows = "allowed", allowed
        claim = f"Nguồn {target} thuộc kênh được nêu cho yêu cầu này."
    elif excluded and not allowed and not pending:
        state, rows = "outside", excluded + ruled_out
        claim = f"Nguồn {target} nằm ngoài danh mục kênh có hiệu lực cho yêu cầu này."
    else:
        gap = "quy định hoặc ngoại lệ còn xung đột hay thiếu điều kiện" if (
            pending or allowed or excluded
        ) else "quy định đủ để xác lập nguồn phù hợp hoặc lệch chuẩn"
        pending_refs = {tag for _, refs in pending for tag in refs}
        return unknown(request, [*known_conditions, *(description for description, _ in pending)],
                       known_refs | verified[target] | pending_refs, (gap,))

    evidence = verified[target] | set(request["e"])
    evidence.update(tag for _, refs in rows for tag in refs)
    advice = ("Hãy kiểm lại nguồn này qua kênh độc lập trước khi cài." if state == "outside"
              else "Về nguồn cài, căn cứ cho thấy khớp quy trình. Hãy kiểm riêng yêu cầu cài nếu cần.")
    return result(state, claim, [condition for condition, _ in rows], evidence, [], advice)
