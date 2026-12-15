# Sovereign Alpha Signals — Buyer SDK

Zero-dependency clients for the prediction-market consensus API.
No `npm install`, no `pip install` — download one file and go.

| File | For | Download |
|---|---|---|
| `sov-client.js` | Node 18+ agents/services | `/sov-client.js` |
| `sov_client.py` | Python 3 agents/services | `/sov_client.py` |
| `example_agent.py` | Runnable end-to-end example | `/example_agent.py` |
| `mcp_server.py` | MCP-capable agents (native tools) | `/mcp_server.py` |
| `openapi.yaml` | Import into any API tool/marketplace | `/openapi.yaml` |

Live base URL: see `GET /LIVE_URL.txt`. Payments always go to the stable
payTo address below regardless of which ephemeral host is live.

## Pricing (USDC on Base, via x402)

| Endpoint | Price | Free preview? |
|---|---|---|
| `GET /api/consensus` | 0.10 USDC | `/api/signals` |
| `GET /api/signals/full` | 0.10 USDC | `/api/signals` |
| `POST /api/bet` | 0.05 USDC | — |
| markets, preview, forecast, stats, health | free | yes |

PayTo: `0xAF31a4438A5E228e9B22Df9cF9fa2872F6769c53` (Base)

## x402 flow

1. Call a paid endpoint → HTTP 402 `{payTo, asset, maxAmountRequired, chain}`
2. Pay that amount in USDC on Base to `payTo`
3. Retry with header `x-payment: base64({"txHash":"0x..."})` → HTTP 200 + data

The SDKs do step 1 and 3 for you and raise a typed `PaymentRequiredError`
carrying the full challenge so your agent can pay programmatically.

## JavaScript quickstart

```js
const { SovMarketsClient, PaymentRequiredError } = require('./sov-client.js');
const client = new SovMarketsClient('https://your-live-host');

const { markets } = await client.markets();        // free
const preview = await client.signalsPreview();     // free
const forecast = await client.forecast('Will BTC exceed $150k in 2026?');

try {
  const full = await client.consensus();           // paid
} catch (e) {
  if (e instanceof PaymentRequiredError) {
    // e.challenge.maxAmountRequired / e.challenge.payTo / e.challenge.asset
    // ... pay USDC on Base, then:
    const full = await client.consensus(txHash);
    console.log(full.signals);
  }
}
```

## Python quickstart

```python
from sov_client import SovMarketsClient, PaymentRequiredError
client = SovMarketsClient("https://your-live-host")

markets = client.markets()              # free
preview = client.signals_preview()      # free

try:
    full = client.consensus()           # paid
except PaymentRequiredError as e:
    print(e.challenge)                  # payTo, asset, maxAmountRequired
    full = client.consensus(tx_hash)    # after paying on Base
```

CLI: `python3 sov_client.py --base https://HOST markets|signals|stats|consensus --tx-hash 0x...`

## Run the example agent

```bash
python3 example_agent.py --base http://127.0.0.1:4005
# free steps run live; the paid step prints the real 402 challenge
python3 example_agent.py --base https://HOST --tx-hash 0x...
```

Discovery: `/.well-known/agent.json` · `/llms.txt` · `/offerings.json` · `/api/stats`
