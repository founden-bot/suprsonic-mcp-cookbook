import { z, IntegrationDefinition } from '@botpress/sdk'
import { integrationName } from './package.json'

export default new IntegrationDefinition({
  name: integrationName,
  version: '0.1.0',
  title: 'Suprsonic',
  description:
    'One pay-on-success API key for Botpress AI agents: Google Search, anti-bot Markdown scraping, YouTube/TikTok video downloads & captions, B2B company/email enrichment, and 28+ capabilities. Failed calls cost 0 credits.',
  readme: 'hub.md',
  icon: 'icon.svg',
  attributes: {
    category: 'Developer Tools',
    repo: 'founden-bot/suprsonic-mcp-cookbook',
  },
  configuration: {
    schema: z.object({
      apiKey: z
        .string()
        .min(1)
        .secret()
        .title('Suprsonic API Key')
        .describe(
          'Your Suprsonic API key (omk_...). Get 25 free credits (no card) at https://suprsonic.ai/get-api-key?utm_source=botpress'
        ),
    }),
  },
  actions: {
    searchWeb: {
      title: 'Search Web (Google SERP)',
      description: 'Run a live Google search and return structured organic results and optional AI summary. Failed calls cost 0 credits.',
      input: {
        schema: z.object({
          query: z.string().min(1).title('Query').describe('Search query string'),
          mode: z.enum(['fast', 'deep']).optional().title('Mode').describe('fast (1 cr) or deep (more sources)'),
          numResults: z.number().int().min(1).max(20).optional().title('Number of Results').describe('Maximum organic results to return (default 10)'),
        }),
      },
      output: {
        schema: z.object({
          success: z.boolean(),
          creditsUsed: z.number(),
          resultsJson: z.string().describe('JSON string of structured search results'),
        }),
      },
    },
    scrapeWebpage: {
      title: 'Scrape Webpage to Markdown',
      description: 'Extract clean Markdown, HTML, or text from any JS-rendered or anti-bot protected URL. Failed calls cost 0 credits.',
      input: {
        schema: z.object({
          url: z.string().url().title('URL').describe('Webpage URL to scrape'),
          output: z.enum(['markdown', 'text', 'html']).optional().title('Output Format').describe('Output format (default: markdown)'),
        }),
      },
      output: {
        schema: z.object({
          success: z.boolean(),
          creditsUsed: z.number(),
          title: z.string(),
          content: z.string(),
        }),
      },
    },
    getVideoInfoAndCaptions: {
      title: 'Get Video Info & Captions',
      description: 'Fetch metadata, duration, and captions/transcript from a YouTube or TikTok URL.',
      input: {
        schema: z.object({
          url: z.string().url().title('Video URL').describe('YouTube or TikTok video URL'),
          includeCaptions: z.boolean().optional().title('Include Captions').describe('Return available captions/transcript text (default: true)'),
        }),
      },
      output: {
        schema: z.object({
          success: z.boolean(),
          creditsUsed: z.number(),
          title: z.string(),
          captions: z.string(),
          dataJson: z.string(),
        }),
      },
    },
    downloadVideo: {
      title: 'Download Video or Audio (MP4/MP3)',
      description: 'Server-unblocked YouTube, TikTok, Instagram Reels, or Facebook download returning a signed file URL.',
      input: {
        schema: z.object({
          url: z.string().url().title('Video URL').describe('YouTube, TikTok, Instagram, Facebook, or X video URL'),
          format: z.enum(['mp4', 'mp3']).optional().title('Format').describe('mp4 (video) or mp3 (audio only)'),
          quality: z.enum(['720', '1080', '480']).optional().title('Quality').describe('Target video quality for mp4'),
        }),
      },
      output: {
        schema: z.object({
          success: z.boolean(),
          creditsUsed: z.number(),
          status: z.string(),
          downloadUrl: z.string(),
          jobId: z.string(),
        }),
      },
    },
    enrichCompany: {
      title: 'Enrich Company (B2B Firmographics)',
      description: 'Enrich a company domain into structured firmographics, headcount, HQ, and ICP details.',
      input: {
        schema: z.object({
          domain: z.string().min(1).title('Company Domain').describe('Domain name (e.g. stripe.com)'),
        }),
      },
      output: {
        schema: z.object({
          success: z.boolean(),
          creditsUsed: z.number(),
          dataJson: z.string(),
        }),
      },
    },
    verifyEmail: {
      title: 'Verify Email Address',
      description: 'Run real-time SMTP deliverability verification on an email address.',
      input: {
        schema: z.object({
          email: z.string().email().title('Email').describe('Email address to verify'),
        }),
      },
      output: {
        schema: z.object({
          success: z.boolean(),
          creditsUsed: z.number(),
          status: z.string(),
          dataJson: z.string(),
        }),
      },
    },
    askSuprsonicAgent: {
      title: 'Ask Suprsonic Agent (28+ APIs)',
      description: 'Route a plain-English request across all 28+ Suprsonic capabilities (search, scrape, video, speech, images, screenshots, enrichment).',
      input: {
        schema: z.object({
          request: z.string().min(1).title('Request').describe('Plain-English task to execute on Suprsonic'),
        }),
      },
      output: {
        schema: z.object({
          success: z.boolean(),
          creditsUsed: z.number(),
          dataJson: z.string(),
        }),
      },
    },
  },
})
