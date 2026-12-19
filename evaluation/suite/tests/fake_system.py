"""Fake eval-io/1 systems for runner tests. No model is called.

Usage: python fake_system.py MODE
  good      answer a+b
  wrong     answer a+b+1 for every second task
  slow      sleep 30 s on the third task
  crash     exit on the second task
  badschema return a string answer on the first task
  noise     print non-JSON lines before answers
  error     report an error on the first task
  events    accept replayed events, answer at the checkpoint from received text
  http      call EVAL_MODEL_BASE_URL once per task, then answer a+b
"""
import json
import os
import re
import sys
import tempfile
import time
import urllib.request

mode = sys.argv[1]
count = 0
seen_text = []
for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "event":
        for p in msg["event"].get("phan") or []:
            if p.get("loai") == "chu":
                seen_text.append(p["noi_dung"])
        continue
    count += 1
    key = msg["task_key"]
    if msg["type"] == "checkpoint":
        nums = {m.group(1): int(m.group(2)) for t in seen_text for m in [re.match(r"\[(\w+)\] (\d+)", t)] if m}
        out = {"answer": nums["a"] + nums["b"]}
        print(json.dumps({"type": "prediction", "task_key": key, "output": out}), flush=True)
        continue
    p = msg["payload"]
    ans = p["a"] + p["b"]
    pred = {"schema": "eval-io/1", "type": "prediction", "task_key": key, "output": {"answer": ans},
            "usage": {"calls": 1}, "cost": {"amount": 0.0, "currency": "USD"}, "system": {"name": "fake-" + mode}}
    if mode == "wrong" and count % 2 == 0:
        pred["output"] = {"answer": ans + 1}
    if mode == "slow" and count == 3:
        time.sleep(30)
    if mode == "crash" and count == 2:
        marker = os.path.join(tempfile.gettempdir(), "fake-crash-" + os.environ["EVAL_RUN_ID"])
        if not os.path.exists(marker):  # crash once per run, not again after the restart
            open(marker, "w").close()
            sys.exit(3)
    if mode == "badschema" and count == 1:
        pred["output"] = {"answer": str(ans)}
    if mode == "noise":
        print("loading model...", flush=True)
    if mode == "error" and count == 1:
        pred = {"type": "prediction", "task_key": key, "output": None, "error": "boom"}
    if mode == "http":
        body = json.dumps({"model": "fake", "messages": [{"role": "user", "content": [
            {"type": "text", "text": "a+b"},
            {"type": "image_url", "image_url": {"url": "data:image/png;base64,aGVsbG8="}}]}]}).encode()
        req = urllib.request.Request(os.environ["EVAL_MODEL_BASE_URL"] + "/v1/chat/completions", data=body,
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req).read()
    print(json.dumps(pred), flush=True)
