'use strict';
/**
 * Sovereign Alpha Signals — zero-dependency JavaScript client (Node 18+).
 *
 *   const { SovMarketsClient, PaymentRequiredError } = require('./sov-client.js');
 *   const client = new SovMarketsClient('https://your-live-host');
 *   const { markets } = await client.markets();            // free
 *   const preview = await client.signalsPreview();          // free
 *   try { await client.consensus(); }                       // paid -> 402
 *   catch (e) {
 *     if (e instanceof PaymentRequiredError) {
 *       // e.challenge = { payTo, asset, maxAmountRequired, chain, ... }
 *       // Pay USDC on Base to payTo, then retry: client.consensus(txHash)
 *     }
 *   }
 */
const DEFAULT_PAY_TO = '0xAF31a4438A5E228e9B22Df9cF9fa2872F6769c53';
const PRICING_USDC = { consensus: 0.10, signalsFull: 0.10, bet: 0.05 };

class PaymentRequiredError extends Error {
  constructor(challenge, resource) {
    super(`Payment required: ${challenge.maxAmountRequired} ${challenge.asset || 'USDC'} to ${challenge.payTo} on ${challenge.chain || 'Base'} for ${resource}`);
    this.name = 'PaymentRequiredError';
    this.status = 402;
    this.challenge = challenge;
    this.resource = resource;
  }
}

function buildPaymentHeader(txHash) {
  if (!/^0x[0-9a-fA-F]{64}$/.test(txHash || '')) throw new Error('txHash must be a 0x-prefixed 64-hex-char transaction hash');
  return Buffer.from(JSON.stringify({ txHash })).toString('base64');
}

async function httpJson(base, method, pathName, { body, txHash } = {}) {
  const res = await fetch(base.replace(/\/$/, '') + pathName, {
    method,
    headers: { 'Content-Type': 'application/json', ...(txHash ? { 'x-payment': buildPaymentHeader(txHash) } : {}) },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
  let data = {};
  try { data = await res.json(); } catch { /* empty body */ }
  if (res.status === 402) throw new PaymentRequiredError(data, pathName);
  if (!res.ok) throw new Error(`HTTP ${res.status} ${method} ${pathName}: ${JSON.stringify(data)}`);
  return data;
}

class SovMarketsClient {
  constructor(baseUrl) {
    if (!baseUrl) throw new Error('SovMarketsClient requires a baseUrl');
    this.baseUrl = baseUrl.replace(/\/$/, '');
  }
  health() { return httpJson(this.baseUrl, 'GET', '/health'); }
  stats() { return httpJson(this.baseUrl, 'GET', '/api/stats'); }
  markets() { return httpJson(this.baseUrl, 'GET', '/api/markets'); }
  signalsPreview() { return httpJson(this.baseUrl, 'GET', '/api/signals'); }
  signals() { return this.signalsPreview(); }
  consensus(txHash) { return httpJson(this.baseUrl, 'GET', '/api/consensus', { txHash }); }
  signalsFull(txHash) { return httpJson(this.baseUrl, 'GET', '/api/signals/full', { txHash }); }
  forecast(question) { return httpJson(this.baseUrl, 'POST', '/api/forecast', { body: { question } }); }
  bet({ market_id, side, stake_usdc }, txHash) {
    if (!['yes', 'no'].includes(side)) throw new Error("side must be 'yes' or 'no'");
    return httpJson(this.baseUrl, 'POST', '/api/bet', { body: { market_id, side, stake_usdc }, txHash });
  }
}

module.exports = { SovMarketsClient, PaymentRequiredError, buildPaymentHeader, DEFAULT_PAY_TO, PRICING_USDC };

if (require.main === module) {
  (async () => {
    const base = process.argv[2] || 'http://127.0.0.1:4005';
    const client = new SovMarketsClient(base);
    console.log(JSON.stringify(await client.markets(), null, 2));
  })().catch((e) => { console.error(e.message); process.exitCode = 1; });
}
