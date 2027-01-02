type Suprsonic = {
  api_key: string;
};

export async function main(
  suprsonic: Suprsonic,
  url: string,
  format: "mp4" | "mp3" = "mp4",
  quality: "720" | "1080" | "480" = "720",
) {
  let payload: Record<string, unknown> = { url, format, quality };
  while (true) {
    const res = await fetch("https://suprsonic.ai/v1/video/download", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${suprsonic.api_key}`,
        "Content-Type": "application/json",
        "User-Agent": "suprsonic-windmill/1.0",
      },
      body: JSON.stringify(payload),
    });
    const json = await res.json();
    if (!res.ok || !json.success) {
      const pay = json?.error?.payment_url ? ` Top up: ${json.error.payment_url}` : "";
      throw new Error(`${json?.error?.detail || json?.error?.title || `HTTP ${res.status}`}${pay}`);
    }
    if (json.data?.status === "processing" && json.data?.job_id) {
      const waitMs = Math.max(1000, Number(json.data.retry_after_seconds || 3) * 1000);
      await new Promise((r) => setTimeout(r, waitMs));
      payload = { job_id: json.data.job_id };
      continue;
    }
    return json.data;
  }
}
