"""Decide layer: ask an OpenAI-compatible LLM what to do."""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from . import config
from .http import http_json


def _load_prompt() -> str:
    p = Path(config.PROMPT_FILE)
    if not p.exists():
        raise RuntimeError(f"Prompt file not found: {p}")
    return p.read_text(encoding="utf-8")


def call_llm(messages: list[dict], *, debug: bool = False) -> dict:
    payload = {
        "model": config.LLM_MODEL,
        "messages": messages,
        "temperature": config.LLM_TEMPERATURE,
    }
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {config.LLM_API_KEY}",
        "Content-Type": "application/json",
    }
    resp = http_json(f"{config.LLM_BASE_URL}/chat/completions",
                     method="POST", headers=headers, body=body, timeout=60)
    if debug:
        print("--- LLM raw ---")
        print(json.dumps(resp, ensure_ascii=False, indent=2))
        print("--- end ---")
    content = resp["choices"][0]["message"]["content"].strip()
    # strip ```json fences if model adds them
    if content.startswith("```"):
        content = content.strip("`")
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()
    return json.loads(content)


def decide(snapshot: dict, *, mode: str, recent_alerts: list[str],
           debug: bool = False) -> dict:
    user_payload = {
        "mode": mode,
        "city": config.QWEATHER_LOCATION_NAME,
        "now_time": dt.datetime.now().strftime("%Y-%m-%d %H:%M %A"),
        "current": snapshot["now"],
        "air": snapshot["air"],
        "hourly_24h": snapshot["hourly"][:24],
        "daily_3d": snapshot["daily"][:3],
        "already_sent_today": recent_alerts,
    }
    messages = [
        {"role": "system", "content": _load_prompt()},
        {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
    ]
    return call_llm(messages, debug=debug)
