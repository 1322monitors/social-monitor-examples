# Instagram

Prints every post, Reel, carousel and Story from the public Instagram accounts on your list as it arrives on the 1322 Instagram WebSocket feed. Posts arrive at a ~350ms median from the moment they go public on Instagram (Instagram's own post time can be earlier than that moment, so 1322 clocks Instagram from public availability). You do not need a Meta developer app or an Instagram login.

## Run

```bash
pip install "websockets>=13"   # Python 3.9+
IG_WS_URL=your-ws-url IG_WS_KEY=your-ws-key python main.py
```

| | |
|---|---|
| WebSocket | `{ws_url}?key={ws_key}`. `ws_url` is your own address and has the form `wss://1322.io/ig_...`. |
| Auth | the WS key in the `key` query parameter. The WebSocket uses its own key, `ws_key`; the API key is refused there. |
| Keys | `ws_url` and `ws_key` from `GET https://1322.io/v1/dashboard` (send your API key as `X-API-Key`; it is on the API access page in your dashboard). Copy URL on the Workspace page of your dashboard gives the complete WebSocket URL: put it in `IG_WS_URL` and leave out `IG_WS_KEY`. |
| Branch on | `post_type`: `post`, `reel`, `story` or `carousel` |
| Dedupe on | `key` (the post ID) |

## Frame

```json
{
  "platform": "instagram",
  "username": "examplebrand",
  "display_name": "Example Brand",
  "user_avatar": "https://example.com/avatar.jpg",
  "user_followers": 48210,
  "user_id": "1234567890",
  "key": "3456789012345678901",
  "timestamp": "2026-10-15T14:03:21Z",
  "seen_at": "2026-10-15T14:03:22Z",
  "text": "Drop 02 lands Friday #drop02 @examplestudio",
  "post_type": "post",
  "media_count": 1,
  "hashtags": [
    "drop02"
  ],
  "mentions": [
    "examplestudio"
  ],
  "media": [
    {
      "kind": "image",
      "kind_v2": "image",
      "media_role": "image",
      "media_index": 0,
      "url": "https://example.com/media/drop02.jpg",
      "width": 1080,
      "height": 1350,
      "created_at": "2026-10-15T14:03:21Z"
    }
  ],
  "location": {
    "name": "Example Studio"
  }
}
```

`main.py` prints:

```
[2026-10-15T14:03:21Z] post @examplebrand (1 media): Drop 02 lands Friday #drop02 @examplestudio
```

Fields such as `is_collab`, `collab_with`, `is_pinned`, `is_paid_partnership` and `location` appear only when the post has that context. For media, `media_role` (`image`, `video_cover` or `video`) is the field to branch on.

## Notes

- There is no backfill: the stream starts from the moment an account is tracked, and events are not queued while you are disconnected. `main.py` reconnects with exponential backoff (1 s, 2 s, 4 s ... capped at 30 s).
- Run it on your server: your key is private, and the API is not built for browser (CORS) requests.

Quick start: https://1322.io/docs/instagram · full reference: https://1322.io/docs
