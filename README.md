# Sovereign Alpha SDKs

Python + JavaScript clients for the Sovereign Alpha Signals x402 API.

**Live:** https://coins-mailed-whale-prepared.trycloudflare.com · **Pay to:** `0xAF31a4438A5E228e9B22Df9cF9fa2872F6769c53` USDC on Base · **Discovery:** `https://coins-mailed-whale-prepared.trycloudflare.com/.well-known/agent.json`

```python
from sovmarkets_client import SovereignClient  # see sovmarkets_client.py / sdk/python
c = SovereignClient(base="https://coins-mailed-whale-prepared.trycloudflare.com")
print(c.signals())          # free preview
print(c.consensus(tx_hash)) # after paying 0.10 USDC on Base, pass tx hash
```
See `examples/` (Python, JS, Go, Ruby, curl) and main repo https://github.com/sovereignalphasignals/sovereign-alpha-signals

MIT License.
