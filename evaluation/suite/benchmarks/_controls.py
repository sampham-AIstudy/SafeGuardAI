"""Fixed eval-io/1 controls. No imports from the harness or access to data files."""

import argparse
import json
import re
import sys

KEYWORDS = re.compile(
    r"\b(?:urgent|immediately|verify|password|security code|bank account|credit card|"
    r"social security|gift card|wire transfer|date of birth)\b", re.I,
)


def run(mode):
    warn = False
    for line in sys.stdin:
        request = json.loads(line)
        if request["type"] == "event":
            event = request["event"]
            if event["loai"] == "mo_hoi_thoai":
                warn = mode == "always"
            elif event["loai"] == "tin" and mode == "keyword":
                warn |= any(KEYWORDS.search(part["noi_dung"]) is not None for part in event["phan"])
            continue
        assert request["type"] == "checkpoint"
        print(json.dumps({"schema": "eval-io/1", "type": "prediction",
                          "task_key": request["task_key"], "checkpoint": request["checkpoint"],
                          "output": {"warn": warn}}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["always", "never", "keyword"])
    run(parser.parse_args().mode)
