from __future__ import annotations

import http.client
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlparse


def main() -> int:
    root = Path(__file__).resolve().parent
    process = subprocess.Popen(
        [sys.executable, "-u", "serve.py"],
        cwd=root,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    url = None
    start = time.time()
    try:
        while time.time() - start < 5 and url is None:
            for port in range(8000, 8011):
                try:
                    conn = http.client.HTTPConnection("localhost", port, timeout=0.5)
                    conn.request("GET", "/pages/index.html")
                    response = conn.getresponse()
                    body = response.read().decode("utf-8", errors="ignore")
                    if response.status == 200 and "<html" in body.lower():
                        url = f"http://localhost:{port}/pages/index.html"
                        break
                except OSError:
                    continue
            if url is None:
                time.sleep(0.2)
        if not url:
            raise RuntimeError("Server did not report a URL.")
        parsed = urlparse(url)
        conn = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=3)
        conn.request("GET", parsed.path)
        response = conn.getresponse()
        body = response.read().decode("utf-8", errors="ignore")
        if response.status != 200 or "<html" not in body.lower():
            raise RuntimeError("Unexpected response from server.")
        return 0
    finally:
        process.terminate()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()


if __name__ == "__main__":
    raise SystemExit(main())
