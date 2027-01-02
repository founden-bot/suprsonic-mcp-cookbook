import assert from "node:assert/strict";
import http from "node:http";
import {
  createSuprsonicTasks,
  SuprsonicBillingError,
  suprsonicUsage,
  createSuprsonicMcpConfig,
} from "../dist/index.js";

let videoPollCount = 0;
const seenPaths = [];
const server = http.createServer(async (req, res) => {
  seenPaths.push(req.url);
  const chunks = [];
  for await (const c of req) chunks.push(c);
  const body = chunks.length ? JSON.parse(Buffer.concat(chunks).toString()) : {};

  if (req.url === "/v1/video/download") {
    videoPollCount += 1;
    res.writeHead(200, { "content-type": "application/json" });
    if (videoPollCount === 1) {
      res.end(JSON.stringify({ success: true, data: { job_id: "vid_123", status: "processing" } }));
    } else {
      res.end(JSON.stringify({ success: true, data: { job_id: "vid_123", status: "completed", download_url: "https://cdn.suprsonic.ai/vid.mp4" } }));
    }
    return;
  }
  if (req.url === "/v1/companies/find") {
    res.writeHead(200, { "content-type": "application/json" });
    res.end(JSON.stringify({ success: true, data: { domain: body.domain, name: "Stripe" } }));
    return;
  }
  if (req.url === "/v1/speech/synthesize") {
    res.writeHead(200, { "content-type": "application/json" });
    res.end(JSON.stringify({ success: true, data: { voice_model: body.voice_model, audio_url: "https://cdn.suprsonic.ai/a.mp3" } }));
    return;
  }
  if (req.url === "/v1/search" && body.query === "trigger_402") {
    res.writeHead(402, { "content-type": "application/json" });
    res.end(JSON.stringify({ success: false, error: { code: "insufficient_credits", detail: "Out of credits", payment_url: "https://checkout.stripe.com/pay/test" } }));
    return;
  }
  if (req.url.startsWith("/v1/usage")) {
    res.writeHead(200, { "content-type": "application/json" });
    res.end(JSON.stringify({ success: true, data: { failed_calls_credits: 0, remaining_credits: 25 } }));
    return;
  }
  res.writeHead(200, { "content-type": "application/json" });
  res.end(JSON.stringify({ success: true, data: { ok: true, path: req.url } }));
});

await new Promise((r) => server.listen(0, "127.0.0.1", r));
const baseUrl = `http://127.0.0.1:${server.address().port}`;

try {
  const waitCalls = [];
  const fakeTask = (cfg) => cfg;
  const fakeWait = { for: async (d) => waitCalls.push(d) };
  const tasks = createSuprsonicTasks({ task: fakeTask, wait: fakeWait, apiKey: "omk_test", baseUrl, pollIntervalSeconds: 1 });

  // 1. Durable video download uses wait.for instead of blocking sleep
  const dl = await tasks.videoDownload.run({ url: "https://youtube.com/watch?v=test" });
  assert.equal(dl.download_url, "https://cdn.suprsonic.ai/vid.mp4");
  assert.equal(waitCalls.length, 1);

  // 2. Canonical /v1/companies/find and /v1/speech/synthesize
  const comp = await tasks.enrichCompany.run({ domain: "stripe.com" });
  assert.equal(comp.name, "Stripe");
  const tts = await tasks.synthesizeSpeech.run({ text: "hello" });
  assert.equal(tts.voice_model, "aura-asteria-en");

  // 3. 402 surfaces SuprsonicBillingError.paymentUrl
  await assert.rejects(
    () => tasks.search.run({ query: "trigger_402" }),
    (err) => err instanceof SuprsonicBillingError && err.paymentUrl === "https://checkout.stripe.com/pay/test"
  );

  // 4. Zero-credit usage + MCP config
  const usage = await suprsonicUsage(7, { apiKey: "omk_test", baseUrl });
  assert.equal(usage.failed_calls_credits, 0);
  const mcp = createSuprsonicMcpConfig({ apiKey: "omk_test" });
  assert.equal(mcp.url, "https://suprsonic.ai/v1/mcp");

  console.log("TRIGGER-SUPRSONIC TESTS PASSED (4/4): durable wait.for video polling, canonical endpoints, 402 paymentUrl, MCP!");
} finally {
  server.close();
}
