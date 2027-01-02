import type { MCP, Tool } from "@inngest/agent-kit";

export interface SuprsonicOptions {
  apiKey?: string;
  baseUrl?: string;
  fetchImpl?: typeof fetch;
}

export class SuprsonicError extends Error {
  status: number;
  code: string | null;
  paymentUrl: string | null;
  offers: unknown;
  raw: unknown;
}

export class SuprsonicBillingError extends SuprsonicError {}

export declare function callSuprsonic(
  path: string,
  body?: Record<string, unknown>,
  options?: SuprsonicOptions & { method?: "GET" | "POST" },
): Promise<Record<string, unknown>>;

export declare function createSuprsonicMcpServer(
  options?: Pick<SuprsonicOptions, "apiKey" | "baseUrl"> & { name?: string },
): MCP.Server;

export declare function createSuprsonicTools(options?: SuprsonicOptions): Tool.Any[];

export declare function suprsonicUsage(days?: number, options?: SuprsonicOptions): Promise<Record<string, unknown>>;

export declare function suprsonicTopup(packId?: string, options?: SuprsonicOptions): Promise<Record<string, unknown>>;
