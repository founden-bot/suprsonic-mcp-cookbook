// End-to-end local HTTP test + optional 0-credit live validation for Suprsonic (Node 20+).
import assert from "node:assert/strict";
import { Suprsonic } from "suprsonic";
import { SIMULATED_API_KEY, startVideoTestServer } from "suprsonic/testing";

const VIDEO_URL = process.env.VIDEO_URL || "https://www.youtube.com/watch?v=jNQXAC9IVRw";

async function runLocalHttpTests() {
  // 1. Happy path: start -> poll -> single simulated credit charge -> unauthenticated MP4 fetch
  const doneServer = await startVideoTestServer("done");
  try {
    const api = new Suprsonic(SIMULATED_API_KEY, doneServer.baseUrl);
    const res = await api.videoDownload("https://source.invalid/demo", { background: true, wait: true, pollIntervalMs: 0 });
    assert.equal(res.success, true);
    assert.equal(res.credits_used, 3);
    const fileResp = await fetch(String(res.data?.download_url));
    const bytes = Buffer.from(await fileResp.arrayBuffer());
    assert.equal(fileResp.status, 200);
    assert.equal(bytes.subarray(4, 8).toString("ascii"), "ftyp");
  } finally {
    await doneServer.close();
  }

  // 2. Private source refusal (HTTP 422, 0 credits)
  const privServer = await startVideoTestServer("video_private");
  try {
    const api = new Suprsonic(SIMULATED_API_KEY, privServer.baseUrl);
    const res = await api.videoDownload("https://source.invalid/demo", { background: true, wait: true, pollIntervalMs: 0 });
    assert.equal(res.success, false);
    assert.equal(res.error?.status, 422);
    assert.equal(res.error?.code, "video_private");
    assert.equal(res.credits_used, 0);
  } finally {
    await privServer.close();
  }

  // 3. Out of credits refusal (HTTP 402, 0 credits)
  const creditsServer = await startVideoTestServer("insufficient_credits");
  try {
    const api = new Suprsonic(SIMULATED_API_KEY, creditsServer.baseUrl);
    const res = await api.videoDownload("https://source.invalid/demo", { background: true, wait: true, pollIntervalMs: 0 });
    assert.equal(res.success, false);
    assert.equal(res.error?.status, 402);
    assert.equal(res.credits_used, 0);
  } finally {
    await creditsServer.close();
  }

  console.log("Local loopback HTTP tests passed (done, video_private 422, insufficient_credits 402). 0 credits spent.");
}

async function runLiveValidationIfKeyPresent() {
  if (!process.env.SUPRSONIC_API_KEY) {
    console.log("Skipping live /v1/agent/validate check (set SUPRSONIC_API_KEY to run for 0 credits).");
    return;
  }
  const api = new Suprsonic(process.env.SUPRSONIC_API_KEY, undefined, { maxCredits: 3, maxCostUsd: 0 });
  const typo = await api.validate("video-download", { url: VIDEO_URL, backgrond: true });
  assert.equal(typo.success, false);
  assert.equal(typo.credits_used, 0);

  const ok = await api.validate("video-download", { url: VIDEO_URL, background: true }, { raiseOnError: true });
  assert.equal(ok.credits_used, 0);
  assert.equal(ok.data?.validated, true);
  assert.equal(ok.data?.executed, false);
  console.log(`Live /v1/agent/validate passed (0 credits). Status: ${ok.data?.funding?.status}`);
}

await runLocalHttpTests();
await runLiveValidationIfKeyPresent();
