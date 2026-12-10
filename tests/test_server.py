import json
import os
import threading
import unittest
import urllib.error
import urllib.request

from topframe_detect.server import make_server

HERE = os.path.dirname(os.path.abspath(__file__))


def fixture(name):
    with open(os.path.join(HERE, "fixtures", name), encoding="utf-8") as handle:
        return handle.read()


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def url(self, path):
        return "http://127.0.0.1:%d%s" % (self.port, path)

    def get(self, path):
        with urllib.request.urlopen(self.url(path), timeout=10) as response:
            return response.status, response.headers.get("Content-Type"), response.read()

    def post(self, path, payload):
        request = urllib.request.Request(
            self.url(path), data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            return error.code, json.loads(error.read().decode("utf-8"))

    def test_index_is_served(self):
        status, content_type, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", content_type)
        self.assertIn(b"topframe-detect", body)

    def test_assets(self):
        for path, expected in (
            ("/app.css", "text/css"),
            ("/app.js", "javascript"),
            ("/favicon.svg", "image/svg"),
        ):
            status, content_type, body = self.get(path)
            self.assertEqual(status, 200, path)
            self.assertIn(expected, content_type, path)
            self.assertGreater(len(body), 50, path)

    def test_unknown_path_is_404(self):
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.get("/../topframe_detect/cli.py")
        self.assertEqual(caught.exception.code, 404)

    def test_health(self):
        status, _, body = self.get("/api/health")
        self.assertEqual(status, 200)
        payload = json.loads(body.decode("utf-8"))
        self.assertIn("version", payload)
        self.assertIn("rss_mb", payload)

    def test_detect_returns_a_report(self):
        status, payload = self.post("/api/detect", {"text": fixture("ai_sample.txt")})
        self.assertEqual(status, 200)
        self.assertGreater(payload["score"], 60)
        self.assertTrue(payload["signals"])

    def test_empty_text_is_rejected(self):
        status, payload = self.post("/api/detect", {"text": "   "})
        self.assertEqual(status, 400)
        self.assertIn("paste", payload["error"])

    def test_non_string_text_is_rejected(self):
        status, _ = self.post("/api/detect", {"text": 42})
        self.assertEqual(status, 400)

    def test_malformed_json_is_rejected(self):
        request = urllib.request.Request(
            self.url("/api/detect"), data=b"{not json",
            headers={"Content-Type": "application/json"},
        )
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(request, timeout=10)
        self.assertEqual(caught.exception.code, 400)


if __name__ == "__main__":
    unittest.main()