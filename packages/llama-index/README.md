# llama-index-tools-xdataapi

LlamaIndex tool spec for [xdataapi.io](https://xdataapi.io): read-only public X (Twitter) data.
Profiles, posts, threads, replies, quotes, reposters, followers, lists, polls for new posts, and search
with the x.com operators.

Read-only by design. No posting, no likes, no direct messages, no private data.
Not affiliated with X Corp.

```bash
pip install llama-index-tools-xdataapi
```

## Use

```python
from llama_index.tools.xdataapi import XdataapiToolSpec

# Reads XDATAAPI_KEY from the environment.
tool_spec = XdataapiToolSpec()
tools = tool_spec.to_tool_list()
```

With an agent:

```python
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.llms.anthropic import Anthropic
from llama_index.tools.xdataapi import XdataapiToolSpec

agent = FunctionAgent(
    tools=XdataapiToolSpec(max_results=25).to_tool_list(),
    llm=Anthropic(model="claude-opus-5"),
)
print(await agent.run("What is @vercel posting about this week?"))
```

One call on its own:

```python
XdataapiToolSpec().search_tweets(q="from:vercel since:2026-09-01", count=10)
```

## Tools

| Tool | Reads | Credits |
|---|---|---|
| `search_tweets` | Search with the x.com operators | 1 per result |
| `typeahead_users` | Up to about 10 accounts whose handle or name starts with a text | 1 per call |
| `get_user` | One profile, by `handle` or by numeric user `id` | 1 |
| `get_users` | Up to 100 profiles in one call, by `handles` or by `ids` | 1 per profile |
| `get_user_tweets` | Latest posts of a user; with `replies=True`, also the replies | 1 per post |
| `get_users_tweets` | Latest posts of up to 50 users in one call, by `ids`; `replies=True` as above | 1 per post |
| `get_list_tweets` | Latest posts of an X list, by list `id` | 1 per post |
| `get_list_members` | Accounts in an X list, as profiles | 0.1 per profile |
| `get_user_mentions` | Posts that mention a user | 1 per post |
| `get_tweet` | One post | 1 |
| `get_tweets` | Up to 100 posts in one call | 1 per post |
| `get_thread` | A post with its thread and replies | 1 per post |
| `get_replies` | Direct replies to a post | 1 per reply |
| `get_quotes` | Posts that quote a post | 1 per post |
| `get_retweeters` | Accounts that reposted a post | 0.5 per profile |
| `get_followers` | Followers, as profiles | 0.1 per profile |
| `get_follower_ids` | Follower ids only | 0.02 per id |
| `get_following` | Accounts a user follows | 0.1 per profile |
| `get_balance` | Credits left and rate limit | free |

Failed requests cost nothing. 100 empty `search_tweets`, `get_user_mentions` or `get_quotes` calls in 24 hours
are free, and each one after that costs 1 credit. A poll of a timeline or a list with no new post is free after the
first pack; before it, it counts with those 100. A repeated read inside the cache window costs half. Every tool except `get_balance` takes
`fresh=True`: it skips the cache, and a post or profile that had a cached copy costs double.
Every response carries `credits_charged` and `balance_remaining`, so the model can watch the budget
and stop on its own.

## Polls for new posts

`get_user_tweets`, `get_users_tweets` and `get_list_tweets` take `since_id` (the newest post id you have) or
`since` (an RFC 3339 time or Unix seconds). Only the newer posts come back. Polls of user timelines that read X are
limited to 10 a minute before the first pack and 30 after; reads from the cache do not count. List polls have no
such limit, so to watch many accounts, put them in one public list and poll `get_list_tweets`.

A post that links an X Article has an `article` field with the title, the preview text and the cover.

## Spending guards

`max_results` caps the page size of every paging tool:

```python
tool_spec = XdataapiToolSpec(max_results=25)
```

Narrow the surface with the LlamaIndex argument:

```python
tools = XdataapiToolSpec().to_tool_list(spec_functions=["search_tweets", "get_user", "get_balance"])
```

## Errors

A failure the model can act on — no credits, not found, a search product X refused — comes back as a
dict with `error.code`, so the model can change plan. None of those are charged.
A missing or revoked key raises `XdataapiAuthError`, because no model can repair it.
Rate limits and upstream faults raise `XdataapiError`.

## MCP instead

An agent that speaks MCP needs no package. The hosted server is at `https://api.xdataapi.io/mcp`
(Streamable HTTP, OAuth or `x-api-key`), on the official MCP Registry as `io.xdataapi/xdataapi`.

## Keys and pricing

Get a key at [xdataapi.io/dashboard](https://xdataapi.io/dashboard). 1,000 credits to start, no card.
Prepaid packs from $10; credits never expire. Live status: [xdataapi.io/status](https://xdataapi.io/status).

MIT licensed.
