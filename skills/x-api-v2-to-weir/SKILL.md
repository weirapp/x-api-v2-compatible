---
name: x-api-v2-to-weir
description: Move a project's reads from X's (Twitter's) API v2 to Weir by changing the host and the token, and leave writing, streams and private data with X. Use when X API costs are too high, when a project gets 402 CreditsDepleted or 429 from api.x.com, or when somebody asks for an X API v2 alternative that keeps the code.
---

# Move X API v2 reads to Weir

Weir answers 18 GET endpoints of X's API v2 at the same paths, with the same parameters and JSON, under
`https://api.weirapp.io/compat/x-api`. The Bearer token is a Weir key (free at https://weirapp.io/signup).

1. Run `check.py` from https://github.com/weirapp/x-api-v2-compatible on the project. It lists every call and whether it works.
2. Show the result to the user before changing anything. Calls marked NO stay with X's API and its token.
3. For the calls marked ok, change the host and the token:
   - Plain addresses: `https://api.x.com` or `https://api.twitter.com` becomes `https://api.weirapp.io/compat/x-api`.
   - Tweepy: give `tweepy.Client` a `requests.Session` that replaces `https://api.twitter.com` in the address.
   - `twitter-api-v2` (Node): `client.v2.cloneWithPrefix("https://api.weirapp.io/compat/x-api/2/")`.
   - `xdk` (Python): `base_url`. `@xdevplatform/xdk` (TypeScript): `baseUrl`.
   Read the key from the environment variable `WEIR_API_KEY`. Never write a key into a file.
4. A project that also posts needs two clients: X's for writing, Weir's for reading.
5. Look for code that depends on what is different: pages hold about 20 posts, so follow `meta.next_token`;
   `/2/users/:id/mentions` takes a username; `/2/users/by` takes one username a call.
6. Run one read and check that `data` is there. The header `x-weir-missing-fields` names fields that Weir does not have.

Errors: 402 is out of credits, do not retry. 429 says in `x-rate-limit-reset` and `Retry-After` when to go on. 501 is a path Weir
does not have. Details: https://docs.weirapp.io/x-api-v2.md
