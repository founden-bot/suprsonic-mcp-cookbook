"use strict";

const PLUGIN_VERSION = "1.0.0";
const DEFAULT_BASE_URL = "https://suprsonic.ai";
const USER_AGENT = `suprsonic-obsidian/${PLUGIN_VERSION}`;
const DEVICE_GRANT_TYPE = "urn:ietf:params:oauth:grant-type:device_code";

const STARTER_PACK_URL = "https://suprsonic.ai/get-api-key?buy_pack=starter_500&sent_by=obsidian_402";
const PRO_TRIAL_URL = "https://suprsonic.ai/app/subscription?plan=pro&screen_hint=signup&sent_by=obsidian_402";

function normalizeBaseUrl(raw) {
  return String(raw || DEFAULT_BASE_URL).trim().replace(/\/+$/, "");
}

function extract402Links(payload) {
  const sources = [];
  if (payload && typeof payload === "object") {
    sources.push(payload);
    for (const k of ["detail", "error", "data"]) {
      if (payload[k] && typeof payload[k] === "object") sources.push(payload[k]);
    }
  }
  let packUrl = "";
  let planUrl = "";
  for (const src of sources) {
    if (!packUrl) {
      for (const f of ["pack_pay_link", "pack_pay_url", "buy_credits_url", "checkout_url", "payment_url"]) {
        if (typeof src[f] === "string" && src[f].startsWith("http")) {
          packUrl = src[f];
          break;
        }
      }
    }
    if (!planUrl) {
      for (const f of ["plan_pay_link", "plan_pay_url", "trial_url", "pro_trial_url"]) {
        if (typeof src[f] === "string" && src[f].startsWith("http")) {
          planUrl = src[f];
          break;
        }
      }
    }
  }
  return { packUrl: packUrl || STARTER_PACK_URL, planUrl: planUrl || PRO_TRIAL_URL };
}

function extractErrorMessage(status, payload) {
  if (payload && typeof payload === "object") {
    if (typeof payload.detail === "string" && payload.detail.trim()) return payload.detail.trim();
    if (payload.detail && typeof payload.detail === "object") {
      const m = payload.detail.detail || payload.detail.title || payload.detail.message;
      if (m) return String(m);
    }
    if (payload.error && typeof payload.error === "object") {
      const m = payload.error.detail || payload.error.title || payload.error.message;
      if (m) return String(m);
    }
    if (payload.title) return String(payload.title);
    if (payload.message) return String(payload.message);
  }
  return `Suprsonic API failed (HTTP ${status})`;
}

function sanitizeNoteTitle(raw, fallback = "Suprsonic Note") {
  const clean = String(raw || "")
    .replace(/[\\/:*?"<>|#^\[\]]+/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 90);
  return clean || fallback;
}

function buildClippedNoteMarkdown({ url, title, markdown, clippedAtIso }) {
  const safeTitle = String(title || url).replace(/"/g, "'");
  const dateStr = clippedAtIso || new Date().toISOString();
  return [
    "---",
    `title: "${safeTitle}"`,
    `source: "${url}"`,
    `clipped_at: "${dateStr}"`,
    "clipped_by: suprsonic",
    "---",
    "",
    `# ${title || url}`,
    "",
    String(markdown || "").trim(),
    "",
  ].join("\n");
}

function buildTranscriptMarkdown({ url, title, transcript, clippedAtIso }) {
  const safeTitle = String(title || "Video Transcript").replace(/"/g, "'");
  const dateStr = clippedAtIso || new Date().toISOString();
  return [
    "---",
    `title: "${safeTitle}"`,
    `source: "${url}"`,
    `transcribed_at: "${dateStr}"`,
    "transcribed_by: suprsonic",
    "---",
    "",
    `# ${title || "Video Transcript"}`,
    "",
    `Source: ${url}`,
    "",
    String(transcript || "").trim(),
    "",
  ].join("\n");
}

function buildSearchCitationsMarkdown(query, results) {
  const lines = [`## Google Search: ${query}`, ""];
  (results || []).forEach((hit, idx) => {
    const title = hit.title || hit.url || hit.link || `Result ${idx + 1}`;
    const link = hit.url || hit.link || "";
    const snippet = hit.snippet || hit.description || "";
    lines.push(`${idx + 1}. [${title}](${link})${snippet ? ` - ${snippet}` : ""}`);
  });
  lines.push("");
  return lines.join("\n");
}

async function parseJsonSafe(resp) {
  const text = await resp.text();
  if (!text.trim()) return {};
  try {
    const parsed = JSON.parse(text);
    return parsed && typeof parsed === "object" ? parsed : { detail: String(parsed) };
  } catch {
    return { detail: text.slice(0, 400) };
  }
}

async function callAgent({ capability, params, apiKey, baseUrl = DEFAULT_BASE_URL, fetchImpl = fetch }) {
  const resp = await fetchImpl(`${normalizeBaseUrl(baseUrl)}/v1/agent`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
      Accept: "application/json",
      "User-Agent": USER_AGENT,
    },
    body: JSON.stringify({ capability, params }),
  });
  const body = await parseJsonSafe(resp);
  if (!resp.ok || body.success === false) {
    const err = new Error(extractErrorMessage(resp.status, body));
    err.status = resp.status;
    err.payload = body;
    if (resp.status === 402) err.billingLinks = extract402Links(body);
    throw err;
  }
  return body;
}

async function getAccount({ apiKey, baseUrl = DEFAULT_BASE_URL, fetchImpl = fetch }) {
  const resp = await fetchImpl(`${normalizeBaseUrl(baseUrl)}/v1/account`, {
    method: "GET",
    headers: {
      Authorization: `Bearer ${apiKey}`,
      Accept: "application/json",
      "User-Agent": USER_AGENT,
    },
  });
  if (resp.status === 401 || resp.status === 403) return null;
  const body = await parseJsonSafe(resp);
  if (!resp.ok) {
    const err = new Error(extractErrorMessage(resp.status, body));
    err.status = resp.status;
    throw err;
  }
  return body.data && typeof body.data === "object" ? body.data : body;
}

async function startDeviceLogin({ baseUrl = DEFAULT_BASE_URL, fetchImpl = fetch } = {}) {
  const resp = await fetchImpl(`${normalizeBaseUrl(baseUrl)}/v1/oauth/device`, {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
      Accept: "application/json",
      "User-Agent": USER_AGENT,
    },
    body: new URLSearchParams({ client_id: "suprsonic-obsidian" }).toString(),
  });
  const body = await parseJsonSafe(resp);
  if (!resp.ok || !body.device_code) {
    throw new Error(body.error_description || extractErrorMessage(resp.status, body));
  }
  return body;
}

async function pollDeviceToken({
  tokenEndpoint,
  deviceCode,
  intervalSeconds = 5,
  expiresInSeconds = 600,
  isCancelled = () => false,
  sleepImpl = (ms) => new Promise((r) => setTimeout(r, ms)),
  fetchImpl = fetch,
}) {
  let intervalMs = Math.max(1, Number(intervalSeconds) || 5) * 1000;
  const deadline = Date.now() + Math.max(10, Number(expiresInSeconds) || 600) * 1000;
  while (Date.now() < deadline) {
    if (isCancelled()) return null;
    await sleepImpl(intervalMs);
    if (isCancelled()) return null;
    const resp = await fetchImpl(tokenEndpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
        Accept: "application/json",
        "User-Agent": USER_AGENT,
      },
      body: new URLSearchParams({ grant_type: DEVICE_GRANT_TYPE, device_code: deviceCode }).toString(),
    });
    const body = await parseJsonSafe(resp);
    if (body.access_token) return String(body.access_token);
    if (body.error === "slow_down") intervalMs += 5000;
    else if (body.error === "access_denied" || body.error === "expired_token" || body.error === "invalid_grant") {
      throw new Error(body.error_description || body.error);
    }
  }
  throw new Error("Browser sign-in timed out. Run Suprsonic: Sign In again.");
}

module.exports = {
  PLUGIN_VERSION,
  DEFAULT_BASE_URL,
  USER_AGENT,
  STARTER_PACK_URL,
  PRO_TRIAL_URL,
  normalizeBaseUrl,
  extract402Links,
  extractErrorMessage,
  sanitizeNoteTitle,
  buildClippedNoteMarkdown,
  buildTranscriptMarkdown,
  buildSearchCitationsMarkdown,
  callAgent,
  getAccount,
  startDeviceLogin,
  pollDeviceToken,
};
