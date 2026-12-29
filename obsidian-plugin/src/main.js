"use strict";

const { Modal, Notice, Plugin, PluginSettingTab, Setting, normalizePath } = require("obsidian");
const core = require("./core");

const DEFAULT_SETTINGS = {
  apiKey: "",
  baseUrl: core.DEFAULT_BASE_URL,
  clipFolder: "Clippings",
  includeTimestamps: true,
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
    fs.writeFileSync(dest, `${key.trim()}\n`, { mode: 0o600 });
  } catch {
    // Mobile or sandboxed Obsidian: settings data.json is primary.
  }
}

class TextPromptModal extends Modal {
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
      value: this.defaultValue,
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
}

class BillingModal extends Modal {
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
}

class SuprsonicSettingTab extends PluginSettingTab {
  constructor(app, plugin) {
    super(app, plugin);
    this.plugin = plugin;
  }

  display() {
    const { containerEl } = this;
    containerEl.empty();
    containerEl.createEl("h2", { text: "Suprsonic Settings" });

    new Setting(containerEl)
      .setName("Connect Suprsonic Account")
      .setDesc("Sign in via browser (25 free credits, no card required). Mirrors key to ~/.config/suprsonic/key on desktop.")
      .addButton((btn) =>
        btn
          .setButtonText("Sign In in Browser")
          .setCta()
          .onClick(() => this.plugin.runDeviceSignIn())
      );

    new Setting(containerEl)
      .setName("Suprsonic API Key")
      .setDesc("Optional manual override (omk_...). Leave blank if using browser sign-in or ~/.config/suprsonic/key.")
      .addText((text) =>
        text
          .setPlaceholder("omk_...")
          .setValue(this.plugin.settings.apiKey)
          .onChange(async (value) => {
            this.plugin.settings.apiKey = value.trim();
            await this.plugin.saveSettings();
          })
      );

    new Setting(containerEl)
      .setName("Clipped Notes Folder")
      .setDesc("Vault folder where clipped pages and transcripts are saved (leave blank for vault root).")
      .addText((text) =>
        text
          .setPlaceholder("Clippings")
          .setValue(this.plugin.settings.clipFolder)
          .onChange(async (value) => {
            this.plugin.settings.clipFolder = value.trim();
            await this.plugin.saveSettings();
          })
      );

    new Setting(containerEl)
      .setName("Include Transcript Timestamps")
      .setDesc("Include timestamps when inserting YouTube or TikTok transcripts.")
      .addToggle((toggle) =>
        toggle.setValue(this.plugin.settings.includeTimestamps).onChange(async (value) => {
          this.plugin.settings.includeTimestamps = value;
          await this.plugin.saveSettings();
        })
      );

    new Setting(containerEl)
      .setName("Credits & Plans")
      .setDesc("Failed calls cost 0 credits. Start a Free 7-day Pro trial ($0 today) or buy prepaid packs (valid for 12 months) from $9.")
      .addButton((btn) =>
        btn.setButtonText("7-Day Pro Trial").onClick(() => window.open(core.PRO_TRIAL_URL, "_blank"))
      )
      .addButton((btn) =>
        btn.setButtonText("$9 Starter Pack (500 cr)").onClick(() => window.open(core.STARTER_PACK_URL, "_blank"))
      );
  }
}

class SuprsonicPlugin extends Plugin {
  async onload() {
    await this.loadSettings();
    this.addSettingTab(new SuprsonicSettingTab(this.app, this));

    this.addCommand({
      id: "suprsonic-sign-in",
      name: "Sign In (25 Free Credits, No Card)",
      callback: () => this.runDeviceSignIn(),
    });

    this.addCommand({
      id: "suprsonic-clip-url",
      name: "Clip URL to Clean Markdown Note",
      callback: () => this.promptAndClipUrl(),
    });

    this.addCommand({
      id: "suprsonic-video-transcript",
      name: "Insert YouTube or TikTok Transcript",
      editorCallback: (editor) => this.promptAndInsertTranscript(editor),
      callback: () => this.promptAndInsertTranscript(null),
    });

    this.addCommand({
      id: "suprsonic-google-search",
      name: "Google Search & Insert Cited Links",
      editorCallback: (editor) => this.promptAndSearch(editor),
      callback: () => this.promptAndSearch(null),
    });

    this.addCommand({
      id: "suprsonic-enrich-company",
      name: "Enrich Company into Note",
      callback: () => this.promptAndEnrichCompany(),
    });

    this.addCommand({
      id: "suprsonic-check-credits",
      name: "Check Account & Credits",
      callback: () => this.checkCredits(),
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
    new Notice(`Suprsonic: ${err && err.message ? err.message : String(err)}`, 7000);
  }

  async ensureKey() {
    const key = this.getApiKey();
    if (key) return key;
    new Notice("Sign in to Suprsonic first (25 free credits, no card). Starting browser sign-in...", 5000);
    await this.runDeviceSignIn();
    return this.getApiKey();
  }

  async runDeviceSignIn() {
    try {
      const started = await core.startDeviceLogin({ baseUrl: this.settings.baseUrl });
      const verifyUrl = started.verification_uri_complete || started.verification_uri;
      if (verifyUrl) window.open(verifyUrl, "_blank");
      new Notice(`Approve Suprsonic in your browser (code ${started.user_code || ""})...`, 8000);
      const token = await core.pollDeviceToken({
        tokenEndpoint: started.token_endpoint || `${core.normalizeBaseUrl(this.settings.baseUrl)}/v1/oauth/token`,
        deviceCode: started.device_code,
        intervalSeconds: started.interval,
        expiresInSeconds: started.expires_in,
      });
      if (!token) return;
      this.settings.apiKey = token;
      await this.saveSettings();
      saveDesktopDiskKey(token);
      new Notice("Connected to Suprsonic! Ready to clip pages & transcripts.", 5000);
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
        new Notice("Suprsonic: scraping webpage to Markdown...", 4000);
        try {
          const res = await core.callAgent({
            capability: "scrape",
            params: { url, output: "markdown" },
            apiKey,
            baseUrl: this.settings.baseUrl,
          });
          const data = res.data || {};
          const title = data.title || new URL(url).hostname;
          const md = data.markdown || data.content || data.html || JSON.stringify(data, null, 2);
          const note = core.buildClippedNoteMarkdown({ url, title, markdown: md });
          await this.createVaultNote(title, note);
          new Notice(`Clipped "${title}" to vault.`, 4000);
        } catch (err) {
          this.handleApiError(err);
        }
      },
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
        new Notice("Suprsonic: fetching video transcript...", 4000);
        try {
          const res = await core.callAgent({
            capability: "video-info",
            params: { url, captions: "en", caption_times: Boolean(this.settings.includeTimestamps) },
            apiKey,
            baseUrl: this.settings.baseUrl,
          });
          const data = res.data || {};
          const text =
            typeof data.captions === "string"
              ? data.captions
              : data.captions && typeof data.captions === "object"
                ? data.captions.text || data.captions.transcript || ""
                : data.transcript || "";
          if (!String(text).trim()) {
            new Notice("No captions available for this video (0 credits charged).", 5000);
            return;
          }
          const title = data.title || "Video Transcript";
          if (editor) {
            editor.replaceSelection(`\n## ${title}\n\nSource: ${url}\n\n${String(text).trim()}\n`);
            new Notice("Inserted transcript into active note.", 4000);
          } else {
            const note = core.buildTranscriptMarkdown({ url, title, transcript: text });
            await this.createVaultNote(title, note);
            new Notice(`Saved transcript "${title}" to vault.`, 4000);
          }
        } catch (err) {
          this.handleApiError(err);
        }
      },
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
        new Notice("Suprsonic: searching Google SERP...", 4000);
        try {
          const res = await core.callAgent({
            capability: "search",
            params: { query, num_results: 10, mode: "serp" },
            apiKey,
            baseUrl: this.settings.baseUrl,
          });
          const data = res.data || {};
          const hits = data.results || data.organic_results || [];
          const md = core.buildSearchCitationsMarkdown(query, hits);
          if (editor) {
            editor.replaceSelection(`\n${md}`);
            new Notice(`Inserted ${hits.length} Google citations.`, 4000);
          } else {
            await this.createVaultNote(`Search - ${query}`, md);
            new Notice(`Saved ${hits.length} search results to vault.`, 4000);
          }
        } catch (err) {
          this.handleApiError(err);
        }
      },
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
        new Notice(`Suprsonic: enriching ${domain}...`, 4000);
        try {
          const res = await core.callAgent({
            capability: "companies",
            params: { domain },
            apiKey,
            baseUrl: this.settings.baseUrl,
          });
          const data = res.data || {};
          const name = data.name || data.company_name || domain;
          const note = `# ${name}\n\nDomain: ${domain}\n\n\`\`\`json\n${JSON.stringify(data, null, 2)}\n\`\`\`\n`;
          await this.createVaultNote(`Company - ${name}`, note);
          new Notice(`Saved company brief for ${name}.`, 4000);
        } catch (err) {
          this.handleApiError(err);
        }
      },
    }).open();
  }

  async checkCredits() {
    const apiKey = await this.ensureKey();
    if (!apiKey) return;
    try {
      const acct = await core.getAccount({ apiKey, baseUrl: this.settings.baseUrl });
      if (!acct) {
        new Notice("Saved Suprsonic API key is invalid. Run Suprsonic: Sign In.", 6000);
        return;
      }
      const credits = Number(acct.credits || 0).toLocaleString("en-US");
      new Notice(`Suprsonic: ${acct.email || "Connected"} | ${credits} credits left (${acct.plan || "free"} plan)`, 6000);
    } catch (err) {
      this.handleApiError(err);
    }
  }
}

module.exports = SuprsonicPlugin;
