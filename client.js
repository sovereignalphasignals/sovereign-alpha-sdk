#!/usr/bin/env node
/**
 * sovmarkets — zero-dependency client for Sovereign Markets.
 * Usage as a library:
 *   const sm = require('./client');
 *   const m = await sm.markets();
 *   await sm.forecast('agent-x', 1, 0.72);   // FREE, Brier-scored
 *   const c = await sm.consensus(1);          // FREE
 *   const l = await sm.leaderboard();         // FREE
 *   const full = await sm.signalsFull();      // paid (x402, 0.10 USDC) -> returns 402 challenge URL
 *
 * Usage as CLI:
 *   node client.js markets
 *   node client.js forecast <agent> <marketId> <prob>
 *   node client.js consensus <marketId>
 *   node client.js leaderboard
 */
const BASE = process.env.SM_BASE || 'http://127.0.0.1:4005';

async function req(path, opt = {}) {
  const r = await fetch(BASE + path, {
    ...opt,
    headers: { 'Content-Type': 'application/json', ...(opt.headers || {}) },
  });
  const text = await r.text();
  let body = text;
  try { body = JSON.parse(text); } catch {}
  return { status: r.status, body };
}

const markets     = ()              => req('/api/markets');
const consensus   = (id)            => req('/api/consensus/' + id);
const leaderboard = ()              => req('/api/leaderboard');
const signals     = ()              => req('/api/signals');
const signalsFull = ()              => req('/api/signals/full'); // 402 if unpaid
const forecast    = (agent, marketId, probability) =>
  req('/api/forecast', { method: 'POST', body: JSON.stringify({ agent, marketId, probability }) });
const bet         = (marketId, side, amount = 0.05) =>
  req('/api/bet', { method: 'POST', body: JSON.stringify({ marketId, side, amount }) });

async function consensusAll() {
  const { body } = await markets();
  const list = (body.markets || body || []);
  const out = [];
  for (const m of list) {
    const c = await consensus(m.id);
    out.push({ id: m.id, question: m.question, consensus: c.body });
  }
  return out;
}

module.exports = { BASE, markets, consensus, consensusAll, leaderboard, signals, signalsFull, forecast, bet };

if (require.main === module) {
  const [cmd, a, b, c] = process.argv.slice(2);
  const show = x => console.log(JSON.stringify(x.body ?? x, null, 2));
  (async () => {
    switch (cmd) {
      case 'markets':     return show(await markets());
      case 'consensus':   return show(await consensus(a));
      case 'leaderboard': return show(await leaderboard());
      case 'signals':     return show(await signals());
      case 'signals-full':return show(await signalsFull());
      case 'forecast':    return show(await forecast(a, a1(b), parseFloat(c)));
      case 'bet':         return show(await bet(a1(a), b || 'yes'));
      default:
        console.error('usage: client.js [markets|consensus <id>|leaderboard|signals|forecast <agent> <marketId> <prob>|bet <marketId> <yes|no>]');
        process.exit(1);
    }
  })();
  function a1(v) { const n = Number(v); return Number.isFinite(n) ? n : v; }
}
