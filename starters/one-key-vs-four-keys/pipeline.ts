/**
 * Run Search + Anti-Bot Scrape + B2B Company Enrichment + Speech TTS on ONE SUPRSONIC_API_KEY.
 * Node 22+ (native fetch, zero extra packages required).
 *
 * Usage:
 *   export SUPRSONIC_API_KEY="omk_..."
 *   npx tsx pipeline.ts stripe.com "Stripe billing API pricing"
 */

const BASE = "https://suprsonic.ai";
const apiKey = process.env.SUPRSONIC_API_KEY?.trim();

if (!apiKey) {
  console.error("Set SUPRSONIC_API_KEY (25 free credits at https://suprsonic.ai/get-api-key)");
  process.exit(1);
}

const domain = process.argv[2] || "stripe.com";
const query = process.argv[3] || "Stripe billing API pricing";

async function callSuprsonic(path: string, body: Record<string, unknown>) {
  const res = await fetch(`${BASE}${path}`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });
  const data = (await res.json()) as Record<string, unknown>;
  const remaining = res.headers.get("x-suprsonic-credits-remaining");
  const topup = res.headers.get("x-suprsonic-topup-url");
  console.log(`${path} -> HTTP ${res.status} | credits_remaining=${remaining ?? "n/a"}`);
  if (topup) console.log(`  Low credits top-up URL: ${topup}`);
  if (res.status === 402) {
    console.log("  Top up once ($9 for 500 cr): https://suprsonic.ai/get-api-key?buy_pack=starter_500");
  }
  return { status: res.status, data };
}

async function main() {
  await callSuprsonic("/v1/search", { query, num: 3 });
  await callSuprsonic("/v1/scrape", { url: `https://${domain}`, mode: "fast" });
  await callSuprsonic("/v1/companies/find", { domain });
  await callSuprsonic("/v1/speech/synthesize", { text: `Executive briefing ready for ${domain}.` });
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
