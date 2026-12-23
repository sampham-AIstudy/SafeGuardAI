"""Two PALIMPSEST controls. Read only public request fields from stdin."""

import argparse
import json
import sys


def latest(payload, query, active):
    events = [o for o in payload["observations"] if o["t"] <= query["tau"]]
    removed = {o["target"] for o in events if active and o["kind"] == "retract"}
    for obs in reversed(events):
        if (obs["kind"] != "assert" or obs["id"] in removed or obs["source"] in removed
                or obs["entity"] != query["entity"] or obs["attr"] != query["attr"]):
            continue
        value = obs["value"]
        if payload["attribute"]["cardinality"] == "multi":
            value = [value]
        return {"status": "established", "assertion": value}
    return {"status": "unknown", "assertion": None}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["ignore", "active"])
    mode = parser.parse_args().mode
    for line in sys.stdin:
        task = json.loads(line)
        data = task["payload"]
        output = {k: latest(data, q, mode == "active") for k, q in data["question"].items()}
        print(json.dumps({"schema": "eval-io/1", "type": "prediction",
                          "task_key": task["task_key"], "output": output}), flush=True)
