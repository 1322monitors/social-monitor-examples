# News

Prints every new article from the news feeds you subscribe to, with its categories, as it arrives on the 1322 News WebSocket feed. 22 news outlets are available, all included in the plan. Articles arrive sub-second from the moment each article is publicly available (an outlet's own publish time can be earlier, so 1322 clocks News from public availability).

## Run

```bash
pip install "websockets>=13"   # Python 3.9+
NEWS_WS_PATH=your-ws-path NEWS_WS_KEY=your-ws-key python main.py
```

| | |
|---|---|
| WebSocket | `wss://newsfeed.1322.io/{ws_path}?key={ws_key}`, always on `newsfeed.1322.io`, the same host as REST |
| Auth | the WS key in the `key` query parameter |
| Keys | `ws_path` and `ws_key` from `GET https://newsfeed.1322.io/v1/dashboard` (send your API key as `X-Api-Key`); the API key is on the API access page in your dashboard |
| Branch on | `_event_type`, which is `LIVE_POST` for a new article |
| Dedupe on | `guid` (the article ID) |

Subscribe to feeds over REST first, for example `POST /v1/subscribe` with `{"feed": "BBC News"}`. Feed names must match the available feeds list exactly.

## Frame

```json
{
  "feed": "Example Wire",
  "guid": "https://news.example.com/city/transit-line-opens",
  "url": "https://news.example.com/city/transit-line-opens",
  "title": "Example City opens its new transit line",
  "publish_time": "2026-10-15T14:02:58+00:00",
  "primary_category": "News",
  "categories": [
    "News",
    "Local"
  ],
  "author": "Example Wire staff",
  "keywords": [
    "transit",
    "city"
  ],
  "description": "The line adds six stations.",
  "summary": "The line adds six stations and runs every eight minutes.",
  "media": [
    {
      "url": "https://news.example.com/img/transit.jpg",
      "type": "image",
      "caption": "The first train"
    }
  ],
  "full_text": "Full article body text.",
  "_event_type": "LIVE_POST",
  "_sent_time": "2026-10-15T14:03:00.412000+00:00"
}
```

`main.py` prints:

```
[2026-10-15T14:02:58+00:00] Example Wire [News,Local] Example City opens its new transit line https://news.example.com/city/transit-line-opens
```

`feed` is the outlet name from the available feeds list, `full_text` is the extracted article body, and `_sent_time` is when 1322 sent the article.

## Notes

- One message per article, from every feed you subscribe to.
- Events are not queued while you are disconnected, so `main.py` reconnects with exponential backoff (1 s, 2 s, 4 s ... capped at 30 s).
- Run it on your server: your keys are private, and the API is not built for browser (CORS) requests.

Quick start: https://1322.io/docs/news · full reference and the available feeds: https://1322.io/docs
