/**
 * One table for every read the node can do.
 *
 * Kept free of n8n imports so it can be unit tested on its own, and so the node
 * file stays a thin loop over this table.
 */

export type Resource = 'tweet' | 'user' | 'list' | 'account';

export interface OperationSpec {
	/** Value stored in the `operation` parameter. */
	name: string;
	/** Label in the node's operation dropdown. */
	displayName: string;
	/** What the dropdown says under the label. */
	description: string;
	/** REST path. `id` and `user` are already url-encoded. */
	path: (p: Params) => string;
	/** Fixed query parameters built from the node's own fields. */
	query?: (p: Params) => Record<string, string | number | boolean | undefined>;
	/** Reads a page at a time and answers `next_cursor`. */
	paged?: boolean;
	/**
	 * Largest `count` the API takes for this read: the `maximum` of its `count` in openapi.yaml.
	 * Not set for a paged read with no `count` (thread, replies): the node sends no page size then.
	 */
	pageMax?: number;
	/** Where the entities sit in the response body. */
	collection: 'data' | 'single';
	/** Shown in the field hints, so the cost is visible while building a flow. */
	credits: string;
}

export interface Params {
	q?: string;
	/** Start of a handle or a name, for the handle typeahead. */
	text?: string;
	product?: string;
	tweetId?: string;
	tweetIds?: string;
	handle?: string;
	handles?: string;
	userId?: string;
	userIds?: string;
	/** Posts for each user in the posts batch. */
	perUser?: number;
	/** The Replies tab of a profile: posts, reposts and replies of the user. */
	replies?: boolean;
	user?: string;
	/** Numeric id of an X list, the number in x.com/i/lists/<id>. */
	listId?: string;
	/** Poll: only the posts newer than this post id. */
	sinceId?: string;
	/** Poll: only the posts created at this time or later (RFC 3339 or Unix seconds). */
	since?: string;
	count?: number;
	cursor?: string;
	fresh?: boolean;
}

/** Handles arrive from users in every shape. Take the @ off and trim. */
export function cleanHandle(value: string): string {
	return value.trim().replace(/^@/, '');
}

/** "a, @b ,c" -> "a,b,c". Empty entries are dropped. */
export function cleanList(value: string, handles: boolean): string {
	return String(value ?? '')
		.split(',')
		.map((entry) => (handles ? cleanHandle(entry) : entry.trim()))
		.filter((entry) => entry.length > 0)
		.join(',');
}

/**
 * One URL path segment from a node field. A slash is sent percent-encoded.
 * encodeURIComponent leaves a dot as it is, so a value that is empty or only
 * dots ("..") is refused: it would point at another path.
 */
export function segment(value: string): string {
	const clean = String(value ?? '').trim();
	if (clean.replace(/\./g, '') === '') {
		throw new Error('A handle, user or ID must not be empty or only dots');
	}
	return encodeURIComponent(clean);
}

/** A list id is digits only, as in x.com/i/lists/<id>. */
export function listId(value: string): string {
	const clean = String(value ?? '').trim();
	if (!/^\d{1,19}$/.test(clean)) throw new Error('A list ID is the number in x.com/i/lists/<id>');
	return clean;
}

/** since_id and since of a poll, left out when empty. */
export function sinceQuery(p: Params): Record<string, string | undefined> {
	const sinceId = p.sinceId?.trim();
	if (sinceId && !/^\d{1,19}$/.test(sinceId)) throw new Error('Since ID must be a numeric post ID');
	return { since_id: sinceId || undefined, since: p.since?.trim() || undefined };
}

const POLL =
	' With Since ID or Since, only newer posts come back. A poll with no new post is free after the first pack; before it, it counts with the empty searches.';

const paths = {
	user: (p: Params) => segment(cleanHandle(p.user ?? '')),
	tweet: (p: Params) => segment(String(p.tweetId ?? '')),
	list: (p: Params) => listId(p.listId ?? ''),
};

export const OPERATIONS: Record<Resource, OperationSpec[]> = {
	tweet: [
		{
			name: 'search',
			displayName: 'Search',
			description: 'Search public posts with the x.com operators',
			path: () => '/v1/tweets/search',
			query: (p) => ({ q: p.q, product: p.product }),
			paged: true,
			pageMax: 50,
			collection: 'data',
			credits:
				'1 credit per post returned. An empty result is free after the first pack; before it, 100 in 24 hours are free, then 1 credit each.',
		},
		{
			name: 'get',
			displayName: 'Get',
			description: 'Get one post by id, with its author',
			path: (p) => `/v1/tweets/${paths.tweet(p)}`,
			collection: 'single',
			credits: '1 credit.',
		},
		{
			name: 'getMany',
			displayName: 'Get Many by ID',
			description: 'Get up to 100 posts by id in one request',
			path: () => '/v1/tweets/batch',
			query: (p) => ({ ids: cleanList(p.tweetIds ?? '', false) }),
			collection: 'data',
			credits: '1 credit per post found. Deleted and private posts cost nothing.',
		},
		{
			name: 'getThread',
			displayName: 'Get Thread',
			description: 'Get a post with its thread and replies, focal post first',
			path: (p) => `/v1/tweets/${paths.tweet(p)}/thread`,
			paged: true,
			collection: 'data',
			credits: '1 credit per post returned.',
		},
		{
			name: 'getReplies',
			displayName: 'Get Replies',
			description: 'Get the direct replies to a post',
			path: (p) => `/v1/tweets/${paths.tweet(p)}/replies`,
			paged: true,
			collection: 'data',
			credits: '1 credit per reply.',
		},
		{
			name: 'getQuotes',
			displayName: 'Get Quotes',
			description: 'Get the posts that quote a post, newest first',
			path: (p) => `/v1/tweets/${paths.tweet(p)}/quotes`,
			paged: true,
			pageMax: 50,
			collection: 'data',
			credits: '1 credit per post.',
		},
		{
			name: 'getRetweeters',
			displayName: 'Get Reposters',
			description: 'Get the accounts that reposted a post',
			path: (p) => `/v1/tweets/${paths.tweet(p)}/retweeters`,
			paged: true,
			pageMax: 200,
			collection: 'data',
			credits: '0.5 credit per profile. X refuses this to some reading accounts; a 403 is free.',
		},
	],
	user: [
		{
			name: 'get',
			displayName: 'Get',
			description: 'Get the public profile of one user',
			path: (p) => `/v1/users/${segment(cleanHandle(p.handle ?? ''))}`,
			collection: 'single',
			credits: '1 credit.',
		},
		{
			name: 'getMany',
			displayName: 'Get Many by Handle',
			description: 'Get up to 100 profiles in one request',
			path: () => '/v1/users/batch',
			query: (p) => ({ handles: cleanList(p.handles ?? '', true) }),
			collection: 'data',
			credits: '1 credit per profile found. Handles that do not exist cost nothing.',
		},
		{
			name: 'getById',
			displayName: 'Get by ID',
			description: 'Get the public profile of one user by numeric user ID',
			path: (p) => `/v1/users/id/${segment(String(p.userId ?? ''))}`,
			collection: 'single',
			credits: '1 credit.',
		},
		{
			name: 'getManyById',
			displayName: 'Get Many by ID',
			description: 'Get up to 100 profiles in one request by numeric user ID',
			path: () => '/v1/users/batch',
			query: (p) => ({ ids: cleanList(p.userIds ?? '', false) }),
			collection: 'data',
			credits: '1 credit per profile found. IDs that do not exist cost nothing.',
		},
		{
			name: 'typeahead',
			displayName: 'Search Handles',
			description:
				'Find up to about 10 accounts whose handle or name starts with a text, as the x.com search box suggests them',
			path: () => '/v1/users/typeahead',
			query: (p) => ({ q: p.text?.trim() }),
			collection: 'data',
			credits: '1 credit per request, whatever the number of profiles. An empty result is free.',
		},
		{
			name: 'getTweets',
			displayName: 'Get Posts',
			description: 'Get the latest posts of a user, newest first',
			path: (p) => `/v1/users/${paths.user(p)}/tweets`,
			query: (p) => ({ replies: p.replies || undefined, ...sinceQuery(p) }),
			paged: true,
			pageMax: 100,
			collection: 'data',
			credits:
				'1 credit per post.' +
				POLL +
				' Polls of user timelines are limited to 10 a minute before the first pack, 30 after; to watch many accounts, poll a list.',
		},
		{
			name: 'getMentions',
			displayName: 'Get Mentions',
			description: "Get the posts that mention a user, newest first, without the user's own posts",
			path: (p) => `/v1/users/${paths.user(p)}/mentions`,
			paged: true,
			pageMax: 50,
			collection: 'data',
			credits: '1 credit per post.',
		},
		{
			name: 'getManyTweets',
			displayName: 'Get Posts of Many',
			description:
				'Get the latest posts of up to 50 users in one request by numeric user ID, one item per user',
			path: () => '/v1/users/tweets/batch',
			query: (p) => ({
				ids: cleanList(p.userIds ?? '', false),
				count: p.perUser,
				replies: p.replies || undefined,
				...sinceQuery(p),
			}),
			collection: 'data',
			credits:
				'1 credit per post. A user with no public posts costs nothing.' +
				POLL +
				' Each user read from X is one poll of the poll limit.',
		},
		{
			name: 'getFollowers',
			displayName: 'Get Followers',
			description: 'Get the followers of a user, as full profiles',
			path: (p) => `/v1/users/${paths.user(p)}/followers`,
			paged: true,
			pageMax: 200,
			collection: 'data',
			credits: '0.1 credit per profile. X refuses this to some reading accounts; a 403 is free.',
		},
		{
			name: 'getFollowerIds',
			displayName: 'Get Follower IDs',
			description: 'Get follower ids without the profiles, five times cheaper',
			path: (p) => `/v1/users/${paths.user(p)}/followers/ids`,
			paged: true,
			pageMax: 200,
			collection: 'data',
			credits: '0.02 credit per id.',
		},
		{
			name: 'getFollowing',
			displayName: 'Get Following',
			description: 'Get the accounts a user follows',
			path: (p) => `/v1/users/${paths.user(p)}/following`,
			paged: true,
			pageMax: 200,
			collection: 'data',
			credits: '0.1 credit per profile. X refuses this to some reading accounts; a 403 is free.',
		},
	],
	list: [
		{
			name: 'getTweets',
			displayName: 'Get Posts',
			description: 'Get the latest posts of an X list, newest first',
			path: (p) => `/v1/lists/${paths.list(p)}/tweets`,
			query: (p) => sinceQuery(p),
			paged: true,
			pageMax: 100,
			collection: 'data',
			credits:
				'1 credit per post. A missing or private list gives an empty page, free.' +
				POLL +
				' List polls have no per-minute limit, so one list is the way to watch many accounts.',
		},
		{
			name: 'getMembers',
			displayName: 'Get Members',
			description: 'Get the accounts in an X list, as full profiles',
			path: (p) => `/v1/lists/${paths.list(p)}/members`,
			paged: true,
			pageMax: 200,
			collection: 'data',
			credits: '0.1 credit per profile. A missing or private list gives an empty page, free.',
		},
	],
	account: [
		{
			name: 'getBalance',
			displayName: 'Get Balance',
			description: 'Get the credits left on the key and its rate limit',
			path: () => '/v1/me',
			collection: 'single',
			credits: 'Free.',
		},
	],
};

export function findOperation(resource: string, operation: string): OperationSpec {
	const found = OPERATIONS[resource as Resource]?.find((spec) => spec.name === operation);
	if (!found) throw new Error(`Unknown operation "${operation}" for resource "${resource}"`);
	return found;
}

/**
 * A page size that neither over-fetches nor wastes a round trip: what is still wanted, at most the
 * largest page of the read (OperationSpec.pageMax). The API cuts a larger count to its maximum.
 */
export function pageSize(remaining: number, pageMax: number): number {
	return Math.max(1, Math.min(pageMax, remaining));
}
