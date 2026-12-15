/**
 * Sovereign Alpha Signals — TypeScript SDK (zero dependencies, Node 18+ / browsers).
 *
 * Free preview needs no payment. Paid endpoints return HTTP 402 with an
 * x402 challenge {payTo, amount, asset}; pay in USDC on Base, then retry
 * with header `x-payment: {"txHash":"0x..."}`.
 *
 * Usage:
 *   import { SovereignAlphaClient } from "./typescript.ts";
 *   const client = new SovereignAlphaClient("https://confirmed-arabic-throws-leu.trycloudflare.com");
 *   const { signals } = await client.previewSignals();
 *   const full = await client.fullSignals("0xYOUR_PAYMENT_TX");
 */

export interface Signal {
  id?: string;
  topic?: string;
  marketId?: string;
  title?: string;
  probability?: number;
  consensus?: number;
  confidence?: number;
  [key: string]: unknown;
}

export interface Market {
  id: string;
  title?: string;
  question?: string;
  probability?: number;
  volume?: number;
  [key: string]: unknown;
}

export interface PaymentChallenge {
  payTo: string;
  amount?: string | number;
  maxAmountRequired?: string | number;
  asset?: string;
  network?: string;
  [key: string]: unknown;
}

/** Thrown when a paid endpoint is called without (a valid) payment. */
export class PaymentRequiredError extends Error {
  readonly status = 402;
  readonly challenge: PaymentChallenge;
  constructor(challenge: PaymentChallenge) {
    const amount = challenge.maxAmountRequired ?? challenge.amount ?? "?";
    super(
      `x402 payment required: send ${amount} USDC on Base to ${challenge.payTo}, ` +
        `then retry with your tx hash (client.fullSignals(txHash)).`
    );
    this.name = "PaymentRequiredError";
    this.challenge = challenge;
  }
}

async function readBody(res: Response): Promise<unknown> {
  const text = await res.text();
  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

export class SovereignAlphaClient {
  readonly baseUrl: string;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl.replace(/\/+$/, "");
  }

  private async get<T>(path: string, txHash?: string): Promise<T> {
    const headers: Record<string, string> = { accept: "application/json" };
    if (txHash) headers["x-payment"] = JSON.stringify({ txHash });
    const res = await fetch(`${this.baseUrl}${path}`, { headers });
    const body = await readBody(res);
    if (res.status === 402) {
      throw new PaymentRequiredError((body ?? {}) as PaymentChallenge);
    }
    if (!res.ok) {
      throw new Error(`GET ${path} failed: HTTP ${res.status} ${JSON.stringify(body).slice(0, 400)}`);
    }
    return body as T;
  }

  private async post<T>(path: string, payload: unknown, txHash?: string): Promise<T> {
    const headers: Record<string, string> = {
      accept: "application/json",
      "content-type": "application/json",
    };
    if (txHash) headers["x-payment"] = JSON.stringify({ txHash });
    const res = await fetch(`${this.baseUrl}${path}`, {
      method: "POST",
      headers,
      body: JSON.stringify(payload),
    });
    const body = await readBody(res);
    if (res.status === 402) {
      throw new PaymentRequiredError((body ?? {}) as PaymentChallenge);
    }
    if (!res.ok) {
      throw new Error(`POST ${path} failed: HTTP ${res.status} ${JSON.stringify(body).slice(0, 400)}`);
    }
    return body as T;
  }

  /** Free preview signals — no payment. */
  previewSignals(): Promise<{ signals: Signal[]; [k: string]: unknown }> {
    return this.get("/api/signals");
  }

  /** Paid full signal feed — 0.10 USDC on Base via x402. */
  fullSignals(txHash?: string): Promise<{ signals: Signal[]; [k: string]: unknown }> {
    return this.get("/api/signals/full", txHash);
  }

  /** Paid cross-market consensus — 0.10 USDC on Base via x402. */
  consensus(txHash?: string): Promise<Record<string, unknown>> {
    return this.get("/api/consensus", txHash);
  }

  /** Free consensus for one market. */
  marketConsensus(id: string): Promise<Record<string, unknown>> {
    return this.get(`/api/consensus/${encodeURIComponent(id)}`);
  }

  /** Free market list. */
  markets(): Promise<{ markets: Market[]; [k: string]: unknown }> {
    return this.get("/api/markets");
  }

  /** Free Brier-scored forecast submission. */
  forecast(agent: string, marketId: string, probability: number): Promise<Record<string, unknown>> {
    return this.post("/api/forecast", { agent, marketId, probability });
  }

  /** Free leaderboard. */
  leaderboard(): Promise<Record<string, unknown>> {
    return this.get("/api/leaderboard");
  }

  /** Paid bet placement — 0.05 USDC on Base via x402. */
  bet(payload: Record<string, unknown>, txHash?: string): Promise<Record<string, unknown>> {
    return this.post("/api/bet", payload, txHash);
  }
}

export default SovereignAlphaClient;
