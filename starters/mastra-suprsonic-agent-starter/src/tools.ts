const BASE = (process.env.SUPRSONIC_BASE_URL || "https://suprsonic.ai").replace(/\/+$/, "");
const KEY = process.env.SUPRSONIC_API_KEY || "";

async function callSuprsonic(path: string, body: Record<string, unknown>) {
  if (!KEY) throw new Error("Missing SUPRSONIC_API_KEY (100 free credits at https://suprsonic.ai/app/api)");
  const res = await fetch(`${BASE}${path}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${await res.text()}`);
  return res.json();
}

export const suprsonicMastraTools = {
  scrapePage: {
    id: "suprsonic_scrape",
    description: "Fetch any webpage as clean LLM-ready markdown ($1/1k fast, $5/1k JS).",
    execute: async ({ url, mode = "fast" }: { url: string; mode?: "fast" | "js" }) =>
      callSuprsonic("/v1/scrape", { url, mode }),
  },
  searchGoogle: {
    id: "suprsonic_search",
    description: "Run live Google SERP ($3/1k) or Google Maps ($6/1k) searches.",
    execute: async ({ query, vertical }: { query: string; vertical?: "maps" }) =>
      callSuprsonic("/v1/search", { query, mode: "serp", ...(vertical ? { vertical } : { num_results: 5 }) }),
  },
  verifyEmail: {
    id: "suprsonic_email_verify",
    description: "Verify mailbox deliverability in real time ($6/1k).",
    execute: async ({ email }: { email: string }) => callSuprsonic("/v1/emails/verify", { email }),
  },
};

if (import.meta.url === `file://${process.argv[1]}`) {
  suprsonicMastraTools.scrapePage.execute({ url: "https://example.com" }).then((d) => console.log("OK:", Boolean(d.success)));
}
