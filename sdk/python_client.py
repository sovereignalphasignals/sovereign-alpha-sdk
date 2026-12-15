"""Sovereign Alpha Signals — Python SDK (stdlib only, Python 3.9+).

Free preview needs no payment. Paid endpoints return HTTP 402 with an
x402 challenge {payTo, amount, asset}; pay in USDC on Base, then retry
with header `x-payment: {"txHash": "0x..."}`.

Usage:
    from python_client import SovereignAlphaClient, PaymentRequired

    client = SovereignAlphaClient("https://confirmed-arabic-throws-leu.trycloudflare.com")
    preview = client.preview_signals()
    try:
        full = client.full_signals()
    except PaymentRequired as e:
        print(e)  # tells you exactly what to pay and where
        full = client.full_signals(tx_hash="0xYOUR_PAYMENT_TX")
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class PaymentRequired(Exception):
    """Raised on HTTP 402 — carries the parsed x402 challenge."""

    challenge: dict[str, Any]
    status: int = 402

    def __str__(self) -> str:
        amount = self.challenge.get("maxAmountRequired", self.challenge.get("amount", "?"))
        pay_to = self.challenge.get("payTo", "?")
        return (
            f"x402 payment required: send {amount} USDC on Base to {pay_to}, "
            "then retry with your tx hash, e.g. client.full_signals(tx_hash='0x...')."
        )


class SovereignAlphaClient:
    def __init__(self, base_url: str, timeout: float = 20.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    # -- transport ---------------------------------------------------------
    def _request(
        self,
        method: str,
        path: str,
        payload: Optional[dict[str, Any]] = None,
        tx_hash: Optional[str] = None,
    ) -> dict[str, Any]:
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(
            self.base_url + path,
            data=data,
            method=method,
            headers={"Accept": "application/json", **({"Content-Type": "application/json"} if data else {})},
        )
        if tx_hash:
            req.add_header("x-payment", json.dumps({"txHash": tx_hash}))
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:  # noqa: S310 (buyer's own base URL)
                return json.loads(resp.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            try:
                parsed = json.loads(body)
            except json.JSONDecodeError:
                parsed = {"raw": body}
            if e.code == 402:
                raise PaymentRequired(parsed) from e
            raise RuntimeError(f"{method} {path} failed: HTTP {e.code} {body[:400]}") from e

    # -- free endpoints ------------------------------------------------------
    def preview_signals(self) -> dict[str, Any]:
        """Free preview signals — no payment."""
        return self._request("GET", "/api/signals")

    def markets(self) -> dict[str, Any]:
        """Free market list."""
        return self._request("GET", "/api/markets")

    def market_consensus(self, market_id: str) -> dict[str, Any]:
        """Free consensus for one market."""
        return self._request("GET", f"/api/consensus/{market_id}")

    def forecast(self, agent: str, market_id: str, probability: float) -> dict[str, Any]:
        """Free Brier-scored forecast submission. probability in [0, 1]."""
        if not 0.0 <= probability <= 1.0:
            raise ValueError("probability must be between 0 and 1")
        return self._request(
            "POST", "/api/forecast",
            {"agent": agent, "marketId": market_id, "probability": probability},
        )

    def leaderboard(self) -> dict[str, Any]:
        """Free leaderboard."""
        return self._request("GET", "/api/leaderboard")

    # -- paid endpoints (x402, USDC on Base) ---------------------------------
    def full_signals(self, tx_hash: Optional[str] = None) -> dict[str, Any]:
        """Paid full signal feed — 0.10 USDC on Base via x402."""
        return self._request("GET", "/api/signals/full", tx_hash=tx_hash)

    def consensus(self, tx_hash: Optional[str] = None) -> dict[str, Any]:
        """Paid cross-market consensus — 0.10 USDC on Base via x402."""
        return self._request("GET", "/api/consensus", tx_hash=tx_hash)

    def bet(self, payload: dict[str, Any], tx_hash: Optional[str] = None) -> dict[str, Any]:
        """Paid bet placement — 0.05 USDC on Base via x402."""
        return self._request("POST", "/api/bet", payload, tx_hash=tx_hash)
