"use strict";

const fs = require("node:fs");
const path = require("node:path");
const vscode = require("vscode");
const core = require("./core");

const SECRET_KEY_ID = "suprsonic.apiKey";

function getConfig() {
  const cfg = vscode.workspace.getConfiguration("suprsonic");
  return {
    baseUrl: core.normalizeBaseUrl(cfg.get("baseUrl", core.DEFAULT_BASE_URL)),
    profile: cfg.get("serverProfile", "all"),
  };
}

async function readApiKey(context) {
  const secretKey = await context.secrets.get(SECRET_KEY_ID);
  return core.resolveApiKey({ secretKey: secretKey || "" });
}

async function storeApiKey(context, apiKey) {
  const clean = String(apiKey || "").trim();
  await context.secrets.store(SECRET_KEY_ID, clean);
  try {
    core.saveDiskKey(clean);
  } catch {
    // Disk mirror is best-effort for CLI/Docker interop.
  }
}

async function openMarkdownDoc(content) {
  const doc = await vscode.workspace.openTextDocument({ content, language: "markdown" });
  await vscode.window.showTextDocument(doc, { preview: false });
}

async function handleApiError(err) {
  if (err && err.status === 402) {
    const links = err.billingLinks || core.extract402Links(err.payload);
    const choice = await vscode.window.showWarningMessage(
      `Suprsonic credits exhausted: ${err.message}`,
      "Start Free 7-Day Pro Trial",
      "Buy 500 Credits ($9)"
    );
    if (choice === "Start Free 7-Day Pro Trial") {
      await vscode.env.openExternal(vscode.Uri.parse(links.planUrl));
    } else if (choice === "Buy 500 Credits ($9)") {
      await vscode.env.openExternal(vscode.Uri.parse(links.packUrl));
    }
    return;
  }
  vscode.window.showErrorMessage(`Suprsonic: ${err && err.message ? err.message : String(err)}`);
}

async function ensureApiKey(context) {
  const existing = await readApiKey(context);
  if (existing) return existing;
  const pick = await vscode.window.showInformationMessage(
    "Sign in to Suprsonic to run tools (new accounts get 25 free credits, no card required).",
    "Sign In (Browser)",
    "Paste API Key"
  );
  if (pick === "Sign In (Browser)") {
    await vscode.commands.executeCommand("suprsonic.signIn");
    return readApiKey(context);
  }
  if (pick === "Paste API Key") {
    await vscode.commands.executeCommand("suprsonic.setApiKey");
    return readApiKey(context);
  }
  return "";
}

async function refreshStatusBar(context, statusBar) {
  const key = await readApiKey(context);
  if (!key) {
    statusBar.text = "$(plug) Suprsonic: Sign In";
    statusBar.tooltip = "Connect Suprsonic MCP & 28 AI tools (25 free credits)";
    statusBar.command = "suprsonic.signIn";
    statusBar.show();
    return;
  }
  try {
    const { baseUrl } = getConfig();
    const acct = await core.getAccount({ apiKey: key, baseUrl });
    if (!acct) {
      statusBar.text = "$(warning) Suprsonic: Key Invalid";
      statusBar.command = "suprsonic.signIn";
    } else {
      const credits = Number(acct.credits || 0).toLocaleString("en-US");
      statusBar.text = `$(sparkle) Suprsonic: ${credits} cr`;
      statusBar.tooltip = `${acct.email || "Connected"} (${acct.plan || "free"} plan). Click to check account or upgrade.`;
      statusBar.command = "suprsonic.status";
    }
  } catch {
    statusBar.text = "$(sparkle) Suprsonic: Connected";
    statusBar.command = "suprsonic.status";
  }
  statusBar.show();
}

function activate(context) {
  const statusBar = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 95);
  context.subscriptions.push(statusBar);

  const mcpChangeEmitter = new vscode.EventEmitter();
  context.subscriptions.push(mcpChangeEmitter);

  if (vscode.lm && typeof vscode.lm.registerMcpServerDefinitionProvider === "function") {
    const provider = {
      onDidChangeMcpServerDefinitions: mcpChangeEmitter.event,
      provideMcpServerDefinitions: async () => {
        const { baseUrl, profile } = getConfig();
        const key = await readApiKey(context);
        const url = core.mcpUrlForProfile(profile, baseUrl);
        const meta = core.MCP_PROFILES[profile] || core.MCP_PROFILES.all;
        const headers = key ? { Authorization: `Bearer ${key}` } : undefined;
        if (typeof vscode.McpHttpServerDefinition === "function") {
          return [new vscode.McpHttpServerDefinition(meta.label, vscode.Uri.parse(url), headers, core.EXTENSION_VERSION)];
        }
        return [{ label: meta.label, uri: vscode.Uri.parse(url), headers, version: core.EXTENSION_VERSION }];
      },
      resolveMcpServerDefinition: async (server) => server,
    };
    context.subscriptions.push(vscode.lm.registerMcpServerDefinitionProvider("suprsonic.mcpProvider", provider));
  }

  async function runToolCommand({ prompt, placeHolder, capability, buildParams }) {
    const apiKey = await ensureApiKey(context);
    if (!apiKey) return;
    const input = await vscode.window.showInputBox({ prompt, placeHolder, ignoreFocusOut: true });
    if (!input || !input.trim()) return;
    const clean = input.trim();
    const { baseUrl } = getConfig();
    await vscode.window.withProgress(
      { location: vscode.ProgressLocation.Notification, title: `Suprsonic: running ${capability}...`, cancellable: false },
      async () => {
        try {
          const res = await core.callAgent({ capability, params: buildParams(clean), apiKey, baseUrl });
          await openMarkdownDoc(core.formatResultMarkdown(capability, res, clean));
          refreshStatusBar(context, statusBar);
        } catch (err) {
          await handleApiError(err);
        }
      }
    );
  }

  context.subscriptions.push(
    vscode.commands.registerCommand("suprsonic.signIn", async () => {
      const { baseUrl } = getConfig();
      await vscode.window.withProgress(
        { location: vscode.ProgressLocation.Notification, title: "Suprsonic: Waiting for browser sign-in...", cancellable: true },
        async (progress, token) => {
          try {
            const started = await core.startDeviceLogin({ baseUrl, clientId: "suprsonic-vscode" });
            const verifyUrl = started.verification_uri_complete || started.verification_uri;
            if (verifyUrl) {
              await vscode.env.openExternal(vscode.Uri.parse(verifyUrl));
            }
            progress.report({ message: `Code ${started.user_code || ""} opened in browser` });
            const key = await core.pollDeviceToken({
              tokenEndpoint: started.token_endpoint || `${baseUrl}/v1/oauth/token`,
              deviceCode: started.device_code,
              intervalSeconds: started.interval,
              expiresInSeconds: started.expires_in,
              isCancelled: () => token.isCancellationRequested,
            });
            if (!key) return;
            await storeApiKey(context, key);
            mcpChangeEmitter.fire();
            await refreshStatusBar(context, statusBar);
            vscode.window.showInformationMessage("Suprsonic connected. Hosted MCP tools and editor commands are ready.");
          } catch (err) {
            await handleApiError(err);
          }
        }
      );
    }),

    vscode.commands.registerCommand("suprsonic.setApiKey", async () => {
      const value = await vscode.window.showInputBox({
        prompt: "Paste your Suprsonic API key (omk_...)",
        placeHolder: "omk_...",
        password: true,
        ignoreFocusOut: true,
      });
      if (!value || !value.trim()) return;
      await storeApiKey(context, value.trim());
      mcpChangeEmitter.fire();
      await refreshStatusBar(context, statusBar);
      vscode.window.showInformationMessage("Suprsonic API key saved.");
    }),

    vscode.commands.registerCommand("suprsonic.status", async () => {
      const key = await ensureApiKey(context);
      if (!key) return;
      const { baseUrl } = getConfig();
      try {
        const acct = await core.getAccount({ apiKey: key, baseUrl });
        if (!acct) {
          vscode.window.showWarningMessage("Your Suprsonic API key is invalid or revoked. Run Suprsonic: Sign In.");
          return;
        }
        const credits = Number(acct.credits || 0).toLocaleString("en-US");
        const pick = await vscode.window.showInformationMessage(
          `Suprsonic: ${acct.email || "connected"} | ${credits} credits left | ${acct.plan || "free"} plan`,
          "Start Free 7-Day Pro Trial",
          "Buy 500 Credits ($9)",
          "Open Dashboard"
        );
        if (pick === "Start Free 7-Day Pro Trial") {
          await vscode.env.openExternal(vscode.Uri.parse(core.PRO_TRIAL_URL));
        } else if (pick === "Buy 500 Credits ($9)") {
          await vscode.env.openExternal(vscode.Uri.parse(core.STARTER_PACK_URL));
        } else if (pick === "Open Dashboard") {
          await vscode.env.openExternal(vscode.Uri.parse(`${baseUrl}/app/api`));
        }
      } catch (err) {
        await handleApiError(err);
      }
    }),

    vscode.commands.registerCommand("suprsonic.configureMcp", async () => {
      const folders = vscode.workspace.workspaceFolders;
      if (!folders || folders.length === 0) {
        vscode.window.showWarningMessage("Open a workspace folder first to write .vscode/mcp.json or .cursor/mcp.json.");
        return;
      }
      const target = await vscode.window.showQuickPick(
        [
          { label: ".vscode/mcp.json (VS Code & Copilot)", format: "vscode", rel: path.join(".vscode", "mcp.json") },
          { label: ".cursor/mcp.json (Cursor & Windsurf)", format: "cursor", rel: path.join(".cursor", "mcp.json") },
        ],
        { placeHolder: "Select which workspace MCP config file to write" }
      );
      if (!target) return;
      const { baseUrl, profile } = getConfig();
      const apiKey = await readApiKey(context);
      const dest = path.join(folders[0].uri.fsPath, target.rel);
      const existing = fs.existsSync(dest) ? fs.readFileSync(dest, "utf8") : "";
      const nextJson = core.mergeMcpJson(existing, { format: target.format, profile, baseUrl, apiKey });
      fs.mkdirSync(path.dirname(dest), { recursive: true });
      fs.writeFileSync(dest, nextJson, "utf8");
      const doc = await vscode.workspace.openTextDocument(dest);
      await vscode.window.showTextDocument(doc);
      vscode.window.showInformationMessage(`Configured Suprsonic MCP in ${target.rel}`);
    }),

    vscode.commands.registerCommand("suprsonic.scrapeUrl", () =>
      runToolCommand({
        prompt: "Enter URL to scrape as clean Markdown",
        placeHolder: "https://example.com/docs",
        capability: "scrape",
        buildParams: (url) => ({ url, output: "markdown" }),
      })
    ),

    vscode.commands.registerCommand("suprsonic.videoTranscript", () =>
      runToolCommand({
        prompt: "Enter YouTube or TikTok URL to fetch captions/transcript (1 credit)",
        placeHolder: "https://www.youtube.com/watch?v=jNQXAC9IVRw",
        capability: "video-info",
        buildParams: (url) => ({ url, captions: "en", caption_times: true }),
      })
    ),

    vscode.commands.registerCommand("suprsonic.webSearch", () =>
      runToolCommand({
        prompt: "Enter Google search query",
        placeHolder: "best MCP servers for web scraping 2026",
        capability: "search",
        buildParams: (query) => ({ query, num_results: 10 }),
      })
    ),

    vscode.commands.registerCommand("suprsonic.enrichCompany", () =>
      runToolCommand({
        prompt: "Enter company domain to enrich",
        placeHolder: "stripe.com",
        capability: "companies",
        buildParams: (domain) => ({ domain }),
      })
    ),

    vscode.commands.registerCommand("suprsonic.verifyEmail", () =>
      runToolCommand({
        prompt: "Enter email address to verify in real time",
        placeHolder: "support@suprsonic.ai",
        capability: "email-verify",
        buildParams: (email) => ({ email }),
      })
    ),

    vscode.commands.registerCommand("suprsonic.siteIntel", () =>
      runToolCommand({
        prompt: "Enter domain to inspect DNS, SSL, WHOIS & tech stack",
        placeHolder: "suprsonic.ai",
        capability: "site-intel",
        buildParams: (domain) => ({ domain, mode: "overview" }),
      })
    ),

    vscode.commands.registerCommand("suprsonic.upgrade", async () => {
      const choice = await vscode.window.showQuickPick(
        [
          { label: "Start Free 7-Day Pro Trial ($0 today, 300 credits, then $29/mo)", url: core.PRO_TRIAL_URL },
          { label: "Buy 500 Prepaid Credits ($9 one-time Starter Pack)", url: core.STARTER_PACK_URL },
          { label: "Pro Annual Pass ($290 once, 24,000 credits valid for 12 months, save $58)", url: "https://suprsonic.ai/get-api-key?buy_pack=annual_pro_290&sent_by=vscode_menu" },
        ],
        { placeHolder: "Choose a Suprsonic upgrade option" }
      );
      if (choice) {
        await vscode.env.openExternal(vscode.Uri.parse(choice.url));
      }
    })
  );

  refreshStatusBar(context, statusBar);
}

function deactivate() {}

module.exports = { activate, deactivate };
