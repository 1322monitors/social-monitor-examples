# YouTube

Prints every upload (videos and Shorts), thumbnail upgrade and deletion from the YouTube channels on your list as it arrives on the 1322 YouTube WebSocket feed. Uploads and Shorts arrive sub-second from the moment they go public on YouTube; a deletion follows once confirmed.

## Run

```bash
pip install "websockets>=13"   # Python 3.9+
YT_WS_URL=wss://youtube.1322.io/your-ws-path YT_WS_KEY=your-ws-key python main.py
```

| | |
|---|---|
| WebSocket | `ws_url` from `GET https://youtube.1322.io/v1/dashboard`, in the form `wss://youtube.1322.io/{ws_path}`, plus `?key={ws_key}` |
| Auth | the WS key, either in the `key` query parameter (as `main.py` does) or as the `X-WS-KEY` header: one or the other, not both |
| Keys | `ws_url` and `ws_key` from `GET /v1/dashboard` (send your API key as `X-Api-Key`; it is on the API access page in your dashboard). Copy URL on the Workspace page of your dashboard gives the complete WebSocket URL: put it in `YT_WS_URL` and leave out `YT_WS_KEY`. |
| Branch on | `type`: `upload`, `upgrade` or `deletion` |

## Frame

```json
{
  "type": "upload",
  "subtype": "video",
  "detected_at": "2026-10-15T14:03:22Z",
  "channel": {
    "id": "UCexampleChannel0000001a",
    "name": "Example Studio",
    "url": "https://www.youtube.com/channel/UCexampleChannel0000001a",
    "avatar": null
  },
  "video": {
    "id": "aBcDeF12345",
    "url": "https://www.youtube.com/watch?v=aBcDeF12345",
    "title": "Studio tour, part 2",
    "description": null,
    "published_at": "2026-10-15T14:03:00Z",
    "updated_at": null
  },
  "images": {
    "seed": null,
    "chosen": "https://example.com/thumbs/aBcDeF12345.jpg",
    "thumbnail_small": null
  }
}
```

`main.py` prints:

```
[2026-10-15T14:03:22Z] video from Example Studio: Studio tour, part 2 https://www.youtube.com/watch?v=aBcDeF12345
```

`subtype` is `video` or `short`. An `upgrade` carries `upgrade.video_id` and a better image at `upgrade.url`; a `deletion` carries `video.id`, `video.url` and the channel. They are not a fixed sequence: most videos never get an `upgrade` or a `deletion`, so treat every message as standalone.

## Notes

- One UTF-8 JSON object per text frame. The server pings every 30 seconds and the library answers automatically.
- Events are not replayed while you are offline, so `main.py` reconnects with exponential backoff (1 s, 2 s, 4 s ... capped at 30 s).
- Run it on your server: your keys are private, and the API is not built for browser (CORS) requests.

Quick start: https://1322.io/docs/youtube · full reference: https://1322.io/docs
