#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Suprsonic: Get Video Transcript
# @raycast.mode fullOutput
#
# Optional parameters:
# @raycast.icon https://suprsonic.ai/images/suprsonic/suprsonic_orb_app_icon.png
# @raycast.packageName Suprsonic
# @raycast.argument1 { "type": "text", "placeholder": "YouTube or TikTok URL" }
#
# Documentation:
# @raycast.description Pull YouTube or TikTok captions with timestamps using Suprsonic (1 credit).
# @raycast.author Suprsonic
# @raycast.authorURL https://suprsonic.ai/raycast

if ! command -v suprsonic >/dev/null 2>&1; then
  echo "Install the Suprsonic CLI first:"
  echo "  brew tap founden-bot/suprsonic https://github.com/founden-bot/suprsonic-mcp-cookbook.git"
  echo "  brew install founden-bot/suprsonic/suprsonic && suprsonic login"
  exit 1
fi

suprsonic transcript "$1" --timestamps
