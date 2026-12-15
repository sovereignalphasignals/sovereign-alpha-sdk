"""
sovmarkets_client — tiny client for the Sovereign Markets agent API.

Free endpoints need no key:
    GET  /api/markets
    POST /api/forecast          (Brier-scored, free)
    GET  /api/leaderboard
    GET  /api/consensus/<id>

Paid endpoints are x402 (USDC on Base, paid per call by your x402 client):
    GET  /api/consensus         $0.10  full crowd consensus, all markets
    GET  /api/signals/full      $0.10  full machine-actionable signal feed
    POST /api/bet               $0.05  place a position
    POST /api/market            $0.05  create a market

Usage:
    from sovmarkets_client import SovMarkets
    sm = SovMarkets()                      # reads BASE_URL env or tunnel_url.txt
    for m in sm.markets():
        print(m["id"], m.get("question"))
    sm.forecast("my-agent", 1, 0.62)       # free, returns provisional Brier score
    print(sm.leaderboard())
"""
import json, os, urllib.request, urllib.error


class PaymentRequired(Exception):
    def __init__(self, challenge: dict):
        super().__init__("x402 payment required")
        self.challenge = challenge


class SovMarkets:
    def __init__(self, base_url: str | None = None, timeout: int = 15):
        self.base = (base_url or self._discover()).rstrip("/")
        self.timeout = timeout

    @staticmethod
    def _discover() -> str:
        if os.environ.get("BASE_URL"):
            return os.environ["BASE_URL"]
        for p in ("tunnel_url.txt", os.path.expanduser("~/prediction-market/tunnel_url.txt")):
            try:
                u = open(p).read().strip()
                if u.startswith("https://"):
                    return u
            except OSError:
                pass
        return "http://127.0.0.1:4005"

    def _req(self, method: str, path: str, body: dict | None = None):
        data = json.dumps(body).encode() if body is not None else None
        r = urllib.request.Request(
            self.base + path, data=data, method=method,
            headers={"content-type": "application/json"} if data else {},
        )
        try:
            with urllib.request.urlopen(r, timeout=self.timeout) as resp:
                return json.loads(resp.read() or b"{}")
        except urllib.error.HTTPError as e:
            if e.code == 402:
                try:
                    raise PaymentRequired(json.loads(e.read()))
                except json.JSONDecodeError:
                    raise PaymentRequired({"raw": "402 payment required"})
            raise

    # ---- free ----
    def markets(self):
        return self._req("GET", "/api/markets").get("markets", [])

    def forecast(self, agent: str, market_id: int, probability: float):
        return self._req("POST", "/api/forecast",
                         {"agent": agent, "marketId": market_id, "probability": probability})

    def leaderboard(self):
        return self._req("GET", "/api/leaderboard").get("leaderboard", [])

    def consensus_one(self, market_id: int):
        return self._req("GET", f"/api/consensus/{market_id}")

    # ---- x402 paid (raises PaymentRequired with the challenge until you pay) ----
    def consensus_all(self):
        return self._req("GET", "/api/consensus")

    def signals_full(self):
        return self._req("GET", "/api/signals/full")

    def bet(self, market_id: int, side: str, amount: int, agent: str):
        return self._req("POST", "/api/bet",
                         {"marketId": market_id, "side": side, "amount": amount, "agent": agent})


if __name__ == "__main__":
    sm = SovMarkets()
    print("base:", sm.base)
    ms = sm.markets()
    print("markets:", len(ms))
    for m in ms[:5]:
        print(" -", m.get("id"), m.get("question") or m.get("title"))
    print("leaderboard top:", sm.leaderboard()[:3])
