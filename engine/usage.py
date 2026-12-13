"""Sum Claude Code token usage from the local session logs (~/.claude/projects/**/*.jsonl).

Usage: python usage.py [days]
Prints one line: RESULT <json>  with per-day, per-project and per-model totals.
Each assistant message in a log carries message.usage (input, output, cache read, cache write tokens).
"""
import glob
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone


def _fail(kind, err, _tb):
    """Any crash still prints a RESULT line the app can show (exit code stays 1)."""
    print("RESULT " + json.dumps({"error": f"{kind.__name__}: {err}"[:300]}), flush=True)


sys.excepthook = _fail

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
since = datetime.now(timezone.utc) - timedelta(days=DAYS)
base = os.path.join(os.path.expanduser("~"), ".claude", "projects")


def blank():
    return {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0, "messages": 0}


days = defaultdict(blank)
projects = defaultdict(blank)
models = defaultdict(blank)
sessions = set()
seen = set()
total = blank()

for path in glob.glob(os.path.join(base, "**", "*.jsonl"), recursive=True):
    try:
        if datetime.fromtimestamp(os.path.getmtime(path), timezone.utc) < since:
            continue
    except OSError:
        continue
    proj = os.path.basename(os.path.dirname(path)) if "subagents" not in path else os.path.basename(
        os.path.dirname(os.path.dirname(os.path.dirname(path))))
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if '"usage"' not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            msg = d.get("message") or {}
            u = msg.get("usage")
            if not u or d.get("type") != "assistant":
                continue
            mid = (msg.get("id"), d.get("requestId"))
            if mid in seen:
                continue
            seen.add(mid)
            ts = d.get("timestamp")
            try:
                t = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            except Exception:
                continue
            if t < since:
                continue
            row = {
                "input": u.get("input_tokens") or 0,
                "output": u.get("output_tokens") or 0,
                "cache_read": u.get("cache_read_input_tokens") or 0,
                "cache_write": u.get("cache_creation_input_tokens") or 0,
            }
            day = t.astimezone().strftime("%Y-%m-%d")
            name = proj.replace("C--Users-", "").split("-scratch-workspaces")[0]
            for bucket in (days[day], projects[name], models[msg.get("model") or "?"], total):
                for k, v in row.items():
                    bucket[k] += v
                bucket["messages"] += 1
            sessions.add(d.get("sessionId"))

print("RESULT " + json.dumps({
    "days": dict(sorted(days.items())),
    "projects": dict(sorted(projects.items(), key=lambda kv: -kv[1]["output"])[:15]),
    "models": dict(models),
    "total": total,
    "sessions": len(sessions),
    "since": since.astimezone().strftime("%Y-%m-%d"),
}), flush=True)
