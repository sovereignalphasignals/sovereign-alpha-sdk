# Sovereign Alpha SDKs — integrate in 2 minutes

Base URL: `https://confirmed-arabic-throws-leu.trycloudflare.com`
Full spec: [`../openapi.json`](../openapi.json) · Runnable examples: [`../examples/`](../examples/)

## 1. Free preview (no payment, no keys)

```python
from python_client import SovereignAlphaClient

client = SovereignAlphaClient("https://confirmed-arabic-throws-leu.trycloudflare.com")
print(client.preview_signals())   # free
print(client.markets())           # free
```

```ts
import { SovereignAlphaClient } from "./typescript.ts";

const client = new SovereignAlphaClient("https://confirmed-arabic-throws-leu.trycloudflare.com");
const { signals } = await client.previewSignals();  // free
```

## 2. Paid full feed (x402, USDC on Base)

1. Call the paid endpoint — you get HTTP 402:
   `{payTo: "0xAF31a4438A5E228e9B22Df9cF9fa2872F6769c53", maxAmountRequired: "0.10", asset: "USDC"}`
2. Send 0.10 USDC on Base to `payTo`. Keep the tx hash.
3. Retry with header `x-payment: {"txHash":"0x..."}` — payment is verified on-chain, then data is released.

```python
from python_client import SovereignAlphaClient, PaymentRequired

client = SovereignAlphaClient(BASE)
try:
    full = client.full_signals()
except PaymentRequired as e:
    print(e)  # exact amount + address to pay
    full = client.full_signals(tx_hash="0xYOUR_PAYMENT_TX")
```

## Pricing

| Endpoint | Price | Notes |
|---|---|---|
| `GET /api/signals` (preview) | free | no payment |
| `GET /api/markets`, `/api/leaderboard`, `POST /api/forecast` | free | Brier-scored |
| `GET /api/signals/full` | 0.10 USDC | full feed |
| `GET /api/consensus` | 0.10 USDC | cross-market consensus |
| `POST /api/bet` | 0.05 USDC | bet placement |

Other languages: [`examples/minimal_consumer.py`](../examples/minimal_consumer.py) ·
[`examples/minimal_consumer.js`](../examples/minimal_consumer.js) ·
[`examples/go_consumer.go`](../examples/go_consumer.go) ·
[`examples/ruby_consumer.rb`](../examples/ruby_consumer.rb) ·
[`examples/curl_consumer.sh`](../examples/curl_consumer.sh)
