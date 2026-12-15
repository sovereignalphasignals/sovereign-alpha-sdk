#!/usr/bin/env python3
"""Buy the Sovereign Alpha Signals full feed in one step (x402 on Base).

Usage:
    BASE=https://your-host python3 buy_and_fetch.py

Flow: GET /api/consensus -> 402 challenge (payTo/asset/maxAmountRequired)
      -> send USDC on Base via the wallet in $WALLET_KEY (hex, no 0x)
      -> retry with x-payment: base64({"txHash": ...}) -> print JSON.

Requires: pip install web3 requests
If WALLET_KEY is unset, prints the exact challenge and exits — useful for
inspecting the offer before paying.
"""
import base64, json, os, sys
import requests

BASE = os.environ.get("BASE", "http://127.0.0.1:4005").rstrip("/")
ENDPOINT = "/api/consensus"
KEY = os.environ.get("WALLET_KEY", "")

def main():
    u = f"{BASE}{ENDPOINT}"
    r = requests.get(u, timeout=20)
    if r.status_code != 402:
        print(f"Unexpected status {r.status_code}: {r.text[:500]}"); return 1
    ch = r.json()
    print("402 challenge:", json.dumps(ch, indent=2))
    if not KEY:
        print("\nSet WALLET_KEY (Base wallet private key, hex without 0x) to pay automatically.\n"
              f"Or pay manually: send {ch.get('maxAmountRequired')} {ch.get('asset','USDC')} "
              f"to {ch.get('payTo')} on Base, then retry with header x-payment: base64({{\"txHash\":\"0x...\"}})")
        return 0
    # Pay on Base (USDC contract)
    from web3 import Web3
    w3 = Web3(Web3.HTTPProvider(os.environ.get("BASE_RPC", "https://mainnet.base.org")))
    acct = w3.eth.account.from_key(KEY if KEY.startswith("0x") else "0x" + KEY)
    USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
    amt = int(float(ch.get("maxAmountRequired", "0.10")) * 1e6)
    erc20 = w3.eth.contract(w3.to_checksum_address(USDC),
                            abi=[{"inputs":[{"name":"to","type":"address"},{"name":"amount","type":"uint256"}],
                                  "name":"transfer","outputs":[{"name":"","type":"bool"}], "type":"function"}])
    tx = erc20.functions.transfer(ch["payTo"], amt).build_transaction(
        {"from": acct.address, "nonce": w3.eth.get_transaction_count(acct.address),
         "gasPrice": w3.eth.gas_price, "chainId": 8453})
    tx["gas"] = 100000
    signed = acct.sign_transaction(tx)
    h = w3.eth.send_raw_transaction(signed.raw_transaction)
    print("Paid, tx:", h.hex())
    hdr = base64.b64encode(json.dumps({"txHash": h.hex()}).encode()).decode()
    r2 = requests.get(u, headers={"x-payment": hdr}, timeout=20)
    print("Status:", r2.status_code)
    print(r2.text[:4000])
    return 0 if r2.status_code == 200 else 1

if __name__ == "__main__":
    sys.exit(main())
