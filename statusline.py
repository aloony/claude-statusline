#!/usr/bin/env python3
"""Claude Code status line.

Reads the session JSON on stdin (provided by Claude Code on every refresh),
parses the transcript to compute current context load and the last prompt's
token usage, and prints a one-line summary.

Output example:
    ctx 18.8k/200k (9%) · last ↑174 ↓237 · $0.42
"""
import json
import sys

CONTEXT_WINDOW = 200_000


def human(n):
    """Compact token count: 950 -> '950', 18779 -> '18.8k'."""
    if n < 1000:
        return str(n)
    return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "k"


def last_usage(transcript_path):
    """Return the usage dict of the most recent assistant turn, or None."""
    last = None
    try:
        with open(transcript_path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                usage = (obj.get("message") or {}).get("usage")
                if usage and "output_tokens" in usage:
                    last = usage
    except OSError:
        return None
    return last


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        data = {}

    parts = []
    usage = last_usage(data.get("transcript_path", ""))

    if usage:
        new_in = usage.get("input_tokens", 0) + usage.get("cache_creation_input_tokens", 0)
        cached = usage.get("cache_read_input_tokens", 0)
        out = usage.get("output_tokens", 0)
        ctx = new_in + cached
        pct = round(100 * ctx / CONTEXT_WINDOW)
        parts.append(f"ctx {human(ctx)}/{human(CONTEXT_WINDOW)} ({pct}%)")
        parts.append(f"last ↑{human(new_in)} ↓{human(out)}")
    else:
        parts.append("ctx n/a")

    cost = (data.get("cost") or {}).get("total_cost_usd")
    if cost is not None:
        parts.append(f"${cost:.2f}")

    print(" · ".join(parts))


if __name__ == "__main__":
    main()
