import json
import threading
import unittest
import urllib.error
import urllib.request
from service import make_server


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.server = make_server(port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:" + str(self.server.server_address[1])

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def request(self, path, method="GET"):
        req = urllib.request.Request(self.base + path, method=method)
        try:
            with urllib.request.urlopen(req, timeout=3) as resp:
                return resp.status, resp.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()

    def test_normal_failure_recovery(self):
        self.assertEqual(self.request("/healthz")[0], 200)
        self.assertEqual(self.request("/orders")[0], 200)
        self.assertEqual(self.request("/lab/mode/error", "POST")[0], 200)
        self.assertEqual(self.request("/healthz")[0], 200)
        self.assertEqual(self.request("/readyz")[0], 503)
        self.assertEqual(self.request("/orders")[0], 503)
        self.request("/lab/mode/normal", "POST")
        self.assertEqual(self.request("/readyz")[0], 200)
        self.assertEqual(self.request("/orders")[0], 200)
        metrics = self.request("/metrics")[1]
        self.assertIn('lab_orders_requests_total{status="200"} 2', metrics)
        self.assertIn('lab_orders_requests_total{status="503"} 1', metrics)

    def test_slow_mode_histogram(self):
        self.request("/lab/mode/slow", "POST")
        code, body = self.request("/orders")
        self.assertEqual(code, 200)
        self.assertTrue(json.loads(body)["synthetic"])
        metrics = self.request("/metrics")[1]
        self.assertIn('lab_orders_duration_seconds_bucket{le="0.25"} 0', metrics)
        self.assertIn('lab_orders_duration_seconds_bucket{le="+Inf"} 1', metrics)
        self.assertIn("lab_orders_duration_seconds_count 1", metrics)

    def test_unknown_route(self):
        self.assertEqual(self.request("/wrong")[0], 404)
        self.assertEqual(self.request("/lab/mode/bad", "POST")[0], 404)
