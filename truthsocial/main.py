# Truth Social consumer for the 1322 WebSocket feed. Docs: https://1322.io/docs/truth
# pip install "websockets>=13"   (Python 3.9+)
import asyncio
import json
import os

from websockets.asyncio.client import connect

# ws_path and WS key: Copy URL on the Workspace page of your dashboard gives the
# complete URL, wss://truth.1322.io/{ws_path}?key={ws_key}. Take both values from
# it. The API key is for REST and is refused here.
WS_PATH = os.environ.get("TRUTH_WS_PATH", "").strip("/")
WS_KEY = os.environ.get("TRUTH_WS_KEY", "")
WS_URL = "wss://truth.1322.io/" + WS_PATH + "?key=" + WS_KEY

_seen = {}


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
    # Every message is one post; there is no type field.
    if post.get("platform") != "truth":
        return None
    if post.get("key") and not first_time(post["key"]):  # key is the post ID
        return None
    if post.get("is_retruth"):
        original = (post.get("retruth_of") or {}).get("username")
        kind = f"retruth of @{original}" if original else "retruth"
    elif post.get("is_quote"):
        kind = "quote"
    else:
        kind = "post"
    text = (post.get("text") or "").replace("\n", " ")
    return f"[{post.get('timestamp')}] {kind} @{post.get('username')}: {text}"


async def main():
    if not WS_PATH or not WS_KEY:
        raise SystemExit("set TRUTH_WS_PATH and TRUTH_WS_KEY (both are in the Copy URL value on the Workspace page)")
    backoff = 1
    while True:
        try:
            async with connect(WS_URL) as ws:
                print("connected: truth social feed")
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
