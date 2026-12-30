// xdataapi: typed client for https://api.xdataapi.io.
// Everything under ./generated comes from openapi.yaml; regenerate with `pnpm generate`.
import { createClient, createConfig, type Client } from './generated/client/index.js';
import * as ops from './generated/sdk.gen.js';

export * from './generated/types.gen.js';
export * from './generated/sdk.gen.js';
export { client } from './generated/client.gen.js';

export interface XdataapiOptions {
  /** Your key from https://xdataapi.io/dashboard, `xd_live_...`. */
  apiKey: string;
  /** Override for tests or a private deployment. */
  baseUrl?: string;
  /** Custom fetch, for example an instrumented one. */
  fetch?: typeof globalThis.fetch;
}

/**
 * Build a client bound to one API key. The returned object carries every
 * operation from the API reference as a method, already pointed at this client:
 *
 *   const api = xdataapi({ apiKey: process.env.XDATAAPI_KEY! });
 *   const { data } = await api.getUser({ path: { handle: 'x' } });
 *   console.log(data?.data?.followers, data?.credits_charged);
 */
export function xdataapi(o: XdataapiOptions) {
  const client: Client = createClient(createConfig({
    baseUrl: o.baseUrl ?? 'https://api.xdataapi.io',
    headers: { 'x-api-key': o.apiKey },
    ...(o.fetch ? { fetch: o.fetch } : {}),
  }));
  const bind = <F extends (opts: any) => any>(f: F) =>
    ((opts?: Parameters<F>[0]) => f({ ...(opts ?? {}), client })) as unknown as
      (opts?: Omit<NonNullable<Parameters<F>[0]>, 'client'>) => ReturnType<F>;
  return {
    client,
    getMe: bind(ops.getMe),
    listPacks: bind(ops.listPacks),
    createCheckout: bind(ops.createCheckout),
    getUser: bind(ops.getUser),
    getUserById: bind(ops.getUserById),
    typeaheadUsers: bind(ops.typeaheadUsers),
    getUsers: bind(ops.getUsers),
    getUserTweets: bind(ops.getUserTweets),
    getUsersTweets: bind(ops.getUsersTweets),
    getFollowers: bind(ops.getFollowers),
    getFollowerIds: bind(ops.getFollowerIds),
    getFollowing: bind(ops.getFollowing),
    searchTweets: bind(ops.searchTweets),
    getUserMentions: bind(ops.getUserMentions),
    getTweet: bind(ops.getTweet),
    getTweets: bind(ops.getTweets),
    getThread: bind(ops.getThread),
    getReplies: bind(ops.getReplies),
    getQuotes: bind(ops.getQuotes),
    getRetweeters: bind(ops.getRetweeters),
    getListTweets: bind(ops.getListTweets),
    getListMembers: bind(ops.getListMembers),
    getTrends: bind(ops.getTrends),
    getTrendLocations: bind(ops.getTrendLocations),
    sendFeedback: bind(ops.sendFeedback),
    listFeedback: bind(ops.listFeedback),
    getFeedback: bind(ops.getFeedback),
  };
}

export type Xdataapi = ReturnType<typeof xdataapi>;

/**
 * Build check: every operation of the generated client is a method of xdataapi(). The list above is
 * written by hand, so an operation that openapi.yaml adds is not in it until someone adds it. Until
 * then `pnpm build` fails here and names the operation:
 *   Type '"newOperation"' does not satisfy the constraint 'never'.
 * Types only: nothing of this is in dist/.
 */
type NoUnboundOperation<Unbound extends never> = Unbound;
type _EveryOperationIsBound = NoUnboundOperation<Exclude<keyof typeof ops, keyof Xdataapi>>;
