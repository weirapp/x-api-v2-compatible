"""A search in the format of X's API v2, with Python's standard library only. Only HOST and the token are new."""
import json
import os
import sys
import urllib.parse
import urllib.request

# HOST = "https://api.x.com"
HOST = "https://api.weirapp.io/compat/x-api"
TOKEN = os.environ["WEIR_API_KEY"]


def get(path, **params):
    query = urllib.parse.urlencode({name.replace("__", "."): value for name, value in params.items()})
    request = urllib.request.Request(f"{HOST}{path}?{query}", headers={"Authorization": f"Bearer {TOKEN}"})
    with urllib.request.urlopen(request, timeout=60) as answer:
        return json.load(answer)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # posts have emoji, and Windows would write them in its own code page
    page = get("/2/tweets/search/recent", query="from:NASA -is:retweet", max_results=10,
               tweet__fields="created_at,public_metrics", expansions="author_id")
    for post in page.get("data", []):
        print(post["created_at"], post["public_metrics"]["like_count"], post["text"][:80].replace("\n", " "))
