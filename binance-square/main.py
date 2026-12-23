# Binance Square consumer for the 1322 WebSocket feed. Docs: https://1322.io/docs/binance
# pip install "websockets>=13"   (Python 3.9+)
import asyncio
import json
import os

from websockets.asyncio.client import connect

# ws_path and ws_key from GET https://binance.1322.io/v1/ws/status. They are also
# the two parts of the Copy URL value on the Workspace page of your dashboard.
# The API key is for REST and is refused here.
WS_PATH = os.environ.get("BINANCE_WS_PATH", "").strip("/")
WS_KEY = os.environ.get("BINANCE_WS_KEY", "")
WS_URL = "wss://binance.1322.io/" + WS_PATH + "?key=" + WS_KEY


def handle(frame):
    """Return the line to print for one frame, or None to skip it."""
    # Every frame is {"type": ..., "data": ...}.
    kind = frame.get("type")
    data = frame.get("data") or {}
    if kind == "binance.post":
        pairs = ",".join(data.get("coin_pairs") or []) or "-"
        tendency = data.get("tendency") or "-"  # bullish, bearish or empty
        reply = ""
        if data.get("is_reply"):
            parent = (data.get("reply_to") or {}).get("username")
            reply = f" (reply to @{parent})" if parent else " (reply)"
        text = (data.get("text") or "").replace("\n", " ")
        return f"[{data.get('published_at')}] @{data.get('username')}{reply} [{pairs}] {tendency}: {text}"
    if kind == "binance.pin.update":
        added = len(data.get("added") or [])
        removed = len(data.get("removed") or [])
        return f"[{data.get('detected_at')}] pins changed @{data.get('username')}: {added} added, {removed} removed"
    return None


async def main():
    if not WS_PATH or not WS_KEY:
        raise SystemExit("set BINANCE_WS_PATH and BINANCE_WS_KEY (ws_path and ws_key from GET /v1/ws/status)")
    backoff = 1
    while True:
        try:
            async with connect(WS_URL) as ws:
                print("connected: binance square feed")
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
