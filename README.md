<p align="center">
  <img src="docs/logo.png" alt="黑猫警长 Weather" width="320" />
</p>

<h1 align="center">黑猫警长 Weather</h1>

<p align="center">
  <i>「请市民注意，明天有雨，请带好雨伞。」</i>
</p>

<p align="center">
  An LLM-powered weather alert agent inspired by Inspector Black Cat (黑猫警长) —
  stands watch over your weather and pings your phone when something is up.
</p>

It's a small, self-contained example of an agent loop:
**Sense** weather data → **Decide** with an LLM → **Execute** a push.

## Features

- **LLM brain**: an OpenAI-compatible model decides whether to alert *and* how
  to phrase it. Swap providers freely (OpenAI, DeepSeek, Moonshot, Ollama, …).
- **Pluggable push channels**: Server酱 (WeChat), Enterprise WeChat, Bark, Telegram.
- **Pluggable prompt**: drop your own `prompts/*.md` — change the persona,
  language, length, anything.
- **Three modes**:
  - `morning` (8 AM) — daily greeting + today's plan
  - `evening` (7 PM) — tonight's tips + tomorrow's preview
  - `watch` — opportunistic check-ins (rain incoming, temp swing, high UV, …)
- **Dedupe** so the same advice isn't pushed twice on the same day.
- **Stdlib only** for runtime (apart from `python-dotenv`). No bloated SDKs.

## Quick start

```bash
git clone https://github.com/<you>/heimao-weather.git
cd heimao-weather

# 1. install
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. configure
cp .env.example .env
$EDITOR .env   # fill in QWeather + LLM + push channel

# 3. test (no push)
python -m agent.main --mode morning --dry-run --debug

# 4. send for real
python -m agent.main --mode morning
```

Then schedule it with cron, launchd, or Docker — see `deploy/`.

## Configuration

All configuration is environment variables (see `.env.example` for a full list).

| Variable | Required | Description |
| --- | --- | --- |
| `QWEATHER_API_HOST` | yes | Per-project API host from QWeather console |
| `QWEATHER_API_KEY` | yes | QWeather API key |
| `QWEATHER_LOCATION_ID` | yes | City id, [list](https://github.com/qwd/LocationList) |
| `QWEATHER_LAT` / `QWEATHER_LON` | optional | Enables the v1 air-quality endpoint |
| `LLM_BASE_URL` | yes | Any OpenAI-compatible `/v1` endpoint |
| `LLM_API_KEY` | yes | Token for the LLM endpoint |
| `LLM_MODEL` | yes | e.g. `gpt-4o-mini`, `deepseek-chat`, `qwen-max`, `llama3` |
| `LLM_TEMPERATURE` | optional | Default `0.4` |
| `PUSH_CHANNEL` | yes | `serverchan` / `wecom` / `bark` / `telegram` |
| `SERVERCHAN_SENDKEY` | conditional | Required if `PUSH_CHANNEL=serverchan` |
| `WECOM_*` | conditional | Required if `PUSH_CHANNEL=wecom` |
| `BARK_KEY` | conditional | Required if `PUSH_CHANNEL=bark` |
| `TELEGRAM_*` | conditional | Required if `PUSH_CHANNEL=telegram` |
| `PROMPT_FILE` | optional | Prompt path. Default `prompts/default.md`. Try `prompts/heimao.md` for the Black Cat Sheriff persona. |

## CLI

```
python -m agent.main [--mode {auto,morning,evening,watch}] [--force] [--dry-run] [--debug]
```

- `--mode auto` (default): picks `morning` at 8, `evening` at 19, otherwise `watch`.
- `--force`: bypass the dedupe check.
- `--dry-run`: print the message but don't push.
- `--debug`: also dump the raw LLM response.

## Project layout

```
heimao-weather/
├── agent/
│   ├── main.py        # entry point — the Sense → Decide → Execute loop
│   ├── config.py      # env loading
│   ├── sense.py       # QWeather fetchers
│   ├── decide.py      # LLM call
│   ├── memory.py      # state.json (dedupe)
│   ├── http.py        # tiny stdlib http helper
│   └── push/          # one file per channel
├── prompts/
│   ├── default.md     # neutral English persona
│   └── heimao.md      # 黑猫警长 (Black Cat Sheriff) Chinese persona
├── deploy/
│   ├── launchd.plist.example
│   ├── crontab.example
│   └── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example
```

## Adding a new push channel

1. Create `agent/push/<name>.py` with a `send(title, body)` function.
2. Wire it in `agent/push/__init__.py`.
3. Add the env vars to `.env.example`.

PRs welcome.

## Why "agent" and not "script"?

The classic agent loop applies even at this scale:

| Stage | This project |
| --- | --- |
| Sense | `sense.collect()` pulls now / hourly / daily / air |
| Decide | `decide.decide()` lets the LLM judge severity & tone |
| Execute | `push.push()` delivers via the chosen channel |
| Memory | `memory.Memory` dedupes on a rolling 3-day window |
| Autonomy | cron / launchd / Docker scheduler |

There's no human in the inner loop — that's what makes it an agent.

## License

[MIT](LICENSE)
