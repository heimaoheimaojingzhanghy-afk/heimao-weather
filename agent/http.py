"""Generic HTTP helpers (stdlib only, gzip-aware)."""
from __future__ import annotations

import gzip
import json
import urllib.request


def http_json(url: str, *, method: str = "GET", headers: dict | None = None,
              body: bytes | None = None, timeout: int = 30) -> dict:
    headers = {
        "Accept-Encoding": "gzip",
        "User-Agent": "heimao-weather/0.1",
        **(headers or {}),
    }
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        return json.loads(raw.decode("utf-8"))
