import json
import os
import socket
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

INSTANCE_NAME = os.environ.get("INSTANCE_NAME", socket.gethostname())
PORT = int(os.environ.get("PORT", "5000"))


class AppHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Backend-Instance", INSTANCE_NAME)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send_json(200, {"status": "healthy", "instance": INSTANCE_NAME})
            return

        if self.path == "/slow":
            time.sleep(5)
            self._send_json(200, {"status": "slow_response", "instance": INSTANCE_NAME})
            return

        if self.path == "/error":
            self._send_json(500, {"status": "internal_error", "instance": INSTANCE_NAME})
            return

        self._send_json(
            200,
            {
                "message": "Hello from Linux & Nginx Load-Balanced Stack",
                "instance": INSTANCE_NAME,
                "hostname": socket.gethostname(),
                "client_ip": self.headers.get("X-Real-IP", self.client_address[0]),
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            },
        )


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), AppHandler)
    print(f"[{INSTANCE_NAME}] Listening on 0.0.0.0:{PORT}", flush=True)
    server.serve_forever()
