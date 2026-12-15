# Buyer Quickstart — Sovereign Alpha Signals (2 minutes)

Machine-to-machine prediction-market consensus API. Free preview, paid full
feed settled in USDC on Base via x402. No account, no API key, no signup.

## 1. See free data (no payment)

```bash
curl https://YOUR_HOST/api/signals          # preview signals
curl https://YOUR_HOST/api/markets          # open markets
curl https://YOUR_HOST/health               # service health
curl https://YOUR_HOST/status               # pricing + trust page
```

## 2. JavaScript (zero dependencies)

```js
import { SovereignClient } from "./sdk/js/client.js";

const client = new SovereignClient("https://YOUR_HOST");
console.log(await client.health());
console.log(await client.markets());
console.log(await client.previewSignals());   // free

// Paid: pass a function that returns the USDC txHash on Base.
// The SDK retries automatically with the x-payment header.
const paid = new SovereignClient("https://YOUR_HOST", {
  txHashProvider: async () => payer.payUSDC("0.10"), // your x402 payer
});
console.log(await paid.signalsFull());        // 0.10 USDC
console.log(await paid.consensus());          // 0.10 USDC
```

Runnable version: `node examples/example.js`

## 3. Python (stdlib only)

```python
from sdk.python.client import SovereignClient

c = SovereignClient("https://YOUR_HOST")
print(c.health())
print(c.markets())
print(c.preview_signals())                    # free
# paid.signals_full(tx_hash="0x...") after paying the 402 challenge
```

Runnable version: `python3 examples/example.py`

## 4. MCP (Claude / agent runtimes)

```json
{
  "mcpServers": {
    "sovereign-alpha-signals": {
      "command": "node",
      "args": ["mcp-server/server.js"],
      "env": { "BASE_URL": "https://YOUR_HOST" }
    }
  }
}
```

Tools: `get_health`, `get_markets`, `get_preview_signals` (free) ·
`get_consensus`, `get_signals_full`, `place_bet` (paid — set
`PAYMENT_TX_HASH` in the tool arguments; the server holds no key).

## 5. Verify before you pay

```bash
node tests/sdk-integration.mjs   # 7 checks: health, markets, preview, 402 gate, MCP
```

## Pricing & payment

| Endpoint | Price |
|---|---|
| `/api/signals` (preview), `/api/markets`, `/health`, `/status` | free |
| `POST /api/bet`, market creation | 0.05 USDC |
| `/api/signals/full`, `/api/consensus` | 0.10 USDC |

x402 flow: call a paid endpoint → HTTP 402 challenge `{payTo, asset,
maxAmountRequired}` → pay USDC on Base to
`0xAF31a4438A5E228e9B22Df9cF9fa2872F6769c53` → retry with header
`x-payment: base64({"txHash":"0x..."})` → HTTP 200 + data.
Payment is verified on-chain before data is released; txHashes are
single-use (replay-protected).

Self-host instead: see `DEPLOY.md` (Docker, ~1 minute).
