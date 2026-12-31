#!/usr/bin/env python3
"""Find the calls of X's API v2 in a project and say which ones Weir answers at the same path.

    python check.py            # the folder you are in
    python check.py path/to/project

Knows plain addresses (api.x.com/2/..., api.twitter.com/2/...), Tweepy's Client and the Node package twitter-api-v2.
Reads files only. No network, no packages, changes nothing. Works with Python 3.8 and newer.
"""
import os
import re
import sys

NEW = "https://api.weirapp.io/compat/x-api"

# The GET paths Weir answers. An id is written as X's documentation does.
WORKS = [
    "tweets/search/recent", "tweets/search/all", "tweets", "tweets/:id", "tweets/:id/quote_tweets",
    "tweets/:id/retweeted_by", "users", "users/:id", "users/by", "users/by/username/:username", "users/:id/tweets",
    "users/:id/mentions", "users/:id/followers", "users/:id/following", "lists/:id", "lists/:id/tweets",
    "lists/:id/members", "spaces/:id",
]
NOTES = {
    "users/:id/mentions": "with the username in place of the id",
    "users/by": "one username a call",
}
INSTEAD = [
    ("tweets/search/stream", "live alerts for up to 50 accounts, or a saved search: https://weirapp.io/twitter-alerts"),
    ("tweets/sample", "live alerts for up to 50 accounts, or a saved search: https://weirapp.io/twitter-alerts"),
    ("tweets/counts", "page through the search and count"),
    ("users/search", "POST https://api.weirapp.io/v1/x/users/search"),
    ("spaces/search", "one Space at a time: spaces/:id"),
    ("users/me", "stay with X: Weir has no X login"),
]
TWEEPY = {
    "search_recent_tweets": "tweets/search/recent", "search_all_tweets": "tweets/search/all", "get_tweets": "tweets",
    "get_tweet": "tweets/:id", "get_quote_tweets": "tweets/:id/quote_tweets", "get_retweeters": "tweets/:id/retweeted_by",
    "get_users": "users", "get_user": "users/:id", "get_users_tweets": "users/:id/tweets",
    "get_users_mentions": "users/:id/mentions", "get_users_followers": "users/:id/followers",
    "get_users_following": "users/:id/following", "get_list": "lists/:id", "get_list_tweets": "lists/:id/tweets",
    "get_list_members": "lists/:id/members", "get_space": "spaces/:id",
}
TWEEPY_NO = ("create_tweet delete_tweet like unlike retweet unretweet follow_user unfollow_user bookmark remove_bookmark "
             "get_bookmarks get_liking_users get_liked_tweets get_home_timeline get_recent_tweets_count get_all_tweets_count "
             "get_me create_direct_message get_direct_message_events mute unmute hide_reply search_spaces").split()
NODE = {
    "search": "tweets/search/recent", "searchAll": "tweets/search/all", "tweets": "tweets", "singleTweet": "tweets/:id",
    "quotes": "tweets/:id/quote_tweets", "tweetRetweetedBy": "tweets/:id/retweeted_by", "users": "users",
    "user": "users/:id", "userByUsername": "users/by/username/:username", "usersByUsernames": "users/by",
    "userTimeline": "users/:id/tweets", "userMentionTimeline": "users/:id/mentions", "followers": "users/:id/followers",
    "following": "users/:id/following", "list": "lists/:id", "listTweets": "lists/:id/tweets",
    "listMembers": "lists/:id/members", "space": "spaces/:id",
}
SKIP = {".git", "node_modules", ".venv", "venv", "dist", "build", ".next", "__pycache__", "target", "site-packages"}
CODE = ".py .js .mjs .cjs .ts .tsx .jsx .go .rs .rb .php .java .kt .cs .sh .yml .yaml .json .toml .ipynb .swift .dart".split()
PATH = re.compile(r"(?:api\.(?:x|twitter)\.com)/2/([A-Za-z0-9_:{}$<>.%/-]*)")


def shape(path):
    """tweets/1234/quote_tweets, users/{user_id}/tweets and users/${id}/tweets are the same endpoint."""
    parts = [p for p in path.strip("/").split("/") if p]
    out = []
    for i, part in enumerate(parts):
        before = parts[i - 1] if i else ""
        if before == "username":
            out.append(":username")
        elif re.fullmatch(r"[a-z_]+", part):
            out.append(part)
        else:
            out.append(":id")
    return "/".join(out)


def verdict(path):
    if path in WORKS:
        return True, NOTES.get(path, "")
    for start, instead in INSTEAD:
        if path.startswith(start):
            return False, instead
    return False, "stay with X's API for this one" if path else "no path next to the address"


def files(top):
    if os.path.isfile(top):
        yield top
        return
    for folder, names, found in os.walk(top):
        names[:] = [n for n in names if n not in SKIP]
        for name in found:
            if os.path.splitext(name)[1].lower() in CODE:
                yield os.path.join(folder, name)


def main(top):
    good, other, lines, libraries = 0, 0, [], set()
    for name in files(top):
        if os.path.abspath(name) == os.path.abspath(__file__):
            continue
        try:
            with open(name, encoding="utf-8", errors="ignore") as handle:
                text = handle.read()
        except OSError:
            continue
        tweepy = "tweepy" in text and re.search(r"tweepy\.(asynchronous\.)?(Async)?Client|from tweepy import", text)
        node = "twitter-api-v2" in text and not name.endswith(".json")
        for number, line in enumerate(text.splitlines(), 1):
            calls = [(shape(p), "GET " + p) for p in PATH.findall(line)]
            if tweepy:
                libraries.add("Tweepy")
                for method in re.findall(r"\.([a-z_]+)\(", line):
                    if method in TWEEPY:
                        calls.append((TWEEPY[method], f"{method}()"))
                    elif method in TWEEPY_NO:
                        calls.append(("", f"{method}()"))
            if node:
                libraries.add("twitter-api-v2")
                calls += [(NODE[m], f"{m}()") for m in re.findall(r"v2\.([A-Za-z]+)\(", line) if m in NODE]
                calls += [("", f"{m}()") for m in re.findall(r"v2\.(tweet|reply|like|unlike|retweet|follow|unfollow|me|"
                                                              r"searchStream|sampleStream|tweetLikedBy|bookmarks|sendDmToParticipant)\(", line)]
            for path, shown in calls:
                works, note = verdict(path) if path else (False, "stay with X's API for this one")
                good += works
                other += not works
                lines.append(f"  {'ok  ' if works else 'NO  '} {shown:<44} {name}:{number}" + (f"\n       {note}" if note else ""))
    if not lines:
        print("No call of X's API v2 found.")
        return 0
    print("\n".join(lines))
    print(f"\n{good} call(s) work on Weir at the same path, {other} do not.")
    print(f"Change the host to {NEW} and the Bearer token to a Weir key.")
    if libraries:
        print(f"For {' and '.join(sorted(libraries))}, the README has the lines.")
    return 1 if other else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
