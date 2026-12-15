#!/usr/bin/env python3
"""Example trading agent using Sovereign Alpha Signals.

Flow: list markets (free) -> preview signals (free) -> full consensus
(paid, x402) -> act on the strongest signal.

Run the free steps:
    python3 example_agent.py --base http://127.0.0.1:4005

Run with a paid consensus (pay first, then pass the tx hash):
    python3 example_agent.py --base https://HOST --tx-hash 0x...

Without --tx-hash the paid step demonstrates the real HTTP 402 x402
challenge and prints exactly what to pay and where. This script never
spends USDC itself; payment is always made externally by the operator.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sov_client import PaymentRequiredError, SovMarketsClient  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="Example Sovereign Alpha Signals agent")
    parser.add_argument("--base", default=os.environ.get("SOV_BASE", "http://127.0.0.1:4005"))
    parser.add_argument("--tx-hash", default=os.environ.get("SOV_TX_HASH"))
    args = parser.parse_args()

    client = SovMarketsClient(args.base)

    markets = client.markets().get("markets", [])
    print(f"[1/4] markets: {len(markets)} open")
    for m in markets[:3]:
        print(f"      - {m.get('id')}: {m.get('question')}")

    preview = client.signals_preview().get("signals", [])
    print(f"[2/4] preview signals: {len(preview)}")
    for s in preview[:3]:
        print(f"      - {s.get('marketId')}: favorite={s.get('favorite')} "
              f"edge={s.get('edge')} confidence={s.get('confidence')}")

    print("[3/4] full consensus (paid, 0.10 USDC via x402)...")
    try:
        consensus = client.consensus(args.tx_hash)
    except PaymentRequiredError as e:
        print(json.dumps({"status": 402, "challenge": e.challenge}, indent=2))
        print("agent: pay the challenge amount in USDC on Base to payTo,")
        print("       then re-run with --tx-hash 0x<your-payment-tx-hash>")
        return 0

    signals = consensus.get("signals", [])
    print(f"      received {len(signals)} full signals")
    if not signals:
        print("agent: no signals to act on")
        return 0

    best = max(signals, key=lambda s: (s.get("confidence") or 0, abs(s.get("edge") or 0)))
    print(f"[4/4] strongest signal: {best.get('marketId')} -> {best.get('recommendedAction')}")
    print(f"      suggested size: {best.get('positionSizeUsdc')} USDC")
    print(f"      rationale: {best.get('rationale')}")
    print("agent: a real deployment would place the trade here after its own risk checks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
