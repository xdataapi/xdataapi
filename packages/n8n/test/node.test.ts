import { readFileSync } from 'node:fs';

import { describe, expect, it, vi } from 'vitest';

import { Xdataapi } from '../nodes/Xdataapi/Xdataapi.node';
import { OPERATIONS, cleanHandle, cleanList, findOperation, pageSize, segment } from '../nodes/Xdataapi/operations';

type Body = Record<string, unknown>;

/**
 * The `maximum` of the `count` query parameter of each path in openapi.yaml at the top of the
 * repository, or undefined for a path with no `count`. Each path block starts with "  /v1/".
 */
function openapiPageMax(): Map<string, number | undefined> {
	const text = readFileSync(new URL('../../../openapi.yaml', import.meta.url), 'utf8');
	const out = new Map<string, number | undefined>();
	for (const block of text.split(/^(?= {2}\/v1\/)/m).slice(1)) {
		const path = /^ {2}(\/v1\/\S+):/.exec(block)?.[1];
		if (!path) continue;
		const count = /name: count, in: query, schema: \{ type: integer, default: \d+, maximum: (\d+) \}/.exec(block);
		out.set(path, count ? Number(count[1]) : undefined);
	}
	return out;
}

/** The openapi.yaml path of a URL the node builds: a literal path, else the one template that matches. */
function openapiPath(url: string, paths: Iterable<string>): string {
	const all = [...paths];
	if (all.includes(url)) return url;
	const matches = all.filter((path) => new RegExp(`^${path.replace(/\{[^}]+\}/g, '[^/]+')}$`).test(url));
	expect(matches, url).toHaveLength(1);
	return matches[0];
}

/** A stand-in for the n8n execution context, with a scripted sequence of responses. */
function context(params: Record<string, unknown>, responses: Body[], opts: { items?: number; continueOnFail?: boolean } = {}) {
	const requests: Array<Record<string, unknown>> = [];
	let call = 0;
	const ctx = {
		getInputData: () => Array.from({ length: opts.items ?? 1 }, () => ({ json: {} })),
		getNodeParameter: (name: string, _i: number, fallback?: unknown) =>
			name in params ? params[name] : fallback,
		continueOnFail: () => opts.continueOnFail ?? false,
		getNode: () => ({ name: 'xdataapi', type: 'xdataapi' }),
		helpers: {
			httpRequestWithAuthentication: vi.fn(async function (this: unknown, _cred: string, request: Record<string, unknown>) {
				requests.push(request);
				const next = responses[Math.min(call, responses.length - 1)];
				call += 1;
				if (next instanceof Error) throw next;
				return next;
			}),
		},
	};
	return { ctx, requests };
}

const run = async (ctx: unknown) => (await Xdataapi.prototype.execute.call(ctx as never))[0];

describe('the operation table', () => {
	it('strips the at sign and the spaces from a handle', () => {
		expect(cleanHandle('  @vercel ')).toBe('vercel');
	});

	it('folds a messy list into one comma separated string', () => {
		expect(cleanList('a, @b ,, c ', true)).toBe('a,b,c');
	});

	it('leaves ids alone but still trims them', () => {
		expect(cleanList(' 20 ,21', false)).toBe('20,21');
	});

	it('never asks for more than one page holds', () => {
		expect(pageSize(500, 50)).toBe(50);
		expect(pageSize(500, 200)).toBe(200);
		expect(pageSize(7, 200)).toBe(7);
		expect(pageSize(0, 50)).toBe(1);
	});

	it('gives each paged read the largest page of openapi.yaml, and none to a read with no count', () => {
		const maxima = openapiPageMax();
		expect(maxima.size).toBeGreaterThan(15);
		const sample = { user: 'u', tweetId: '1', handle: 'h', userId: '1', listId: '1' };
		const checked: string[] = [];
		for (const specs of Object.values(OPERATIONS)) {
			for (const spec of specs) {
				if (!spec.paged) {
					expect(spec.pageMax, spec.name).toBeUndefined();
					continue;
				}
				const path = openapiPath(spec.path(sample), maxima.keys());
				expect(spec.pageMax, `${spec.name}: ${path}`).toBe(maxima.get(path));
				checked.push(`${path} ${spec.pageMax ?? 'no count'}`);
			}
		}
		expect(checked).toEqual([
			'/v1/tweets/search 50',
			'/v1/tweets/{id}/thread no count',
			'/v1/tweets/{id}/replies no count',
			'/v1/tweets/{id}/quotes 50',
			'/v1/tweets/{id}/retweeters 200',
			'/v1/users/{user}/tweets 100',
			'/v1/users/{user}/mentions 50',
			'/v1/users/{user}/followers 200',
			'/v1/users/{user}/followers/ids 200',
			'/v1/users/{user}/following 200',
			'/v1/lists/{id}/tweets 100',
			'/v1/lists/{id}/members 200',
		]);
	});

	it('says that only 100 empty searches in 24 hours are free before the first pack', () => {
		expect(findOperation('tweet', 'search').credits).toMatch(/before it, 100 in 24 hours are free, then 1 credit each/);
	});

	it('refuses an operation that does not exist', () => {
		expect(() => findOperation('user', 'delete')).toThrow(/Unknown operation/);
	});

	it('says what every operation costs, so the cost shows while building a flow', () => {
		for (const specs of Object.values(OPERATIONS)) {
			for (const spec of specs) {
				expect(spec.credits.toLowerCase()).toMatch(/credit|free/);
			}
		}
	});

	it('offers every read the API has', () => {
		const names = Object.values(OPERATIONS).flat().length;
		expect(names).toBe(21);
	});
});

describe('reading one object', () => {
	it('unwraps data and returns a single item', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'get', handle: '@vercel' },
			[{ data: { handle: 'vercel', followers: 12 }, credits_charged: 1 }],
		);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/users/vercel');
		expect(out).toHaveLength(1);
		expect(out[0].json).toEqual({ handle: 'vercel', followers: 12 });
	});

	it('reads a profile by user id on the id route', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getById', userId: ' 783214 ' },
			[{ data: { id: '783214', handle: 'X' }, credits_charged: 1 }],
		);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/users/id/783214');
		expect(out[0].json).toEqual({ id: '783214', handle: 'X' });
	});

	it('adds _meta only when asked', async () => {
		const { ctx } = context(
			{ resource: 'user', operation: 'get', handle: 'x', options: { includeMetadata: true } },
			[{ data: { handle: 'x' }, credits_charged: 1, balance_remaining: 4678, cache: 'miss' }],
		);
		const out = await run(ctx);
		expect((out[0].json as Body)._meta).toMatchObject({ credits_charged: 1, balance_remaining: 4678 });
	});

	it('reads the balance with no query at all', async () => {
		const { ctx, requests } = context({ resource: 'account', operation: 'getBalance' }, [
			{ balance: 4679.87, qps: 25 },
		]);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/me');
		expect(out[0].json).toMatchObject({ balance: 4679.87 });
	});
});

describe('searching', () => {
	it('sends the operators through untouched and caps the page at the limit', async () => {
		const { ctx, requests } = context(
			{ resource: 'tweet', operation: 'search', q: 'from:x since:2026-09-01', product: 'Latest', limit: 5 },
			[{ data: [{ id: '1' }, { id: '2' }] }],
		);
		const out = await run(ctx);
		expect(requests[0].qs).toMatchObject({ q: 'from:x since:2026-09-01', product: 'Latest', count: 5 });
		expect(out).toHaveLength(2);
	});

	it('leaves fresh out unless the option is on', async () => {
		const { ctx, requests } = context(
			{ resource: 'tweet', operation: 'search', q: 'hello', limit: 5 },
			[{ data: [] }],
		);
		await run(ctx);
		expect(requests[0].qs).not.toHaveProperty('fresh');
	});

	it('sends fresh when the option is on', async () => {
		const { ctx, requests } = context(
			{ resource: 'tweet', operation: 'search', q: 'hello', limit: 5, options: { fresh: true } },
			[{ data: [] }],
		);
		await run(ctx);
		expect(requests[0].qs).toMatchObject({ fresh: true });
	});
});

describe('paging', () => {
	it('stops at the limit instead of buying a whole page', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getTweets', user: 'x', limit: 3 },
			[{ data: [{ id: '1' }, { id: '2' }, { id: '3' }], next_cursor: 'c1' }],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(requests[0].qs).toMatchObject({ count: 3 });
		expect(out).toHaveLength(3);
	});

	it('asks for a second page only when the first did not fill the limit', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getTweets', user: 'x', limit: 4 },
			[
				{ data: [{ id: '1' }, { id: '2' }], next_cursor: 'c1' },
				{ data: [{ id: '3' }, { id: '4' }], next_cursor: 'c2' },
			],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(2);
		expect(requests[1].qs).toMatchObject({ cursor: 'c1', count: 2 });
		expect(out).toHaveLength(4);
	});

	it('follows the cursor to the end when Return All is on', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getTweets', user: 'x', returnAll: true },
			[
				{ data: [{ id: '1' }], next_cursor: 'c1' },
				{ data: [{ id: '2' }], next_cursor: 'c2' },
				{ data: [{ id: '3' }] },
			],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(3);
		expect(requests[0].qs).toMatchObject({ count: 100 });
		expect(out.map((item) => (item.json as Body).id)).toEqual(['1', '2', '3']);
	});

	it('asks for 200 followers a page with Return All, not 50', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getFollowers', user: 'x', returnAll: true },
			[{ data: [{ id: '1' }], next_cursor: 'c1' }, { data: [{ id: '2' }] }],
		);
		await run(ctx);
		expect(requests).toHaveLength(2);
		expect(requests.map((r) => (r.qs as Body).count)).toEqual([200, 200]);
	});

	it('cuts the page of a limit to the largest page of the read', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getFollowerIds', user: 'x', limit: 450 },
			[{ data: ['1'], next_cursor: 'c1' }],
		);
		await run(ctx);
		expect((requests[0].qs as Body).count).toBe(200);
	});

	it('sends no page size for a thread or the replies of a post, which take none', async () => {
		for (const operation of ['getThread', 'getReplies']) {
			const { ctx, requests } = context(
				{ resource: 'tweet', operation, tweetId: '20', limit: 3 },
				[{ data: [{ id: '20' }, { id: '21' }], next_cursor: 'c1' }, { data: [{ id: '22' }] }],
			);
			const out = await run(ctx);
			expect(requests[0].qs, operation).not.toHaveProperty('count');
			expect(requests[1].qs, operation).toEqual({ cursor: 'c1' });
			expect(out, operation).toHaveLength(3);
		}
	});

	it('stops at Max Pages even when the cursor keeps going', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getTweets', user: 'x', returnAll: true, options: { maxPages: 2 } },
			[{ data: [{ id: '1' }], next_cursor: 'always' }],
		);
		await run(ctx);
		expect(requests).toHaveLength(2);
	});

	it('stops on an empty page even when a cursor comes back', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getTweets', user: 'x', returnAll: true },
			[{ data: [], next_cursor: 'c1' }],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(out).toHaveLength(0);
	});

	it('never pages a single read', async () => {
		const { ctx, requests } = context({ resource: 'tweet', operation: 'get', tweetId: '20' }, [
			{ data: { id: '20' }, next_cursor: 'c1' },
		]);
		await run(ctx);
		expect(requests).toHaveLength(1);
	});
});

describe('shapes the API returns', () => {
	it('wraps bare follower ids into objects n8n can carry', async () => {
		const { ctx } = context(
			{ resource: 'user', operation: 'getFollowerIds', user: 'x', limit: 2 },
			[{ data: ['111', '222'] }],
		);
		const out = await run(ctx);
		expect(out.map((item) => item.json)).toEqual([{ id: '111' }, { id: '222' }]);
	});

	it('folds a comma separated batch into one request', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getMany', handles: '@x, github ,vercel' },
			[{ data: [{ handle: 'x' }] }],
		);
		await run(ctx);
		expect(requests[0].url).toBe('/v1/users/batch');
		expect(requests[0].qs).toMatchObject({ handles: 'x,github,vercel' });
	});

	it('sends a batch of user ids as ids, with no handles', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getManyById', userIds: '783214, 13334762 ,' },
			[{ data: [{ id: '783214' }, { id: '13334762' }] }],
		);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/users/batch');
		expect(requests[0].qs).toEqual({ ids: '783214,13334762' });
		expect(out).toHaveLength(2);
	});

	it('gets the latest posts of many users, one item per user', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getManyTweets', userIds: '813286, 783214', perUser: 3 },
			[
				{
					data: [
						{ user_id: '813286', tweets: [{ id: '1' }, { id: '2' }, { id: '3' }] },
						{ user_id: '783214', tweets: [] },
					],
				},
			],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(requests[0].url).toBe('/v1/users/tweets/batch');
		expect(requests[0].qs).toEqual({ ids: '813286,783214', count: 3 });
		expect(out.map((o) => (o.json as Body).user_id)).toEqual(['813286', '783214']);
	});

	it('reports the inputs a batch skipped, with the metadata option on', async () => {
		const { ctx } = context(
			{ resource: 'tweet', operation: 'getMany', tweetIds: '20,999', options: { includeMetadata: true } },
			[{ data: [{ id: '20' }], errors: [{ input: '999', code: 'not_found' }] }],
		);
		const out = await run(ctx);
		expect((out[1].json as Body)._errors).toEqual([{ input: '999', code: 'not_found' }]);
	});

	it('refuses a path value that is empty or only dots, which encoding does not change', async () => {
		for (const bad of ['..', '.', ' ', '']) expect(() => segment(bad)).toThrow(/only dots/);
		expect(segment(' a/b ')).toBe('a%2Fb');
		const { ctx, requests } = context({ resource: 'user', operation: 'getTweets', user: '..', limit: 1 }, [{ data: [] }]);
		await expect(run(ctx)).rejects.toThrow();
		expect(requests).toHaveLength(0);
	});

	it('url-encodes a user id so a path cannot be escaped', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getTweets', user: '../../me', limit: 1 },
			[{ data: [] }],
		);
		await run(ctx);
		expect(requests[0].url).toBe('/v1/users/..%2F..%2Fme/tweets');
	});
});

describe('failures', () => {
	it('carries on with an error item when the node is set to continue', async () => {
		const { ctx } = context(
			{ resource: 'user', operation: 'get', handle: 'x' },
			[new Error('balance is zero') as never],
			{ continueOnFail: true },
		);
		const out = await run(ctx);
		expect(out[0].json).toMatchObject({ error: 'balance is zero' });
	});

	it('throws otherwise', async () => {
		const { ctx } = context({ resource: 'user', operation: 'get', handle: 'x' }, [
			new Error('balance is zero') as never,
		]);
		await expect(run(ctx)).rejects.toThrow();
	});

	it('keeps one output item per input item', async () => {
		const { ctx } = context({ resource: 'user', operation: 'get', handle: 'x' }, [{ data: { handle: 'x' } }], {
			items: 3,
		});
		const out = await run(ctx);
		expect(out).toHaveLength(3);
		expect(out.map((item) => item.pairedItem)).toEqual([{ item: 0 }, { item: 1 }, { item: 2 }]);
	});
});

describe('handle typeahead and mentions', () => {
	it('searches handles with the text in one request, with no page size', async () => {
		const { ctx, requests } = context({ resource: 'user', operation: 'typeahead', text: ' elonm ' }, [
			{ data: [{ handle: 'elonmusk' }, { handle: 'elonm' }], credits_charged: 1 },
		]);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(requests[0].url).toBe('/v1/users/typeahead');
		expect(requests[0].qs).toEqual({ q: 'elonm' });
		expect(out.map((item) => (item.json as Body).handle)).toEqual(['elonmusk', 'elonm']);
	});

	it('reads the mentions of a user a page at a time, at most 50 to a page', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getMentions', user: '@vercel', returnAll: false, limit: 5 },
			[{ data: [{ id: '1' }, { id: '2' }], credits_charged: 2 }],
		);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/users/vercel/mentions');
		expect((requests[0].qs as Body).count).toBe(5);
		expect(out).toHaveLength(2);
	});
});

describe('replies', () => {
	it('reads the Replies tab of a user only when Include Replies is on', async () => {
		const off = context({ resource: 'user', operation: 'getTweets', user: 'x', limit: 5 }, [{ data: [] }]);
		await run(off.ctx);
		expect(off.requests[0].qs).toEqual({ count: 5 });

		const on = context({ resource: 'user', operation: 'getTweets', user: 'x', limit: 5, replies: true }, [
			{ data: [] },
		]);
		await run(on.ctx);
		expect(on.requests[0].qs).toEqual({ replies: true, count: 5 });
	});

	it('sends replies again with the cursor of the next page, as the API asks', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getTweets', user: 'x', limit: 4, replies: true },
			[
				{ data: [{ id: '1' }, { id: '2' }], next_cursor: 'c1' },
				{ data: [{ id: '3' }, { id: '4' }] },
			],
		);
		await run(ctx);
		expect(requests[1].qs).toEqual({ replies: true, count: 2, cursor: 'c1' });
	});

	it('reads the Replies tab of many users in the batch', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getManyTweets', userIds: '813286', perUser: 2, replies: true },
			[{ data: [{ user_id: '813286', tweets: [] }] }],
		);
		await run(ctx);
		expect(requests[0].url).toBe('/v1/users/tweets/batch');
		expect(requests[0].qs).toEqual({ ids: '813286', count: 2, replies: true });
	});

	it('sends no replies to an operation that has no such option', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getMentions', user: 'x', limit: 5, replies: true },
			[{ data: [] }],
		);
		await run(ctx);
		expect(requests[0].qs).toEqual({ count: 5 });
	});
});

describe('lists and polls', () => {
	it('reads the posts of a list a page at a time, at most 100 to a page', async () => {
		const { ctx, requests } = context(
			{ resource: 'list', operation: 'getTweets', listId: ' 1477950212878618625 ', limit: 150 },
			[{ data: [{ id: '1' }], next_cursor: 'c1' }, { data: [{ id: '2' }] }],
		);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/lists/1477950212878618625/tweets');
		expect(requests[0].qs).toEqual({ count: 100 });
		expect(out).toHaveLength(2);
	});

	it('reads the members of a list, at most 200 to a page', async () => {
		const { ctx, requests } = context(
			{ resource: 'list', operation: 'getMembers', listId: '1477950212878618625', returnAll: true },
			[{ data: [{ handle: 'a' }] }],
		);
		await run(ctx);
		expect(requests[0].url).toBe('/v1/lists/1477950212878618625/members');
		expect(requests[0].qs).toEqual({ count: 200 });
	});

	it('refuses a list ID that is not a number', async () => {
		const { ctx, requests } = context({ resource: 'list', operation: 'getTweets', listId: '../me' }, [{ data: [] }]);
		await expect(run(ctx)).rejects.toThrow(/list ID/);
		expect(requests).toHaveLength(0);
	});

	it('sends since_id and since only when they are set', async () => {
		const empty = context({ resource: 'user', operation: 'getTweets', user: 'x', sinceId: '', since: '' }, [{ data: [] }]);
		await run(empty.ctx);
		expect(empty.requests[0].qs).toEqual({ count: 20 });

		const one = context(
			{ resource: 'user', operation: 'getTweets', user: 'x', sinceId: ' 20 ', since: '2026-12-20T14:00:00Z' },
			[{ data: [] }],
		);
		await run(one.ctx);
		expect(one.requests[0].qs).toMatchObject({ since_id: '20', since: '2026-12-20T14:00:00Z' });

		const many = context({ resource: 'user', operation: 'getManyTweets', userIds: '783214', sinceId: '20' }, [{ data: [] }]);
		await run(many.ctx);
		expect(many.requests[0].qs).toMatchObject({ ids: '783214', since_id: '20' });

		const list = context({ resource: 'list', operation: 'getTweets', listId: '1', sinceId: '20' }, [{ data: [] }]);
		await run(list.ctx);
		expect(list.requests[0].qs).toMatchObject({ since_id: '20' });
	});

	it('refuses a Since ID that is not a post ID', async () => {
		const { ctx, requests } = context({ resource: 'user', operation: 'getTweets', user: 'x', sinceId: 'abc' }, [{ data: [] }]);
		await expect(run(ctx)).rejects.toThrow(/Since ID/);
		expect(requests).toHaveLength(0);
	});

	it('says the poll limit on the user timeline and points to a list', () => {
		expect(findOperation('user', 'getTweets').credits).toMatch(/10 a minute before the first pack, 30 after/);
		expect(findOperation('list', 'getTweets').credits).toMatch(/no per-minute limit/);
	});
});
