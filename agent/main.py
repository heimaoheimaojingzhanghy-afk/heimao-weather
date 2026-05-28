"""Entry point: orchestrates Sense → Decide → Execute."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys

from . import sense
from .decide import decide
from .memory import Memory
from .push import push


def _resolve_mode(arg_mode: str) -> str:
    if arg_mode != "auto":
        return arg_mode
    h = dt.datetime.now().hour
    if h == 8:
        return "morning"
    if h == 19:
        return "evening"
    return "watch"


def run(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="heimao-weather")
    p.add_argument("--mode", choices=["auto", "morning", "evening", "watch"],
                   default="auto")
    p.add_argument("--force", action="store_true", help="bypass dedupe")
    p.add_argument("--dry-run", action="store_true", help="don't push")
    p.add_argument("--debug", action="store_true", help="print LLM raw response")
    args = p.parse_args(argv)

    mode = _resolve_mode(args.mode)
    print(f"[{dt.datetime.now():%F %T}] mode={mode}, fetching weather…")
    snapshot = sense.collect()

    mem = Memory()
    print(f"[{dt.datetime.now():%F %T}] asking LLM…")
    decision = decide(snapshot, mode=mode,
                      recent_alerts=mem.recent_bodies, debug=args.debug)
    print(f"  decision: {json.dumps(decision, ensure_ascii=False)}")

    if not decision.get("should_alert"):
        print("LLM says no alert needed")
        return 0

    title = decision.get("title", "Weather alert").strip()
    body = decision.get("body", "").strip()
    if not body:
        print("LLM returned empty body, skip")
        return 0

    skip_dedupe = mode in ("morning", "evening") or args.force
    if not skip_dedupe and mem.already_sent(body):
        print("dedupe hit, skip")
        return 0

    full_body = body + f"\n\n— updated at {dt.datetime.now():%H:%M}"
    print(f"[{dt.datetime.now():%F %T}] sending: {title}")
    print(full_body)

    if not args.dry_run:
        push(title, full_body)
        mem.record(body)
        mem.commit()

    return 0


def main() -> None:
    try:
        sys.exit(run())
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
