import http from "node:http";
import assert from "node:assert/strict";
import { createSuprsonicTools, createSuprsonicMcpServer, SuprsonicBillingError, suprsonicUsage } from "../dist/index.js";

const calls = [];
const server = http.createServer((req, res) => {
  let body = "";
  req.on("data", (c) => (body += c));
  req.on("end", () => {
    calls.push({ method: req.method, url: req.url, auth: req.headers.authorization, body: body ? JSON.parse(body) : null });
    res.setHeader("Content-Type", "application/json");
    if (req.url === "/v1/search") {
      res.end(JSON.stringify({ success: true, data: { organic_results: [{ url: "https://inngest.com" }] } }));
    } else if (req.url === "/v1/scrape") {
      res.statusCode = 402;
      res.end(JSON.stringify({ success: false, error: { detail: "Out of credits", payment_url: "https://suprsonic.ai/app/api?buy_pack=starter_500&sent_by=api_402" } }));
    } else if (req.url.startsWith("/v1/usage")) {
      res.end(JSON.stringify({ success: true, data: { totals: { failed_credits_charged: 0 } } }));
    } else {
      res.statusCode = 404;
      res.end(JSON.stringify({ success: false }));
    }
  });
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const baseUrl = `http://127.0.0.1:${server.address().port}`;

const tools = createSuprsonicTools({ apiKey: "omk_inngest_test", baseUrl });
assert.equal(tools.length, 8);

const stepRuns = [];
const fakeStep = { run: async (id, fn) => { stepRuns.push(id); return fn(); } };

const search = tools.find((t) => t.name === "suprsonic_search");
const res = await search.handler({ query: "inngest agentkit" }, { step: fakeStep });
assert.equal(res.organic_results[0].url, "https://inngest.com");
assert.equal(stepRuns.length, 1);
assert.equal(calls[0].auth, "Bearer omk_inngest_test");

const scrape = tools.find((t) => t.name === "suprsonic_scrape");
await assert.rejects(
  () => scrape.handler({ url: "https://example.com" }, { step: fakeStep }),
  (err) => err instanceof SuprsonicBillingError && err.status === 402 && err.paymentUrl?.includes("starter_500"),
);

const mcp = createSuprsonicMcpServer({ apiKey: "omk_inngest_test", baseUrl });
assert.equal(mcp.transport.type, "streamable-http");
assert.equal(mcp.transport.url, `${baseUrl}/v1/mcp`);

const usage = await suprsonicUsage(7, { apiKey: "omk_inngest_test", baseUrl });
assert.equal(usage.totals.failed_credits_charged, 0);

server.close();
console.log("INNGEST-AGENT-SUPRSONIC TESTS PASSED (4/4): durable step.run, 402 paymentUrl, Streamable HTTP MCP, zero-credit usage!");
