"""Unit tests for the zero-dependency Suprsonic CLI (cli/suprsonic)."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

CLI_PATH = Path(__file__).resolve().parent / "suprsonic"


def load_cli():
    loader = importlib.machinery.SourceFileLoader("suprsonic_cli_mod", str(CLI_PATH))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


class TestSuprsonicCli(unittest.TestCase):
    def setUp(self) -> None:
        self.cli = load_cli()
        self.tmp = tempfile.TemporaryDirectory()
        self.old_xdg = os.environ.get("XDG_CONFIG_HOME")
        self.old_key = os.environ.get("SUPRSONIC_API_KEY")
        os.environ["XDG_CONFIG_HOME"] = self.tmp.name
        os.environ.pop("SUPRSONIC_API_KEY", None)

    def tearDown(self) -> None:
        if self.old_xdg is None:
            os.environ.pop("XDG_CONFIG_HOME", None)
        else:
            os.environ["XDG_CONFIG_HOME"] = self.old_xdg
        if self.old_key is None:
            os.environ.pop("SUPRSONIC_API_KEY", None)
        else:
            os.environ["SUPRSONIC_API_KEY"] = self.old_key
        self.tmp.cleanup()

    def test_save_and_resolve_key_with_0600_perms(self) -> None:
        saved = self.cli.save_key("omk_test_12345")
        self.assertTrue(saved.exists())
        self.assertEqual(saved.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.cli.resolve_key(), "omk_test_12345")

    def test_402_does_not_label_a_developer_link_as_a_starter_pack(self) -> None:
        url = "https://suprsonic.ai/api/subscription/pack-pay/dev"
        msg = self.cli.format_error(402, {"error": {"detail": "Insufficient credits", "payment_url": url}})
        self.assertIn(url, msg)
        self.assertNotIn("$9", msg)
        self.assertNotIn("Trial", msg)
        self.assertIn("suprsonic topup", msg)
        guidance = "Review 2500 credits for $29 at " + url
        self.assertIn(guidance, self.cli.format_error(402, {"detail": {"tell_user": guidance}}))

    def test_private_offer_matches_selected_pack(self) -> None:
        self.cli.save_key("omk_test")
        url = "https://suprsonic.ai/api/subscription/pack-pay/dev"
        offer = {"name": "Developer", "url": url, "price_usd": 29, "credits": 2500,
                 "kind": "credit_pack", "valid_months": 12, "recurring": False}
        data = {"selected_offer": offer, "checkout_url": url, "offers": [{"url": "private-alternative"}]}

        def reply(method, endpoint, **kwargs):
            self.assertEqual(method, "GET")
            self.assertTrue(endpoint.endswith("/v1/account/topup?source=homebrew-topup&pack=dev"))
            self.assertEqual(kwargs["headers"]["Authorization"], "Bearer omk_test")
            return 200, {"success": True, "data": data}

        selected = self.cli.get_topup("dev", transport=reply)
        self.assertEqual(selected, offer)
        self.assertIn("$29 once, valid for 12 months", self.cli._checkout_terms(selected))
        data["checkout_url"] = "https://suprsonic.ai/api/subscription/pack-pay/other"
        with self.assertRaises(self.cli.CliError):
            self.cli.get_topup("dev", transport=reply)

    def test_trial_terms_need_the_live_renewal(self) -> None:
        trial = {"kind": "trial", "credits": 300, "price_usd": 0, "card_required": True}
        self.assertIsNone(self.cli._checkout_terms(trial))
        trial["then_usd_per_month"] = 32
        self.assertIn("card required, then $32/month", self.cli._checkout_terms(trial))

    def test_device_login_polls_until_token(self) -> None:
        calls = []

        def fake_transport(method, url, **kwargs):
            calls.append((method, url))
            if url.endswith("/v1/oauth/device"):
                return 200, {
                    "device_code": "dev_123",
                    "user_code": "ABCD-1234",
                    "verification_uri_complete": "https://suprsonic.ai/device?code=ABCD-1234",
                    "token_endpoint": "https://suprsonic.ai/v1/oauth/token",
                    "interval": 1,
                    "expires_in": 60,
                }
            if len(calls) == 2:
                return 400, {"error": "authorization_pending"}
            return 200, {"access_token": "omk_live_device_key"}

        printed = []
        key = self.cli.device_login(
            open_browser=False,
            say=printed.append,
            sleep=lambda _: None,
            transport=fake_transport,
        )
        self.assertEqual(key, "omk_live_device_key")
        self.assertTrue(any("ABCD-1234" in line for line in printed))

    def test_call_agent_sends_capability_and_auth(self) -> None:
        captured = {}

        def fake_transport(method, url, **kwargs):
            captured["method"] = method
            captured["url"] = url
            captured["headers"] = kwargs.get("headers")
            captured["json_body"] = kwargs.get("json_body")
            return 200, {"success": True, "data": {"markdown": "# Hello"}}

        self.cli.save_key("omk_abc")
        res = self.cli.call_agent("scrape", {"url": "https://example.com"}, transport=fake_transport)
        self.assertEqual(res["data"]["markdown"], "# Hello")
        self.assertEqual(captured["headers"]["Authorization"], "Bearer omk_abc")
        self.assertEqual(captured["json_body"]["capability"], "scrape")

    def test_render_mcp_configs(self) -> None:
        cmd, target = self.cli.render_mcp_config("claude-code", "all")
        self.assertIn("claude mcp add --transport http suprsonic https://suprsonic.ai/v1/mcp", cmd)
        self.assertIsNone(target)

        vscode_json, vscode_path = self.cli.render_mcp_config("vscode", "video", "omk_v")
        parsed = json.loads(vscode_json)
        self.assertEqual(parsed["servers"]["suprsonic-video"]["url"], "https://suprsonic.ai/v1/mcp/video")
        self.assertEqual(parsed["servers"]["suprsonic-video"]["headers"]["Authorization"], "Bearer omk_v")
        self.assertTrue(str(vscode_path).endswith(".vscode/mcp.json"))

        cursor_json, _ = self.cli.render_mcp_config("cursor", "web", "omk_w")
        parsed_c = json.loads(cursor_json)
        self.assertEqual(parsed_c["mcpServers"]["suprsonic-web"]["url"], "https://suprsonic.ai/v1/mcp/web/connect")


if __name__ == "__main__":
    unittest.main()
