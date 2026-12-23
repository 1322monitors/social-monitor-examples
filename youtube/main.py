# YouTube consumer for the 1322 WebSocket feed. Docs: https://1322.io/docs/youtube
# pip install "websockets>=13"   (Python 3.9+)
import asyncio
import json
import os
from urllib.parse import quote

from websockets.asyncio.client import connect


# ws_url and ws_key from GET https://youtube.1322.io/v1/dashboard. The WS key
# goes in the query string.
def ws_url():
    """The final WebSocket URL, or "" when a value is missing."""
    base = os.environ.get("YT_WS_URL", "")
    key = os.environ.get("YT_WS_KEY", "")
    if "key=" in base:  # a Copy URL value already has the key
        return base
    return f"{base}?key={quote(key, safe='')}" if base and key else ""


def handle(msg):
    """Return the line to print for one frame, or None to skip it."""
    # Every message stands alone: most videos never get an upgrade or a deletion.
    kind = msg.get("type")
    if kind == "upload":
        video = msg.get("video") or {}
        channel = msg.get("channel") or {}
        return f"[{msg.get('detected_at')}] {msg.get('subtype') or 'video'} from {channel.get('name')}: {video.get('title')} {video.get('url')}"
    if kind == "upgrade":
        upgrade = msg.get("upgrade") or {}
        return f"[{msg.get('detected_at')}] better thumbnail for {upgrade.get('video_id')}: {upgrade.get('url')}"
    if kind == "deletion":
        video = msg.get("video") or {}
        channel = msg.get("channel") or {}
        return f"[{msg.get('detected_at')}] deleted {video.get('id')} from {channel.get('name')}"
    return None


async def main():
    url = ws_url()
    if not url:
        raise SystemExit("set YT_WS_URL and YT_WS_KEY (ws_url and ws_key from GET /v1/dashboard)")
    backoff = 1
    while True:
        try:
            async with connect(url) as ws:
                print("connected: youtube feed")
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
        # Events are not replayed while you are offline: reconnect promptly.
        await asyncio.sleep(backoff)
        backoff = min(backoff * 2, 30)


if __name__ == "__main__":
    asyncio.run(main())
