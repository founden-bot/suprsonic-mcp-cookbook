"use strict";

const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");

const EXTENSION_VERSION = "1.0.0";
const DEFAULT_BASE_URL = "https://suprsonic.ai";
const USER_AGENT = `suprsonic-vscode/${EXTENSION_VERSION}`;
const DEVICE_GRANT_TYPE = "urn:ietf:params:oauth:grant-type:device_code";

const STARTER_PACK_URL = "https://suprsonic.ai/get-api-key?buy_pack=starter_500&sent_by=vscode_402";
const PRO_TRIAL_URL = "https://suprsonic.ai/app/subscription?plan=pro&screen_hint=signup&sent_by=vscode_402";

const MCP_PROFILES = {
  all: { label: "Suprsonic MCP (All 28 Tools)", path: "/v1/mcp" },
  video: { label: "Suprsonic Video MCP", path: "/v1/mcp/video" },
  web: { label: "Suprsonic Web Search & Scrape MCP", path: "/v1/mcp/web/connect" },
  enrich: { label: "Suprsonic B2B Enrich & Verify MCP", path: "/v1/mcp/enrich/connect" },
  voice: { label: "Suprsonic Voice TTS & STT MCP", path: "/v1/mcp/voice/connect" },
};

function normalizeBaseUrl(raw) {
  return String(raw || DEFAULT_BASE_URL).trim().replace(/\/+$/, "");
}

function mcpUrlForProfile(profile, baseUrl) {
  const entry = MCP_PROFILES[profile] || MCP_PROFILES.all;
  return `${normalizeBaseUrl(baseUrl)}${entry.path}`;
}

function keyFilePath(env = process.env, homeDir = os.homedir()) {
  const xdg = env.XDG_CONFIG_HOME && env.XDG_CONFIG_HOME.trim();
  const root = xdg || path.join(homeDir, ".config");
  return path.join(root, "suprsonic", "key");
}

function readDiskKey(env = process.env, homeDir = os.homedir()) {
  try {
    return fs.readFileSync(keyFilePath(env, homeDir), "utf8").trim();
  } catch {
    return "";
  }
}

function saveDiskKey(key, env = process.env, homeDir = os.homedir()) {
  const file = keyFilePath(env, homeDir);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const tmp = `${file}.${process.pid}`;
  fs.writeFileSync(tmp, `${String(key).trim()}\n`, { mode: 0o600 });
  fs.renameSync(tmp, file);
  return file;
}

function resolveApiKey({ secretKey = "", env = process.env, homeDir = os.homedir() } = {}) {
  const fromSecret = String(secretKey || "").trim();
  if (fromSecret) return fromSecret;
  const fromEnv = String(env.SUPRSONIC_API_KEY || "").trim();
  if (fromEnv) return fromEnv;
  return readDiskKey(env, homeDir);
}

function extract402Links(payload) {
  const sources = [];
  if (payload && typeof payload === "object") {
    sources.push(payload);
    for (const k of ["detail", "error", "data"]) {
      if (payload[k] && typeof payload[k] === "object") {
        sources.push(payload[k]);
      }
    }
  }
  let packUrl = "";
  let planUrl = "";
  for (const src of sources) {
    if (!packUrl) {
      for (const field of ["pack_pay_link", "pack_pay_url", "buy_credits_url", "checkout_url", "payment_url"]) {
        if (typeof src[field] === "string" && src[field].startsWith("http")) {
          packUrl = src[field];
          break;
        }
      }
    }
    if (!planUrl) {
      for (const field of ["plan_pay_link", "plan_pay_url", "trial_url", "pro_trial_url"]) {
        if (typeof src[field] === "string" && src[field].startsWith("http")) {
          planUrl = src[field];
          break;
        }
      }
    }
  }
  return {
    packUrl: packUrl || STARTER_PACK_URL,
    planUrl: planUrl || PRO_TRIAL_URL,
  };
}

function extractErrorMessage(status, payload) {
  if (payload && typeof payload === "object") {
    if (typeof payload.detail === "string" && payload.detail.trim()) return payload.detail.trim();
    if (payload.detail && typeof payload.detail === "object") {
      const d = payload.detail.detail || payload.detail.title || payload.detail.message;
      if (d) return String(d);
    }
    if (payload.error && typeof payload.error === "object") {
      const e = payload.error.detail || payload.error.title || payload.error.message;
      if (e) return String(e);
    }
    if (payload.title) return String(payload.title);
    if (payload.message) return String(payload.message);
  }
  return `Suprsonic request failed (HTTP ${status})`;
}

async function parseJsonSafe(response) {
  const text = await response.text();
  if (!text.trim()) return {};
  try {
    const parsed = JSON.parse(text);
    return parsed && typeof parsed === "object" ? parsed : { detail: String(parsed) };
  } catch {
    return { detail: text.slice(0, 400) };
  }
}

async function startDeviceLogin({ baseUrl = DEFAULT_BASE_URL, clientId = "suprsonic-vscode", fetchImpl = fetch } = {}) {
  const url = `${normalizeBaseUrl(baseUrl)}/v1/oauth/device`;
  const resp = await fetchImpl(url, {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
      Accept: "application/json",
      "User-Agent": USER_AGENT,
    },
    body: new URLSearchParams({ client_id: clientId }).toString(),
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
      body: new URLSearchParams({
        grant_type: DEVICE_GRANT_TYPE,
        device_code: deviceCode,
      }).toString(),
    });
    const body = await parseJsonSafe(resp);
    if (body.access_token) return String(body.access_token);
    if (body.error === "slow_down") {
      intervalMs += 5000;
    } else if (body.error === "access_denied" || body.error === "expired_token" || body.error === "invalid_grant") {
      throw new Error(body.error_description || body.error);
    }
  }
  throw new Error("Sign-in timed out before approval. Run Suprsonic: Sign In again.");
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
  const body = await parseJsonSafe(resp);
  if (resp.status === 401 || resp.status === 403) return null;
  if (!resp.ok) {
    const err = new Error(extractErrorMessage(resp.status, body));
    err.status = resp.status;
    err.payload = body;
    throw err;
  }
  return body.data && typeof body.data === "object" ? body.data : body;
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
    if (resp.status === 402) {
      err.billingLinks = extract402Links(body);
    }
    throw err;
  }
  return body;
}

function mergeMcpJson(existingText, { format = "vscode", profile = "all", baseUrl = DEFAULT_BASE_URL, apiKey = "" }) {
  let doc = {};
  if (existingText && existingText.trim()) {
    try {
      const parsed = JSON.parse(existingText);
      if (parsed && typeof parsed === "object") doc = parsed;
    } catch {
      doc = {};
    }
  }
  const url = mcpUrlForProfile(profile, baseUrl);
  const serverName = profile === "all" ? "suprsonic" : `suprsonic-${profile}`;
  const authHeader = `Bearer ${apiKey || "${env:SUPRSONIC_API_KEY}"}`;

  if (format === "vscode") {
    const servers = doc.servers && typeof doc.servers === "object" ? doc.servers : {};
    servers[serverName] = {
      type: "http",
      url,
      headers: { Authorization: authHeader },
    };
    doc.servers = servers;
  } else {
    const mcpServers = doc.mcpServers && typeof doc.mcpServers === "object" ? doc.mcpServers : {};
    mcpServers[serverName] = {
      url,
      headers: { Authorization: authHeader },
    };
    doc.mcpServers = mcpServers;
  }
  return `${JSON.stringify(doc, null, 2)}\n`;
}

function formatResultMarkdown(capability, result, label) {
  const data = result && typeof result.data === "object" && result.data !== null ? result.data : result;
  if (capability === "scrape") {
    const md = data.markdown || data.content || data.html;
    if (typeof md === "string" && md.trim()) {
      return `<!-- Scraped via Suprsonic: ${label} -->\n\n${md}\n`;
    }
  }
  if (capability === "video-info") {
    const title = data.title || label;
    const raw =
      typeof data.captions === "string"
        ? data.captions
        : data.captions && typeof data.captions === "object"
          ? data.captions.text || data.captions.transcript || ""
          : data.transcript || "";
    if (raw && String(raw).trim()) {
      return `# ${title}\n\nSource: ${label}\n\n${String(raw).trim()}\n`;
    }
  }
  if (capability === "search") {
    const items = Array.isArray(data.results) ? data.results : Array.isArray(data.organic_results) ? data.organic_results : [];
    if (items.length > 0) {
      const lines = [`# Google Search: ${label}`, ""];
      items.forEach((item, idx) => {
        lines.push(`${idx + 1}. **${item.title || "(untitled)"}**`);
        if (item.url || item.link) lines.push(`   ${item.url || item.link}`);
        if (item.snippet || item.description) lines.push(`   ${item.snippet || item.description}`);
        lines.push("");
      });
      return lines.join("\n");
    }
  }
  return `# Suprsonic ${capability}: ${label}\n\n\`\`\`json\n${JSON.stringify(data, null, 2)}\n\`\`\`\n`;
}

module.exports = {
  EXTENSION_VERSION,
  DEFAULT_BASE_URL,
  USER_AGENT,
  STARTER_PACK_URL,
  PRO_TRIAL_URL,
  MCP_PROFILES,
  normalizeBaseUrl,
  mcpUrlForProfile,
  keyFilePath,
  readDiskKey,
  saveDiskKey,
  resolveApiKey,
  extract402Links,
  extractErrorMessage,
  startDeviceLogin,
  pollDeviceToken,
  getAccount,
  callAgent,
  mergeMcpJson,
  formatResultMarkdown,
};
