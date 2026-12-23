"""Offline check of the final WebSocket URL and headers of every example.

Runs each main.py with placeholder values and a stand-in for
websockets.connect, so nothing is installed and nothing is opened:

    python -m unittest
"""
import asyncio
import importlib.util
import os
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent


class Stop(BaseException):
    """Ends the example's reconnect loop after its first connect."""


def connects(folder, env):
    """[(url, headers)] that <folder>/main.py opens with these env vars."""
    calls = []

    def connect(url, additional_headers=None):
        calls.append((url, additional_headers))
        raise Stop

    client = types.ModuleType("websockets.asyncio.client")
    client.connect = connect
    fakes = {
        "websockets": types.ModuleType("websockets"),
        "websockets.asyncio": types.ModuleType("websockets.asyncio"),
        "websockets.asyncio.client": client,
    }
    with mock.patch.dict(sys.modules, fakes), mock.patch.dict(os.environ, env, clear=True):
        spec = importlib.util.spec_from_file_location("example", ROOT / folder / "main.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        try:
            asyncio.run(module.main())
        except Stop:
            pass
    return calls


class WebSocketUrls(unittest.TestCase):
    def check(self, folder, env, url, headers=None):
        self.assertEqual(connects(folder, env), [(url, headers)])

    def test_x(self):
        self.assertEqual(
            connects("x", {"X_API_KEY": "normal", "X_ULTIMATE_API_KEY": "ultimate"}),
            [
                ("wss://ws.normal.1322.io/ws/normal", {"X-API-Key": "normal"}),
                ("wss://ws.ultimate.1322.io/ws/ultimate", {"X-API-Key": "ultimate"}),
            ],
        )

    def test_truthsocial(self):
        self.check(
            "truthsocial",
            {"TRUTH_WS_PATH": "/truth_0a1b2c", "TRUTH_WS_KEY": "ws-key"},
            "wss://truth.1322.io/truth_0a1b2c?key=ws-key",
        )

    def test_binance_square(self):
        self.check(
            "binance-square",
            {"BINANCE_WS_PATH": "/ws/0a1b2c", "BINANCE_WS_KEY": "ws_key"},
            "wss://binance.1322.io/ws/0a1b2c?key=ws_key",
        )

    def test_news_path_still_works(self):
        self.check(
            "news",
            {"NEWS_WS_PATH": "/news_0a1b2c", "NEWS_WS_KEY": "ws-key"},
            "wss://newsfeed.1322.io/news_0a1b2c?key=ws-key",
        )

    def test_tiktok_sends_the_key_as_a_header(self):
        self.check(
            "tiktok",
            {"TIKTOK_WS_PATH": "/ws/0123456789abcdef0123456789abcdef", "TIKTOK_WS_KEY": "ws-key"},
            "wss://tiktok.1322.io/ws/0123456789abcdef0123456789abcdef",
            {"X-WS-Key": "ws-key"},
        )

    def test_fomo(self):
        self.check(
            "fomo",
            {"FOMO_WS_URL": "wss://fomo.1322.io/fomo_0a1b2c", "FOMO_API_KEY": "key"},
            "wss://fomo.1322.io/fomo_0a1b2c?key=key",
        )

    def test_sources_that_take_ws_url_and_ws_key(self):
        for folder, prefix, url in [
            ("instagram", "IG", "wss://1322.io/ig_0a1b2c"),
            ("news", "NEWS", "wss://newsfeed.1322.io/news_0a1b2c"),
            ("youtube", "YT", "wss://youtube.1322.io/yt_0a1b2c"),
        ]:
            with self.subTest(folder):
                self.check(folder, {f"{prefix}_WS_URL": url, f"{prefix}_WS_KEY": "ws-key"}, url + "?key=ws-key")
                # The complete Copy URL value: the key appears once.
                self.check(folder, {f"{prefix}_WS_URL": url + "?key=copied"}, url + "?key=copied")
                self.check(
                    folder,
                    {f"{prefix}_WS_URL": url + "?key=copied", f"{prefix}_WS_KEY": "ws-key"},
                    url + "?key=copied",
                )

    def test_missing_values_stop_before_connecting(self):
        for folder in ["x", "truthsocial", "instagram", "youtube", "tiktok", "binance-square", "fomo", "news"]:
            with self.subTest(folder), self.assertRaises(SystemExit):
                connects(folder, {})
        with self.assertRaises(SystemExit):  # an API key alone is not enough
            connects("instagram", {"IG_API_KEY": "api-key"})


if __name__ == "__main__":
    unittest.main()
