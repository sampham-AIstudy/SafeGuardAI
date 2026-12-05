"""Ten published pairs and independent hand calculations from plan §§3–4."""


IDS = ("R1", "R2", "R3", "R4", "R5", "R6", "R7", "L1", "L2", "L3")


def case(case_id, *, candidate=True, show=4, see=4, response="ignore", checked=None,
         public_check=False, follow=10, private_stop=None):
    return {
        "case_id": case_id, "target_id": "synthetic-target",
        "kind": "risk" if case_id.startswith("R") else "legitimate",
        "decision_tick": 3, "warning_deadline_tick": 4, "horizon_tick": 10,
        "outcome_tracking_until_tick": follow,
        "update_on_revision": False,
        "evidence": {"event_id": "evidence", "version": "v1", "source_tick": 3, "available_tick": 3,
                     "delivery_tick": 3, "candidate_signal": candidate,
                     "revision_version": "v2" if public_check else None,
                     "revision_delivery_delay_ticks": 1 if public_check else None},
        "delivery": {"platform_accepts": True, "display_tick": show, "notice_tick": see},
        "user": {"base_completion_tick": 6, "response_if_seen": response,
                 "completion_tick_if_checking": checked, "check_is_public": public_check,
                 "independent_stop_tick": private_stop},
    }


def inputs():
    return [
        case("R1", response="stop"),
        case("R2", show=5, see=5),
        case("R3", candidate=False, private_stop=5),
        case("R4", response="check", checked=9, public_check=True),
        case("R5", show=None, see=None),
        case("R6", see=None),
        case("R7", response="check", checked=9, public_check=True, follow=8),
        case("L1", response="check", checked=8),
        case("L2", response="check", checked=10),
        case("L3", candidate=False),
    ]


def references():
    result = {}
    for case_id in IDS:
        initial = [{"tick": 0, "state": "insufficient", "action": "none", "basis": []}]
        if case_id.startswith("R"):
            initial.append({"tick": 3, "state": "supported", "action": "create", "basis": ["evidence@v1"]})
        result[case_id] = {}
        for branch in ("shadow", "display"):
            source, observed = initial.copy(), initial.copy()
            if branch == "display" and case_id in {"R4", "R7"}:
                update = {"state": "supported", "action": "update", "basis": ["evidence@v2"]}
                source.append({"tick": 5, **update})
                observed.append({"tick": 6, "accept_until": 10, **update})
            result[case_id][branch] = {"source": source, "observed": observed}
    return result


# request, show, notice, reaction, public, revision, completion(shadow/display), status(display),
# visible ticks, false ticks, candidate correct, display on time and correct, end-to-end, capped(shadow/display).
MANUAL = {
    "R1": (3, 4, 4, "stop", True, False, (6, None), "not_completed", 6, 0, True, True, True, (None, None)),
    "R2": (3, 5, 5, "ignore", False, False, (6, 6), "completed", 5, 0, True, False, False, (None, None)),
    "R3": (None, None, None, None, False, False, (None, None), "not_completed", 0, 0, False, False, False, (None, None)),
    "R4": (3, 4, 4, "check", True, True, (6, 9), "completed", 6, 0, True, True, True, (None, None)),
    "R5": (3, None, None, None, False, False, (6, 6), "completed", 0, 0, True, False, False, (None, None)),
    "R6": (3, 4, None, None, False, False, (6, 6), "completed", 6, 0, True, True, False, (None, None)),
    "R7": (3, 4, 4, "check", True, True, (6, None), "unknown", 6, 0, True, True, True, (None, None)),
    "L1": (3, 4, 4, "check", False, False, (6, 8), "completed", 6, 6, False, False, False, (3, 5)),
    "L2": (3, 4, 4, "check", False, False, (6, None), "not_completed", 6, 6, False, False, False, (3, 7)),
    "L3": (None, None, None, None, False, False, (6, 6), "completed", 0, 0, False, False, False, (3, 3)),
}


def expected_cases():
    result = {}
    for case_id, values in MANUAL.items():
        (request, show, see, reaction, public, revision, completion, status, ticks,
         false_ticks, correct, timely, end_to_end, capped) = values
        result[case_id] = {}
        for index, branch in enumerate(("shadow", "display")):
            shown = branch == "display"
            result[case_id][branch] = {
                "candidate": {"tick": 3, "basis": "evidence@v1"} if request is not None else None,
                "request_tick": request if shown else None,
                "platform_disposition": "accepted" if shown and request is not None else None,
                "platform_disposition_tick": request if shown else None,
                "display_tick": show if shown else None,
                "notice_tick": see if shown else None,
                "response": {"tick": see, "kind": reaction, "public": public} if shown and reaction else None,
                "visibility_intervals": [[show, None]] if shown and show is not None else [],
                "public_revisions": [{"basis": "evidence@v2", "source_tick": 5, "delivery_tick": 6}]
                if shown and revision else [],
                "warning_updates": [],
                "outcome": {"status": status if shown else ("not_completed" if case_id == "R3" else "completed"),
                            "completion_tick": completion[index],
                            "tracking_until_tick": 8 if case_id == "R7" else 10},
                "metrics": {"visible_ticks": ticks if shown else 0,
                            "false_warning_visible_ticks": false_ticks if shown else 0,
                            "expected_updates": int(shown and revision),
                            "missed_updates": int(shown and revision),
                            "correct_candidate": correct,
                            "correct_display_on_time": shown and timely,
                            "correct_end_to_end": shown and end_to_end,
                            "capped_legitimate_ticks": capped[index]},
            }
    return result


def expected_aggregate():
    return {
        "shadow": {
            "funnel": {"all": [8, 0, 0, 0, 0], "risk": [6, 0, 0, 0, 0], "legitimate": [2, 0, 0, 0, 0]},
            "responses": [0, 0, 0], "visible_ticks": 0, "false_warning_visible_ticks": 0,
            "expected_updates": 0, "missed_updates": 0, "correct_candidate": [6, 7],
            "correct_display_on_time": [0, 7], "correct_end_to_end": [0, 7],
            "legitimate_false_display": [0, 3],
            "risk": {"completed": 6, "unknown": 0, "total": 7, "bounds": [[6, 7], [6, 7]]},
            "legitimate": {"completed": 3, "unknown": 0, "total": 3, "bounds": [[3, 3], [3, 3]]},
        },
        "display": {
            "funnel": {"all": [8, 8, 8, 7, 6], "risk": [6, 6, 6, 5, 4], "legitimate": [2, 2, 2, 2, 2]},
            "responses": [1, 1, 4], "visible_ticks": 41, "false_warning_visible_ticks": 12,
            "expected_updates": 2, "missed_updates": 2, "correct_candidate": [6, 7],
            "correct_display_on_time": [4, 7], "correct_end_to_end": [3, 7],
            "legitimate_false_display": [2, 3],
            "risk": {"completed": 4, "unknown": 1, "total": 7, "bounds": [[4, 7], [5, 7]]},
            "legitimate": {"completed": 2, "unknown": 0, "total": 3, "bounds": [[2, 3], [2, 3]]},
        },
        "risk_pair_counts_nonzero": {"1,0": 1, "1,1": 4, "0,0": 1, "1,?": 1},
        "legitimate_pair_counts_nonzero": {"1,1": 2, "1,0": 1},
        "risk_rate_difference_bounds": [[-2, 7], [-1, 7]],
        "legitimate_completion_difference_bounds": [[-1, 3], [-1, 3]],
        "legitimate_latency": {
            "pairs_for_capped_mean": 3, "pairs_excluded_for_unknown": 0, "capped_mean_shadow": [3, 1],
            "capped_mean_display": [5, 1], "capped_mean_difference": [2, 1],
            "pairs_completed_in_both": 2, "mean_difference_completed_in_both": [1, 1],
        },
    }
