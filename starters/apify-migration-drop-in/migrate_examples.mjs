// 1-line Apify Actor drop-in + native Suprsonic equivalents using native fetch (Node 20+).

const BASE_URL = "https://suprsonic.ai";

function getApiKey() {
  const apiKey = (process.env.SUPRSONIC_API_KEY || "").trim();
  if (!apiKey) {
    throw new Error(
      "Set SUPRSONIC_API_KEY (25 free credits at https://suprsonic.ai/get-api-key)"
    );
  }
  return apiKey;
}

export async function apifyDropInGooglePlaces(query, location, limit = 5) {
  const token = encodeURIComponent(getApiKey());
  const res = await fetch(
    `${BASE_URL}/v1/apify/v2/acts/compass~crawler-google-places/run-sync-get-dataset-items?token=${token}`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        searchStringsArray: [query],
        locationQuery: location,
        maxCrawledPlacesPerSearch: limit,
      }),
    }
  );
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${await res.text()}`);
  return res.json();
}

export async function apifyDropInWebsiteCrawler(url) {
  const token = encodeURIComponent(getApiKey());
  const res = await fetch(
    `${BASE_URL}/v1/apify/v2/acts/apify~website-content-crawler/run-sync-get-dataset-items?token=${token}`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ startUrls: [{ url }] }),
    }
  );
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${await res.text()}`);
  return res.json();
}

export async function videoTranscript(url) {
  const res = await fetch(`${BASE_URL}/v1/video/info`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${getApiKey()}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ url, captions: true }),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${await res.text()}`);
  return res.json();
}

if (process.argv.includes("--dry-run")) {
  console.log("Ready: apifyDropInGooglePlaces, apifyDropInWebsiteCrawler, videoTranscript");
} else {
  const places = await apifyDropInGooglePlaces("specialty coffee roasters", "Austin, TX", 3);
  console.log("Apify drop-in places:", places.length);
  const pages = await apifyDropInWebsiteCrawler("https://suprsonic.ai/briefs/apify");
  console.log("Apify drop-in pages:", pages.length);
  const vid = await videoTranscript("https://www.youtube.com/watch?v=jNQXAC9IVRw");
  console.log("Video title:", vid?.data?.title ?? "");
}
