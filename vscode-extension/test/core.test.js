"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const core = require("../src/core");

test("resolveApiKey prefers secretKey, then env, then disk key", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "suprsonic-vsc-"));
  try {
    const saved = core.saveDiskKey("omk_disk", { XDG_CONFIG_HOME: tmp }, tmp);
    assert.equal(fs.statSync(saved).mode & 0o777, 0o600);
    assert.equal(core.resolveApiKey({ env: { XDG_CONFIG_HOME: tmp }, homeDir: tmp }), "omk_disk");
    assert.equal(
      core.resolveApiKey({ env: { XDG_CONFIG_HOME: tmp, SUPRSONIC_API_KEY: "omk_env" }, homeDir: tmp }),
      "omk_env"
    );
    assert.equal(
      core.resolveApiKey({ secretKey: "omk_secret", env: { XDG_CONFIG_HOME: tmp, SUPRSONIC_API_KEY: "omk_env" }, homeDir: tmp }),
      "omk_secret"
    );
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});

test("extract402Links parses nested and flat 402 payloads with fallback", () => {
  const nested = core.extract402Links({
    detail: {
      pack_pay_link: "https://suprsonic.ai/pay/p1",
      plan_pay_link: "https://suprsonic.ai/pay/t1",
    },
  });
  assert.equal(nested.packUrl, "https://suprsonic.ai/pay/p1");
  assert.equal(nested.planUrl, "https://suprsonic.ai/pay/t1");

  const flat = core.extract402Links({ checkout_url: "https://suprsonic.ai/pay/p2" });
  assert.equal(flat.packUrl, "https://suprsonic.ai/pay/p2");
  assert.equal(flat.planUrl, core.PRO_TRIAL_URL);
});

test("mergeMcpJson merges cleanly without dropping existing servers", () => {
  const existing = JSON.stringify({ servers: { other: { type: "http", url: "https://other.example/mcp" } } });
  const merged = JSON.parse(core.mergeMcpJson(existing, { format: "vscode", profile: "all", apiKey: "omk_123" }));
  assert.equal(merged.servers.other.url, "https://other.example/mcp");
  assert.equal(merged.servers.suprsonic.url, "https://suprsonic.ai/v1/mcp");
  assert.equal(merged.servers.suprsonic.headers.Authorization, "Bearer omk_123");

  const cursor = JSON.parse(core.mergeMcpJson("", { format: "cursor", profile: "video", apiKey: "omk_v" }));
  assert.equal(cursor.mcpServers["suprsonic-video"].url, "https://suprsonic.ai/v1/mcp/video");
});

test("device login start and poll succeed on mocked fetch", async () => {
  let count = 0;
  const fakeFetch = async (url) => {
    count += 1;
    if (url.endsWith("/v1/oauth/device")) {
      return {
        ok: true,
        status: 200,
        text: async () =>
          JSON.stringify({
            device_code: "dc_1",
            user_code: "WXYZ-9999",
            verification_uri_complete: "https://suprsonic.ai/device?code=WXYZ-9999",
            token_endpoint: "https://suprsonic.ai/v1/oauth/token",
            interval: 1,
            expires_in: 30,
          }),
      };
    }
    if (count === 2) {
      return { ok: false, status: 400, text: async () => JSON.stringify({ error: "authorization_pending" }) };
    }
    return { ok: true, status: 200, text: async () => JSON.stringify({ access_token: "omk_device_ok" }) };
  };

  const started = await core.startDeviceLogin({ fetchImpl: fakeFetch });
  assert.equal(started.user_code, "WXYZ-9999");
  const token = await core.pollDeviceToken({
    tokenEndpoint: started.token_endpoint,
    deviceCode: started.device_code,
    intervalSeconds: 1,
    expiresInSeconds: 30,
    sleepImpl: async () => {},
    fetchImpl: fakeFetch,
  });
  assert.equal(token, "omk_device_ok");
});

test("callAgent attaches 402 billingLinks on HTTP 402", async () => {
  const fakeFetch = async () => ({
    ok: false,
    status: 402,
    text: async () =>
      JSON.stringify({
        detail: {
          title: "Out of credits",
          pack_pay_link: "https://suprsonic.ai/pay/pack",
          plan_pay_link: "https://suprsonic.ai/pay/trial",
        },
      }),
  });

  await assert.rejects(
    () => core.callAgent({ capability: "scrape", params: { url: "https://example.com" }, apiKey: "omk_1", fetchImpl: fakeFetch }),
    (err) => {
      assert.equal(err.status, 402);
      assert.equal(err.billingLinks.packUrl, "https://suprsonic.ai/pay/pack");
      assert.equal(err.billingLinks.planUrl, "https://suprsonic.ai/pay/trial");
      return true;
    }
  );
});

test("formatResultMarkdown formats scrape, search, and video-info cleanly", () => {
  const scrapeMd = core.formatResultMarkdown("scrape", { data: { markdown: "# Docs\nBody" } }, "https://example.com");
  assert.match(scrapeMd, /# Docs/);

  const txMd = core.formatResultMarkdown("video-info", { data: { title: "Demo Video", captions: { text: "00:00 Hello" } } }, "https://youtu.be/abc");
  assert.match(txMd, /# Demo Video/);
  assert.match(txMd, /00:00 Hello/);

  const serpMd = core.formatResultMarkdown("search", { data: { results: [{ title: "Suprsonic", url: "https://suprsonic.ai", snippet: "API" }] } }, "suprsonic");
  assert.match(serpMd, /1\. \*\*Suprsonic\*\*/);
});
