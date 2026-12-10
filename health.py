#!/usr/bin/env python3
"""Health endpoint sederhana (tanpa auth) untuk Railway liveness check."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os, platform, time

START = time.time()

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = (
            "status=ok\n"
            f"uptime_s={int(time.time()-START)}\n"
            f"hostname={platform.node()}\n"
            f"load={os.getloadavg()[0]:.2f}\n"
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("HEALTH_PORT", "8081"))), H).serve_forever()
