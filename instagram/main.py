# Instagram consumer for the 1322 WebSocket feed. Docs: https://1322.io/docs/instagram
# pip install "websockets>=13"   (Python 3.9+)
import asyncio
import json
import os
from urllib.parse import quote

from websockets.asyncio.client import connect

_seen = {}


# ws_url and ws_key from GET https://1322.io/v1/dashboard. The WebSocket takes
# ws_key; the API key is for REST and is refused here.
def ws_url():
    """The final WebSocket URL, or "" when a value is missing."""
    base = os.environ.get("IG_WS_URL", "")
    key = os.environ.get("IG_WS_KEY", "")
    if "key=" in base:  # a Copy URL value already has the key
        return base
    return f"{base}?key={quote(key, safe='')}" if base and key else ""


def first_time(key):
    """True the first time a key is seen (remembers the last 10,000)."""
    if key in _seen:
        return False
    _seen[key] = True
    if len(_seen) > 10000:
        del _seen[next(iter(_seen))]
    return True


def handle(post):
    """Return the line to print for one frame, or None to skip it."""
    # Every message is one post; post_type is post, reel, story or carousel.
    if post.get("platform") != "instagram":
        return None
    if post.get("key") and not first_time(post["key"]):  # key is the post ID
        return None
    media = len(post.get("media") or [])
    text = (post.get("text") or "").replace("\n", " ")
    return f"[{post.get('timestamp')}] {post.get('post_type')} @{post.get('username')} ({media} media): {text}"


async def main():
    url = ws_url()
    if not url:
        raise SystemExit("set IG_WS_URL and IG_WS_KEY (ws_url and ws_key from GET /v1/dashboard)")
    backoff = 1
    while True:
        try:
            async with connect(url) as ws:
                print("connected: instagram feed")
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
        # There is no backfill and nothing is queued while you are disconnected.
        await asyncio.sleep(backoff)
        backoff = min(backoff * 2, 30)


if __name__ == "__main__":
    asyncio.run(main())
