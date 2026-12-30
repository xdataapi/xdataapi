# xdataapi

Typed TypeScript client for [xdataapi.io](https://xdataapi.io), the read-only X (Twitter) data API.
Generated from the API's OpenAPI document, so every endpoint, parameter and response type is here.

```bash
npm install xdataapi
```

```ts
import { xdataapi } from 'xdataapi';

const api = xdataapi({ apiKey: process.env.XDATAAPI_KEY! });

const { data: profile } = await api.getUser({ path: { handle: 'x' } });
console.log(profile?.data?.followers, profile?.credits_charged);

const { data: page } = await api.searchTweets({ query: { q: 'from:x since:2026-09-01', count: 20 } });
for (const t of page?.data ?? []) if ('text' in t) console.log(t.id, t.text);

const { data: many } = await api.getUsers({ body: { handles: ['x', 'github', 'vercel'] } });
console.log(many?.items, many?.errors);

const { data: trends } = await api.getTrends({ query: { country: 'US' } });
for (const t of trends?.data ?? []) console.log(t.rank, t.name, t.tweet_volume);
```

Every call returns `{ data, error, response }`. On a non-2xx status `data` is undefined and `error` holds the
API error with its `code` (`no_credits`, `not_found`, `rate_limited`, ...). Works in Node 18+, Bun, Deno,
browsers and edge runtimes; it uses `fetch`.

`searchTweets` gives a `SearchPage`: a `TweetPage`, or a `UserPage` with `product: 'People'`. So an item of
its `data` is a `Tweet` or a `User`, and `'text' in t` tells which.

Methods: `getMe`, `listPacks`, `createCheckout`, `getUser`, `getUserById`, `typeaheadUsers`, `getUsers`, `getUserTweets`,
`getUsersTweets`, `getFollowers`, `getFollowerIds`, `getFollowing`, `searchTweets`, `getUserMentions`, `getTweet`, `getTweets`,
`getThread`, `getReplies`, `getQuotes`, `getRetweeters`, `getListTweets`, `getListMembers`, `getTrends`, `getTrendLocations`,
`sendFeedback`, `listFeedback`, `getFeedback`. Pagination: pass `next_cursor` from a page back as `query.cursor`.

Docs: https://xdataapi.io/docs. API reference: https://xdataapi.io/reference.
