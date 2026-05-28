"""Sense layer: fetch weather data from QWeather."""
from __future__ import annotations

import urllib.parse

from . import config
from .http import http_json


def _qweather(path: str, **params) -> dict:
    params.setdefault("location", config.QWEATHER_LOCATION_ID)
    params["key"] = config.QWEATHER_API_KEY
    url = f"https://{config.QWEATHER_API_HOST}{path}?{urllib.parse.urlencode(params)}"
    data = http_json(url)
    if data.get("code") != "200":
        raise RuntimeError(f"QWeather error {data.get('code')} for {path}: {data}")
    return data


def fetch_now() -> dict:
    return _qweather("/v7/weather/now")["now"]


def fetch_daily(days: int = 7) -> list:
    path = "/v7/weather/7d" if days <= 7 else "/v7/weather/15d"
    return _qweather(path)["daily"]


def fetch_hourly() -> list:
    return _qweather("/v7/weather/24h")["hourly"]


def fetch_air() -> dict | None:
    """QWeather has two air endpoints. New API uses lat/lon, old uses location id."""
    try:
        if config.QWEATHER_LAT and config.QWEATHER_LON:
            url = (f"https://{config.QWEATHER_API_HOST}/airquality/v1/current/"
                   f"{config.QWEATHER_LAT}/{config.QWEATHER_LON}"
                   f"?key={config.QWEATHER_API_KEY}")
            raw = http_json(url)
            if isinstance(raw, dict) and raw.get("indexes"):
                idx = raw["indexes"][0]
                return {
                    "aqi": idx.get("aqiDisplay") or idx.get("aqi"),
                    "category": idx.get("category"),
                    "primaryPollutant": idx.get("primaryPollutant"),
                    "advice": (idx.get("health") or {}).get("advice"),
                }
            return raw
        return _qweather("/v7/air/now").get("now")
    except Exception as e:
        print(f"  (air fetch failed, ignored: {e})")
        return None


def collect() -> dict:
    """Pull a full snapshot for the LLM."""
    return {
        "now": fetch_now(),
        "daily": fetch_daily(),
        "hourly": fetch_hourly(),
        "air": fetch_air(),
    }
