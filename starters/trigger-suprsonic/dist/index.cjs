const DEFAULT_BASE_URL = "https://suprsonic.ai";
const DEFAULT_TOPUP_URL = "https://suprsonic.ai/app/api?utm_source=triggerdev";

class SuprsonicError extends Error {
  constructor(message, { status = 0, code = "error", body = null, creditsUsed = 0 } = {}) {
    super(message);
    this.name = "SuprsonicError";
    this.status = status;
    this.code = code;
    this.body = body;
    this.creditsUsed = creditsUsed;
  }
}

class SuprsonicBillingError extends SuprsonicError {
  constructor(message, { status = 402, code = "insufficient_credits", body = null, paymentUrl = DEFAULT_TOPUP_URL } = {}) {
    super(message, { status, code, body, creditsUsed: 0 });
    this.name = "SuprsonicBillingError";
    this.paymentUrl = paymentUrl || DEFAULT_TOPUP_URL;
  }
}

function resolveConfig(options = {}) {
  const apiKey = (options.apiKey || process.env.SUPRSONIC_API_KEY || "").trim();
  if (!apiKey) {
    throw new SuprsonicError(
      "Missing SUPRSONIC_API_KEY. Create a free key (25 free credits, no card) at https://suprsonic.ai/get-api-key?utm_source=triggerdev",
      { status: 401, code: "missing_api_key" }
    );
  }
  const baseUrl = (options.baseUrl || process.env.SUPRSONIC_BASE_URL || DEFAULT_BASE_URL).replace(/\/+$/, "");
  const fetchImpl = options.fetch || globalThis.fetch;
  if (typeof fetchImpl !== "function") {
    throw new SuprsonicError("Global fetch is unavailable; pass options.fetch or use Node 18+.", { code: "no_fetch" });
  }
  return { apiKey, baseUrl, fetchImpl, timeoutMs: options.timeoutMs ?? 60_000 };
}

async function callSuprsonic(path, body, options = {}) {
  const { apiKey, baseUrl, fetchImpl, timeoutMs } = resolveConfig(options);
  const method = options.method || (body === undefined ? "GET" : "POST");
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetchImpl(`${baseUrl}${path}`, {
      method,
      headers: {
        Authorization: `Bearer ${apiKey}`,
        "Content-Type": "application/json",
        "User-Agent": "trigger-suprsonic/0.1.0",
      },
      body: method === "GET" ? undefined : JSON.stringify(body ?? {}),
      signal: controller.signal,
    });
    const text = await res.text();
    let json = null;
    try {
      json = text ? JSON.parse(text) : {};
    } catch {
      json = { raw: text };
    }
    if (res.status === 402 || json?.error?.code === "insufficient_credits") {
      const paymentUrl = json?.error?.payment_url || json?.payment_url || DEFAULT_TOPUP_URL;
      throw new SuprsonicBillingError(
        `${json?.error?.detail || json?.error?.message || "Insufficient Suprsonic credits."} Top up here: ${paymentUrl}`,
        { status: 402, body: json, paymentUrl }
      );
    }
    if (!res.ok || json?.success === false) {
      throw new SuprsonicError(
        json?.error?.detail || json?.error?.message || `Suprsonic HTTP ${res.status}`,
        { status: res.status, code: json?.error?.code || `http_${res.status}`, body: json, creditsUsed: Number(json?.credits_used ?? 0) }
      );
    }
    return json?.data !== undefined ? json.data : json;
  } finally {
    clearTimeout(timer);
  }
}

async function runVideoDownloadDurable(payload, options = {}) {
  const maxPolls = options.maxPolls ?? 30;
  const pollIntervalSeconds = options.pollIntervalSeconds ?? 3;
  const waitFor = options.waitFor;
  const initialBody = {
    url: payload.url,
    format: payload.format ?? "mp4",
    ...(payload.quality ? { quality: payload.quality } : {}),
  };
  let data = await callSuprsonic("/v1/video/download", initialBody, options);
  let polls = 0;
  while (data?.job_id && !data?.download_url && data?.status !== "failed" && polls < maxPolls) {
    polls += 1;
    if (typeof waitFor === "function") {
      await waitFor({ seconds: pollIntervalSeconds });
    } else {
      await new Promise((r) => setTimeout(r, pollIntervalSeconds * 1000));
    }
    data = await callSuprsonic("/v1/video/download", { job_id: data.job_id }, options);
  }
  return data;
}

/**
 * Create durable Trigger.dev v4 tasks backed by one Suprsonic pay-on-success API key.
 * Pass Trigger.dev's `task` and optional `wait` from `@trigger.dev/sdk` so async video downloads
 * checkpoint and pause with zero compute billing while polling.
 */
function createSuprsonicTasks({ task, wait, ...clientOptions } = {}) {
  if (typeof task !== "function") {
    throw new SuprsonicError(
      "Pass Trigger.dev's `task` function from `@trigger.dev/sdk`, e.g. createSuprsonicTasks({ task, wait })",
      { code: "missing_trigger_task" }
    );
  }
  const waitFor = wait && typeof wait.for === "function" ? (opts) => wait.for(opts) : undefined;
  const retry = clientOptions.retry ?? { maxAttempts: 3, factor: 2, minTimeoutInMs: 1000, maxTimeoutInMs: 15000 };

  return {
    search: task({
      id: "suprsonic-search",
      retry,
      run: async (payload) => callSuprsonic("/v1/search", payload, clientOptions),
    }),
    scrape: task({
      id: "suprsonic-scrape",
      retry,
      run: async (payload) => callSuprsonic("/v1/scrape", { output: "markdown", ...payload }, clientOptions),
    }),
    videoInfo: task({
      id: "suprsonic-video-info",
      retry,
      run: async (payload) => callSuprsonic("/v1/video/info", { include_captions: true, ...payload }, clientOptions),
    }),
    videoDownload: task({
      id: "suprsonic-video-download",
      retry,
      run: async (payload) => runVideoDownloadDurable(payload, { ...clientOptions, waitFor }),
    }),
    enrichCompany: task({
      id: "suprsonic-enrich-company",
      retry,
      run: async (payload) => callSuprsonic("/v1/companies/find", payload, clientOptions),
    }),
    verifyEmail: task({
      id: "suprsonic-verify-email",
      retry,
      run: async (payload) => callSuprsonic("/v1/emails/verify", payload, clientOptions),
    }),
    synthesizeSpeech: task({
      id: "suprsonic-speech-synthesize",
      retry,
      run: async (payload) =>
        callSuprsonic(
          "/v1/speech/synthesize",
          { text: payload.text, voice_model: payload.voice_model || payload.voice || "aura-asteria-en" },
          clientOptions
        ),
    }),
    agent: task({
      id: "suprsonic-agent",
      retry,
      run: async (payload) => callSuprsonic("/v1/agent", payload, clientOptions),
    }),
  };
}

async function suprsonicUsage(days = 7, options = {}) {
  return callSuprsonic(`/v1/usage?days=${Math.max(1, Math.floor(days))}`, undefined, { ...options, method: "GET" });
}

async function suprsonicTopup(packId = "dev_29", options = {}) {
  return callSuprsonic(`/v1/account/topup?pack_id=${encodeURIComponent(packId)}&source=triggerdev`, undefined, {
    ...options,
    method: "GET",
  });
}

function createSuprsonicMcpConfig(options = {}) {
  const { apiKey, baseUrl } = resolveConfig(options);
  const url = options.scope ? `${baseUrl}/v1/mcp/${options.scope}` : `${baseUrl}/v1/mcp`;
  return {
    name: "suprsonic",
    transport: "streamable-http",
    url,
    headers: { Authorization: `Bearer ${apiKey}` },
  };
}

module.exports = {
  SuprsonicError,
  SuprsonicBillingError,
  callSuprsonic,
  runVideoDownloadDurable,
  createSuprsonicTasks,
  suprsonicUsage,
  suprsonicTopup,
  createSuprsonicMcpConfig,
};
