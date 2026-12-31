"""Tweepy's Client, reading through Weir. pip install tweepy"""
import os
import sys

import requests
import tweepy

WEIR = "https://api.weirapp.io/compat/x-api"


class WeirSession(requests.Session):
    """Tweepy writes X's address into its request method, so the session changes it."""

    def request(self, method, url, **options):
        return super().request(method, url.replace("https://api.twitter.com", WEIR), **options)


client = tweepy.Client(bearer_token=os.environ["WEIR_API_KEY"], wait_on_rate_limit=True)
client.session = WeirSession()

sys.stdout.reconfigure(encoding="utf-8")  # posts have emoji, and Windows would write them in its own code page
response = client.search_recent_tweets("from:NASA -is:retweet", max_results=10,
                                       tweet_fields=["created_at", "public_metrics"])
for tweet in response.data or []:
    print(tweet.created_at, tweet.public_metrics["like_count"], tweet.text[:80].replace("\n", " "))
