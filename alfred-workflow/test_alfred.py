"""Unit tests for the zero-dependency Suprsonic Alfred 5 workflow."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import suprsonic_alfred as mod


class TestSuprsonicAlfred(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.old_xdg = os.environ.get("XDG_CONFIG_HOME")
        os.environ["XDG_CONFIG_HOME"] = self.tmp.name

    def tearDown(self) -> None:
        if self.old_xdg is None:
            os.environ.pop("XDG_CONFIG_HOME", None)
        else:
            os.environ["XDG_CONFIG_HOME"] = self.old_xdg
        self.tmp.cleanup()

    def test_unauthenticated_shows_login_and_trial(self) -> None:
        res = mod.build_filter_response("", api_key="")
        titles = [i["title"] for i in res["items"]]
        self.assertTrue(any("Sign In" in t for t in titles))
        self.assertTrue(any("Pro Trial" in t for t in titles))

    def test_empty_query_lists_commands(self) -> None:
        res = mod.build_filter_response("", api_key="omk_test")
        titles = [i["title"] for i in res["items"]]
        self.assertIn("ss scrape <url>", titles)
        self.assertIn("ss tx <youtube-or-tiktok-url>", titles)
        self.assertIn("ss search <query>", titles)

    def test_search_filter_returns_serp_and_cmd_scrape_mod(self) -> None:
        def fake_transport(method, url, **kwargs):
            return 200, {"success": True, "data": {"results": [{"title": "Suprsonic", "url": "https://suprsonic.ai", "snippet": "API"}]}}

        res = mod.build_filter_response("search mcp server", api_key="omk_test", transport=fake_transport)
        item = res["items"][0]
        self.assertEqual(item["title"], "Suprsonic")
        self.assertEqual(json.loads(item["arg"])["action"], "open")
        self.assertEqual(json.loads(item["mods"]["cmd"]["arg"])["action"], "scrape")

    def test_search_402_surfaces_trial_and_pack_items(self) -> None:
        def fake_transport(method, url, **kwargs):
            return 402, {"detail": {"pack_pay_link": "https://suprsonic.ai/pay/p", "plan_pay_link": "https://suprsonic.ai/pay/t"}}

        res = mod.build_filter_response("search test", api_key="omk_test", transport=fake_transport)
        urls = [json.loads(i["arg"])["value"] for i in res["items"]]
        self.assertIn("https://suprsonic.ai/pay/t", urls)
        self.assertIn("https://suprsonic.ai/pay/p", urls)

    def test_run_action_scrape_copies_markdown(self) -> None:
        copied = []

        def fake_transport(method, url, **kwargs):
            return 200, {"success": True, "data": {"markdown": "# Hello World"}}

        out = mod.run_action(
            mod.make_arg("scrape", "https://example.com"),
            api_key="omk_test",
            transport=fake_transport,
            clipboard=copied.append,
        )
        self.assertEqual(copied, ["# Hello World"])
        self.assertIn("Copied Markdown", out)

    def test_device_login_saves_0600_key(self) -> None:
        calls = []

        def fake_transport(method, url, **kwargs):
            calls.append(url)
            if url.endswith("/v1/oauth/device"):
                return 200, {
                    "device_code": "dc_a",
                    "user_code": "ALF-123",
                    "verification_uri_complete": "https://suprsonic.ai/device?code=ALF-123",
                    "token_endpoint": "https://suprsonic.ai/v1/oauth/token",
                    "interval": 1,
                    "expires_in": 30,
                }
            return 200, {"access_token": "omk_alfred_live"}

        opened = []
        msg = mod.device_login(transport=fake_transport, sleep=lambda _: None, open_url=opened.append)
        self.assertIn("Connected", msg)
        self.assertEqual(mod.resolve_key(), "omk_alfred_live")
        self.assertEqual(mod.key_file().stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
