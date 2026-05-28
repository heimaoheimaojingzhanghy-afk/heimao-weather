"""Centralised configuration loaded from environment / .env."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def _req(name: str) -> str:
    val = os.environ.get(name, "").strip()
    if not val:
        raise RuntimeError(f"Missing required env var: {name}")
    return val


def _opt(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


# --- Weather provider (QWeather) ---
QWEATHER_API_HOST = _req("QWEATHER_API_HOST")
QWEATHER_API_KEY = _req("QWEATHER_API_KEY")
QWEATHER_LOCATION_ID = _req("QWEATHER_LOCATION_ID")
QWEATHER_LOCATION_NAME = _opt("QWEATHER_LOCATION_NAME", QWEATHER_LOCATION_ID)
QWEATHER_LAT = _opt("QWEATHER_LAT")
QWEATHER_LON = _opt("QWEATHER_LON")

# --- LLM (OpenAI-compatible) ---
LLM_BASE_URL = _req("LLM_BASE_URL").rstrip("/")
LLM_API_KEY = _req("LLM_API_KEY")
LLM_MODEL = _req("LLM_MODEL")
LLM_TEMPERATURE = float(_opt("LLM_TEMPERATURE", "0.4"))

# --- Push channel ---
PUSH_CHANNEL = _opt("PUSH_CHANNEL", "serverchan").lower()

# Server酱
SERVERCHAN_SENDKEY = _opt("SERVERCHAN_SENDKEY")

# Enterprise WeChat
WECOM_CORP_ID = _opt("WECOM_CORP_ID")
WECOM_AGENT_ID = _opt("WECOM_AGENT_ID")
WECOM_SECRET = _opt("WECOM_SECRET")
WECOM_TO_USER = _opt("WECOM_TO_USER")

# Bark (iOS)
BARK_KEY = _opt("BARK_KEY")
BARK_SERVER = _opt("BARK_SERVER", "https://api.day.app")

# Telegram
TELEGRAM_BOT_TOKEN = _opt("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = _opt("TELEGRAM_CHAT_ID")

# --- Prompt ---
PROMPT_FILE = _opt("PROMPT_FILE", str(ROOT / "prompts" / "default.md"))

# --- Persistence ---
STATE_FILE = ROOT / _opt("STATE_FILE", "state.json")
