# X API v2 compatible: keep your code, change the host

[Weir](https://weirapp.io) answers 18 read endpoints of X's (Twitter's) API v2 **at the same paths, with the same parameters
and the same JSON**. A program that reads from X changes two things, the host and the token:

```diff
- https://api.x.com/2/tweets/search/recent
+ https://api.weirapp.io/compat/x-api/2/tweets/search/recent
```

```bash
curl "https://api.weirapp.io/compat/x-api/2/tweets/search/recent?query=from:NASA&tweet.fields=created_at,public_metrics" \
  -H "Authorization: Bearer $WEIR_API_KEY"
```

1,000 posts cost $0.105 to $0.175 instead of X's $5.00, and you need no X developer account. A key is free:
[sign up](https://weirapp.io/signup), 2,000 credits a month, no card. We make Weir, so test it with your own calls before
you rely on it.

## Which of your calls keep working?

`check.py` reads your project and tells you, line by line. It knows plain addresses, Tweepy and `twitter-api-v2`, needs no
packages, uses no network and changes nothing:

```bash
curl -O https://raw.githubusercontent.com/weirapp/x-api-v2-compatible/main/check.py
python check.py path/to/your/project
```

```text
  ok   search_recent_tweets()                       bot.py:3
  NO   create_tweet()                               bot.py:4
       stay with X's API for this one

1 call(s) work on Weir at the same path, 1 do not.
```

| Works (GET, 18) | |
| --- | --- |
| Search | `/2/tweets/search/recent`, `/2/tweets/search/all` |
| Posts | `/2/tweets?ids=`, `/2/tweets/:id`, `/2/tweets/:id/quote_tweets`, `/2/tweets/:id/retweeted_by` |
| Accounts | `/2/users?ids=` and `/2/users/by?usernames=` (up to 100 in one call), `/2/users/:id`, `/2/users/by/username/:username` |
| Of an account | `/2/users/:id/tweets`, `/2/users/:username/mentions`, `/2/users/:id/followers`, `/2/users/:id/following` |
| Lists and Spaces | `/2/lists/:id`, `/2/lists/:id/tweets`, `/2/lists/:id/members`, `/2/spaces/:id` |

| Does not work | What to use |
| --- | --- |
| Posting, liking, reposting, following, messages, bookmarks | X's own API. Weir only reads, and many programs post through X and read through Weir |
| Streams and webhooks | [Live alerts](https://weirapp.io/twitter-alerts) for up to 50 accounts, to a webhook or over a [WebSocket](https://docs.weirapp.io/live-stream), or a [saved search](https://docs.weirapp.io/monitors) |
| Post counts | Page through the search and count |
| Who liked a post | Nothing: X made likes private |

An unsupported path answers HTTP 501 and says what to use, instead of failing in silence.

## Tweepy

Tweepy writes X's address into its request method, so a small session class changes it:

```python
class WeirSession(requests.Session):
    def request(self, method, url, **options):
        return super().request(method, url.replace("https://api.twitter.com", "https://api.weirapp.io/compat/x-api"), **options)

client = tweepy.Client(bearer_token=os.environ["WEIR_API_KEY"], wait_on_rate_limit=True)
client.session = WeirSession()
```

`search_recent_tweets`, `get_users_tweets`, `Paginator` and `wait_on_rate_limit` then work as before. The whole example:
[`examples/tweepy_search.py`](examples/tweepy_search.py).

## Node.js: twitter-api-v2

```js
const weir = new TwitterApi(process.env.WEIR_API_KEY).v2.cloneWithPrefix("https://api.weirapp.io/compat/x-api/2/");
const found = await weir.search("from:NASA -is:retweet");
```

The whole example: [`examples/search.mjs`](examples/search.mjs).

## X's own SDKs

`xdk` for Python takes `base_url`, `@xdevplatform/xdk` for TypeScript takes `baseUrl`: give both
`https://api.weirapp.io/compat/x-api` and your Weir key as the Bearer token.

## No library

[`examples/plain_search.py`](examples/plain_search.py) needs only Python.

## If a coding agent does the work

Give it [this skill](skills/x-api-v2-to-weir/SKILL.md), or paste this into Claude Code, Codex or Cursor:

```text
This project reads from X's API v2. Run https://raw.githubusercontent.com/weirapp/x-api-v2-compatible/main/check.py on it and
show me the result. Then send the calls that are marked ok to https://api.weirapp.io/compat/x-api instead of
https://api.x.com, with the Bearer token from the environment variable WEIR_API_KEY. Leave the others with X's API and its
token. Paths, parameters and response fields stay as they are. For Tweepy and twitter-api-v2 use the lines in
https://github.com/weirapp/x-api-v2-compatible.
```

## What is different

- **Pages hold about 20 posts,** whatever `max_results` says. `meta.next_token` leads on, and paginators follow it.
- **Mentions take the username** in the place of the id.
- **Lookups of several accounts work as at X:** up to 100 in one call, by username or by id. Names that don't exist come back
  in `errors`.
- **Searches can go back further.** With a `start_time`, `/2/tweets/search/recent` is not limited to 7 days.
- **A field Weir does not have is left out** and named in the header `x-weir-missing-fields`.
- **HTTP 429 carries `x-rate-limit-reset`,** as X's does. HTTP 402 means the credits are used up.

Every endpoint with its cost, the search operators and the errors: [the guide](docs/guide.md), also at
[docs.weirapp.io/x-api-v2](https://docs.weirapp.io/x-api-v2).

## Questions

**Is this X's API?** No. Weir is an independent service that reads public X data and answers in the format of X's API. X's own
tokens do not work here.

**When should I stay with X?** When you post, when you need a stream or private data, or when a contract asks for X's own
API. X's per-post price also covers a post for the whole day, so reading the same few posts again and again costs nothing extra
there.

**Something answers differently than X did?** Open an issue here with the path and the field, without your key, or write to
support@weirapp.io.

## License

MIT. The names X and Twitter belong to their owner and are used here only to say what this is for.
