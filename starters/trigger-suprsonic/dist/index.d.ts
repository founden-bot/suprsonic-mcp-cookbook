export interface SuprsonicOptions {
  apiKey?: string;
  baseUrl?: string;
  timeoutMs?: number;
  fetch?: typeof fetch;
  retry?: Record<string, unknown>;
}

export interface TriggerTaskFactory {
  task: <TPayload = any, TResult = any>(config: {
    id: string;
    retry?: Record<string, unknown>;
    run: (payload: TPayload, ctx?: any) => Promise<TResult>;
  }) => any;
  wait?: {
    for: (duration: { seconds?: number; minutes?: number }) => Promise<any>;
  };
}

export class SuprsonicError extends Error {
  status: number;
  code: string;
  body: unknown;
  creditsUsed: number;
}

export class SuprsonicBillingError extends SuprsonicError {
  paymentUrl: string;
}

export function callSuprsonic<T = any>(
  path: string,
  body?: unknown,
  options?: SuprsonicOptions & { method?: "GET" | "POST" }
): Promise<T>;

export function runVideoDownloadDurable(
  payload: { url: string; format?: "mp4" | "mp3"; quality?: string },
  options?: SuprsonicOptions & { maxPolls?: number; pollIntervalSeconds?: number; waitFor?: (d: { seconds: number }) => Promise<unknown> }
): Promise<any>;

export function createSuprsonicTasks(options: TriggerTaskFactory & SuprsonicOptions): {
  search: any;
  scrape: any;
  videoInfo: any;
  videoDownload: any;
  enrichCompany: any;
  verifyEmail: any;
  synthesizeSpeech: any;
  agent: any;
};

export function suprsonicUsage(days?: number, options?: SuprsonicOptions): Promise<any>;
export function suprsonicTopup(packId?: string, options?: SuprsonicOptions): Promise<any>;
export function createSuprsonicMcpConfig(options?: SuprsonicOptions & { scope?: "web" | "video" | "enrich" | "voice" }): {
  name: string;
  transport: "streamable-http";
  url: string;
  headers: { Authorization: string };
};
