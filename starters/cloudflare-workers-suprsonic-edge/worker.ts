export interface Env {
  SUPRSONIC_API_KEY: string;
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const reqUrl = new URL(request.url);
    const target = reqUrl.searchParams.get("url") || "https://example.com";
    const upstream = await fetch("https://suprsonic.ai/v1/scrape", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": env.SUPRSONIC_API_KEY,
      },
      body: JSON.stringify({ url: target, mode: "fast" }),
    });
    const body = await upstream.text();
    return new Response(body, {
      status: upstream.status,
      headers: { "Content-Type": "application/json" },
    });
  },
};
