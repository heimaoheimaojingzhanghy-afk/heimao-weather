"""Bark (iOS) push."""
from __future__ import annotations

import urllib.parse

from .. import config
from ..http import http_json


def send(title: str, body: str) -> None:
    if not config.BARK_KEY:
        raise RuntimeError("BARK_KEY not configured")
    url = (f"{config.BARK_SERVER.rstrip('/')}/{config.BARK_KEY}/"
           f"{urllib.parse.quote(title)}/{urllib.parse.quote(body)}")
    result = http_json(url)
    if result.get("code") != 200:
        raise RuntimeError(f"Bark push failed: {result}")
