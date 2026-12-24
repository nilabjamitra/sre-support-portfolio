"""Local-only, synthetic production-support learning service."""
import argparse
import json
import logging
import threading
import time
import uuid
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

LOG = logging.getLogger("reliability-lab")
BUCKETS = [0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0]


class State:
    def __init__(self):
        self.lock = threading.Lock()
        self.mode = "normal"
        self.counts = Counter()
        self.buckets = Counter()
        self.latency_count = 0
        self.latency_sum = 0.0

    def get_mode(self):
        with self.lock:
            return self.mode

    def set_mode(self, mode):
        with self.lock:
            self.mode = mode

    def record(self, status, elapsed):
        with self.lock:
            self.counts[str(status)] += 1
            self.latency_count += 1
            self.latency_sum += elapsed
            for bound in BUCKETS:
                if elapsed <= bound:
                    self.buckets[bound] += 1

    def metrics(self):
        with self.lock:
            lines = [
                "# HELP lab_orders_requests_total Synthetic order endpoint requests.",
                "# TYPE lab_orders_requests_total counter",
            ]
            for status in ("200", "503"):
                lines.append(f'lab_orders_requests_total{{status="{status}"}} {self.counts[status]}')
            lines += [
                "# HELP lab_orders_duration_seconds Synthetic order endpoint latency.",
                "# TYPE lab_orders_duration_seconds histogram",
            ]
            for bound in BUCKETS:
                lines.append(f'lab_orders_duration_seconds_bucket{{le="{bound:g}"}} {self.buckets[bound]}')
            lines += [
                f'lab_orders_duration_seconds_bucket{{le="+Inf"}} {self.latency_count}',
                f"lab_orders_duration_seconds_count {self.latency_count}",
                f"lab_orders_duration_seconds_sum {self.latency_sum:.9f}",
                "# HELP lab_incident_mode Whether an injected mode is active.",
                "# TYPE lab_incident_mode gauge",
            ]
            for mode in ("normal", "slow", "error"):
                lines.append(f'lab_incident_mode{{mode="{mode}"}} {int(self.mode == mode)}')
            return "\n".join(lines) + "\n"


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def _response(self, code, body, content_type="application/json"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, code, payload):
        self._response(code, json.dumps(payload))

    def log_request(self, code="-", size="-"):
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        state = self.server.state
        if path == "/healthz":
            self._json(200, {"status": "alive"})
        elif path == "/readyz":
            mode = state.get_mode()
            self._json(503 if mode == "error" else 200, {"ready": mode != "error"})
        elif path == "/metrics":
            self._response(200, state.metrics(), "text/plain; version=0.0.4; charset=utf-8")
        elif path == "/orders":
            request_id = str(uuid.uuid4())
            mode = state.get_mode()
            started = time.perf_counter()
            if mode == "slow":
                time.sleep(0.35)
            code = 503 if mode == "error" else 200
            elapsed = time.perf_counter() - started
            state.record(code, elapsed)
            LOG.info(json.dumps({"event": "order_request", "request_id": request_id,
                                 "status": code, "mode": mode, "duration_ms": round(elapsed * 1000, 3),
                                 "timestamp": time.time()}))
            self._json(code, {"request_id": request_id, "status": "ok" if code == 200 else "unavailable",
                              "synthetic": True})
        else:
            self._json(404, {"error": "unknown endpoint"})

    def do_POST(self):
        path = urlsplit(self.path).path
        if path not in ("/lab/mode/normal", "/lab/mode/slow", "/lab/mode/error"):
            self._json(404, {"error": "unknown endpoint"})
            return
        mode = path.rsplit("/", 1)[1]
        self.server.state.set_mode(mode)
        LOG.info(json.dumps({"event": "lab_mode_change", "mode": mode, "timestamp": time.time()}))
        self._json(200, {"mode": mode, "synthetic": True})


def make_server(host="127.0.0.1", port=8000):
    server = ThreadingHTTPServer((host, port), Handler)
    server.state = State()
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8000, type=int)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    with make_server(args.host, args.port) as server:
        print(f"Learning service listening on {args.host}:{args.port}", flush=True)
        server.serve_forever()
