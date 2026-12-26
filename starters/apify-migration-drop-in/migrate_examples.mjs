// Drop-in equivalents for common Apify Actors using native fetch (Node 20+) and one Suprsonic API key.

const BASE_URL = "https://suprsonic.ai";

function getHeaders() {
  const apiKey = (process.env.SUPRSONIC_API_KEY || "").trim();
  if (!apiKey) {
    throw new Error(
      "Set SUPRSONIC_API_KEY (25 free credits at https://suprsonic.ai/get-api-key)"
    );
  }
  return {
    Authorization: `Bearer ${apiKey}`,
    "Content-Type": "application/json",
  };
}

export async function googleMapsPlaces(query, limit = 10) {
  const res = await fetch(`${BASE_URL}/v1/search`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify({ query, vertical: "maps", num_results: limit }),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${await res.text()}`);
  return res.json();
}

export async function scrapeMarkdown(url, mode = "fast") {
  const res = await fetch(`${BASE_URL}/v1/scrape`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify({ url, mode, format: "markdown" }),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${await res.text()}`);
  return res.json();
}

export async function videoTranscript(url) {
  const res = await fetch(`${BASE_URL}/v1/video/info`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify({ url, captions: true }),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${await res.text()}`);
  return res.json();
}

if (process.argv.includes("--dry-run")) {
  console.log("Ready: googleMapsPlaces, scrapeMarkdown, videoTranscript");
} else {
  const maps = await googleMapsPlaces("specialty coffee roasters Austin TX", 3);
  console.log("Maps results:", maps?.data?.results?.length ?? 0);
  const page = await scrapeMarkdown("https://suprsonic.ai/briefs/apify");
  console.log("Scraped chars:", String(page?.data?.markdown ?? "").length);
  const vid = await videoTranscript("https://www.youtube.com/watch?v=jNQXAC9IVRw");
  console.log("Video title:", vid?.data?.title ?? "");
}
