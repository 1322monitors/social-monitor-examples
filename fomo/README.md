# FOMO

Prints every thesis, trade, token verification and FOMO signal (new accounts, multi-user buys and sells, listings, milestones) for the FOMO users and coins on your list as it arrives on the 1322 FOMO WebSocket feed, typically within seconds.

FOMO is an independent social trading app; 1322 is not affiliated with or endorsed by FOMO.

## Run

```bash
pip install "websockets>=13"   # Python 3.9+
FOMO_WS_URL=wss://fomo.1322.io/fomo_your-feed-id FOMO_API_KEY=your-key python main.py
```

| | |
|---|---|
| WebSocket | `wss://fomo.1322.io/fomo_<id>?key=<key>` |
| Auth | your key in the `key` query parameter. FOMO uses one key for REST and the WebSocket. |
| Keys | `GET https://fomo.1322.io/v1/dashboard` (send the key as `X-Api-Key`) returns the URL as `ws_url`, without the key, and the key as `ws_key`. Both are also on the API access page in your dashboard, and `/fomo websocket` shows them in Discord. |
| Branch on | `op`, after a first `{"status": "LIVE_MODE_ACTIVATED", "platform": "fomo"}` message |
| Dedupe on | `id`, stable per event |

## Frame

Every message after the first is an envelope `{ v, t, op, id, ts, d }`. `op` is `thesis`, `trade`, `token_verified`, `new_account`, `multi_user`, `listing`, `milestone` or `profile_update` (opt-in).

```json
{
  "v": 1,
  "t": "account",
  "op": "thesis",
  "id": "fomo:thesis:5c0e2a91-7d43-4b8e-9f21-3a6d8e4b1c70",
  "ts": 1760537001412,
  "d": {
    "platform": "fomo",
    "author": {
      "id": "8b3f1d2e-4a6c-4e9b-a1d7-2f5c9e0b3a48",
      "username": "exampletrader",
      "displayName": "Example Trader",
      "url": "https://fomo.family/profile/exampletrader"
    },
    "coin": {
      "networkId": 1399811149,
      "network": "solana",
      "address": "Exmp1eCoinMint4Fake9aBcDeFgHjKmNpQrStUvWxYz",
      "symbol": "EXMPL",
      "priceUsd": "0.00412",
      "marketCapUsd": "4120000"
    },
    "thesis": {
      "id": "5c0e2a91-7d43-4b8e-9f21-3a6d8e4b1c70",
      "text": "Volume is building into the weekly level. Adding here.",
      "createdAt": 1760537000981,
      "marketCapAtCreation": "4050000",
      "likes": 12,
      "replies": 3
    },
    "position": {
      "usdValue": "1250.5",
      "unrealizedPnlUsd": "84.2",
      "unrealizedPnlPercent": "7.21"
    }
  }
}
```

`main.py` prints:

```
[2025-10-15 14:03:21] thesis @exampletrader on EXMPL: Volume is building into the weekly level. Adding here.
```

The author of a thesis is `d.author`; on `trade`, `new_account` and `profile_update` it is `d.user`. A trade has `d.side` (`buy` or `sell`), `d.kind` and `d.trade.usdAmount`. Times are Unix milliseconds, money and amounts are decimal strings, and a missing field means the value is unavailable, never zero.

## Notes

- Send the text `PING` at any time and the server answers `PONG`; the server also sends protocol pings, which the library answers automatically.
- Handshake failures return before the upgrade: `401` missing or wrong key, `404` wrong path, `429` connection limit.
- Events are not queued while you are disconnected, so `main.py` reconnects with exponential backoff (1 s, 2 s, 4 s ... capped at 30 s).
- Run it on your server: your key is private, and the API is not built for browser (CORS) requests.

Quick start: https://1322.io/docs/fomo · full reference: https://1322.io/docs
