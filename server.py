"""Serve the static sample and the two runtime probes."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


PAGE = Path(__file__).with_name("index.html")


def make_server(host, port, version):
    pages = {
        "/": ("text/html; charset=utf-8", PAGE.read_bytes()),
        "/healthz": ("application/json", b'{"ok":true}'),
        "/version": ("application/json", json.dumps({"version": version}, separators=(",", ":")).encode()),
    }

    class Site(BaseHTTPRequestHandler):
        def do_GET(self):
            page = pages.get(self.path)
            if page is None:
                self.send_error(404)
                return
            content_type, body = page
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *args):
            pass

    return ThreadingHTTPServer((host, port), Site)


if __name__ == "__main__":
    make_server("0.0.0.0", int(os.environ.get("PORT", "8080")),
                os.environ.get("K12_COMMIT", "local")).serve_forever()
