type Suprsonic = {
  api_key: string;
};

export async function main(
  suprsonic: Suprsonic,
  query: string,
  mode: "fast" | "deep" = "fast",
  num_results: number = 10,
) {
  const res = await fetch("https://suprsonic.ai/v1/search", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${suprsonic.api_key}`,
      "Content-Type": "application/json",
      "User-Agent": "suprsonic-windmill/1.0",
    },
    body: JSON.stringify({ query, mode, num_results }),
  });
  const json = await res.json();
  if (!res.ok || !json.success) {
    const pay = json?.error?.payment_url ? ` Top up: ${json.error.payment_url}` : "";
    throw new Error(`${json?.error?.detail || json?.error?.title || `HTTP ${res.status}`}${pay}`);
  }
  return json.data;
}
