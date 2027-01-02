# frozen_string_literal: true

require_relative "lib/suprsonic/version"

Gem::Specification.new do |spec|
  spec.name          = "suprsonic"
  spec.version       = Suprsonic::VERSION
  spec.authors       = ["Suprsonic (O-mega Enterprise, Inc.)"]
  spec.email         = ["support@suprsonic.ai"]

  spec.summary       = "One pay-on-success API key for Ruby & Rails AI agents: Search, Anti-Bot Scrape, Video Downloads/Transcripts, Enrichment, Speech & Images."
  spec.description   = "Zero-dependency Ruby SDK, CLI, and RubyLLM/Rails/Sidekiq tool client for Suprsonic (https://suprsonic.ai). Call Google Search, anti-bot JS-to-Markdown scraping, YouTube/TikTok/IG/FB video downloads & captions, B2B company/email enrichment, text-to-speech, and image generation with one API key. Failed calls cost 0 credits."
  spec.homepage      = "https://suprsonic.ai/integrations/ruby"
  spec.license       = "MIT"
  spec.required_ruby_version = ">= 3.0.0"

  spec.metadata["homepage_uri"]      = spec.homepage
  spec.metadata["source_code_uri"]   = "https://github.com/founden-bot/suprsonic-mcp-cookbook"
  spec.metadata["documentation_uri"] = "https://suprsonic.ai/docs/api"
  spec.metadata["bug_tracker_uri"]   = "https://suprsonic.ai/support"

  spec.files         = Dir["lib/**/*.rb", "exe/*", "README.md", "LICENSE.txt"]
  spec.bindir        = "exe"
  spec.executables   = ["suprsonic"]
  spec.require_paths = ["lib"]
end
