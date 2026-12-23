# Truth Social

Prints every post, retruth and quote from the Truth Social accounts on your list as it arrives on the 1322 Truth Social WebSocket feed. Regular lanes deliver 150-250ms, and the @realDonaldTrump and @WhiteHouse priority lanes around 50ms on average from the moment a post goes public on Truth Social.

## Run

```bash
pip install "websockets>=13"   # Python 3.9+
TRUTH_WS_PATH=your-ws-path TRUTH_WS_KEY=your-ws-key python main.py
```

| | |
|---|---|
| WebSocket | `wss://truth.1322.io/{ws_path}?key={ws_key}` |
| Auth | the WS key in the `key` query parameter |
| Keys | Copy URL on the Workspace page of your dashboard gives the complete WebSocket URL; `ws_path` and the WS key are the two parts shown above. The API key (`X-Api-Key` header, on the API access page) is for REST only. |
| Branch on | there is no `type` field: every message is one post. `is_retruth` and `is_quote` say how it relates to other posts. |
| Dedupe on | `key` (the post ID) |

## Frame

```json
{
  "platform": "truth",
  "username": "examplecampaign",
  "display_name": "Example Campaign",
  "user_avatar": "https://example.com/avatar.jpg",
  "user_following": 48,
  "user_followers": 125400,
  "user_id": "109000000000000001",
  "key": "115000000000000001",
  "timestamp": "2026-10-15T14:03:21Z",
  "seen_at": "2026-10-15T14:03:21Z",
  "text": "Town hall moves to Thursday at 7pm.",
  "media": [
    {
      "kind": "image",
      "url": "https://example.com/media/townhall.jpg",
      "poster_url": "",
      "created_at": "2026-10-15T14:03:21Z",
      "source": "own"
    }
  ]
}
```

`main.py` prints:

```
[2026-10-15T14:03:21Z] post @examplecampaign: Town hall moves to Thursday at 7pm.
```

On a retruth the outer `username` is the account that retruthed, and `retruth_of.username` is the original author. `quoted`, `retruth_of`, `card` and `media` appear only when the post has them.

## Notes

- Events are not queued while you are disconnected, so `main.py` reconnects with exponential backoff (1 s, 2 s, 4 s ... capped at 30 s).
- Run it on your server: your keys are private, and the API is not built for browser (CORS) requests.

Quick start: https://1322.io/docs/truth · full reference: https://1322.io/docs
