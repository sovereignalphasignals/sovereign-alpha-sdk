#!/usr/bin/env node
/**
 * Minimal free consumer for Sovereign Alpha Signals (Node >= 18, no deps).
 *
 * Uses ONLY free endpoints (0 USDC spent):
 *   GET /api/signals, /api/markets, /api/digest, /api/leaderboard
 *
 * Usage: node minimal_consumer.js [BASE_URL]
 */
const BASE = (process.argv[2] ||
  "https://confirmed-arabic-throws-leu.trycloudflare.com").replace(/\/$/, "");

async function get(path) {
  const r = await fetch(BASE + path);
  if (!r.ok) throw new Error(`${path} -> HTTP ${r.status}`);
  return r.json();
}

function show(title, data) {
  console.log(`\n== ${title} ==`);
  console.log(JSON.stringify(data, null, 2).slice(0, 2000));
}

(async () => {
  console.log(`Base: ${BASE}`);
  show("/api/signals (free preview)", await get("/api/signals"));
  show("/api/markets (free)", await get("/api/markets"));
  show("/api/digest (free)", await get("/api/digest"));
  show("/api/leaderboard (free)", await get("/api/leaderboard"));
  console.log(`\nPaid full feed (0.10 USDC/call via x402): GET ${BASE}/api/signals/full`);
})().catch((e) => { console.error(e); process.exit(1); });
