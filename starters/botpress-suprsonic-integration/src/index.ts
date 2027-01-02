import * as sdk from '@botpress/sdk'
import * as bp from '.botpress'

const BASE_URL = 'https://suprsonic.ai'
const USER_AGENT = 'suprsonic-botpress-hub/0.1.0'

interface SuprsonicEnvelope {
  success?: boolean
  data?: Record<string, unknown>
  credits_used?: number
  error?: {
    title?: string
    detail?: string
    payment_url?: string
  }
  detail?: string
}

async function callSuprsonic(
  apiKey: string,
  method: 'GET' | 'POST',
  path: string,
  body?: Record<string, unknown>
): Promise<{ data: Record<string, unknown>; creditsUsed: number }> {
  const key = (apiKey || '').trim()
  if (!key) {
    throw new sdk.RuntimeError(
      'Missing Suprsonic API key. Get 25 free credits at https://suprsonic.ai/get-api-key?utm_source=botpress'
    )
  }

  const res = await fetch(`${BASE_URL}${path}`, {
    method,
    headers: {
      Authorization: `Bearer ${key}`,
      'Content-Type': 'application/json',
      Accept: 'application/json',
      'User-Agent': USER_AGENT,
    },
    ...(method === 'POST' ? { body: JSON.stringify(body ?? {}) } : {}),
  })

  const rawText = await res.text()
  let parsed: SuprsonicEnvelope = {}
  try {
    parsed = rawText ? (JSON.parse(rawText) as SuprsonicEnvelope) : {}
  } catch {
    parsed = { detail: rawText.slice(0, 300) }
  }

  if (!res.ok || parsed.success === false) {
    const baseMsg =
      parsed.error?.detail ||
      parsed.error?.title ||
      parsed.detail ||
      `Suprsonic API request failed (HTTP ${res.status})`
    const payHint = parsed.error?.payment_url ? ` Top up in 1 click: ${parsed.error.payment_url}` : ''
    throw new sdk.RuntimeError(`${baseMsg}${payHint}`)
  }

  const data = (parsed.data && typeof parsed.data === 'object' ? parsed.data : parsed) as Record<string, unknown>
  const creditsUsed = typeof parsed.credits_used === 'number' ? parsed.credits_used : 0
  return { data, creditsUsed }
}

export default new bp.Integration({
  register: async ({ ctx, logger }) => {
    logger.forBot().info('Validating Suprsonic API key via GET /v1/account (0 credits)...')
    await callSuprsonic(ctx.configuration.apiKey, 'GET', '/v1/account')
    logger.forBot().info('Suprsonic API key verified.')
  },
  unregister: async () => {
    // Stateless API integration; nothing to tear down remotely.
  },
  actions: {
    searchWeb: async ({ ctx, input }) => {
      const { data, creditsUsed } = await callSuprsonic(ctx.configuration.apiKey, 'POST', '/v1/search', {
        query: input.query,
        mode: input.mode ?? 'fast',
        ...(input.numResults ? { num_results: input.numResults } : {}),
      })
      return { success: true, creditsUsed, resultsJson: JSON.stringify(data) }
    },
    scrapeWebpage: async ({ ctx, input }) => {
      const { data, creditsUsed } = await callSuprsonic(ctx.configuration.apiKey, 'POST', '/v1/scrape', {
        url: input.url,
        output: input.output ?? 'markdown',
      })
      return {
        success: true,
        creditsUsed,
        title: String(data.title ?? ''),
        content: String(data.content ?? data.markdown ?? data.text ?? ''),
      }
    },
    getVideoInfoAndCaptions: async ({ ctx, input }) => {
      const { data, creditsUsed } = await callSuprsonic(ctx.configuration.apiKey, 'POST', '/v1/video/info', {
        url: input.url,
        include_captions: input.includeCaptions ?? true,
      })
      const captionsRaw = data.captions ?? data.transcript ?? ''
      const captions = typeof captionsRaw === 'string' ? captionsRaw : JSON.stringify(captionsRaw)
      return {
        success: true,
        creditsUsed,
        title: String(data.title ?? ''),
        captions,
        dataJson: JSON.stringify(data),
      }
    },
    downloadVideo: async ({ ctx, input }) => {
      let payload: Record<string, unknown> = {
        url: input.url,
        format: input.format ?? 'mp4',
        quality: input.quality ?? '720',
      }
      let totalCredits = 0
      for (let attempt = 0; attempt < 10; attempt++) {
        const { data, creditsUsed } = await callSuprsonic(ctx.configuration.apiKey, 'POST', '/v1/video/download', payload)
        totalCredits += creditsUsed
        if (data.status === 'processing' && typeof data.job_id === 'string') {
          const waitMs = Math.min(5000, Math.max(1000, Number(data.retry_after_seconds ?? 2) * 1000))
          await new Promise((resolve) => setTimeout(resolve, waitMs))
          payload = { job_id: data.job_id }
          continue
        }
        return {
          success: true,
          creditsUsed: totalCredits,
          status: String(data.status ?? 'completed'),
          downloadUrl: String(data.download_url ?? ''),
          jobId: String(data.job_id ?? ''),
        }
      }
      return {
        success: true,
        creditsUsed: totalCredits,
        status: 'processing',
        downloadUrl: '',
        jobId: String(payload.job_id ?? ''),
      }
    },
    enrichCompany: async ({ ctx, input }) => {
      const { data, creditsUsed } = await callSuprsonic(ctx.configuration.apiKey, 'POST', '/v1/companies/enrich', {
        domain: input.domain,
      })
      return { success: true, creditsUsed, dataJson: JSON.stringify(data) }
    },
    verifyEmail: async ({ ctx, input }) => {
      const { data, creditsUsed } = await callSuprsonic(ctx.configuration.apiKey, 'POST', '/v1/emails/verify', {
        email: input.email,
      })
      return {
        success: true,
        creditsUsed,
        status: String(data.verification_status ?? data.status ?? 'unknown'),
        dataJson: JSON.stringify(data),
      }
    },
    askSuprsonicAgent: async ({ ctx, input }) => {
      const { data, creditsUsed } = await callSuprsonic(ctx.configuration.apiKey, 'POST', '/v1/agent', {
        request: input.request,
      })
      return { success: true, creditsUsed, dataJson: JSON.stringify(data) }
    },
  },
  channels: {},
  handler: async () => {},
})
