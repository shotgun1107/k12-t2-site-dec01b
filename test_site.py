"""Check the site and its health and version responses on a local listener."""

import http.client
import json
from pathlib import Path
from threading import Thread
from unittest import TestCase, main

from server import make_server


class StaticSiteTest(TestCase):
    def test_static_page_and_probes(self):
        self.assertFalse(Path("k12/migrations").exists())
        self.assertEqual(json.loads(Path("k12/service.json").read_text())["data"], {"kind": "none"})
        with make_server("127.0.0.1", 0, "a" * 40) as server:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                with_http = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=3)
                try:
                    responses = {"/": b"Trail Notes", "/healthz": b'{"ok":true}',
                                 "/version": b'{"version":"' + b"a" * 40 + b'"}'}
                    for path, part in responses.items():
                        with_http.request("GET", path)
                        response = with_http.getresponse()
                        self.assertEqual(response.status, 200)
                        self.assertIn(part, response.read())
                finally:
                    with_http.close()
            finally:
                server.shutdown()
                worker.join(3)


if __name__ == "__main__":
    main()
