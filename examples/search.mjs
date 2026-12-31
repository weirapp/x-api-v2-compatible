// The Node package twitter-api-v2, reading through Weir. npm install twitter-api-v2
import { TwitterApi } from "twitter-api-v2";

const weir = new TwitterApi(process.env.WEIR_API_KEY).v2.cloneWithPrefix(
  "https://api.weirapp.io/compat/x-api/2/",
);

const found = await weir.search("from:NASA -is:retweet", {
  max_results: 10,
  "tweet.fields": "created_at,public_metrics",
});
for (const post of found.tweets) {
  console.log(post.created_at, post.public_metrics.like_count, post.text.slice(0, 80));
}
