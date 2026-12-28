#!/usr/bin/env node
// Multi-capability x402/MPP pipeline:
//   Step 1: POST /api/pay/youtube-transcript ($0.01)
//   Step 2: POST /api/pay/video-download ($0.02)
//   Step 3 (optional --ad-breakdown): POST /api/pay/ad-breakdown ($0.18)
//
// Run with mppx CLI or an @x402/fetch payer:
//   npm install @x402/fetch @x402/evm viem
//   X402_PRIVATE_KEY=0x... node chain_video_pipeline.mjs "https://www.youtube.com/watch?v=jNQXAC9IVRw"

import { wrapFetchWithPayment } from "@x402/fetch";
import { ExactEvmScheme } from "@x402/evm/exact/client";
import { privateKeyToAccount } from "viem/accounts";

const url = process.argv[2] || "https://www.youtube.com/watch?v=jNQXAC9IVRw";
const includeAdBreakdown = process.argv.includes("--ad-breakdown");
const privateKey = process.env.X402_PRIVATE_KEY;

if (!privateKey) {
  console.error("Set X402_PRIVATE_KEY (Base USDC wallet) or run each route with `npx mppx`.");
  process.exit(1);
}

const account = privateKeyToAccount(privateKey);
const fetchPaid = wrapFetchWithPayment(fetch, new ExactEvmScheme(account));

async function callSuprsonic(capability, body) {
  const res = await fetchPaid(`https://suprsonic.ai/api/pay/${capability}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const json = await res.json();
  if (!res.ok || json.success === false) {
    throw new Error(`${capability} failed (${res.status}): ${JSON.stringify(json.error || json)}`);
  }
  return json.data;
}

const [transcript, download] = await Promise.all([
  callSuprsonic("youtube-transcript", { url }),
  callSuprsonic("video-download", { url, quality: "720", format: "mp4" }),
]);

const output = {
  url,
  title: transcript.title || download.title,
  download_url: download.download_url,
  transcript_words: (transcript.captions?.text || transcript.text || "").split(/\s+/).filter(Boolean).length,
  transcript_preview: (transcript.captions?.text || transcript.text || "").slice(0, 280),
};

if (includeAdBreakdown) {
  const ad = await callSuprsonic("ad-breakdown", { url, frames: 8 });
  output.ad_breakdown = {
    creative_format: ad.creative_format,
    hook: ad.hook?.spoken_hook || ad.hook?.visual_hook,
    cta: ad.script?.cta?.spoken || ad.script?.cta?.on_screen,
    summary: ad.summary,
  };
}

console.log(JSON.stringify(output, null, 2));
