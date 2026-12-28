#!/usr/bin/env node
// 3-Capability Competitor Web Audit over x402 Base USDC ($0.03 total per URL):
//   1. POST /api/pay/scrape-fast ($0.01) -> LLM-ready Markdown
//   2. POST /api/pay/screenshot ($0.01)  -> Rendered desktop PNG
//   3. POST /api/pay/site-intel ($0.01)  -> Live tech stack, CDN, DNS & SSL
//
// Usage:
//   X402_PRIVATE_KEY=0x... node chain_web_audit.mjs https://stripe.com/pricing

import { wrapFetchWithPayment } from "@x402/fetch";
import { ExactEvmScheme } from "@x402/evm/exact/client";
import { privateKeyToAccount } from "viem/accounts";

const targetUrl = process.argv[2] || "https://stripe.com/pricing";
const domain = new URL(targetUrl).hostname.replace(/^www\./, "");
const privateKey = process.env.X402_PRIVATE_KEY;

if (!privateKey) {
  console.error("Set X402_PRIVATE_KEY (Base USDC wallet) or run via `npx mppx`.");
  process.exit(1);
}

const fetchPaid = wrapFetchWithPayment(fetch, new ExactEvmScheme(privateKeyToAccount(privateKey)));

async function callPay(capability, body) {
  const res = await fetchPaid(`https://suprsonic.ai/api/pay/${capability}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return res.json();
}

const [scraped, shot, intel] = await Promise.all([
  callPay("scrape-fast", { url: targetUrl, output: "markdown", main_content_only: true }),
  callPay("screenshot", { url: targetUrl, full_page: false }),
  callPay("site-intel", { domain, mode: "tech-stack" }),
]);

const technologies = (intel.data?.technologies || []).map((t) =>
  typeof t === "string" ? t : t.technology || t.name || ""
).filter(Boolean);

console.log(JSON.stringify({
  url: targetUrl,
  domain,
  title: scraped.data?.title || "",
  markdown_words: (scraped.data?.markdown || "").split(/\s+/).filter(Boolean).length,
  screenshot_url: shot.data?.screenshot_url || shot.data?.url || null,
  technologies,
}, null, 2));
