const { z } = require("zod");

const DEFAULT_BASE_URL = "https://suprsonic.ai";
const USER_AGENT = "inngest-agent-suprsonic/0.1.0";

class SuprsonicError extends Error {
  constructor(message, { status = 0, code = null, paymentUrl = null, offers = null, raw = null } = {}) {
    super(message);
    this.name = "SuprsonicError";
    this.status = status;
    this.code = code;
    this.paymentUrl = paymentUrl;
    this.offers = offers;
    this.raw = raw;
  }
}

class SuprsonicBillingError extends SuprsonicError {
  constructor(message, opts = {}) {
    super(message, opts);
    this.name = "SuprsonicBillingError";
  }
}

function resolveKey(apiKey) {
  const key = String(apiKey ?? process.env.SUPRSONIC_API_KEY ?? "").trim();
  if (!key) {
    throw new SuprsonicError(
      "Missing SUPRSONIC_API_KEY. Get 25 free credits (no card) at https://suprsonic.ai/get-api-key?utm_source=inngest",
      { status: 401, code: "missing_api_key" },
    );
  }
  return key;
}

async function callSuprsonic(path, body, { apiKey, baseUrl = DEFAULT_BASE_URL, method = "POST", fetchImpl = globalThis.fetch } = {}) {
  const key = resolveKey(apiKey);
  const url = `${String(baseUrl).replace(/\/+$/, "")}${path}`;
  const res = await fetchImpl(url, {
    method,
    headers: {
      Authorization: `Bearer ${key}`,
      "Content-Type": "application/json",
      Accept: "application/json",
      "User-Agent": USER_AGENT,
    },
    ...(method === "POST" ? { body: JSON.stringify(body ?? {}) } : {}),
  });
  const text = await res.text();
  let parsed = {};
  try {
    parsed = text ? JSON.parse(text) : {};
  } catch {
    parsed = { detail: text.slice(0, 300) };
  }
  if (!res.ok || parsed.success === false) {
    const errObj = parsed.error && typeof parsed.error === "object" ? parsed.error : {};
    const detail = errObj.detail || errObj.title || parsed.detail || `Suprsonic HTTP ${res.status}`;
    const paymentUrl = errObj.payment_url || null;
    const msg = paymentUrl && !detail.includes(paymentUrl) ? `${detail} (Top up: ${paymentUrl})` : detail;
    const Cls = res.status === 402 ? SuprsonicBillingError : SuprsonicError;
    throw new Cls(msg, {
      status: res.status,
      code: errObj.code || errObj.error_category || null,
      paymentUrl,
      offers: errObj.offers || null,
      raw: parsed,
    });
  }
  return parsed.data !== undefined ? parsed.data : parsed;
}

async function runDurable(step, stepId, fn) {
  if (step && typeof step.run === "function") {
    return step.run(stepId, fn);
  }
  return fn();
}

function createSuprsonicMcpServer(options = {}) {
  const key = resolveKey(options.apiKey);
  const baseUrl = String(options.baseUrl ?? DEFAULT_BASE_URL).replace(/\/+$/, "");
  return {
    name: options.name ?? "suprsonic",
    transport: {
      type: "streamable-http",
      url: `${baseUrl}/v1/mcp`,
      requestInit: {
        headers: {
          Authorization: `Bearer ${key}`,
        },
      },
    },
  };
}

function createSuprsonicTools(options = {}) {
  const cfg = {
    apiKey: options.apiKey,
    baseUrl: options.baseUrl ?? DEFAULT_BASE_URL,
    fetchImpl: options.fetchImpl ?? globalThis.fetch,
  };

  const searchTool = {
    name: "suprsonic_search",
    description: "Run live Google Web, News, Maps, or Scholar search via Suprsonic. Failed calls cost 0 credits.",
    parameters: z.object({
      query: z.string().min(1).describe("Search query"),
      mode: z.enum(["fast", "deep"]).optional().describe("fast (1 credit) or deep"),
      num_results: z.number().int().min(1).max(20).optional().describe("Number of organic results"),
    }),
    handler: async (input, opts) =>
      runDurable(opts?.step, `suprsonic-search-${input.query.slice(0, 32)}`, () =>
        callSuprsonic("/v1/search", input, cfg),
      ),
  };

  const scrapeTool = {
    name: "suprsonic_scrape",
    description: "Extract clean Markdown, HTML, or text from JS-rendered or anti-bot protected URLs. Failed calls cost 0 credits.",
    parameters: z.object({
      url: z.string().url().describe("Target URL"),
      output: z.enum(["markdown", "text", "html"]).optional().describe("Desired output format (default: markdown)"),
    }),
    handler: async (input, opts) =>
      runDurable(opts?.step, `suprsonic-scrape-${input.url.slice(0, 32)}`, () =>
        callSuprsonic("/v1/scrape", { url: input.url, output: input.output ?? "markdown" }, cfg),
      ),
  };

  const videoInfoTool = {
    name: "suprsonic_video_info",
    description: "Fetch YouTube or TikTok video metadata, duration, and transcript captions on cloud servers.",
    parameters: z.object({
      url: z.string().url().describe("YouTube or TikTok video URL"),
      include_captions: z.boolean().optional().describe("Include available captions (default: true)"),
    }),
    handler: async (input, opts) =>
      runDurable(opts?.step, "suprsonic-video-info", () =>
        callSuprsonic("/v1/video/info", { url: input.url, include_captions: input.include_captions ?? true }, cfg),
      ),
  };

  const videoDownloadTool = {
    name: "suprsonic_video_download",
    description: "Download YouTube, TikTok, Instagram Reels, or Facebook video/audio as a signed MP4/MP3 URL (auto-polls async jobs).",
    parameters: z.object({
      url: z.string().url().describe("Video URL"),
      format: z.enum(["mp4", "mp3"]).optional().describe("Output format (mp4 or mp3)"),
      quality: z.enum(["720", "1080", "480"]).optional().describe("Target video quality"),
    }),
    handler: async (input, opts) =>
      runDurable(opts?.step, "suprsonic-video-download", async () => {
        let payload = { url: input.url, format: input.format ?? "mp4", quality: input.quality ?? "720" };
        for (let i = 0; i < 20; i++) {
          const data = await callSuprsonic("/v1/video/download", payload, cfg);
          if (data?.status === "processing" && data?.job_id) {
            const waitMs = Math.max(500, Math.min(5000, Number(data.retry_after_seconds ?? 2) * 1000));
            await new Promise((r) => setTimeout(r, waitMs));
            payload = { job_id: data.job_id };
            continue;
          }
          return data;
        }
        return callSuprsonic("/v1/video/download", payload, cfg);
      }),
  };

  const enrichCompanyTool = {
    name: "suprsonic_enrich_company",
    description: "Enrich a company domain into structured B2B firmographics, headcount, HQ, and ICP details.",
    parameters: z.object({
      domain: z.string().min(1).describe("Company domain (e.g. stripe.com)"),
    }),
    handler: async (input, opts) =>
      runDurable(opts?.step, `suprsonic-enrich-${input.domain}`, () =>
        callSuprsonic("/v1/companies/find", input, cfg),
      ),
  };

  const verifyEmailTool = {
    name: "suprsonic_verify_email",
    description: "Run real-time SMTP email deliverability verification via Suprsonic.",
    parameters: z.object({
      email: z.string().email().describe("Email address to verify"),
    }),
    handler: async (input, opts) =>
      runDurable(opts?.step, "suprsonic-verify-email", () =>
        callSuprsonic("/v1/emails/verify", input, cfg),
      ),
  };

  const ttsTool = {
    name: "suprsonic_text_to_speech",
    description: "Synthesize natural voice audio with multi-provider failover via Suprsonic.",
    parameters: z.object({
      text: z.string().min(1).describe("Text to convert to speech"),
      voice: z.string().optional().describe("Voice ID (default: aura-asteria-en)"),
    }),
    handler: async (input, opts) =>
      runDurable(opts?.step, "suprsonic-tts", () =>
        callSuprsonic("/v1/speech/synthesize", { text: input.text, voice_model: input.voice ?? "aura-asteria-en" }, cfg),
      ),
  };

  const agentTool = {
    name: "suprsonic_agent",
    description: "Route a plain-English task across all 28+ Suprsonic capabilities on one pay-on-success key.",
    parameters: z.object({
      request: z.string().min(1).describe("Plain-English task to execute"),
    }),
    handler: async (input, opts) =>
      runDurable(opts?.step, "suprsonic-agent", () =>
        callSuprsonic("/v1/agent", input, cfg),
      ),
  };

  return [
    searchTool,
    scrapeTool,
    videoInfoTool,
    videoDownloadTool,
    enrichCompanyTool,
    verifyEmailTool,
    ttsTool,
    agentTool,
  ];
}

async function suprsonicUsage(days = 7, options = {}) {
  return callSuprsonic(`/v1/usage?days=${Math.max(1, Math.floor(days))}`, undefined, { ...options, method: "GET" });
}

async function suprsonicTopup(packId = "starter_500", options = {}) {
  return callSuprsonic(`/v1/account/topup?pack_id=${encodeURIComponent(packId)}&source=inngest`, undefined, {
    ...options,
    method: "GET",
  });
}

module.exports = {
  SuprsonicError,
  SuprsonicBillingError,
  callSuprsonic,
  createSuprsonicMcpServer,
  createSuprsonicTools,
  suprsonicUsage,
  suprsonicTopup,
};
