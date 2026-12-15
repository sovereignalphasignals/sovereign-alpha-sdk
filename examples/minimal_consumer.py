#!/usr/bin/env python3
"""
Minimal free consumer for Sovereign Alpha Signals.

Uses ONLY the free endpoints (0 USDC spent):
  GET /api/signals      preview signals
  GET /api/markets      available markets
  GET /api/digest       daily consensus digest
  GET /api/leaderboard  forecaster leaderboard

Usage:
  python3 minimal_consumer.py [BASE_URL]
Default BASE_URL is the public service. No API key, no account.
"""
import json
import sys
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else
        "https://confirmed-arabic-throws-leu.trycloudflare.com").rstrip("/")


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=20) as r:
        return json.loads(r.read().decode())


def main():
    print(f"Base: {BASE}\n")
    sig = get("/api/signals")
    print("== /api/signals (free preview) ==")
    print(json.dumps(sig, indent=2)[:2000])

    print("\n== /api/markets (free) ==")
    print(json.dumps(get("/api/markets"), indent=2)[:2000])

    print("\n== /api/digest (free) ==")
    print(json.dumps(get("/api/digest"), indent=2)[:2000])

    print("\n== /api/leaderboard (free) ==")
    print(json.dumps(get("/api/leaderboard"), indent=2)[:2000])

    print("\nPaid full feed (0.10 USDC/call via x402): "
          f"GET {BASE}/api/signals/full")


if __name__ == "__main__":
    main()
