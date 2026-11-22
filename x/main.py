# X (Twitter) consumer for the 1322 WebSocket feed. Docs: https://1322.io/docs/x
# pip install "websockets>=13"   (Python 3.9+)
import asyncio
import json
import os
from datetime import datetime, timezone

from websockets.asyncio.client import connect

# Each stream has its own key: the normal key for ws.normal, the ultimate key
# for ws.ultimate. Set X_ULTIMATE_API_KEY too on an X Ultimate (hybrid) plan.
STREAMS = [
    ("wss://ws.normal.1322.io/ws/normal", os.environ.get("X_API_KEY", "")),
    ("wss://ws.ultimate.1322.io/ws/ultimate", os.environ.get("X_ULTIMATE_API_KEY", "")),
]

_seen = {}


def first_time(key):
    """True the first time a key is seen (remembers the last 10,000)."""
    if key in _seen:
        return False
    _seen[key] = True
    if len(_seen) > 10000:
        del _seen[next(iter(_seen))]
    return True


def when(ms):
    """Unix milliseconds -> 'YYYY-MM-DD HH:MM:SS' (UTC)."""
    if not isinstance(ms, (int, float)):
        return "?"
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def handle(event):
    """Return the line to print for one frame, or None to skip it."""
    kind = event.get("type")
    tweet = event.get("tweet") or {}
    author = (tweet.get("author") or {}).get("handle")
    if kind in ("tweet.mini.update", "tweet.update"):
        # A tweet arrives in stages that share tweet.id (tweet.mini.update first).
        # Print each tweet once; merge the later stages if you need cards,
        # quoted chains or untruncated text.
        if tweet.get("id") and not first_time(tweet["id"]):
            return None
        text = ((tweet.get("body") or {}).get("text") or "").replace("\n", " ")
        return f"[{when(tweet.get('created_at'))}] {str(tweet.get('type') or 'TWEET').lower()} @{author}: {text}"
    if kind == "tweet.deleted":
        if not first_time(("deleted", tweet.get("id"))):
            return None
        return f"deleted @{author}: tweet {tweet.get('id')}"
    if kind == "profile.update":
        return f"profile update @{(event.get('user') or {}).get('handle')}"
    if kind == "following.update":
        user = (event.get("user") or {}).get("handle")
        other = (event.get("following") or {}).get("handle")
        return f"@{user} {event.get('change')} @{other}"
    return None  # tweet.update.expanded, tweet.full, pinned changes: see the docs


async def consume(url, key):
    backoff = 1
    while True:
        try:
            async with connect(url, additional_headers={"X-API-Key": key}) as ws:
                print("connected:", url)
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
            print(f"disconnected from {url} ({exc}); retrying in {backoff}s")
        # Events are not queued while you are disconnected: reconnect promptly.
        await asyncio.sleep(backoff)
        backoff = min(backoff * 2, 30)


async def main():
    streams = [(url, key) for url, key in STREAMS if key]
    if not streams:
        raise SystemExit("set X_API_KEY (and X_ULTIMATE_API_KEY on an X Ultimate plan)")
    # One consumer per stream; handle() dedupes on tweet.id across both.
    await asyncio.gather(*(consume(url, key) for url, key in streams))


if __name__ == "__main__":
    asyncio.run(main())
