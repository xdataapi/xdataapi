# xdataapi

Python client for [xdataapi.io](https://xdataapi.io), the read-only X (Twitter) data API.
It is generated from the API's OpenAPI document. It has every endpoint, parameter and response type.
It needs Python 3.11 or later.

## Install

```bash
pip install xdataapi
```

## Create a client

The API is at `https://api.xdataapi.io`. Send your key in the `x-api-key` header.
Get a key in the [dashboard](https://xdataapi.io/dashboard). A key starts with `xd_live_`.

```python
import os

from xdataapi import AuthenticatedClient

client = AuthenticatedClient(
    base_url="https://api.xdataapi.io",
    token=os.environ["XDATAAPI_KEY"],
    auth_header_name="x-api-key",
    prefix="",  # send the key alone, with no "Bearer " before it
)
```

Use the key on your server only. Do not put it in a browser or in a mobile app.

## Get a profile

```python
from xdataapi.api.users import get_user
from xdataapi.models import Error

profile = get_user.sync(client=client, handle="x")
if isinstance(profile, Error):
    raise SystemExit(f"{profile.error.code}: {profile.error.message}")

print(profile.data.name, profile.data.followers)
print(profile.credits_charged, profile.balance_remaining)
```

A call gives the parsed body. A failed call gives an `Error`. See "Errors" below.

## Get many profiles in one call

Send up to 100 handles. A handle that is not found goes into `errors`, and it costs nothing.

```python
from xdataapi.api.users import get_users
from xdataapi.models import GetUsersBody

batch = get_users.sync(client=client, body=GetUsersBody(handles=["x", "github", "vercel"]))
if isinstance(batch, Error):
    raise SystemExit(f"{batch.error.code}: {batch.error.message}")

for user in batch.data:
    print(user.handle, user.followers)
for miss in batch.errors:
    print(miss.input_, miss.code)
```

## Search tweets

`q` takes the X search operators, for example `from:`, `since:`, `min_faves:` and `-filter:replies`.

```python
from xdataapi.api.tweets import search_tweets

page = search_tweets.sync(client=client, q="from:x since:2026-09-01", count=20)
if isinstance(page, Error):
    raise SystemExit(f"{page.error.code}: {page.error.message}")

for tweet in page.data:
    print(tweet.id, tweet.created_at, tweet.text)
```

The call gives a `TweetPage`. With `product=SearchTweetsProduct.PEOPLE` it gives a `UserPage`, and `data` is a
list of `User`. A page with no items is always a `TweetPage`, with an empty `data`.

## Get the next page

A page has `next_cursor` when there are more items. Send it back as `cursor`.
A page with no `next_cursor` is the last page. You pay for each item that you get, so stop when you have enough.

```python
from xdataapi.types import UNSET, Unset

tweets = []
cursor: str | Unset = UNSET
while len(tweets) < 200:
    page = search_tweets.sync(client=client, q="from:x", cursor=cursor)
    if isinstance(page, Error):
        raise SystemExit(f"{page.error.code}: {page.error.message}")
    tweets.extend(page.data)
    if not page.next_cursor:
        break
    cursor = page.next_cursor
```

## Errors

A failed call does not raise an exception. It gives an `Error`. An error costs no credits.

```json
{"error": {"code": "not_found", "message": "the account is suspended", "reason": "suspended"}, "request_id": "..."}
```

Use `error.code` in your code. Do not use `error.message`: it is for people, and its words can change.
`error.code` is equal to its string, for example `error.code == "not_found"`. If the API sends a code
that your version of this package does not know, the code is kept. It does not cause an exception.

```python
profile = get_user.sync(client=client, handle="no_such_user_123")
if isinstance(profile, Error):
    print(profile.error.code, profile.error.message, profile.request_id)
    if profile.error.code == "not_found":
        print("reason:", profile.error.reason)
```

| Status | `error.code` | What to do |
|---|---|---|
| 400 | `bad_request` | Fix the request. |
| 401 | `missing_key`, `invalid_key` | Check the key. |
| 402 | `no_credits` | Buy credits. `error.top_up_url` is the page for that. |
| 403 | `access_denied` | X does not show this item now. Try again later. |
| 403 | `product_unavailable` | Search with the `Latest` product. |
| 404 | `not_found` | The user or tweet is not there. For a profile, `error.reason` tells why. |
| 429 | `rate_limited` | Wait for the number of seconds in the `retry-after` header. |
| 503 | `busy`, `upstream_rate_limited`, `upstream_error`, `no_account`, `query_id_stale` | Try again after `retry-after` seconds. |
| 502 | `upstream_error`, `request_rejected` | X changed something on its side. Try again one time. |
| 500 | `internal` | Send the `request_id` to hello@xdataapi.io. |

All codes: https://xdataapi.io/docs/errors

The `_detailed` form of a call also gives the status code and the headers. Use it to read `retry-after`:

```python
import time

for _ in range(3):
    response = search_tweets.sync_detailed(client=client, q="from:x")
    if response.status_code not in (429, 502, 503):
        break
    time.sleep(int(response.headers.get("retry-after", "2")))
page = response.parsed
```

A status that the API document does not list for a call gives `None`, not an `Error`. An example is a `504`
from a proxy between you and the API. An error status with a body that is not an `Error` also gives `None`,
for example a `502` with no body or with an HTML page from a proxy. To get an exception for these, create the
client with `raise_on_unexpected_status=True`. Then the call raises `xdataapi.errors.UnexpectedStatus`, and
its `content` is the body.

## More

- Each call has four forms. `sync` gives the body. `sync_detailed` gives the status code, the headers and
  the body. `asyncio` and `asyncio_detailed` do the same in `async` code.
- The calls are in `xdataapi.api.users`, `xdataapi.api.tweets`, `xdataapi.api.lists`, `xdataapi.api.trends`,
  `xdataapi.api.feedback`, `xdataapi.api.account` and `xdataapi.api.billing`.
- Docs: https://xdataapi.io/docs
- API reference: https://xdataapi.io/reference
