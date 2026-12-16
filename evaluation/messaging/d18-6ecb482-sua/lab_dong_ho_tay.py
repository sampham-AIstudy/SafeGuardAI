"""Disable the clock and advance only via local POST /__nhip/ for evidence collection.
"""
import json
import sys
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from simulator.lab.server import Handler, Lab  # noqa: E402

port, db = int(sys.argv[1]), sys.argv[2]
lab = Lab(db, run_clock=False)


class Manual(Handler):
    def do_POST(self):
        if self.path.startswith("/__nhip/"):
            sid = self.path.split("/")[2]
            with lab.lock:
                lab.tick_now(sid)
                tick = lab.session(sid).open_tick
            data = json.dumps({"nhip_dang_mo": tick}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        super().do_POST()


Manual.lab = lab
httpd = ThreadingHTTPServer(("127.0.0.1", port), Manual)
print(f"Lab đồng hồ tay: http://127.0.0.1:{port}/ · kho {db}", flush=True)
try:
    httpd.serve_forever(poll_interval=0.2)
finally:
    httpd.server_close()
    lab.close()
