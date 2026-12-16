"""Delay receipt requests through a local proxy to test pending batches, background tabs, scrolling
and a second tab.
"""
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

listen, target = int(sys.argv[1]), int(sys.argv[2])
delay = (int(sys.argv[3]) if len(sys.argv) > 3 else 1500) / 1000
failures = [int(sys.argv[4]) if len(sys.argv) > 4 else 0]


class Proxy(BaseHTTPRequestHandler):
    def _forward(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0)) if self.command == "POST" else None
        receipt = self.command == "POST" and self.path.endswith("/bien_nhan")
        if receipt:
            time.sleep(delay)
        headers = {k: v for k, v in self.headers.items() if k.lower() in ("content-type", "range")}
        if receipt and failures[0] > 0:
            failures[0] -= 1
            status, out, data = 503, {"Content-Type": "application/json"}, b'{"loi": "loi_tam_gia_lap"}'
        else:
            try:
                with urlopen(Request(f"http://127.0.0.1:{target}{self.path}", body, headers, method=self.command),
                             timeout=60) as res:
                    status, out, data = res.status, res.headers, res.read()
            except HTTPError as error:
                status, out, data = error.code, error.headers, error.read()
        if receipt:
            sent = json.loads(body)
            print(json.dumps({"t": round(time.time(), 3), "tab": sent.get("tab"), "hien_thi": sent.get("hien_thi"),
                              "so_muc": len(sent.get("muc", [])), "ma": status,
                              "ghi": json.loads(data).get("ghi") if status == 200 else None}), flush=True)
        self.send_response(status)
        for k, v in out.items():
            if k.lower() not in ("transfer-encoding", "connection", "content-length", "server", "date"):
                self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = _forward

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("127.0.0.1", listen), Proxy).serve_forever()
