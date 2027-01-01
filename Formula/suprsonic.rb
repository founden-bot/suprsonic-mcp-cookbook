class Suprsonic < Formula
  desc "Search the web, transcribe videos and connect agents with Suprsonic"
  homepage "https://suprsonic.ai/cli"
  url "https://github.com/founden-bot/suprsonic-mcp-cookbook/archive/refs/tags/cli-v1.1.0.tar.gz"
  sha256 "0684bc5ce6cbaf0a5131b7d54458d771b1d943e6426c1891f85bae04845d3770"
  license "MIT"
  version "1.1.0"

  depends_on "python@3.12"

  def install
    bin.install "cli/suprsonic"
  end

  def caveats
    <<~EOS
      Connect your machine in one step (25 free credits, no card required):
        suprsonic login

      Review a private checkout link for the connected account
        suprsonic topup

      Wire Suprsonic MCP into your coding assistant:
        suprsonic mcp-install claude-code
        suprsonic mcp-install cursor --write
        suprsonic mcp-install vscode --write

      Docs: https://suprsonic.ai/cli
    EOS
  end

  test do
    assert_match "suprsonic 1.1.0", shell_output("#{bin}/suprsonic --version")
    assert_match "topup", shell_output("#{bin}/suprsonic --help")
    assert_match "https://suprsonic.ai/v1/mcp", shell_output("#{bin}/suprsonic mcp-install claude-code")
  end
end
