# FOMO consumer for the 1322 WebSocket feed. Docs: https://1322.io/docs/fomo
# pip install "websockets>=13"   (Python 3.9+)
import asyncio
import json
import os
from datetime import datetime, timezone

from websockets.asyncio.client import connect

# ws_url: GET https://fomo.1322.io/v1/dashboard -> "ws_url" (wss://fomo.1322.io/fomo_<id>,
# without the key). One key works for REST and the WebSocket.
BASE_URL = os.environ.get("FOMO_WS_URL", "")
API_KEY = os.environ.get("FOMO_API_KEY", "")
WS_URL = BASE_URL + "?key=" + API_KEY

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
    # The first message is {"status": "LIVE_MODE_ACTIVATED", "platform": "fomo"}.
    if event.get("status") == "LIVE_MODE_ACTIVATED":
        return "live mode active"
    op = event.get("op")  # every later message is an envelope {v, t, op, id, ts, d}
    if not op:
        return None
    if event.get("id") and not first_time(event["id"]):  # id is stable per event
        return None
    d = event.get("d") or {}
    symbol = (d.get("coin") or {}).get("symbol") or "?"
    ts = when(event.get("ts"))
    if op == "thesis":
        author = (d.get("author") or {}).get("username")
        text = ((d.get("thesis") or {}).get("text") or "").replace("\n", " ")
        return f"[{ts}] thesis @{author} on {symbol}: {text}"
    if op == "trade":
        user = (d.get("user") or {}).get("username")
        usd = (d.get("trade") or {}).get("usdAmount")  # decimal string
        return f"[{ts}] trade @{user} {d.get('side')} {symbol} ${usd}"
    if op == "token_verified":
        return f"[{ts}] token verified {symbol}"
    if op == "new_account":
        return f"[{ts}] new account @{(d.get('user') or {}).get('username')}"
    if op == "profile_update":  # opt-in: add "profile_update" to user_events
        changed = ", ".join(sorted(d.get("changes") or {}))
        return f"[{ts}] profile update @{(d.get('user') or {}).get('username')} ({changed})"
    # multi_user, listing, milestone: FOMO's own signals; d.kind names the signal.
    return f"[{ts}] {op} {d.get('kind') or ''} {symbol}"


async def main():
    if not BASE_URL or not API_KEY:
        raise SystemExit("set FOMO_WS_URL and FOMO_API_KEY (from GET /v1/dashboard)")
    backoff = 1
    while True:
        try:
            async with connect(WS_URL) as ws:
                print("connected: fomo feed")
                backoff = 1
                async for raw in ws:
                    try:
                        event = json.loads(raw)  # a plain-text PONG reply is skipped here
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
