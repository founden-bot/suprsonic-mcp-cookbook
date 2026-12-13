import { tool } from "ai";
import { z } from "zod";
import { Suprsonic } from "suprsonic";

const suprsonic = new Suprsonic({ apiKey: process.env.SUPRSONIC_API_KEY! });

export const suprsonicTools = {
  googleSearch: tool({
    description: "Search Google SERP via Suprsonic",
    parameters: z.object({ query: z.string(), numResults: z.number().default(5) }),
    execute: async ({ query, numResults }) => suprsonic.search.google({ query, num_results: numResults }),
  }),
  fastScrape: tool({
    description: "Scrape a URL into clean markdown via Suprsonic",
    parameters: z.object({ url: z.string().url() }),
    execute: async ({ url }) => suprsonic.scrape.fast({ url }),
  }),
  verifyEmail: tool({
    description: "Live SMTP/provider verification for a business email",
    parameters: z.object({ email: z.string().email() }),
    execute: async ({ email }) => suprsonic.enrichment.emailVerify({ email }),
  }),
};

console.log("Registered Suprsonic Vercel AI SDK tools:", Object.keys(suprsonicTools));
