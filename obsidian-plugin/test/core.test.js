"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const core = require("../src/core");

test("sanitizeNoteTitle strips vault-unsafe characters", () => {
  assert.equal(core.sanitizeNoteTitle('Hello: World / Test? [2026]*'), "Hello World Test 2026");
  assert.equal(core.sanitizeNoteTitle("   ", "Fallback"), "Fallback");
});

test("buildClippedNoteMarkdown emits valid YAML frontmatter and body", () => {
  const md = core.buildClippedNoteMarkdown({
    url: "https://example.com/post",
    title: 'My "Great" Post',
    markdown: "# Body\nHello",
    clippedAtIso: "2026-12-26T10:00:00Z",
  });
  assert.match(md, /^---\ntitle: "My 'Great' Post"/);
  assert.match(md, /source: "https:\/\/example\.com\/post"/);
  assert.match(md, /clipped_by: suprsonic/);
  assert.match(md, /# Body/);
});

test("buildTranscriptMarkdown and buildSearchCitationsMarkdown format cleanly", () => {
  const tx = core.buildTranscriptMarkdown({
    url: "https://youtu.be/abc",
    title: "Demo",
    transcript: "00:00 Intro",
    clippedAtIso: "2026-12-26T10:00:00Z",
  });
  assert.match(tx, /transcribed_by: suprsonic/);
  assert.match(tx, /00:00 Intro/);

  const serp = core.buildSearchCitationsMarkdown("mcp servers", [{ title: "Suprsonic", url: "https://suprsonic.ai", snippet: "API" }]);
  assert.match(serp, /1\. \[Suprsonic\]\(https:\/\/suprsonic\.ai\) - API/);
});

test("extract402Links handles nested and fallback URLs", () => {
  const nested = core.extract402Links({
    detail: { pack_pay_link: "https://suprsonic.ai/p", plan_pay_link: "https://suprsonic.ai/t" },
  });
  assert.equal(nested.packUrl, "https://suprsonic.ai/p");
  assert.equal(nested.planUrl, "https://suprsonic.ai/t");

  const fb = core.extract402Links({});
  assert.equal(fb.packUrl, core.STARTER_PACK_URL);
  assert.equal(fb.planUrl, core.PRO_TRIAL_URL);
});

test("callAgent attaches billingLinks on HTTP 402", async () => {
  const fakeFetch = async () => ({
    ok: false,
    status: 402,
    text: async () => JSON.stringify({ detail: { title: "No credits", pack_pay_link: "https://suprsonic.ai/p1" } }),
  });
  await assert.rejects(
    () => core.callAgent({ capability: "scrape", params: { url: "https://example.com" }, apiKey: "omk_x", fetchImpl: fakeFetch }),
    (err) => err.status === 402 && err.billingLinks.packUrl === "https://suprsonic.ai/p1"
  );
});

test("device login start and poll return access_token", async () => {
  let n = 0;
  const fakeFetch = async (url) => {
    n += 1;
    if (url.endsWith("/v1/oauth/device")) {
      return {
        ok: true,
        status: 200,
        text: async () => JSON.stringify({ device_code: "dc1", user_code: "OBS-1", token_endpoint: "https://suprsonic.ai/v1/oauth/token", interval: 1, expires_in: 30 }),
      };
    }
    return { ok: true, status: 200, text: async () => JSON.stringify({ access_token: "omk_obs_ok" }) };
  };
  const started = await core.startDeviceLogin({ fetchImpl: fakeFetch });
  const key = await core.pollDeviceToken({
    tokenEndpoint: started.token_endpoint,
    deviceCode: started.device_code,
    intervalSeconds: 1,
    expiresInSeconds: 30,
    sleepImpl: async () => {},
    fetchImpl: fakeFetch,
  });
  assert.equal(key, "omk_obs_ok");
});
