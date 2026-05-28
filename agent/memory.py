"""Memory layer: persistent state for dedupe across runs."""
from __future__ import annotations

import datetime as dt
import hashlib
import json

from . import config


def _load() -> dict:
    if config.STATE_FILE.exists():
        try:
            return json.loads(config.STATE_FILE.read_text())
        except Exception:
            pass
    return {}


def _save(state: dict) -> None:
    config.STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2))


def alert_id(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()[:10]


class Memory:
    """Tracks alerts already sent today (and a few days back)."""

    def __init__(self) -> None:
        self.state = _load()
        self.today = dt.date.today().isoformat()
        slot = self.state.get(self.today, {})
        self.sent_ids: set[str] = set(slot.get("ids", []))
        self.recent_bodies: list[str] = list(slot.get("bodies", []))

    def already_sent(self, body: str) -> bool:
        return alert_id(body) in self.sent_ids

    def record(self, body: str) -> None:
        self.sent_ids.add(alert_id(body))
        self.recent_bodies.append(body)

    def commit(self, *, retention_days: int = 3) -> None:
        keep = {
            self.today: {
                "ids": list(self.sent_ids),
                "bodies": self.recent_bodies[-10:],
            }
        }
        for k, v in self.state.items():
            if k == self.today:
                continue
            try:
                age = (dt.date.today() - dt.date.fromisoformat(k)).days
            except ValueError:
                continue
            if 0 < age <= retention_days:
                keep[k] = v
        _save(keep)
