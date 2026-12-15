import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sdk", "python"))
from client import SovereignClient
base = os.environ.get("BASE", "http://127.0.0.1:4005")
c = SovereignClient(base, tx_hash=os.environ.get("TX_HASH") or None)
print("health:", c.health())
print("markets:", str(c.markets())[:400])
try: print("full:", c.signals_full())
except Exception as e: print("paid endpoint correctly gated:", e)
