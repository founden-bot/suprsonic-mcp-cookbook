#!/usr/bin/env node
// Verify all 31 live Suprsonic x402/MPP endpoints return HTTP 402 with both
// PAYMENT-REQUIRED (x402 v2 Base USDC) and WWW-Authenticate (Stripe MPP Tempo USDC.e).

const wellKnown = await fetch("https://suprsonic.ai/.well-known/x402").then((r) => r.json());
const resources = wellKnown.resources || [];
console.log(`Probing ${resources.length} routes from /.well-known/x402...`);

let ok = 0;
for (const entry of resources) {
  const url = entry.split(" ").pop();
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: "{}",
  });
  const hasX402 = res.headers.has("payment-required");
  const hasMpp = (res.headers.get("www-authenticate") || "").includes("Payment");
  const pass = res.status === 402 && hasX402 && hasMpp;
  if (pass) ok += 1;
  console.log(`${pass ? "OK  " : "FAIL"} ${res.status} x402=${hasX402} mpp=${hasMpp} ${url}`);
}
console.log(`Result: ${ok}/${resources.length} endpoints verified live.`);
if (ok !== resources.length) process.exit(1);
