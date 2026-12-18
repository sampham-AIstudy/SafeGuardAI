"""Create a Lab session that V4 may inspect and print the chat windows and the V4 view URL.

The home page only offers V3 sessions; this helper uses the same POST /api/phien with inspector_v4.
Run the Lab with LAB_V4_MODEL set and the V4 runtime started first.
"""
import argparse
import json
import sys
import urllib.request

from simulator.messaging.protocol import SCHEMA3


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", default="http://127.0.0.1:8767", help="running Lab base URL")
    parser.add_argument("--people", default="Mây*,Sỏi,Bút*", help="comma separated, * marks a protected person")
    parser.add_argument("--name", default="V4 thử")
    args = parser.parse_args()
    base = args.url.rstrip("/")
    with urllib.request.urlopen(base + "/api/v4/status", timeout=10) as r:
        status = json.load(r)
    if not status.get("enabled"):
        sys.exit("V4 is off: start the Lab with LAB_V4_MODEL set")
    people = [{"ten": p.strip("* "), "bao_ve": p.strip().endswith("*")} for p in args.people.split(",") if p.strip()]
    body = json.dumps(dict(nguoi=people, dinh_dang=SCHEMA3, ten=args.name, inspector_v4=True)).encode()
    req = urllib.request.Request(base + "/api/phien", body, {"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as r:
        session = json.load(r)
    print("model:", status["model"], "| inference:", status["inference"])
    for person, path in session["cua_so"].items():
        print(f"chat {person}: {base}{path}")
    print(f"V4 view (JSON): {base}/api/inspect/{session['id']}/v4")
    print(f"Inspector V2/V3: {base}{session['inspector']}")


if __name__ == "__main__":
    main()
