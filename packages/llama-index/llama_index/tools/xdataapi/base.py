"""LlamaIndex tool spec for xdataapi.io: read-only public X (Twitter) data.

Every method is a tool. The docstring is what the model reads, so each one says
what the call costs in credits.
"""

from __future__ import annotations

import functools
import re
from typing import Any, Callable, List, Optional
from urllib.parse import quote

from llama_index.core.tools.tool_spec.base import BaseToolSpec

from .client import XdataapiAuthError, XdataapiClient, XdataapiError

__all__ = ["XdataapiToolSpec", "XdataapiClient", "XdataapiError", "XdataapiAuthError"]


def _bad_request(message: str) -> dict:
    """An argument error in the shape of an API error, so the model can repair the call."""
    return {"error": {"code": "bad_request", "message": message}}


_USER_ID = re.compile(r"^\d{1,19}$")


def _handle(value: str) -> str:
    return value.strip().lstrip("@")


class _BadArgument(ValueError):
    """An argument no request can be built from."""


def _since_id(value: Optional[str]) -> Optional[str]:
    """A since_id is a post id: digits only, sent as a string."""
    if value is None:
        return None
    clean = str(value).strip()
    if not _USER_ID.match(clean):
        raise _BadArgument("since_id must be a numeric post id")
    return clean


def _list_id(value: Any) -> str:
    clean = str(value).strip()
    if not _USER_ID.match(clean):
        raise _BadArgument("id must be a numeric list id, the number in x.com/i/lists/<id>")
    return clean


def _seg(value: Any) -> str:
    """One URL path segment. The value comes from a model, so nothing in it may
    act as a path: a slash is sent percent-encoded, and a segment that is empty
    or only dots ("..") is refused, because encoding does not change a dot."""
    s = str(value).strip()
    if s.strip(".") == "":
        raise _BadArgument("a handle, user or id must not be empty or only dots")
    return quote(s, safe="")


def _repairable(fn: Callable[..., dict]) -> Callable[..., dict]:
    """Give a bad argument back as data, like an API error, so the model can repair the call."""

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> dict:
        try:
            return fn(*args, **kwargs)
        except _BadArgument as err:
            return _bad_request(str(err))

    return wrapper


class XdataapiToolSpec(BaseToolSpec):
    """Read public X (Twitter) data: profiles, posts, threads, followers, lists, search.

    Read-only. No posting, no likes, no direct messages, no private data.

    Args:
        api_key: Key from https://xdataapi.io/dashboard. Read from
            ``XDATAAPI_KEY`` when not given.
        max_results: Ceiling on the page size of every paging tool, so one agent
            step cannot spend more than you allow.
    """

    spec_functions = [
        "search_tweets",
        "typeahead_users",
        "get_user",
        "get_users",
        "get_user_tweets",
        "get_users_tweets",
        "get_list_tweets",
        "get_list_members",
        "get_user_mentions",
        "get_tweet",
        "get_tweets",
        "get_thread",
        "get_replies",
        "get_quotes",
        "get_retweeters",
        "get_followers",
        "get_follower_ids",
        "get_following",
        "get_balance",
    ]

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        max_results: Optional[int] = None,
        **client_kwargs: Any,
    ) -> None:
        self.client = XdataapiClient(api_key, max_results=max_results, **client_kwargs)

    def _page(
        self, path: str, count: Optional[int], cursor: Optional[str], fresh: Optional[bool], **extra: Any
    ) -> dict:
        """One page of a list, its size capped by max_results. Not a tool."""
        params = {"count": self.client.cap(count), "cursor": cursor, "fresh": fresh, **extra}
        return self.client.get(path, params)

    # --- tweets ----------------------------------------------------------

    def search_tweets(
        self,
        q: str,
        product: Optional[str] = None,
        count: Optional[int] = None,
        cursor: Optional[str] = None,
        fresh: Optional[bool] = None,
    ) -> dict:
        """Search public X posts with the x.com operators.

        Use it when you do not know a handle or a post id.
        Costs 1 credit per result. An empty result is free after the first pack;
        before it, 100 in 24 hours are free, then 1 credit each.

        Args:
            q: x.com search syntax: from:handle, to:handle, since:YYYY-MM-DD,
                until:YYYY-MM-DD, min_faves:N, lang:xx, "exact phrase", OR, and -
                to exclude. Example: from:vercel since:2026-09-01 -filter:replies
            product: Latest (default, always works), Top (may answer 403, free),
                People (profiles), Photos, Videos.
            count: Results on this page, 1 to 50. Default 20; send 50 for a full page.
            cursor: next_cursor from the previous page.
            fresh: Skip the cache. Costs double.
        """
        return self.client.get(
            "/v1/tweets/search",
            {"q": q, "product": product, "count": self.client.cap(count), "cursor": cursor, "fresh": fresh},
        )

    @_repairable
    def get_tweet(self, id: str, fresh: Optional[bool] = None) -> dict:
        """Read one X post by numeric id, with its author. Costs 1 credit.

        Args:
            id: Numeric post id, as a string.
            fresh: Skip the cache. Costs double.
        """
        return self.client.get(f"/v1/tweets/{_seg(id)}", {"fresh": fresh})

    def get_tweets(self, ids: List[str], fresh: Optional[bool] = None) -> dict:
        """Read up to 100 X posts by id in ONE call.

        Prefer this over repeated single reads: one request, one rate-limit slot.
        Costs 1 credit per post found; deleted or private posts are listed in
        ``errors`` and cost nothing.

        Args:
            ids: Numeric post ids, at most 100.
            fresh: Skip the cache. Costs double.
        """
        return self.client.get("/v1/tweets/batch", {"ids": ",".join(str(i) for i in ids), "fresh": fresh})

    @_repairable
    def get_thread(self, id: str, cursor: Optional[str] = None, fresh: Optional[bool] = None) -> dict:
        """Read one X post with its thread and replies, focal post first.

        Reads a whole conversation in one call. Costs 1 credit per post returned.

        Args:
            id: Numeric post id, as a string.
            cursor: next_cursor from the previous page.
            fresh: Skip the cache. Costs double.
        """
        return self.client.get(f"/v1/tweets/{_seg(id)}/thread", {"cursor": cursor, "fresh": fresh})

    @_repairable
    def get_replies(self, id: str, cursor: Optional[str] = None, fresh: Optional[bool] = None) -> dict:
        """Read the direct replies to one X post, one page. Costs 1 credit per reply.

        Args:
            id: Numeric post id, as a string.
            cursor: next_cursor from the previous page.
            fresh: Skip the cache. Costs double.
        """
        return self.client.get(f"/v1/tweets/{_seg(id)}/replies", {"cursor": cursor, "fresh": fresh})

    @_repairable
    def get_quotes(
        self,
        id: str,
        count: Optional[int] = None,
        cursor: Optional[str] = None,
        fresh: Optional[bool] = None,
    ) -> dict:
        """Read the posts that quote one X post, newest first. Costs 1 credit per post.

        Args:
            id: Numeric post id, as a string.
            count: Results on this page, 1 to 50. Default 20; send 50 for a full page.
            cursor: next_cursor from the previous page.
            fresh: Skip the cache. Costs double.
        """
        return self._page(f"/v1/tweets/{_seg(id)}/quotes", count, cursor, fresh)

    @_repairable
    def get_retweeters(
        self,
        id: str,
        count: Optional[int] = None,
        cursor: Optional[str] = None,
        fresh: Optional[bool] = None,
    ) -> dict:
        """Read the accounts that reposted one X post. Costs 0.5 credit per profile.

        Some reading accounts are refused this by X; a 403 is free.

        Args:
            id: Numeric post id, as a string.
            count: Results on this page, 1 to 200. Default 50; send 200 for a full page.
            cursor: next_cursor from the previous page.
            fresh: Skip the cache. Costs double.
        """
        return self._page(f"/v1/tweets/{_seg(id)}/retweeters", count, cursor, fresh)

    # --- users -----------------------------------------------------------

    def typeahead_users(self, q: str, fresh: Optional[bool] = None) -> dict:
        """Find X accounts whose handle or name starts with a text, as the x.com search box suggests them.

        Gives up to about 10 short profiles (id, handle, name, avatar_url, verified,
        protected, location), with no counts. Use it to find the handle of a person or
        a brand from a part of the name, then get_user for the full profile. Costs 1
        credit per call, whatever the number of profiles; an empty result is free.

        Args:
            q: Start of a handle or a name, at most 50 characters. A leading @ is removed.
            fresh: Skip the cache. Costs double.
        """
        text = str(q).strip()
        if not text.lstrip("@").strip():
            return _bad_request("q must not be empty")
        if len(text) > 50:
            return _bad_request("q must be at most 50 characters")
        return self.client.get("/v1/users/typeahead", {"q": text, "fresh": fresh})

    @_repairable
    def get_user_mentions(
        self,
        user: str,
        count: Optional[int] = None,
        cursor: Optional[str] = None,
        fresh: Optional[bool] = None,
    ) -> dict:
        """Read the posts that mention one X user, newest first. Costs 1 credit per post.

        The user's own posts are not in it.

        Args:
            user: X handle (with or without @) or numeric user id.
            count: Results on this page, 1 to 50. Default 20; send 50 for a full page.
            cursor: next_cursor from the previous page.
            fresh: Skip the cache. Costs double.
        """
        return self._page(f"/v1/users/{_seg(_handle(user))}/mentions", count, cursor, fresh)

    @_repairable
    def get_user(
        self, handle: Optional[str] = None, id: Optional[str] = None, fresh: Optional[bool] = None
    ) -> dict:
        """Read the public profile of one X user, by handle or by user id. Costs 1 credit.

        Give one of the two. The id stays the same when the user changes the handle.

        Args:
            handle: X handle, with or without the leading @.
            id: Numeric user id, in place of the handle.
            fresh: Skip the cache. Costs double.
        """
        if (handle is None) == (id is None):
            return _bad_request("give handle or id, one of the two")
        if id is not None:
            if not _USER_ID.match(str(id).strip()):
                return _bad_request("id must be a numeric user id")
            return self.client.get(f"/v1/users/id/{_seg(id)}", {"fresh": fresh})
        return self.client.get(f"/v1/users/{_seg(_handle(handle or ''))}", {"fresh": fresh})

    def get_users(
        self,
        handles: Optional[List[str]] = None,
        ids: Optional[List[str]] = None,
        fresh: Optional[bool] = None,
    ) -> dict:
        """Read up to 100 X profiles in ONE call, by handle or by user id.

        Give one of the two lists. Prefer this over repeated single reads. Costs 1
        credit per profile found; inputs that do not exist are listed in ``errors``
        and cost nothing.

        Args:
            handles: X handles, at most 100.
            ids: Numeric user ids, at most 100, in place of the handles.
            fresh: Skip the cache. Costs double.
        """
        if (handles is None) == (ids is None):
            return _bad_request("give handles or ids, one of the two")
        if ids is not None:
            clean = [str(i).strip() for i in ids]
            if not all(_USER_ID.match(i) for i in clean):
                return _bad_request("ids must be numeric user ids")
            return self.client.get("/v1/users/batch", {"ids": ",".join(clean), "fresh": fresh})
        return self.client.get(
            "/v1/users/batch", {"handles": ",".join(_handle(h) for h in handles or []), "fresh": fresh}
        )

    @_repairable
    def get_user_tweets(
        self,
        user: str,
        count: Optional[int] = None,
        cursor: Optional[str] = None,
        replies: Optional[bool] = None,
        fresh: Optional[bool] = None,
        since_id: Optional[str] = None,
        since: Optional[str] = None,
    ) -> dict:
        """Read the latest posts of one X user, newest first. Costs 1 credit per post.

        No replies unless replies is true. Polls: 10/min before the first pack,
        30/min after. For many users, poll a list (get_list_tweets).

        Args:
            user: X handle (with or without @) or numeric user id.
            count: Results on this page, 1 to 100. Default 20; send 100 for a full page.
            cursor: next_cursor from the previous page.
            replies: True: the Replies tab, with replies. Same value with the cursor.
            fresh: Skip the cache. Costs double.
            since_id: Poll: only posts newer than this post id.
            since: Poll: only posts from this time (RFC 3339 or Unix seconds).
        """
        return self._page(
            f"/v1/users/{_seg(_handle(user))}/tweets",
            count,
            cursor,
            fresh,
            replies=replies,
            since_id=_since_id(since_id),
            since=since,
        )

    def get_users_tweets(
        self,
        ids: List[str],
        count: Optional[int] = None,
        replies: Optional[bool] = None,
        fresh: Optional[bool] = None,
        since_id: Optional[str] = None,
        since: Optional[str] = None,
    ) -> dict:
        """Read the latest posts of up to 50 X users in ONE call, by user id.

        One entry per user, newest first. No replies unless replies is true.
        Costs 1 credit per post; a user with no public posts costs nothing.

        Args:
            ids: Numeric user ids, at most 50. get_users gives the id of a handle.
            count: Posts for each user, 1 to 20. Default 3.
            replies: True: the Replies tab of each user, with the replies.
            fresh: Skip the cache. Costs double.
            since_id: Poll: only posts newer than this post id. A user over the
                poll limit is a rate_limited entry in errors, free.
            since: Poll: only posts from this time (RFC 3339 or Unix seconds).
        """
        clean = [str(i).strip() for i in ids]
        if not clean or not all(_USER_ID.match(i) for i in clean):
            return _bad_request("ids must be numeric user ids")
        if len(clean) > 50:
            return _bad_request("at most 50 ids in one call")
        if count is not None and not 1 <= count <= 20:
            return _bad_request("count must be from 1 to 20")
        # max_results caps the posts for each user, as it caps a page elsewhere.
        per_user = self.client.cap(count if count is not None else 3)
        return self.client.get(
            "/v1/users/tweets/batch",
            {
                "ids": ",".join(clean),
                "count": per_user,
                "replies": replies,
                "since_id": _since_id(since_id),
                "since": since,
                "fresh": fresh,
            },
        )

    # --- lists -----------------------------------------------------------

    @_repairable
    def get_list_tweets(
        self,
        id: str,
        count: Optional[int] = None,
        cursor: Optional[str] = None,
        since_id: Optional[str] = None,
        since: Optional[str] = None,
        fresh: Optional[bool] = None,
    ) -> dict:
        """Read the latest posts of an X list, newest first. Costs 1 credit per post.

        To watch many accounts, put them in one public list and poll it with
        since_id; list polls have no per-minute limit. A missing or private list
        gives an empty page, free.

        Args:
            id: Numeric list id, the number in x.com/i/lists/<id>.
            count: Results on this page, 1 to 100. Default 20; send 100 for a full page.
            cursor: next_cursor from the previous page.
            since_id: Poll: only posts newer than this post id.
            since: Poll: only posts from this time (RFC 3339 or Unix seconds).
            fresh: Skip the cache. Costs double.
        """
        return self._page(
            f"/v1/lists/{_list_id(id)}/tweets", count, cursor, fresh, since_id=_since_id(since_id), since=since
        )

    @_repairable
    def get_list_members(
        self,
        id: str,
        count: Optional[int] = None,
        cursor: Optional[str] = None,
        fresh: Optional[bool] = None,
    ) -> dict:
        """Read the accounts in an X list as full profiles. Costs 0.1 credit per profile.

        A missing or private list gives an empty page, free.

        Args:
            id: Numeric list id, the number in x.com/i/lists/<id>.
            count: Results on this page, 1 to 200. Default 50; send 200 for a full page.
            cursor: next_cursor from the previous page.
            fresh: Skip the cache. Costs double.
        """
        return self._page(f"/v1/lists/{_list_id(id)}/members", count, cursor, fresh)

    @_repairable
    def get_followers(
        self,
        user: str,
        count: Optional[int] = None,
        cursor: Optional[str] = None,
        fresh: Optional[bool] = None,
    ) -> dict:
        """Read the followers of an X user as full profiles. Costs 0.1 credit per profile.

        Use get_follower_ids when ids are enough: it costs five times less.
        Some reading accounts are refused this by X; a 403 is free.

        Args:
            user: X handle (with or without @) or numeric user id.
            count: Results on this page, 1 to 200. Default 50; send 200 for a full page.
            cursor: next_cursor from the previous page.
            fresh: Skip the cache. Costs double.
        """
        return self._page(f"/v1/users/{_seg(_handle(user))}/followers", count, cursor, fresh)

    @_repairable
    def get_follower_ids(
        self,
        user: str,
        count: Optional[int] = None,
        cursor: Optional[str] = None,
        fresh: Optional[bool] = None,
    ) -> dict:
        """Read the numeric ids of an X user's followers, without profiles.

        Costs 0.02 credit per id. Use it to size or intersect an audience.

        Args:
            user: X handle (with or without @) or numeric user id.
            count: Results on this page, 1 to 200. Default 200; send 200 for a full page.
            cursor: next_cursor from the previous page.
            fresh: Skip the cache. Costs double.
        """
        return self._page(f"/v1/users/{_seg(_handle(user))}/followers/ids", count, cursor, fresh)

    @_repairable
    def get_following(
        self,
        user: str,
        count: Optional[int] = None,
        cursor: Optional[str] = None,
        fresh: Optional[bool] = None,
    ) -> dict:
        """Read the accounts an X user follows. Costs 0.1 credit per profile.

        Some reading accounts are refused this by X; a 403 is free.

        Args:
            user: X handle (with or without @) or numeric user id.
            count: Results on this page, 1 to 200. Default 50; send 200 for a full page.
            cursor: next_cursor from the previous page.
            fresh: Skip the cache. Costs double.
        """
        return self._page(f"/v1/users/{_seg(_handle(user))}/following", count, cursor, fresh)

    # --- account ---------------------------------------------------------

    def get_balance(self) -> dict:
        """Read the credits left on this key and its rate limit. Free.

        Call it before a large read to check the budget covers the plan.
        """
        return self.client.get("/v1/me")
