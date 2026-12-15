/**
 * Sovereign Alpha Signals — JS client (zero dependencies, Node >=18 / browser fetch).
 * Paid flow: call -> 402 {payTo, asset, maxAmountRequired} -> pay USDC on Base ->
 * retry with header x-payment: base64({"txHash":"0x..."})
 */
export class SovereignClient {
  constructor(baseUrl, opts = {}) {
    this.base = (baseUrl || "http://127.0.0.1:4005").replace(/\/$/, "");
    // opts.txHashProvider: async (challenge) => "0x..." | null
    // opts.txHash: static hash if you already paid
    this.txHashProvider = opts.txHashProvider || null;
    this.txHash = opts.txHash || null;
  }
  async _req(method, path, body, extraHeaders = {}) {
    const res = await fetch(this.base + path, {
      method,
      headers: { "content-type": "application/json", ...extraHeaders },
      body: body ? JSON.stringify(body) : undefined,
    });
    const text = await res.text();
    let json; try { json = JSON.parse(text); } catch { json = { raw: text }; }
    return { status: res.status, ok: res.ok, json, headers: res.headers };
  }
  async _paid(method, path, body) {
    let hash = this.txHash;
    let r = await this._req(method, path, body, hash ? { "x-payment": Buffer.from(JSON.stringify({ txHash: hash })).toString("base64") } : {});
    if (r.status === 402) {
      const ch = r.json;
      if (!this.txHashProvider) {
        const e = new Error(`Payment required: ${ch.amount_usdc || ch.maxAmountRequired} to ${ch.payTo} on Base. Pay, then pass txHash to client.`);
        e.status = 402; e.challenge = ch; throw e;
      }
      hash = await this.txHashProvider(ch);
      if (!hash) throw new Error("txHashProvider returned no hash");
      r = await this._req(method, path, body, { "x-payment": Buffer.from(JSON.stringify({ txHash: hash })).toString("base64") });
    }
    if (r.status >= 400) { const e = new Error(`HTTP ${r.status}: ${JSON.stringify(r.json)}`); e.status = r.status; e.body = r.json; throw e; }
    return r.json;
  }
  health()          { return this._req("GET", "/health").then(r => r.json); }
  status()          { return this._req("GET", "/status").then(r => r.json); }
  markets()         { return this._req("GET", "/api/markets").then(r => r.json); }
  previewSignals()  { return this._req("GET", "/api/signals").then(r => r.json); }
  leaderboard()     { return this._req("GET", "/api/leaderboard").then(r => r.json); }
  forecast(agent, marketId, probability) { return this._req("POST", "/api/forecast", { agent, marketId, probability }).then(r => r.json); }
  consensus(id)     { return this._paid("GET", `/api/consensus${id ? "/" + encodeURIComponent(id) : ""}`); }
  signalsFull()     { return this._paid("GET", "/api/signals/full"); }
  bet(body)         { return this._paid("POST", "/api/bet", body); }
  market(body)      { return this._paid("POST", "/api/market", body); }
}
export default SovereignClient;
