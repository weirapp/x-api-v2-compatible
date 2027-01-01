# X API v2 compatibility

> Copied from https://docs.weirapp.io/x-api-v2 on 1 January 2027. That page is always the current version.

Code written for X's own API v2 can read from Weir after two changes: the host and the token. The
paths, the parameters, the answers and the errors keep X's format, so the rest of the program stays
as it is.

|       | X's API                      | Weir                                  |
| ----- | ---------------------------- | ------------------------------------- |
| Host  | `https://api.x.com`          | `https://api.weirapp.io/compat/x-api` |
| Token | The Bearer token of an X app | Your [Weir API key](https://docs.weirapp.io/authentication)  |

`/2/tweets/search/recent` is then `/compat/x-api/2/tweets/search/recent`, and so on. Weir is an
independent service: the format is X's, the data, the limits and the prices are Weir's. X's own tokens
do not work here.

This page is for programs that already exist. New code is simpler with
[Weir's own endpoints](https://docs.weirapp.io/reference/x/searchX): they return every field without being asked, and also read
replies, threads and Articles.

## Check your program first

A small script reads a project and lists, line by line, which of its calls work here and which do not. It
knows plain addresses, tweepy and `twitter-api-v2`, needs only Python, and sends nothing anywhere:

```bash
curl -O https://raw.githubusercontent.com/weirapp/x-api-v2-compatible/main/check.py
python check.py path/to/your/project
```

The [same repository](https://github.com/weirapp/x-api-v2-compatible) has the examples below as files, and a
skill for Claude Code, Codex and other coding agents.

## curl

```bash
curl --get https://api.weirapp.io/compat/x-api/2/tweets/search/recent \
  --header "Authorization: Bearer $WEIR_API_KEY" \
  --data-urlencode 'query=from:XDevelopers -is:retweet' \
  --data-urlencode 'tweet.fields=created_at,public_metrics'
```

## tweepy

`tweepy.Client` has no option for the host, so give it a session that sends every request to Weir's:

```python
import os
from urllib.parse import urlsplit

import requests
import tweepy


class WeirSession(requests.Session):
    def request(self, method, url, **options):
        url = "https://api.weirapp.io/compat/x-api" + urlsplit(url).path
        return super().request(method, url, **options)


client = tweepy.Client(bearer_token=os.environ["WEIR_API_KEY"], wait_on_rate_limit=True)
client.session = WeirSession()

response = client.search_recent_tweets(
    "from:XDevelopers -is:retweet",
    max_results=20,
    tweet_fields=["created_at", "public_metrics"],
    expansions=["author_id"],
)
for tweet in response.data or []:
    print(tweet.created_at, tweet.public_metrics["like_count"], tweet.text)
```

`wait_on_rate_limit` works, and so does `tweepy.Paginator`. Give the paginator a `limit`: each page
is a call that costs credits. `tweepy.API` is for X's older API v1.1 and does not work with Weir.

## twitter-api-v2 for Node.js

`cloneWithPrefix` gives a client with another address:

```js
import { TwitterApi } from "twitter-api-v2";

const weir = new TwitterApi(process.env.WEIR_API_KEY).v2.cloneWithPrefix(
  "https://api.weirapp.io/compat/x-api/2/",
);

const found = await weir.search("from:XDevelopers -is:retweet", {
  "tweet.fields": "created_at,public_metrics",
});
for (const post of found.tweets) console.log(post.created_at, post.text);
```

## X's own SDKs

Both take the host as an option. In Python (`xdk`):

```python
import os

from xdk import Client

client = Client(
    base_url="https://api.weirapp.io/compat/x-api",
    bearer_token=os.environ["WEIR_API_KEY"],
)

pages = client.posts.search_recent(
    query="from:XDevelopers -is:retweet",
    max_results=20,
    post_fields=["created_at", "public_metrics"],
)
for post in next(pages).data or []:
    print(post.created_at, post.text)
```

In TypeScript (`@xdevplatform/xdk`):

```ts
import { Client } from "@xdevplatform/xdk";

const client = new Client({
  baseUrl: "https://api.weirapp.io/compat/x-api",
  bearerToken: process.env.WEIR_API_KEY,
});

const posts = await client.posts.searchRecent("from:XDevelopers -is:retweet", {
  maxResults: 20,
  postFields: ["created_at", "public_metrics"],
});
console.log(posts.data);
```

These SDKs ask for `post.fields` where older code asks for `tweet.fields`. As on X, a request with
`post.fields` is answered in the newer names (`includes.posts`, `repost_count`) and any other in the
older ones (`includes.tweets`, `retweet_count`).

## What works

All of it is read with `GET`. Every call costs 1 credit, plus what it returns:

| Path                             | Returns                  | Credits, on top of 1 a call            |
| -------------------------------- | ------------------------ | -------------------------------------- |
| `/2/tweets/search/recent`        | Posts of the last 7 days | 1 a post                               |
| `/2/tweets/search/all`           | Posts of any time        | 1 a post                               |
| `/2/tweets?ids=`                 | Up to 100 posts          | 1 a post                               |
| `/2/tweets/:id`                  | One post                 | 1                                      |
| `/2/tweets/:id/quote_tweets`     | Its quotes               | 1 a post                               |
| `/2/tweets/:id/retweeted_by`     | Who reposted it          | 1 an account                           |
| `/2/users?ids=`                  | Up to 100 profiles       | 2 a profile                            |
| `/2/users/:id`                   | One profile              | 2                                      |
| `/2/users/by?usernames=`         | Up to 100 profiles       | 2 a profile                            |
| `/2/users/by/username/:username` | One profile              | 2                                      |
| `/2/users/:id/tweets`            | The account's posts      | 1 a post, and 2 for the first page     |
| `/2/users/:username/mentions`    | Posts that mention it    | 1 a post                               |
| `/2/users/:id/followers`         | Who follows it           | 1 an account, and 2 for the first page |
| `/2/users/:id/following`         | Whom it follows          | 1 an account, and 2 for the first page |
| `/2/lists/:id`                   | One List                 | 2                                      |
| `/2/lists/:id/tweets`            | Its posts                | 1 a post                               |
| `/2/lists/:id/members`           | Its members              | 1 an account                           |
| `/2/spaces/:id`                  | One Space                | 2                                      |

`x-credits-charged` in each answer says what the call cost. A failed call costs nothing. What credits
cost is on [Billing and credits](https://docs.weirapp.io/billing).

## What does not

X's other paths answer `501` with a sentence that says what to use instead:

| X's API                                           | On Weir                                                                                         |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| Posting, liking, reposting, following             | Nothing. Weir only reads                                                                        |
| Filtered, sample and full streams, webhooks       | [Live lists](https://docs.weirapp.io/monitors#live-lists) of up to 50 accounts, or a [monitor](https://docs.weirapp.io/monitors) for a search |
| Post counts                                       | Page through a search and count                                                                 |
| `/2/users/search`                                 | [`POST /v1/x/users/search`](https://docs.weirapp.io/reference/x/searchXUsers)                                          |
| Several Spaces, or a search for Spaces            | `/2/spaces/:id`, one at a time                                                                  |
| Who liked a post, and what an account liked       | Nothing. X made both private                                                                    |
| `/2/users/me`, bookmarks, home timeline, messages | Nothing. Weir has no X login                                                                    |
| Trends, Communities, the Lists of an account      | Nothing                                                                                         |

`GET https://api.weirapp.io/compat/x-api` lists every path of both kinds, without a key.

## Fields and expansions

As on X, an answer holds little until you ask for more. A post comes with `id`, `text` and
`edit_history_tweet_ids`; an account with `id`, `name` and `username`. `tweet.fields`, `user.fields`,
`media.fields`, `list.fields`, `space.fields` and `expansions` add the rest. A name that X does not
have is a `400`.

A field that X has and Weir does not is left out, and a response header names it:

```
x-weir-missing-fields: tweet.context_annotations, tweet.geo
```

With `expansions=author_id` a post brings its author's whole profile, counts included, and with
`attachments.media_keys` its pictures and videos with their size, alternative text and files. What is
missing is this:

- **Of a post:** `geo`, `context_annotations`, `reply_settings`, `edit_controls` and
  `attachments.poll_ids`.
- **Of an account:** `affiliation`, `subscription_type`, `most_recent_tweet_id` and what only its
  owner sees.
- **Of a reply:** the answered post is in `includes` when it is in the same answer. Its id is always in
  `referenced_tweets`, and its author's in `in_reply_to_user_id`.
- **Of a pinned post:** `pinned_tweet_id`, without the post in `includes`.
- **Of a quoted or reposted post** in `includes`: whether it quotes a post itself.

## Search operators

Weir searches with X's search box, which has other names for some of the operators. They are translated:
`is:retweet`, `is:reply`, `is:quote`, `is:verified`, `has:media`, `has:images`, `has:video_link`,
`has:links`, `has:hashtags`, `has:mentions`, `min_likes:`, `min_reposts:` and `quotes_of_tweet_id:` all
work, and so do the ones that are the same in both, such as `from:`, `lang:`, `url:` and
`conversation_id:`. `OR` is read before a space, as on X's API: `cat OR dog lang:en` means
`(cat OR dog) lang:en`.

An operator the search box does not have is a `400` that names it, rather than a search that quietly
means something else: `context:`, `entity:`, `place:`, `place_country:`, `point_radius:`,
`bounding_box:`, `has:geo`, `has:cashtags`, `retweets_of:`, `retweets_of_tweet_id:` and
`in_reply_to_tweet_id:`. So are an account's id in `from:` or `to:`, which take a username here, and a
minus in front of a parenthesis.

A query can have 500 characters.

## What is different

- **Pages are shorter.** X serves about 20 posts a page, so that is the most in one answer, whatever
  `max_results` says. `meta.next_token` leads to the rest. A page of followers has about 70 accounts, and
  one of a List up to 100 posts.
- **Searches can go back further.** Without `start_time` or `since_id` they start where X's do: 7 days
  ago, and 30 days ago for `/2/tweets/search/all`. A `start_time` of any age works in both.
- **Mentions take a username.** `/2/users/XDevelopers/mentions` works and an id is a `400`. In tweepy that is
  `client.get_users_mentions("XDevelopers")`. On the other `/2/users/:id` paths both work.
- **Digits alone are an id.** An account whose username is only digits is found by its id.
- **An account's posts come from its profile,** which holds the newest 3,200 posts and replies, or the
  newest 800 posts with `exclude=replies`. With replies, a profile also shows the posts they answer. Those
  are left out here, and so are posts outside `start_time`, `end_time`, `since_id` and `until_id`; they
  were read all the same, and cost the same. To read an older window, search for `from:XDevelopers` with
  `start_time` and `end_time`.
- **Long posts are whole.** `text` is not cut, and `note_tweet` has the same text again.
- **Edits are elsewhere.** `edit_history_tweet_ids` has the id of the post itself only. Its versions are at
  [`GET /v1/x/posts/{id}/edits`](https://docs.weirapp.io/reference/x/getXPostEdits).

## Errors and limits

Errors are X's problem objects, with `title`, `detail`, `type` and `status`. `x-request-id` has the id
to quote in a support request.

| Status | Meaning                                                                                             |
| ------ | --------------------------------------------------------------------------------------------------- |
| `400`  | A parameter, field or operator that cannot be used. `errors` names it.                              |
| `401`  | No key, or not a Weir key.                                                                          |
| `402`  | Out of credits. `detail` says where to buy more. Retrying does not help.                            |
| `429`  | Too many calls for now. `x-rate-limit-reset`, in Unix seconds, and `Retry-After` say when to go on. |
| `501`  | A path of X's API that Weir does not have.                                                          |
| `503`  | X was busy or unreachable. Try again after `Retry-After`.                                           |

A post, account, List or Space that does not exist is a `200` with `errors` and no `data`, as on X. In a
call with several ids, the ones that were found are in `data` and the others in `errors`.

`x-rate-limit-limit`, `x-rate-limit-remaining` and `x-rate-limit-reset` come with the answers, as on X.
Weir's limit is per minute, where X's is per 15 minutes: [Rate limits](https://docs.weirapp.io/errors#rate-limits).
