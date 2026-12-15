// Sovereign Alpha — example webhook receiver (zero dependencies, Node http).
// Run:  WEBHOOK_SECRET=<your-secret> node examples/webhook_receiver.js
// Then subscribe with url http://<your-host>:4007/hook and the same secret.
// Every delivery carries header x-sov-signature: sha256=<hmac hex of raw body>.
// We verify with a timing-safe compare before trusting the payload.

const http = require('http');
const crypto = require('crypto');

const PORT = process.env.PORT || 4007;
const SECRET = process.env.WEBHOOK_SECRET || 'test-secret';

function verify(rawBody, signatureHeader) {
  if (!signatureHeader || !signatureHeader.startsWith('sha256=')) return false;
  const expected = 'sha256=' + crypto.createHmac('sha256', SECRET).update(rawBody).digest('hex');
  const a = Buffer.from(expected);
  const b = Buffer.from(signatureHeader);
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

const server = http.createServer((req, res) => {
  if (req.method === 'GET' && req.url === '/health') {
    res.writeHead(200, { 'Content-Type': 'application/json' });
    return res.end(JSON.stringify({ ok: true, service: 'sov-webhook-receiver-example' }));
  }
  if (req.method === 'POST' && req.url === '/hook') {
    const chunks = [];
    req.on('data', c => chunks.push(c));
    req.on('end', () => {
      const raw = Buffer.concat(chunks);
      if (!verify(raw, req.headers['x-sov-signature'])) {
        res.writeHead(401, { 'Content-Type': 'application/json' });
        return res.end(JSON.stringify({ ok: false, error: 'bad signature' }));
      }
      let payload;
      try { payload = JSON.parse(raw.toString('utf8')); }
      catch { res.writeHead(400); return res.end(JSON.stringify({ ok: false, error: 'bad json' })); }

      const event = req.headers['x-sov-event'] || payload.event;
      console.log(`[${new Date().toISOString()}] verified webhook event=${event}`);
      for (const s of payload.signals || []) {
        console.log(`  SIGNAL ${s.marketId} edge=${s.edge} action=${s.recommendedAction} — ${s.question}`);
      }
      for (const d of payload.divergence || []) {
        console.log(`  DIVERGENCE ${d.marketId} gap=${d.gap} (${d.signal}) consensus=${d.consensus} implied=${d.implied}`);
      }
      // TODO: your action here — trade, alert your users, write to a DB...
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ ok: true, received: event }));
    });
    return;
  }
  res.writeHead(404, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify({ error: 'not found' }));
});

server.listen(PORT, () => {
  console.log(`Sovereign Alpha example webhook receiver on :${PORT} (POST /hook, GET /health)`);
});
