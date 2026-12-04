# TikTok

Prints every upload (video, photo, carousel), repost and LIVE start/end from the TikTok creators on your list, plus the media-ready event for each upload, as they arrive on the 1322 TikTok WebSocket feed. Uploads, reposts and go-lives arrive sub-second from the moment they go public or live; a live end follows once confirmed.

## Run

```bash
pip install "websockets>=13"   # Python 3.9+
TIKTOK_WS_PATH=/ws/your-32-hex-path TIKTOK_WS_KEY=your-ws-key python main.py
```

TikTok differs from the other folders:

| | |
|---|---|
| WebSocket | `wss://tiktok.1322.io{ws_path}`, where the path is an opaque, account-specific `/ws/<32-hex>` value |
| Auth | the **WebSocket key** as the `X-WS-Key` header (or `Authorization: Bearer <ws_key>`). It is a separate key from the REST API key, and there is no query-string key. Sending the API key where the WebSocket key belongs returns `401`. |
| Keys | path from `GET https://tiktok.1322.io/v1/ws/status` (`path`) or `GET /v1/dashboard` (`websocket.path`) with your API key; reveal or generate the WebSocket key on the API access page in your dashboard |
| Branch on | `type` (and `schema`) |
| Dedupe on | `event_id`, unique per event. `tiktok.media.ready` repeats the `event_id` of the upload it belongs to, so `main.py` dedupes on `(event_id, type)`. |

## Frame

```json
{
  "schema": "1322.tiktok.event.v1",
  "event_id": "01J9Z8QX4T7C2V1M0K3R5B6N7P",
  "sequence": 4821,
  "type": "tiktok.upload.created",
  "platform": "tiktok",
  "account": {
    "username": "examplecreator",
    "display_name": "Example Creator",
    "sec_uid": "MS4wLjABAAAA-example"
  },
  "object": {
    "video_id": "7300000000000000000",
    "url": "https://www.tiktok.com/@examplecreator/video/7300000000000000000",
    "kind": "video",
    "description": "studio day @friendcreator #launch",
    "hashtags": [
      "launch"
    ],
    "mentions": [
      "friendcreator"
    ],
    "duration": 27
  },
  "occurred_at": "2026-10-15T14:03:11Z",
  "observed_at": "2026-10-15T14:03:12Z",
  "delivery": {
    "mode": "live_only"
  }
}
```

`main.py` prints:

```
[2026-10-15T14:03:12Z] video @examplecreator: studio day @friendcreator #launch https://www.tiktok.com/@examplecreator/video/7300000000000000000
```

Content events use schema `1322.tiktok.event.v1`: `tiktok.upload.created` (`object.kind` is `video`, `photo` or `carousel`), `tiktok.repost.created` (`object.original_author` is an object, not a username string) and `tiktok.live.started` / `tiktok.live.ended` (the same `room_id` for one session). `tiktok.media.ready` uses the smaller schema `1322.tiktok.media.v1` and gives the playable file at `object.media_url` (signed and short-lived); it is not a second post. `occurred_at` is null on reposts and LIVE frames, so sort on `observed_at`.

## Notes

- Handshake failures return before the upgrade: `401` wrong or missing key, `403` expired account or WebSocket disabled, `404` wrong path, `429` connection limit. Success is `101`.
- Delivery is live only (`delivery.mode` is `live_only`): nothing is queued while you are disconnected, so `main.py` reconnects with exponential backoff (1 s, 2 s, 4 s ... capped at 30 s).
- Run it on your server: your keys are private, and the API is not built for browser (CORS) requests.

Quick start: https://1322.io/docs/tiktok · full reference: https://1322.io/docs
