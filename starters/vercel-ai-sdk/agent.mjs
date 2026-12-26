import { generateText, stepCountIs } from "ai";
import { webSearch, scrape, enrichCompany } from "suprsonic-ai-sdk";

if (!process.env.SUPRSONIC_API_KEY) {
  console.error("Missing SUPRSONIC_API_KEY. Create a key with 25 free credits: https://suprsonic.ai/get-api-key");
  process.exit(1);
}

const { text } = await generateText({
  model: "openai/gpt-5.4-mini",
  prompt: "Search for stripe.com latest developer changelog, enrich stripe.com, and summarize 3 highlights.",
  tools: {
    webSearch: webSearch(),
    scrape: scrape(),
    enrichCompany: enrichCompany(),
  },
  stopWhen: stepCountIs(5),
});

console.log(text);
