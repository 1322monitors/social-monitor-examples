# social-monitor-examples

Tiny, copy-paste WebSocket consumers for real-time social media monitoring, one folder per source: X (Twitter), Truth Social, Instagram, YouTube, TikTok, Binance Square, FOMO and news. Each one connects to that source's 1322 WebSocket feed with the documented URL and key, prints events as they arrive and reconnects with a capped backoff, in a few dozen lines of Python. Maintained by the 1322 team.

Each source has its own WebSocket feed and key, managed in one dashboard. Signed webhooks use one event schema for every source, with one destination per source ([webhooks guide](https://1322.io/docs/webhooks)); Discord delivery is available too, and Telegram and signed webhooks depend on account configuration and enabled features.

Delivery, clocked per source to arrival on the 1322 WebSocket:

- X: 150-250ms from publication on X, measured daily; selected X Ultimate accounts ~100ms average, measured.
- Truth Social: regular lanes 150-250ms; the @realDonaldTrump and @WhiteHouse priority lanes ~50ms average from the moment a post goes public.
- Instagram: ~350ms median from the moment a post goes public on Instagram.
- YouTube uploads and Shorts, TikTok uploads, reposts and go-lives, and Binance Square posts: sub-second from the moment they go public or live. A YouTube deletion and a TikTok live end follow once confirmed.
- News: sub-second from the moment the article is publicly available.
- FOMO: within seconds.

No X developer account, Meta app, YouTube Data API quota or TikTok app authorization is needed: you add public accounts (or news outlets) to your list and the events come to you.

| Folder | Source | Prints | Quick start |
|---|---|---|---|
| [`x/`](x) | X (Twitter) | tweets, replies, quotes, retweets, deletes, profile changes, follows | [1322.io/docs/x](https://1322.io/docs/x) |
| [`truthsocial/`](truthsocial) | Truth Social | posts, retruths, quotes | [1322.io/docs/truth](https://1322.io/docs/truth) |
| [`instagram/`](instagram) | Instagram | posts, Reels, carousels, Stories | [1322.io/docs/instagram](https://1322.io/docs/instagram) |
| [`youtube/`](youtube) | YouTube | uploads and Shorts, thumbnail upgrades, deletions | [1322.io/docs/youtube](https://1322.io/docs/youtube) |
| [`tiktok/`](tiktok) | TikTok | uploads (video, photo, carousel), reposts, LIVE start/end, media ready | [1322.io/docs/tiktok](https://1322.io/docs/tiktok) |
| [`binance-square/`](binance-square) | Binance Square | posts with coin pairs and tendency, pinned-post changes | [1322.io/docs/binance](https://1322.io/docs/binance) |
| [`fomo/`](fomo) | FOMO | theses, trades, token verifications, FOMO signals | [1322.io/docs/fomo](https://1322.io/docs/fomo) |
| [`news/`](news) | News | new articles from the feeds you subscribe to | [1322.io/docs/news](https://1322.io/docs/news) |

## WebSocket endpoints

| Source | WebSocket URL | Key | Env vars in the example |
|---|---|---|---|
| X (Twitter) | `wss://ws.normal.1322.io/ws/normal` (X Ultimate: `wss://ws.ultimate.1322.io/ws/ultimate`) | `X-API-Key` header | `X_API_KEY` (+ `X_ULTIMATE_API_KEY`) |
| Truth Social | `wss://truth.1322.io/{ws_path}?key={ws_key}` | WS key in the query | `TRUTH_WS_PATH`, `TRUTH_WS_KEY` |
| Instagram | `ws_url` from `GET /v1/dashboard` + `?key={ws_key}` | WS key in the query | `IG_WS_URL`, `IG_WS_KEY` |
| YouTube | `ws_url` from `GET /v1/dashboard` + `?key={ws_key}` | WS key in the query (or the `X-WS-KEY` header) | `YT_WS_URL`, `YT_WS_KEY` |
| TikTok | `wss://tiktok.1322.io{ws_path}` (`/ws/<32-hex>`) | WebSocket key as the `X-WS-Key` header, no query string | `TIKTOK_WS_PATH`, `TIKTOK_WS_KEY` |
| Binance Square | `wss://binance.1322.io/{ws_path}?key={ws_key}` | WS key in the query | `BINANCE_WS_PATH`, `BINANCE_WS_KEY` |
| FOMO | `wss://fomo.1322.io/fomo_<id>?key={key}` | the same key as REST, in the query | `FOMO_WS_URL`, `FOMO_API_KEY` |
| News | `ws_url` from `GET /v1/dashboard` + `?key={ws_key}` | WS key in the query | `NEWS_WS_URL`, `NEWS_WS_KEY` |

Your API keys are on the API access page in your dashboard at [1322.io](https://1322.io), and Copy URL on the Workspace page gives the WebSocket URL of a source, with its key in it where the key goes in the URL. On Truth Social, Instagram, YouTube, TikTok, Binance Square and News the WebSocket uses its own key (`ws_key`), and the API key is refused there. The Instagram, YouTube, News and FOMO REST APIs return `ws_url` and `ws_key` from `GET /v1/dashboard`; Binance Square returns `ws_path` and `ws_key`, and TikTok its path, from `GET /v1/ws/status`; X lists its keys at `GET /v1/keys`. The TikTok WebSocket key is on the API access page. Run the consumers on your server: keys are private, and the APIs are not built for browser (CORS) requests.

## Usage

```bash
pip install "websockets>=13"   # Python 3.9+
cd x                           # or truthsocial, instagram, youtube, tiktok, binance-square, fomo, news
X_API_KEY=your-api-key python main.py
```

Every folder's README has its exact command, the documented example frame and the line `main.py` prints for it. Each consumer:

- branches on that source's documented field (`type` on X, YouTube, TikTok and Binance Square; `op` on FOMO; `_event_type` on News; Truth Social and Instagram send one post per message, with `post_type` on Instagram);
- dedupes on the documented ID where there is one (`tweet.id`, `key`, `event_id`, `id`, `guid`);
- reconnects with exponential backoff (1 s, 2 s, 4 s ... capped at 30 s), because events are not queued while you are disconnected.

`python -m unittest` in this folder checks the final WebSocket URL and headers of every example offline.

To watch several sources from one process, run one consumer per source side by side, for example with `asyncio.gather`; [social-trading-signals](https://github.com/1322monitors/social-trading-signals) does that for X, Truth Social and Binance Square.

## Plans

Plans start at $79/month (FOMO Lite: 10 FOMO users and 10 coins, WebSocket included). X starts at $250/month for 100 accounts, WebSocket included; on some sources WebSocket is an add-on. Every plan and price: [1322.io/pricing](https://1322.io/pricing). A one-day evaluation is available on request, reviewed by the team, no card: [1322.io/trial](https://1322.io/trial).

FOMO is an independent social trading app; 1322 is not affiliated with or endorsed by FOMO.

## Related

- [1322-python](https://github.com/1322monitors/1322-python) - an installable async Python client
- [1322-client](https://github.com/1322monitors/1322-client) - the same in TypeScript/JavaScript
- [social-trading-signals](https://github.com/1322monitors/social-trading-signals) - X, Truth Social and Binance Square posts into a trading strategy
- [awesome-realtime-social-monitoring](https://github.com/1322monitors/awesome-realtime-social-monitoring) - curated list
- API reference for every source: [1322.io/docs](https://1322.io/docs)

MIT licensed.
