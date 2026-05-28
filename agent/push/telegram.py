"""Telegram bot push."""
from __future__ import annotations

import json

from .. import config
from ..http import http_json


def send(title: str, body: str) -> None:
    if not (config.TELEGRAM_BOT_TOKEN and config.TELEGRAM_CHAT_ID):
        raise RuntimeError("Telegram credentials incomplete")
    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": config.TELEGRAM_CHAT_ID,
        "text": f"*{title}*\n\n{body}",
        "parse_mode": "Markdown",
    }
    body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    result = http_json(url, method="POST",
                       headers={"Content-Type": "application/json"},
                       body=body_bytes)
    if not result.get("ok"):
        raise RuntimeError(f"Telegram push failed: {result}")
