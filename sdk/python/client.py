"""Sovereign Alpha Signals — Python client (stdlib only)."""
import base64, json, urllib.request, urllib.error

class SovereignClient:
    def __init__(self, base_url="http://127.0.0.1:4005", tx_hash=None, tx_hash_provider=None):
        self.base = base_url.rstrip("/")
        self.tx_hash = tx_hash
        self.tx_hash_provider = tx_hash_provider
    def _req(self, method, path, body=None, headers=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
            headers={"Content-Type": "application/json", **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            raw = e.read().decode()
            try: return e.code, json.loads(raw or "{}")
            except Exception: return e.code, {"raw": raw}
    def _paid(self, method, path, body=None):
        h = {}
        if self.tx_hash:
            h["x-payment"] = base64.b64encode(json.dumps({"txHash": self.tx_hash}).encode()).decode()
        status, data = self._req(method, path, body, h)
        if status == 402:
            if not self.tx_hash_provider:
                raise RuntimeError(f"Payment required: {data.get('amount_usdc') or data.get('maxAmountRequired')} to {data.get('payTo')} on Base")
            tx = self.tx_hash_provider(data)
            h["x-payment"] = base64.b64encode(json.dumps({"txHash": tx}).encode()).decode()
            status, data = self._req(method, path, body, h)
        if status >= 400: raise RuntimeError(f"HTTP {status}: {data}")
        return data
    def health(self): return self._req("GET", "/health")[1]
    def status(self): return self._req("GET", "/status")[1]
    def markets(self): return self._req("GET", "/api/markets")[1]
    def preview_signals(self): return self._req("GET", "/api/signals")[1]
    def leaderboard(self): return self._req("GET", "/api/leaderboard")[1]
    def forecast(self, agent, market_id, probability): return self._req("POST", "/api/forecast", {"agent": agent, "marketId": market_id, "probability": probability})[1]
    def consensus(self, market_id=None): return self._paid("GET", "/api/consensus" + (f"/{market_id}" if market_id else ""))
    def signals_full(self): return self._paid("GET", "/api/signals/full")
    def bet(self, body): return self._paid("POST", "/api/bet", body)
    def market(self, body): return self._paid("POST", "/api/market", body)
