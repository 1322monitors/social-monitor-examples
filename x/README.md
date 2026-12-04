# X (Twitter)

Prints every tweet, reply, quote and retweet from the X accounts on your list, plus deletes, profile changes and follows, as they arrive on the 1322 X WebSocket feed. Standard delivery is 150-250ms from publication on X, measured daily; X Ultimate's selected accounts average ~100ms on their own stream, also measured.

## Run

```bash
pip install "websockets>=13"   # Python 3.9+
X_API_KEY=your-api-key python main.py

# X Ultimate (hybrid) plan: add the ultimate key and main.py runs one consumer per stream
X_API_KEY=your-normal-key X_ULTIMATE_API_KEY=your-ultimate-key python main.py
```

| | |
|---|---|
| WebSocket | `wss://ws.normal.1322.io/ws/normal` (X Ultimate: `wss://ws.ultimate.1322.io/ws/ultimate`) |
| Auth | `X-API-Key: <key>` header on the handshake (`Authorization: Bearer <key>` works too). Use the normal key for `ws.normal` and the ultimate key for `ws.ultimate`. |
| Keys | API access page in your dashboard; `GET https://api.1322.io/v1/keys` lists both keys on a hybrid plan |
| Branch on | `type` |
| Dedupe on | `tweet.id`, across both streams |

## Frame

`tweet.mini.update` is the first event for any tweet. `tweet.update`, `tweet.update.expanded` and `tweet.full` repeat the same `tweet.id` with more fields, so `main.py` prints each tweet once. `tweet.type` is `TWEET`, `RETWEET`, `QUOTE` or `REPLY`; `created_at` is Unix milliseconds.

```json
{
  "id": "6f1d2c3b-1322-4a5e-9b7c-0d1e2f3a4b5c",
  "type": "tweet.mini.update",
  "source": "1322",
  "tweet": {
    "id": "1978456123456789012",
    "type": "TWEET",
    "created_at": 1792073001000,
    "author": {
      "id": "1500000000000000001",
      "handle": "exampledesk",
      "name": "Example Desk",
      "verified": false,
      "metrics": {
        "following": 210,
        "followers": 48210
      }
    },
    "subtweet": null,
    "reply": null,
    "quoted": null,
    "body": {
      "text": "Q3 numbers are live on the blog.",
      "urls": [],
      "mentions": []
    },
    "media": {
      "images": [],
      "videos": [],
      "thumbnails": []
    }
  }
}
```

`main.py` prints:

```
[2026-10-15 14:03:21] tweet @exampledesk: Q3 numbers are live on the blog.
```

## Notes

- Frames are text, one JSON object each. The server pings and the library answers automatically.
- Events are not queued while you are disconnected, so `main.py` reconnects with exponential backoff (1 s, 2 s, 4 s ... capped at 30 s).
- The stream picks up changes to your tracked list on its own; there is no need to reconnect.
- Run it on your server: your key is private, and the API is not built for browser (CORS) requests.

Quick start: https://1322.io/docs/x · full reference (every event type): https://1322.io/docs
