# TikTok consumer for the 1322 WebSocket feed. Docs: https://1322.io/docs/tiktok
# pip install "websockets>=13"   (Python 3.9+)
import asyncio
import json
import os

from websockets.asyncio.client import connect

# Path: GET https://tiktok.1322.io/v1/ws/status -> "path" (a /ws/<32-hex> value).
# Key: the WebSocket key, NOT the REST API key, sent as a header. There is no
# query-string key on TikTok.
WS_PATH = os.environ.get("TIKTOK_WS_PATH", "").strip("/")
WS_KEY = os.environ.get("TIKTOK_WS_KEY", "")
WS_URL = "wss://tiktok.1322.io/" + WS_PATH

_seen = {}


def first_time(key):
    """True the first time a key is seen (remembers the last 10,000)."""
    if key in _seen:
        return False
    _seen[key] = True
    if len(_seen) > 10000:
        del _seen[next(iter(_seen))]
    return True


def handle(event):
    """Return the line to print for one frame, or None to skip it."""
    kind = event.get("type") or ""
    if not kind.startswith("tiktok."):
        return None
    # event_id is unique per event. tiktok.media.ready repeats the event_id of the
    # upload it belongs to, so dedupe on (event_id, type).
    if event.get("event_id") and not first_time((event["event_id"], kind)):
        return None
    obj = event.get("object") or {}
    user = (event.get("account") or {}).get("username")
    ts = event.get("observed_at")  # occurred_at is null on reposts and LIVE frames
    if kind == "tiktok.upload.created":
        return f"[{ts}] {obj.get('kind') or 'video'} @{user}: {obj.get('description') or ''} {obj.get('url')}"
    if kind == "tiktok.repost.created":
        original = (obj.get("original_author") or {}).get("username")  # an object, not a string
        return f"[{ts}] repost @{user} of @{original}: {obj.get('url')}"
    if kind in ("tiktok.live.started", "tiktok.live.ended"):
        return f"[{ts}] LIVE {kind.rsplit('.', 1)[1]} @{user}, room {obj.get('room_id')}"
    if kind == "tiktok.media.ready":
        # Schema 1322.tiktok.media.v1: attach the file to the earlier upload.
        return f"[{ts}] media ready for {obj.get('video_id')}: {obj.get('media_url')}"
    return None


async def main():
    if not WS_PATH or not WS_KEY:
        raise SystemExit("set TIKTOK_WS_PATH and TIKTOK_WS_KEY (the WebSocket key, not the API key)")
    backoff = 1
    while True:
        try:
            async with connect(WS_URL, additional_headers={"X-WS-Key": WS_KEY}) as ws:
                print("connected: tiktok feed")
                backoff = 1
                async for raw in ws:
                    try:
                        event = json.loads(raw)
                    except ValueError:
                        continue
                    line = handle(event) if isinstance(event, dict) else None
                    if line:
                        print(line)
        except Exception as exc:
            print(f"disconnected ({exc}); retrying in {backoff}s")
        # Delivery is live only: nothing is queued while you are disconnected.
        await asyncio.sleep(backoff)
        backoff = min(backoff * 2, 30)


if __name__ == "__main__":
    asyncio.run(main())
