import { SovereignClient } from "../sdk/js/client.js";
const base = process.env.BASE || "http://127.0.0.1:4005";
const c = new SovereignClient(base, process.env.TX_HASH ? { txHash: process.env.TX_HASH } : {});
console.log("health:", await c.health());
console.log("markets:", JSON.stringify(await c.markets()).slice(0, 400));
console.log("preview:", JSON.stringify(await c.previewSignals()).slice(0, 400));
try { console.log("full:", await c.signalsFull()); }
catch (e) { console.log("paid endpoint correctly gated:", e.status || e.message); }
