"""Push channel registry."""
from __future__ import annotations

from .. import config
from . import bark, serverchan, telegram, wecom


def push(title: str, body: str) -> None:
    ch = config.PUSH_CHANNEL
    if ch == "serverchan":
        serverchan.send(title, body)
    elif ch == "wecom":
        wecom.send(title, body)
    elif ch == "bark":
        bark.send(title, body)
    elif ch == "telegram":
        telegram.send(title, body)
    else:
        raise RuntimeError(f"Unknown PUSH_CHANNEL: {ch}")
