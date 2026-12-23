# News consumer for the 1322 WebSocket feed. Docs: https://1322.io/docs/news
# pip install "websockets>=13"   (Python 3.9+)
import asyncio
import json
import os
from urllib.parse import quote

from websockets.asyncio.client import connect

_seen = {}


# ws_url and ws_key from GET https://newsfeed.1322.io/v1/dashboard. NEWS_WS_PATH
# (only the path of ws_url) still works in place of NEWS_WS_URL.
def ws_url():
    """The final WebSocket URL, or "" when a value is missing."""
    base = os.environ.get("NEWS_WS_URL", "")
    key = os.environ.get("NEWS_WS_KEY", "")
    path = os.environ.get("NEWS_WS_PATH", "").strip("/")
    if path and not base:
        base = "wss://newsfeed.1322.io/" + path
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


def handle(article):
    """Return the line to print for one frame, or None to skip it."""
    # One message per article, from every feed you subscribe to.
    if article.get("_event_type") != "LIVE_POST":
        return None
    if article.get("guid") and not first_time(article["guid"]):  # guid is the article ID
        return None
    categories = ",".join(article.get("categories") or [])
    return f"[{article.get('publish_time')}] {article.get('feed')} [{categories}] {article.get('title')} {article.get('url')}"


async def main():
    url = ws_url()
    if not url:
        raise SystemExit("set NEWS_WS_URL and NEWS_WS_KEY (ws_url and ws_key from GET /v1/dashboard)")
    backoff = 1
    while True:
        try:
            async with connect(url) as ws:
                print("connected: news feed")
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
        # Events are not queued while you are disconnected: reconnect promptly.
        await asyncio.sleep(backoff)
        backoff = min(backoff * 2, 30)


if __name__ == "__main__":
    asyncio.run(main())
