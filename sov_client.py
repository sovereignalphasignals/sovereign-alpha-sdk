#!/usr/bin/env python3
"""Sovereign Alpha Signals — zero-dependency Python client (stdlib only).

    from sov_client import SovMarketsClient, PaymentRequiredError
    client = SovMarketsClient("https://your-live-host")
    markets = client.markets()                 # free
    preview = client.signals_preview()         # free
    try:
        consensus = client.consensus()         # paid -> raises PaymentRequiredError
    except PaymentRequiredError as e:
        print(e.challenge)  # {payTo, asset, maxAmountRequired, chain, ...}
        # Pay USDC on Base to payTo, then: client.consensus(tx_hash)

CLI:
    python3 sov_client.py --base http://127.0.0.1:4005 markets
    python3 sov_client.py --base https://HOST consensus --tx-hash 0x...
"""
import argparse
import base64
import json
import re
import sys
import urllib.error
import urllib.request

DEFAULT_PAY_TO = "0xAF31a4438A5E228e9B22Df9cF9fa2872F6769c53"
PRICING_USDC = {"consensus": 0.10, "signals_full": 0.10, "bet": 0.05}
TX_HASH_RE = re.compile(r"^0x[0-9a-fA-F]{64}$")


class PaymentRequiredError(Exception):
    """Raised when a paid endpoint returns HTTP 402 with an x402 challenge."""

    def __init__(self, challenge, resource):
        self.status = 402
        self.challenge = challenge or {}
        self.resource = resource
        super().__init__(
            "Payment required: {} {} to {} on {} for {}".format(
                self.challenge.get("maxAmountRequired", "?"),
                self.challenge.get("asset", "USDC"),
                self.challenge.get("payTo", "?"),
                self.challenge.get("chain", "Base"),
                resource,
            )
        )


def build_payment_header(tx_hash):
    if not TX_HASH_RE.match(tx_hash or ""):
        raise ValueError("tx_hash must be a 0x-prefixed 64-hex-char transaction hash")
    return base64.b64encode(json.dumps({"txHash": tx_hash}).encode()).decode()


class SovMarketsClient:
    def __init__(self, base_url):
        if not base_url:
            raise ValueError("SovMarketsClient requires a base_url")
        self.base_url = base_url.rstrip("/")

    def _request(self, method, path, body=None, tx_hash=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base_url + path, data=data, method=method)
        req.add_header("Content-Type", "application/json")
        if tx_hash:
            req.add_header("x-payment", build_payment_header(tx_hash))
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try:
                payload = json.loads(e.read().decode("utf-8"))
            except Exception:
                payload = {}
            if e.code == 402:
                raise PaymentRequiredError(payload, path) from e
            raise RuntimeError(f"HTTP {e.code} {method} {path}: {json.dumps(payload)}") from e

    # Free endpoints
    def health(self):
        return self._request("GET", "/health")

    def stats(self):
        return self._request("GET", "/api/stats")

    def markets(self):
        return self._request("GET", "/api/markets")

    def signals_preview(self):
        return self._request("GET", "/api/signals")

    signals = signals_preview

    # Paid endpoints (pass tx_hash after paying USDC on Base via x402)
    def consensus(self, tx_hash=None):
        return self._request("GET", "/api/consensus", tx_hash=tx_hash)

    def signals_full(self, tx_hash=None):
        return self._request("GET", "/api/signals/full", tx_hash=tx_hash)

    # Free forecaster
    def forecast(self, question):
        return self._request("POST", "/api/forecast", body={"question": question})

    def bet(self, market_id, side, stake_usdc, tx_hash=None):
        if side not in ("yes", "no"):
            raise ValueError("side must be 'yes' or 'no'")
        return self._request(
            "POST", "/api/bet",
            body={"market_id": market_id, "side": side, "stake_usdc": stake_usdc},
            tx_hash=tx_hash,
        )


def main(argv=None):
    parser = argparse.ArgumentParser(description="Sovereign Alpha Signals client")
    parser.add_argument("--base", default="http://127.0.0.1:4005", help="API base URL")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("health")
    sub.add_parser("stats")
    sub.add_parser("markets")
    sub.add_parser("signals")
    p_forecast = sub.add_parser("forecast")
    p_forecast.add_argument("question")
    p_consensus = sub.add_parser("consensus")
    p_consensus.add_argument("--tx-hash", default=None)
    p_full = sub.add_parser("signals-full")
    p_full.add_argument("--tx-hash", default=None)
    p_bet = sub.add_parser("bet")
    p_bet.add_argument("market_id")
    p_bet.add_argument("--side", choices=["yes", "no"], required=True)
    p_bet.add_argument("--stake-usdc", type=float, required=True)
    p_bet.add_argument("--tx-hash", default=None)
    args = parser.parse_args(argv)

    client = SovMarketsClient(args.base)
    try:
        if args.command == "health":
            result = client.health()
        elif args.command == "stats":
            result = client.stats()
        elif args.command == "markets":
            result = client.markets()
        elif args.command == "signals":
            result = client.signals_preview()
        elif args.command == "forecast":
            result = client.forecast(args.question)
        elif args.command == "consensus":
            result = client.consensus(args.tx_hash)
        elif args.command == "signals-full":
            result = client.signals_full(args.tx_hash)
        elif args.command == "bet":
            result = client.bet(args.market_id, args.side, args.stake_usdc, args.tx_hash)
        else:  # pragma: no cover
            result = {}
    except PaymentRequiredError as e:
        print(json.dumps({"error": "payment_required", "status": 402, "challenge": e.challenge, "resource": e.resource}, indent=2))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
