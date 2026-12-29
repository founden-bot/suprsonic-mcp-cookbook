"use strict";
var __getOwnPropNames = Object.getOwnPropertyNames;
var __commonJS = (cb, mod) => function __require() {
  return mod || (0, cb[__getOwnPropNames(cb)[0]])((mod = { exports: {} }).exports, mod), mod.exports;
};

// ../../../../private/tmp/founden-6b2f60382734341ce6908fcc/suprsonic-cookbook/obsidian-plugin/src/core.js
var require_core = __commonJS({
  "../../../../private/tmp/founden-6b2f60382734341ce6908fcc/suprsonic-cookbook/obsidian-plugin/src/core.js"(exports2, module2) {
    "use strict";
    var PLUGIN_VERSION = "1.0.0";
    var DEFAULT_BASE_URL = "https://suprsonic.ai";
    var USER_AGENT = `suprsonic-obsidian/${PLUGIN_VERSION}`;
    var DEVICE_GRANT_TYPE = "urn:ietf:params:oauth:grant-type:device_code";
    var STARTER_PACK_URL = "https://suprsonic.ai/get-api-key?buy_pack=starter_500&sent_by=obsidian_402";
    var PRO_TRIAL_URL = "https://suprsonic.ai/app/subscription?plan=pro&screen_hint=signup&sent_by=obsidian_402";
    function normalizeBaseUrl(raw) {
      return String(raw || DEFAULT_BASE_URL).trim().replace(/\/+$/, "");
    }
    function extract402Links(payload) {
      const sources = [];
      if (payload && typeof payload === "object") {
        sources.push(payload);
        for (const k of ["detail", "error", "data"]) {
          if (payload[k] && typeof payload[k] === "object") sources.push(payload[k]);
        }
      }
      let packUrl = "";
      let planUrl = "";
      for (const src of sources) {
        if (!packUrl) {
          for (const f of ["pack_pay_link", "pack_pay_url", "buy_credits_url", "checkout_url", "payment_url"]) {
            if (typeof src[f] === "string" && src[f].startsWith("http")) {
              packUrl = src[f];
              break;
            }
          }
        }
        if (!planUrl) {
          for (const f of ["plan_pay_link", "plan_pay_url", "trial_url", "pro_trial_url"]) {
            if (typeof src[f] === "string" && src[f].startsWith("http")) {
              planUrl = src[f];
              break;
            }
          }
        }
      }
      return { packUrl: packUrl || STARTER_PACK_URL, planUrl: planUrl || PRO_TRIAL_URL };
    }
    function extractErrorMessage(status, payload) {
      if (payload && typeof payload === "object") {
        if (typeof payload.detail === "string" && payload.detail.trim()) return payload.detail.trim();
        if (payload.detail && typeof payload.detail === "object") {
          const m = payload.detail.detail || payload.detail.title || payload.detail.message;
          if (m) return String(m);
        }
        if (payload.error && typeof payload.error === "object") {
          const m = payload.error.detail || payload.error.title || payload.error.message;
          if (m) return String(m);
        }
        if (payload.title) return String(payload.title);
        if (payload.message) return String(payload.message);
      }
      return `Suprsonic API failed (HTTP ${status})`;
    }
    function sanitizeNoteTitle(raw, fallback = "Suprsonic Note") {
      const clean = String(raw || "").replace(/[\\/:*?"<>|#^\[\]]+/g, " ").replace(/\s+/g, " ").trim().slice(0, 90);
      return clean || fallback;
    }
    function buildClippedNoteMarkdown({ url, title, markdown, clippedAtIso }) {
      const safeTitle = String(title || url).replace(/"/g, "'");
      const dateStr = clippedAtIso || (/* @__PURE__ */ new Date()).toISOString();
      return [
        "---",
        `title: "${safeTitle}"`,
        `source: "${url}"`,
        `clipped_at: "${dateStr}"`,
        "clipped_by: suprsonic",
        "---",
        "",
        `# ${title || url}`,
        "",
        String(markdown || "").trim(),
        ""
      ].join("\n");
    }
    function buildTranscriptMarkdown({ url, title, transcript, clippedAtIso }) {
      const safeTitle = String(title || "Video Transcript").replace(/"/g, "'");
      const dateStr = clippedAtIso || (/* @__PURE__ */ new Date()).toISOString();
      return [
        "---",
        `title: "${safeTitle}"`,
        `source: "${url}"`,
        `transcribed_at: "${dateStr}"`,
        "transcribed_by: suprsonic",
        "---",
        "",
        `# ${title || "Video Transcript"}`,
        "",
        `Source: ${url}`,
        "",
        String(transcript || "").trim(),
        ""
      ].join("\n");
    }
    function buildSearchCitationsMarkdown(query, results) {
      const lines = [`## Google Search: ${query}`, ""];
      (results || []).forEach((hit, idx) => {
        const title = hit.title || hit.url || hit.link || `Result ${idx + 1}`;
        const link = hit.url || hit.link || "";
        const snippet = hit.snippet || hit.description || "";
        lines.push(`${idx + 1}. [${title}](${link})${snippet ? ` - ${snippet}` : ""}`);
      });
      lines.push("");
      return lines.join("\n");
    }
    async function parseJsonSafe(resp) {
      const text = await resp.text();
      if (!text.trim()) return {};
      try {
        const parsed = JSON.parse(text);
        return parsed && typeof parsed === "object" ? parsed : { detail: String(parsed) };
      } catch {
        return { detail: text.slice(0, 400) };
      }
    }
    async function callAgent({ capability, params, apiKey, baseUrl = DEFAULT_BASE_URL, fetchImpl = fetch }) {
      const resp = await fetchImpl(`${normalizeBaseUrl(baseUrl)}/v1/agent`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${apiKey}`,
          "Content-Type": "application/json",
          Accept: "application/json",
          "User-Agent": USER_AGENT
        },
        body: JSON.stringify({ capability, params })
      });
      const body = await parseJsonSafe(resp);
      if (!resp.ok || body.success === false) {
        const err = new Error(extractErrorMessage(resp.status, body));
        err.status = resp.status;
        err.payload = body;
        if (resp.status === 402) err.billingLinks = extract402Links(body);
        throw err;
      }
      return body;
    }
    async function getAccount({ apiKey, baseUrl = DEFAULT_BASE_URL, fetchImpl = fetch }) {
      const resp = await fetchImpl(`${normalizeBaseUrl(baseUrl)}/v1/account`, {
        method: "GET",
        headers: {
          Authorization: `Bearer ${apiKey}`,
          Accept: "application/json",
          "User-Agent": USER_AGENT
        }
      });
      if (resp.status === 401 || resp.status === 403) return null;
      const body = await parseJsonSafe(resp);
      if (!resp.ok) {
        const err = new Error(extractErrorMessage(resp.status, body));
        err.status = resp.status;
        throw err;
      }
      return body.data && typeof body.data === "object" ? body.data : body;
    }
    async function startDeviceLogin({ baseUrl = DEFAULT_BASE_URL, fetchImpl = fetch } = {}) {
      const resp = await fetchImpl(`${normalizeBaseUrl(baseUrl)}/v1/oauth/device`, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
          Accept: "application/json",
          "User-Agent": USER_AGENT
        },
        body: new URLSearchParams({ client_id: "suprsonic-obsidian" }).toString()
      });
      const body = await parseJsonSafe(resp);
      if (!resp.ok || !body.device_code) {
        throw new Error(body.error_description || extractErrorMessage(resp.status, body));
      }
      return body;
    }
    async function pollDeviceToken({
      tokenEndpoint,
      deviceCode,
      intervalSeconds = 5,
      expiresInSeconds = 600,
      isCancelled = () => false,
      sleepImpl = (ms) => new Promise((r) => setTimeout(r, ms)),
      fetchImpl = fetch
    }) {
      let intervalMs = Math.max(1, Number(intervalSeconds) || 5) * 1e3;
      const deadline = Date.now() + Math.max(10, Number(expiresInSeconds) || 600) * 1e3;
      while (Date.now() < deadline) {
        if (isCancelled()) return null;
        await sleepImpl(intervalMs);
        if (isCancelled()) return null;
        const resp = await fetchImpl(tokenEndpoint, {
          method: "POST",
          headers: {
            "Content-Type": "application/x-www-form-urlencoded",
            Accept: "application/json",
            "User-Agent": USER_AGENT
          },
          body: new URLSearchParams({ grant_type: DEVICE_GRANT_TYPE, device_code: deviceCode }).toString()
        });
        const body = await parseJsonSafe(resp);
        if (body.access_token) return String(body.access_token);
        if (body.error === "slow_down") intervalMs += 5e3;
        else if (body.error === "access_denied" || body.error === "expired_token" || body.error === "invalid_grant") {
          throw new Error(body.error_description || body.error);
        }
      }
      throw new Error("Browser sign-in timed out. Run Suprsonic: Sign In again.");
    }
    module2.exports = {
      PLUGIN_VERSION,
      DEFAULT_BASE_URL,
      USER_AGENT,
      STARTER_PACK_URL,
      PRO_TRIAL_URL,
      normalizeBaseUrl,
      extract402Links,
      extractErrorMessage,
      sanitizeNoteTitle,
      buildClippedNoteMarkdown,
      buildTranscriptMarkdown,
      buildSearchCitationsMarkdown,
      callAgent,
      getAccount,
      startDeviceLogin,
      pollDeviceToken
    };
  }
});

// ../../../../private/tmp/founden-6b2f60382734341ce6908fcc/suprsonic-cookbook/obsidian-plugin/src/main.js
var { Modal, Notice, Plugin, PluginSettingTab, Setting, normalizePath } = require("obsidian");
var core = require_core();
var DEFAULT_SETTINGS = {
  apiKey: "",
  baseUrl: core.DEFAULT_BASE_URL,
  clipFolder: "Clippings",
  includeTimestamps: true
};
function readDesktopDiskKey() {
  try {
    const fs = require("node:fs");
    const os = require("node:os");
    const path = require("node:path");
    const root = process.env.XDG_CONFIG_HOME || path.join(os.homedir(), ".config");
    return fs.readFileSync(path.join(root, "suprsonic", "key"), "utf8").trim();
  } catch {
    return "";
  }
}
function saveDesktopDiskKey(key) {
  try {
    const fs = require("node:fs");
    const os = require("node:os");
    const path = require("node:path");
    const root = process.env.XDG_CONFIG_HOME || path.join(os.homedir(), ".config");
    const dest = path.join(root, "suprsonic", "key");
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.writeFileSync(dest, `${key.trim()}
`, { mode: 384 });
  } catch {
  }
}
var TextPromptModal = class extends Modal {
  constructor(app, { title, placeholder, submitLabel, defaultValue = "", onSubmit }) {
    super(app);
    this.titleText = title;
    this.placeholder = placeholder;
    this.submitLabel = submitLabel;
    this.defaultValue = defaultValue;
    this.onSubmit = onSubmit;
  }
  onOpen() {
    const { contentEl } = this;
    contentEl.empty();
    contentEl.createEl("h3", { text: this.titleText });
    const input = contentEl.createEl("input", {
      type: "text",
      cls: "suprsonic-modal-input",
      placeholder: this.placeholder,
      value: this.defaultValue
    });
    const actions = contentEl.createDiv({ cls: "suprsonic-modal-actions" });
    const cancelBtn = actions.createEl("button", { text: "Cancel" });
    const okBtn = actions.createEl("button", { text: this.submitLabel, cls: "mod-cta" });
    const submit = () => {
      const val = input.value.trim();
      if (!val) return;
      this.close();
      this.onSubmit(val);
    };
    cancelBtn.addEventListener("click", () => this.close());
    okBtn.addEventListener("click", submit);
    input.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter") {
        ev.preventDefault();
        submit();
      }
    });
    setTimeout(() => input.focus(), 20);
  }
};
var BillingModal = class extends Modal {
  constructor(app, message, links) {
    super(app);
    this.message = message;
    this.links = links || { planUrl: core.PRO_TRIAL_URL, packUrl: core.STARTER_PACK_URL };
  }
  onOpen() {
    const { contentEl } = this;
    contentEl.empty();
    contentEl.createEl("h3", { text: "Suprsonic Credits Exhausted" });
    contentEl.createEl("p", { text: this.message });
    const box = contentEl.createDiv({ cls: "suprsonic-billing-actions" });
    const trialBtn = box.createEl("button", { text: "Start Free 7-Day Pro Trial ($0 Today, 300 Credits)", cls: "mod-cta" });
    const packBtn = box.createEl("button", { text: "Buy 500 Prepaid Credits ($9 Starter Pack)" });
    trialBtn.addEventListener("click", () => {
      window.open(this.links.planUrl, "_blank");
      this.close();
    });
    packBtn.addEventListener("click", () => {
      window.open(this.links.packUrl, "_blank");
      this.close();
    });
  }
};
var SuprsonicSettingTab = class extends PluginSettingTab {
  constructor(app, plugin) {
    super(app, plugin);
    this.plugin = plugin;
  }
  display() {
    const { containerEl } = this;
    containerEl.empty();
    containerEl.createEl("h2", { text: "Suprsonic Settings" });
    new Setting(containerEl).setName("Connect Suprsonic Account").setDesc("Sign in via browser (25 free credits, no card required). Mirrors key to ~/.config/suprsonic/key on desktop.").addButton(
      (btn) => btn.setButtonText("Sign In in Browser").setCta().onClick(() => this.plugin.runDeviceSignIn())
    );
    new Setting(containerEl).setName("Suprsonic API Key").setDesc("Optional manual override (omk_...). Leave blank if using browser sign-in or ~/.config/suprsonic/key.").addText(
      (text) => text.setPlaceholder("omk_...").setValue(this.plugin.settings.apiKey).onChange(async (value) => {
        this.plugin.settings.apiKey = value.trim();
        await this.plugin.saveSettings();
      })
    );
    new Setting(containerEl).setName("Clipped Notes Folder").setDesc("Vault folder where clipped pages and transcripts are saved (leave blank for vault root).").addText(
      (text) => text.setPlaceholder("Clippings").setValue(this.plugin.settings.clipFolder).onChange(async (value) => {
        this.plugin.settings.clipFolder = value.trim();
        await this.plugin.saveSettings();
      })
    );
    new Setting(containerEl).setName("Include Transcript Timestamps").setDesc("Include timestamps when inserting YouTube or TikTok transcripts.").addToggle(
      (toggle) => toggle.setValue(this.plugin.settings.includeTimestamps).onChange(async (value) => {
        this.plugin.settings.includeTimestamps = value;
        await this.plugin.saveSettings();
      })
    );
    new Setting(containerEl).setName("Credits & Plans").setDesc("Failed calls cost 0 credits. Start a Free 7-day Pro trial ($0 today) or buy prepaid packs (valid for 12 months) from $9.").addButton(
      (btn) => btn.setButtonText("7-Day Pro Trial").onClick(() => window.open(core.PRO_TRIAL_URL, "_blank"))
    ).addButton(
      (btn) => btn.setButtonText("$9 Starter Pack (500 cr)").onClick(() => window.open(core.STARTER_PACK_URL, "_blank"))
    );
  }
};
var SuprsonicPlugin = class extends Plugin {
  async onload() {
    await this.loadSettings();
    this.addSettingTab(new SuprsonicSettingTab(this.app, this));
    this.addCommand({
      id: "suprsonic-sign-in",
      name: "Sign In (25 Free Credits, No Card)",
      callback: () => this.runDeviceSignIn()
    });
    this.addCommand({
      id: "suprsonic-clip-url",
      name: "Clip URL to Clean Markdown Note",
      callback: () => this.promptAndClipUrl()
    });
    this.addCommand({
      id: "suprsonic-video-transcript",
      name: "Insert YouTube or TikTok Transcript",
      editorCallback: (editor) => this.promptAndInsertTranscript(editor),
      callback: () => this.promptAndInsertTranscript(null)
    });
    this.addCommand({
      id: "suprsonic-google-search",
      name: "Google Search & Insert Cited Links",
      editorCallback: (editor) => this.promptAndSearch(editor),
      callback: () => this.promptAndSearch(null)
    });
    this.addCommand({
      id: "suprsonic-enrich-company",
      name: "Enrich Company into Note",
      callback: () => this.promptAndEnrichCompany()
    });
    this.addCommand({
      id: "suprsonic-check-credits",
      name: "Check Account & Credits",
      callback: () => this.checkCredits()
    });
  }
  getApiKey() {
    return (this.settings.apiKey || "").trim() || readDesktopDiskKey();
  }
  async loadSettings() {
    this.settings = Object.assign({}, DEFAULT_SETTINGS, await this.loadData());
  }
  async saveSettings() {
    await this.saveData(this.settings);
  }
  handleApiError(err) {
    if (err && err.status === 402) {
      new BillingModal(this.app, err.message, err.billingLinks).open();
      return;
    }
    new Notice(`Suprsonic: ${err && err.message ? err.message : String(err)}`, 7e3);
  }
  async ensureKey() {
    const key = this.getApiKey();
    if (key) return key;
    new Notice("Sign in to Suprsonic first (25 free credits, no card). Starting browser sign-in...", 5e3);
    await this.runDeviceSignIn();
    return this.getApiKey();
  }
  async runDeviceSignIn() {
    try {
      const started = await core.startDeviceLogin({ baseUrl: this.settings.baseUrl });
      const verifyUrl = started.verification_uri_complete || started.verification_uri;
      if (verifyUrl) window.open(verifyUrl, "_blank");
      new Notice(`Approve Suprsonic in your browser (code ${started.user_code || ""})...`, 8e3);
      const token = await core.pollDeviceToken({
        tokenEndpoint: started.token_endpoint || `${core.normalizeBaseUrl(this.settings.baseUrl)}/v1/oauth/token`,
        deviceCode: started.device_code,
        intervalSeconds: started.interval,
        expiresInSeconds: started.expires_in
      });
      if (!token) return;
      this.settings.apiKey = token;
      await this.saveSettings();
      saveDesktopDiskKey(token);
      new Notice("Connected to Suprsonic! Ready to clip pages & transcripts.", 5e3);
    } catch (err) {
      this.handleApiError(err);
    }
  }
  async createVaultNote(rawTitle, content) {
    const safeName = core.sanitizeNoteTitle(rawTitle);
    const folder = (this.settings.clipFolder || "").trim().replace(/^\/+|\/+$/g, "");
    if (folder) {
      const existing = this.app.vault.getAbstractFileByPath(normalizePath(folder));
      if (!existing) await this.app.vault.createFolder(normalizePath(folder));
    }
    let filePath = normalizePath(folder ? `${folder}/${safeName}.md` : `${safeName}.md`);
    if (this.app.vault.getAbstractFileByPath(filePath)) {
      filePath = normalizePath(folder ? `${folder}/${safeName} ${Date.now()}.md` : `${safeName} ${Date.now()}.md`);
    }
    const file = await this.app.vault.create(filePath, content);
    await this.app.workspace.getLeaf(false).openFile(file);
    return file;
  }
  async promptAndClipUrl() {
    const apiKey = await this.ensureKey();
    if (!apiKey) return;
    new TextPromptModal(this.app, {
      title: "Suprsonic: Clip URL to Clean Markdown Note",
      placeholder: "https://example.com/article",
      submitLabel: "Clip to Note",
      onSubmit: async (url) => {
        new Notice("Suprsonic: scraping webpage to Markdown...", 4e3);
        try {
          const res = await core.callAgent({
            capability: "scrape",
            params: { url, output: "markdown" },
            apiKey,
            baseUrl: this.settings.baseUrl
          });
          const data = res.data || {};
          const title = data.title || new URL(url).hostname;
          const md = data.markdown || data.content || data.html || JSON.stringify(data, null, 2);
          const note = core.buildClippedNoteMarkdown({ url, title, markdown: md });
          await this.createVaultNote(title, note);
          new Notice(`Clipped "${title}" to vault.`, 4e3);
        } catch (err) {
          this.handleApiError(err);
        }
      }
    }).open();
  }
  async promptAndInsertTranscript(editor) {
    const apiKey = await this.ensureKey();
    if (!apiKey) return;
    new TextPromptModal(this.app, {
      title: "Suprsonic: Get YouTube or TikTok Transcript",
      placeholder: "https://www.youtube.com/watch?v=jNQXAC9IVRw",
      submitLabel: "Fetch Transcript",
      onSubmit: async (url) => {
        new Notice("Suprsonic: fetching video transcript...", 4e3);
        try {
          const res = await core.callAgent({
            capability: "video-info",
            params: { url, captions: "en", caption_times: Boolean(this.settings.includeTimestamps) },
            apiKey,
            baseUrl: this.settings.baseUrl
          });
          const data = res.data || {};
          const text = typeof data.captions === "string" ? data.captions : data.captions && typeof data.captions === "object" ? data.captions.text || data.captions.transcript || "" : data.transcript || "";
          if (!String(text).trim()) {
            new Notice("No captions available for this video (0 credits charged).", 5e3);
            return;
          }
          const title = data.title || "Video Transcript";
          if (editor) {
            editor.replaceSelection(`
## ${title}

Source: ${url}

${String(text).trim()}
`);
            new Notice("Inserted transcript into active note.", 4e3);
          } else {
            const note = core.buildTranscriptMarkdown({ url, title, transcript: text });
            await this.createVaultNote(title, note);
            new Notice(`Saved transcript "${title}" to vault.`, 4e3);
          }
        } catch (err) {
          this.handleApiError(err);
        }
      }
    }).open();
  }
  async promptAndSearch(editor) {
    const apiKey = await this.ensureKey();
    if (!apiKey) return;
    new TextPromptModal(this.app, {
      title: "Suprsonic: Google Search & Insert Cited Links",
      placeholder: "best MCP servers for research",
      submitLabel: "Search Google",
      onSubmit: async (query) => {
        new Notice("Suprsonic: searching Google SERP...", 4e3);
        try {
          const res = await core.callAgent({
            capability: "search",
            params: { query, num_results: 10, mode: "serp" },
            apiKey,
            baseUrl: this.settings.baseUrl
          });
          const data = res.data || {};
          const hits = data.results || data.organic_results || [];
          const md = core.buildSearchCitationsMarkdown(query, hits);
          if (editor) {
            editor.replaceSelection(`
${md}`);
            new Notice(`Inserted ${hits.length} Google citations.`, 4e3);
          } else {
            await this.createVaultNote(`Search - ${query}`, md);
            new Notice(`Saved ${hits.length} search results to vault.`, 4e3);
          }
        } catch (err) {
          this.handleApiError(err);
        }
      }
    }).open();
  }
  async promptAndEnrichCompany() {
    const apiKey = await this.ensureKey();
    if (!apiKey) return;
    new TextPromptModal(this.app, {
      title: "Suprsonic: Enrich Company into Note",
      placeholder: "stripe.com",
      submitLabel: "Enrich Company",
      onSubmit: async (rawDomain) => {
        const domain = rawDomain.replace(/^https?:\/\//i, "").replace(/\/.*$/, "");
        new Notice(`Suprsonic: enriching ${domain}...`, 4e3);
        try {
          const res = await core.callAgent({
            capability: "companies",
            params: { domain },
            apiKey,
            baseUrl: this.settings.baseUrl
          });
          const data = res.data || {};
          const name = data.name || data.company_name || domain;
          const note = `# ${name}

Domain: ${domain}

\`\`\`json
${JSON.stringify(data, null, 2)}
\`\`\`
`;
          await this.createVaultNote(`Company - ${name}`, note);
          new Notice(`Saved company brief for ${name}.`, 4e3);
        } catch (err) {
          this.handleApiError(err);
        }
      }
    }).open();
  }
  async checkCredits() {
    const apiKey = await this.ensureKey();
    if (!apiKey) return;
    try {
      const acct = await core.getAccount({ apiKey, baseUrl: this.settings.baseUrl });
      if (!acct) {
        new Notice("Saved Suprsonic API key is invalid. Run Suprsonic: Sign In.", 6e3);
        return;
      }
      const credits = Number(acct.credits || 0).toLocaleString("en-US");
      new Notice(`Suprsonic: ${acct.email || "Connected"} | ${credits} credits left (${acct.plan || "free"} plan)`, 6e3);
    } catch (err) {
      this.handleApiError(err);
    }
  }
};
module.exports = SuprsonicPlugin;
