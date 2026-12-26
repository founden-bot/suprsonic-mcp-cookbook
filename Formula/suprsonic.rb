class Suprsonic < Formula
  desc "CLI for Suprsonic 28 AI agent, web scrape, video transcript, SERP & MCP APIs"
  homepage "https://suprsonic.ai/cli"
  url "https://github.com/founden-bot/suprsonic-mcp-cookbook/archive/refs/tags/v0.12.0.tar.gz"
  sha256 "b241da04ec35bd9068db94585669c71019916c0791fdc32de57ee27eca4f4d4d"
  license "MIT"
  version "1.0.0"

  depends_on "python@3.12"

  def install
    bin.install "cli/suprsonic"
  end

  def caveats
    <<~EOS
      Connect your machine in one step (25 free credits, no card required):
        suprsonic login

      Wire Suprsonic MCP into your coding assistant:
        suprsonic mcp-install claude-code
        suprsonic mcp-install cursor --write
        suprsonic mcp-install vscode --write

      Docs: https://suprsonic.ai/cli
    EOS
  end

  test do
    assert_match "suprsonic 1.0.0", shell_output("#{bin}/suprsonic --version")
    assert_match "https://suprsonic.ai/v1/mcp", shell_output("#{bin}/suprsonic mcp-install claude-code")
  end
end
