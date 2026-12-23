# Binance Square

Prints every post from the Binance Square accounts on your list, with its coin pairs and bullish/bearish tendency, plus pinned-post changes, as they arrive on the 1322 Binance Square WebSocket feed. Posts arrive sub-second from the moment they go public on Binance Square.

## Run

```bash
pip install "websockets>=13"   # Python 3.9+
BINANCE_WS_PATH=your-ws-path BINANCE_WS_KEY=your-ws-key python main.py
```

| | |
|---|---|
| WebSocket | `wss://binance.1322.io/{ws_path}?key={ws_key}` |
| Auth | the WS key in the `key` query parameter |
| Keys | `ws_path` and `ws_key` from `GET https://binance.1322.io/v1/ws/status` (send your API key as `X-Api-Key`; it is on the API access page in your dashboard). Copy URL on the Workspace page of your dashboard gives the complete WebSocket URL with both in it. |
| Branch on | `type`: `binance.post` or `binance.pin.update`. Every frame is `{ "type": ..., "data": ... }`. |

## Frame

```json
{
  "type": "binance.post",
  "data": {
    "id": "356349125025001",
    "username": "examplecrypto",
    "display_name": "Example Crypto",
    "content_type": "post",
    "is_reply": false,
    "text": "Watching #bitcoin hold the weekly level.",
    "tendency": "bullish",
    "coin_pairs": [
      "BTCUSDT"
    ],
    "hashtags": [
      "bitcoin"
    ],
    "like_count": 12,
    "view_count": 940,
    "published_at": "2026-10-15T14:03:20Z",
    "detected_at": "2026-10-15T14:03:21Z"
  }
}
```

`main.py` prints:

```
[2026-10-15T14:03:20Z] @examplecrypto [BTCUSDT] bullish: Watching #bitcoin hold the weekly level.
```

`tendency` is `bullish`, `bearish` or an empty string. On a reply, `is_reply` is true and the post being replied to is under `reply_to` when Binance provides it; a quoted post is under `quote`. For `binance.pin.update`, `data` lists the `added` and `removed` pinned posts for that account.

## Notes

- Events are not queued while you are disconnected, so `main.py` reconnects with exponential backoff (1 s, 2 s, 4 s ... capped at 30 s).
- Run it on your server: your keys are private, and the API is not built for browser (CORS) requests.

Quick start: https://1322.io/docs/binance · full reference: https://1322.io/docs
