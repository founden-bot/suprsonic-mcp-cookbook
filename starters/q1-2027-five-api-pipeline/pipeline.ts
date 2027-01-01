/**
 * Q1 2027 5-API AI Agent Pipeline on ONE SUPRSONIC_API_KEY (zero external dependencies, Node 20+).
 *
 * Chains Search -> Scrape -> Company Enrichment -> Speech TTS -> AI Image Generation (7 credits total).
 * Failed calls cost 0 credits.
 *
 * Usage:
 *   export SUPRSONIC_API_KEY="omk_..."  # 25 free credits: https://suprsonic.ai/get-api-key
 *   npx tsx pipeline.ts stripe.com
 */

import { mkdirSync, writeFileSync } from "node:fs";

const BASE = "https://suprsonic.ai";
const KEY = (process.env.SUPRSONIC_API_KEY ?? "").trim();
if (!KEY) {
  console.error("Set SUPRSONIC_API_KEY first (25 free credits: https://suprsonic.ai/get-api-key)");
  process.exit(1);
}

async function call<T = Record<string, any>>(path: string, payload: Record<string, unknown>): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${KEY}`,
      "Content-Type": "application/json",
      "User-Agent": "suprsonic-q1-five-api-starter/1.0",
    },
    body: JSON.stringify(payload),
  });
  const body = (await res.json()) as Record<string, any>;
  if (!res.ok) {
    throw new Error(`HTTP ${res.status} on ${path}: ${JSON.stringify(body)}`);
  }
  console.log(`OK ${path} | credits_used=${body.credits_used ?? "?"} | remaining=${res.headers.get("x-credits-remaining") ?? "?"}`);
  return (body.data ?? body) as T;
}

async function main() {
  const domain = process.argv[2] ?? "stripe.com";
  mkdirSync("out", { recursive: true });

  // 1. Google SERP Search (1 credit / $3 per 1k volume)
  const serp = await call("/v1/search", { query: `${domain} API pricing 2027`, mode: "serp", max_results: 3 });
  const topUrl: string = serp.results?.[0]?.url ?? `https://${domain}`;

  // 2. Scrape to clean Markdown (1 credit / $1 per 1k volume)
  const scraped = await call("/v1/scrape", { url: topUrl, mode: "fast" });
  const excerpt = String(scraped.markdown ?? "").slice(0, 400).replace(/\s+/g, " ");

  // 3. Company Enrichment (2 credits / $10 per 1k volume)
  const company = await call("/v1/companies/find", { domain });
  const name = String(company.name ?? domain);
  const industry = String(company.industry ?? "software");

  // 4. Text-to-Speech MP3 (2 credits)
  const speech = await call("/v1/speech/synthesize", {
    text: `Q1 brief for ${name} in ${industry}. Top page reviewed: ${topUrl}. Summary: ${excerpt.slice(0, 180)}`,
    voice_model: "aura-asteria-en",
  });
  if (speech.audio_base64) {
    writeFileSync("out/brief.mp3", Buffer.from(speech.audio_base64, "base64"));
    console.log("Saved out/brief.mp3");
  }

  // 5. AI Image Generation (1 credit at 512px)
  const img = await call("/v1/images/generate", {
    prompt: `Clean minimalist editorial geometric cover graphic for a ${industry} market brief, crisp white background`,
    image_size: "512px",
    aspect_ratio: "16:9",
  });
  const imgB64 = img.b64_json ?? img.image_base64;
  if (imgB64) {
    writeFileSync("out/cover.png", Buffer.from(imgB64, "base64"));
    console.log("Saved out/cover.png");
  }

  writeFileSync("out/report.json", JSON.stringify({ domain, topUrl, company: { name, industry }, excerpt }, null, 2));
  console.log("Done! Refill or enable Auto-Top-Up anytime: https://suprsonic.ai/plans");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
