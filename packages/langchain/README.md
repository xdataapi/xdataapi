# langchain-xdataapi

LangChain tools for [xdataapi.io](https://xdataapi.io): read-only public X (Twitter) data.
Profiles, posts, threads, replies, quotes, reposters, followers, lists, polls for new posts, and search
with the x.com operators.

Read-only by design. No posting, no likes, no direct messages, no private data.
Not affiliated with X Corp.

```bash
pip install langchain-xdataapi
```

## Use

```python
from langchain_xdataapi import XdataapiToolkit

# Reads XDATAAPI_KEY from the environment.
tools = XdataapiToolkit.from_api_key().get_tools()
```

With an agent:

```python
from langchain.agents import create_agent
from langchain_xdataapi import XdataapiToolkit

agent = create_agent(
    "anthropic:claude-opus-5",
    tools=XdataapiToolkit.from_api_key(max_results=25).get_tools(),
)
result = agent.invoke({"messages": [{"role": "user", "content": "What is @vercel posting about this week?"}]})
```

One tool on its own:

```python
from langchain_xdataapi import SearchTweets, XdataapiClient

search = SearchTweets(client=XdataapiClient())
print(search.invoke({"q": "from:vercel since:2026-09-01", "count": 10}))
```

## Tools

| Tool | Reads | Credits |
|---|---|---|
| `x_search_tweets` | Search with the x.com operators | 1 per result |
| `x_typeahead_users` | Up to about 10 accounts whose handle or name starts with a text | 1 per call |
| `x_get_user` | One profile, by `handle` or by numeric user `id` | 1 |
| `x_get_users` | Up to 100 profiles in one call, by `handles` or by `ids` | 1 per profile |
| `x_get_user_tweets` | Latest posts of a user; with `replies=True`, also the replies | 1 per post |
| `x_get_users_tweets` | Latest posts of up to 50 users in one call, by `ids`; `replies=True` as above | 1 per post |
| `x_get_list_tweets` | Latest posts of an X list, by list `id` | 1 per post |
| `x_get_list_members` | Accounts in an X list, as profiles | 0.1 per profile |
| `x_get_user_mentions` | Posts that mention a user | 1 per post |
| `x_get_tweet` | One post | 1 |
| `x_get_tweets` | Up to 100 posts in one call | 1 per post |
| `x_get_thread` | A post with its thread and replies | 1 per post |
| `x_get_replies` | Direct replies to a post | 1 per reply |
| `x_get_quotes` | Posts that quote a post | 1 per post |
| `x_get_retweeters` | Accounts that reposted a post | 0.5 per profile |
| `x_get_followers` | Followers, as profiles | 0.1 per profile |
| `x_get_follower_ids` | Follower ids only | 0.02 per id |
| `x_get_following` | Accounts a user follows | 0.1 per profile |
| `x_get_balance` | Credits left and rate limit | free |

Failed requests cost nothing. 100 empty `x_search_tweets`, `x_get_user_mentions` or `x_get_quotes` calls in 24 hours
are free, and each one after that costs 1 credit. A poll of a timeline or a list with no new post is free after the
first pack; before it, it counts with those 100. A repeated read inside the cache window costs half.
Every response carries `credits_charged` and `balance_remaining`, so the model can see the budget shrink
and stop on its own.

## Polls for new posts

`x_get_user_tweets`, `x_get_users_tweets` and `x_get_list_tweets` take `since_id` (the newest post id you have) or
`since` (an RFC 3339 time or Unix seconds). Only the newer posts come back. Polls of user timelines that read X are
limited to 10 a minute before the first pack and 30 after; reads from the cache do not count. List polls have no
such limit, so to watch many accounts, put them in one public list and poll `x_get_list_tweets`.

A post that links an X Article has an `article` field with the title, the preview text and the cover.

## Spending guards

`max_results` caps the page size of every paging tool, so one agent step cannot ask for more than you allow:

```python
toolkit = XdataapiToolkit.from_api_key(max_results=25)
```

Narrow the surface with `include` or `exclude`:

```python
toolkit = XdataapiToolkit.from_api_key(include=["x_search_tweets", "x_get_user", "x_get_balance"])
```

## Errors

A failure the model can act on — no credits, not found, a search product X refused — comes back as JSON
with `error.code`, so the model can change plan. None of those are charged.
A missing or revoked key raises `XdataapiAuthError`, because no model can repair it.
Rate limits and upstream faults raise `XdataapiError`, so your framework's retry policy sees them.

## MCP instead

An agent that speaks MCP needs no package. Connect the hosted server:

```bash
claude mcp add --transport http xdataapi https://api.xdataapi.io/mcp
```

It signs in with OAuth on first use. It is on the official MCP Registry as `io.xdataapi/xdataapi`.

## Keys and pricing

Get a key at [xdataapi.io/dashboard](https://xdataapi.io/dashboard). 1,000 credits to start, no card.
Prepaid packs from $10; credits never expire. Live status: [xdataapi.io/status](https://xdataapi.io/status).

MIT licensed.
