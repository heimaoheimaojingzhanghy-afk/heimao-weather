"""Server酱 (sct.ftqq.com) — WeChat public-account push for personal accounts."""
from __future__ import annotations

import urllib.parse

from .. import config
from ..http import http_json


def send(title: str, body: str) -> None:
    if not config.SERVERCHAN_SENDKEY:
        raise RuntimeError("SERVERCHAN_SENDKEY not configured")
    url = f"https://sctapi.ftqq.com/{config.SERVERCHAN_SENDKEY}.send"
    data = urllib.parse.urlencode({"title": title, "desp": body}).encode("utf-8")
    result = http_json(url, method="POST",
                       headers={"Content-Type": "application/x-www-form-urlencoded"},
                       body=data)
    if result.get("code") != 0:
        raise RuntimeError(f"Server酱 push failed: {result}")
