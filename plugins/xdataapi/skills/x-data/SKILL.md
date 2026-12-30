---
name: x-data
description: Read public X (Twitter) data through the xdataapi tools — profiles, posts, threads, replies, quotes, reposters, followers, X lists, trends, and search. Use when the task needs what someone posted on X, who follows whom, how a post was received, what trends in a country or a city, or what X says about a topic, company or person. Covers the x.com search operators and how to keep a read cheap.
---

# Reading X data

The `xdataapi` MCP server reads public X (Twitter) data. Every tool is read-only: there is no
posting, no liking, no direct messages, and no private data.

Each call spends credits from the user's balance. Read the two rules below before the first call.

## Rule 1: batch, never loop

`get_users` takes up to 100 handles and `get_tweets` up to 100 ids, each in one request.
`get_users_tweets` takes up to 50 user ids and gives the latest `count` posts of each (default 3).
Ten single reads cost the same credits as one batch of ten but take ten round trips and ten
rate-limit slots.

```
get_users(handles=["vercel", "github", "x"])      # one call
get_tweets(ids=["20", "21", "22"])                # one call
get_users_tweets(ids=["783214", "813286"])        # latest 3 posts of each, one call
```

`get_users_tweets` takes numeric user ids only. For handles, get the ids from `get_users` first.

Reach for a single `get_user`, `get_tweet` or `get_user_tweets` only when there is genuinely one
subject.

## Rule 2: ask for what you need

`count` decides the bill. A search with `count=10` costs about 10 credits; the same search left at
the default costs about 20. Start small and page with `next_cursor` only while the answer is still
missing.

`fresh=true` re-reads X and costs double. Leave it off unless the data must be seconds old — a
cached read costs half.

## Costs

| Tool | Cost |
|---|---|
| `search_tweets`, `get_user_mentions`, `get_tweet`, `get_tweets`, `get_user`, `get_users`, `get_user_tweets`, `get_users_tweets`, `get_thread`, `get_replies`, `get_quotes`, `get_list_tweets` | 1 credit per result |
| `typeahead_users` | 1 credit per call, for up to about 10 short profiles |
| `get_trends` | 5 credits per call, for up to 50 trends |
| `get_trend_locations` | 1 credit per call |
| `get_retweeters` | 0.5 per profile |
| `get_followers`, `get_following`, `get_list_members` | 0.1 per profile |
| `get_follower_ids` | 0.02 per id |
| `get_balance` | free |

Empty results and failed requests are free. Every response carries `credits_charged` and
`balance_remaining` — watch the second one and tell the user before a large read empties it.

Before a job that could run to thousands of results, call `get_balance` and say what the plan will
cost.

## Search

`search_tweets` takes the x.com operators, the same ones the search box on x.com accepts:

| Operator | Finds |
|---|---|
| `from:handle` | posts by that account |
| `to:handle` | replies addressed to that account |
| `since:YYYY-MM-DD` `until:YYYY-MM-DD` | a date window |
| `min_faves:N` `min_retweets:N` | posts above an engagement floor |
| `lang:en` | one language |
| `"exact phrase"` | the phrase, not the words |
| `a OR b` | either term |
| `-term` `-filter:replies` | exclude |
| `filter:links` `filter:media` | only posts with links or media |

Combine them. Narrow first, widen only if the answer is thin:

```
from:vercel since:2026-09-01 -filter:replies
"model context protocol" min_faves:50 lang:en since:2026-09-01
(from:x OR from:xdevelopers) until:2026-09-20
```

`product` is `Latest` by default and always available. `Top` ranks by engagement but X refuses it to
some reading sessions; that refusal is HTTP 403 and costs nothing, so fall back to `Latest`.

## Choosing the tool

| The question | The tool |
|---|---|
| What is being said about X? | `search_tweets` |
| What did this account post? | `get_user_tweets` |
| Who mentions this account? | `get_user_mentions` |
| What did these accounts post lately? | `get_users_tweets` |
| Who is this account? | `get_user`, or `get_users` for several |
| What is the handle of this person or brand? | `typeahead_users` with the start of the name |
| What is in this thread? | `get_thread` — the whole conversation in one call |
| How did people answer this post? | `get_replies`, and `get_quotes` for commentary |
| Who spread this post? | `get_retweeters` |
| Who follows this account? | `get_followers` for profiles, `get_follower_ids` when ids are enough |
| What do the accounts of this X list post? | `get_list_tweets` |
| Who is on this list? | `get_list_members` |
| What trends now, in the world, a country or a city? | `get_trends` |
| Which cities of a country have trends? | `get_trend_locations` |
| How much budget is left? | `get_balance` |

`get_thread` returns the focal post first and then the conversation, so prefer it over walking
replies by hand.

`get_trends` takes `country` (two letters, `US`) or `woeid` (a city, from `get_trend_locations`), and
with neither gives the whole world. To see the posts of a trend, pass its `query` to `search_tweets`
as `q`.

Handles work with or without the leading `@`, and a numeric user id works anywhere a handle does.

## Paging

A response with `next_cursor` has more. Pass it back as `cursor` to continue. A page you have
already read costs half when you read it again inside the cache window, so re-reading a page to
re-check something is cheap; fetching a new page is not.

To poll for new posts, pass `since_id` (the id of the newest post you have) or `since` to
`get_user_tweets`, `get_users_tweets` or `get_list_tweets`: only newer posts come back. Polls of
user timelines have a limit per minute; to watch many accounts, poll one X list with
`get_list_tweets`.

## When a call fails

Failures are free. Read `error.code` and act on it:

| Code | Meaning | Do |
|---|---|---|
| `no_credits` | the balance is empty | stop and tell the user to top up at https://xdataapi.io/dashboard |
| `not_found` | no such account or post, or it is private | say so; do not retry |
| `product_unavailable` | X refused this search product | retry once with `product=Latest` |
| `rate_limited` | the rate limit of the account (all its keys share it) | wait, then retry once |
| `invalid_key` | the key is unknown or revoked | stop; the user must fix the key |

A 403 on `get_followers`, `get_following` or `get_retweeters` means the reading account X gave us
is not allowed that view. It is free. Report it rather than retrying in a loop.

## Reporting

Quote posts with the author's handle and the date. Link a post as
`https://x.com/<handle>/status/<id>`. Say when a figure came from a cached read rather than a fresh
one if the user is asking about something happening right now.
