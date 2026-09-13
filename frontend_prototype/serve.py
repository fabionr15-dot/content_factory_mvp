from __future__ import annotations

import http.server
import socketserver
from pathlib import Path

PORT = 8000


def main() -> None:
    root = Path(__file__).resolve().parent
    handler = http.server.SimpleHTTPRequestHandler
    port = PORT
    while True:
        try:
            with socketserver.TCPServer(("", port), handler) as httpd:
                print(f"Serving {root}", flush=True)
                print(f"http://localhost:{port}/pages/index.html", flush=True)
                httpd.serve_forever()
        except OSError:
            port += 1


if __name__ == "__main__":
    main()
