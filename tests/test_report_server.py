"""Servidor en loopback: solo archivos públicos y métodos de lectura."""

import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from scripts.index_evidence import inventory
from scripts.serve_reports import create_server


class ReportServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server(0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def test_serves_dashboard_with_no_cache_and_csp(self):
        with urlopen(self.base + "/", timeout=3) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers["Cache-Control"], "no-store")
            self.assertIn("frame-ancestors 'none'", response.headers["Content-Security-Policy"])
            with urlopen(self.base + "/app.js", timeout=3) as script:
                self.assertIn(b"metrics.mjs", script.read())
            with urlopen(self.base + "/metrics.mjs", timeout=3) as module:
                self.assertIn("javascript", module.headers["Content-Type"])

    def test_private_paths_directory_listing_and_post_are_unavailable(self):
        for path in (
            "/.git/config",
            "/../firmware/include/secrets.h",
            "/data/",
            "/config.local.json",
        ):
            with self.assertRaises(HTTPError) as error:
                urlopen(self.base + path, timeout=3)
            self.assertEqual(error.exception.code, 404)
            error.exception.close()
        with self.assertRaises(HTTPError) as error:
            urlopen(Request(self.base + "/", data=b"x", method="POST"), timeout=3)
        self.assertEqual(error.exception.code, 405)
        error.exception.close()

    def test_duplicate_evidence_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "one.mp4").write_bytes(b"fixture")
            (root / "copy.mp4").write_bytes(b"fixture")
            (root / "notes.md").write_text("different", encoding="utf-8")
            result = inventory(root)
            self.assertEqual(len(result["files"]), 3)
            self.assertEqual(result["duplicateGroups"], [["copy.mp4", "one.mp4"]])


if __name__ == "__main__":
    unittest.main()
