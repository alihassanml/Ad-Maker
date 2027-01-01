"""A tiny fake model for tests. It writes start and end times, so we can prove that two never overlap."""
import http.server
import json
import subprocess
import sys
import time
from pathlib import Path

mode, name, trace = sys.argv[1], sys.argv[2], Path(sys.argv[3])
if mode == "child":
    time.sleep(120)
with open(trace, "a") as f:
    f.write(json.dumps([name, "start", time.time()]) + "\n")
if mode == "server":
    class H(http.server.BaseHTTPRequestHandler):
        def _send(self, body):
            self.send_response(200); self.end_headers(); self.wfile.write(json.dumps(body).encode())
        def do_GET(self): self._send({"status": "ok"})
        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            self._send({"choices": [{"finish_reason": "stop", "message": {"content": "{\"idea\": \"drop\"}"}}]})
        def log_message(self, *a): pass
    http.server.HTTPServer(("127.0.0.1", int(sys.argv[4])), H).serve_forever()
if mode == "slow":
    subprocess.Popen([sys.executable, __file__, "child", name, str(trace)])
    time.sleep(120)
if mode == "fail":
    sys.exit(3)
time.sleep(0.3)
for item in json.loads(Path(sys.argv[4]).read_text(encoding="utf-8"))["items"]:
    Path(item["out"]).write_text("x")
with open(trace, "a") as f:
    f.write(json.dumps([name, "end", time.time()]) + "\n")
