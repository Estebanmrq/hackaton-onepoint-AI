#!/usr/bin/env python3
"""Rejoue un journal stream-json d'audit sur la sortie standard, en accéléré.

Utilisé par ui/server.py quand AUDIT_UI_REPLAY est défini : on teste l'interface
(suivi en direct, historique, arrêt) sans lancer claude ni consommer de quota.

    python3 ui/replay.py <journal.jsonl> [accélération=30]
"""
import json
import sys
import time
from datetime import datetime


def ts(line: str):
    try:
        e = json.loads(line)
        t = e.get("timestamp") or e.get("written_at")
        return datetime.fromisoformat(t.replace("Z", "+00:00")).timestamp() if t else None
    except (ValueError, AttributeError, json.JSONDecodeError):
        return None


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    speed = float(sys.argv[2]) if len(sys.argv) > 2 else 30.0
    prev = None
    with open(sys.argv[1], encoding="utf-8", errors="replace") as f:
        for line in f:
            t = ts(line)
            if t is not None and prev is not None and t > prev:
                time.sleep(min((t - prev) / speed, 1.5))
            prev = t if t is not None else prev
            sys.stdout.write(line)
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
