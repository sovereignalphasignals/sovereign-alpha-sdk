#!/usr/bin/env bash
# Curl consumer for Sovereign Alpha Signals — x402 on Base. No dependencies.
# Free:  ./curl_consumer.sh [base-url]
# Paid:  TX_HASH=0x... ./curl_consumer.sh [base-url]
set -eu
BASE="${1:-http://127.0.0.1:4005}"
BASE="${BASE%/}"

echo "== free preview (no payment) =="
curl -fsS "$BASE/api/signals"
echo

if [ -z "${TX_HASH:-}" ]; then
  echo "TX_HASH not set: skipping paid call (free preview above is the integration test)."
  echo "Pay 0.10 USDC on Base to 0xAF31a4438A5E228e9B22Df9cF9fa2872F6769c53, then re-run: TX_HASH=0x... $0 $BASE"
  exit 0
fi

echo "== paid full feed =="
curl -fsS -H "x-payment: {\"txHash\":\"$TX_HASH\"}" "$BASE/api/signals/full"
echo
