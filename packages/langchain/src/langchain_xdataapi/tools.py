"""LangChain tools over the xdataapi.io read endpoints.

Every tool is read-only. The credit cost is written into each description, so a
model that plans a multi-step read knows what the plan costs before it runs it.
"""

from __future__ import annotations

import json
import re
from typing import Any, ClassVar, Literal, Sequence
from urllib.parse import quote

from langchain_core.callbacks import AsyncCallbackManagerForToolRun, CallbackManagerForToolRun
from langchain_core.tools import BaseTool
from pydantic import BaseModel, ConfigDict, Field, model_validator

from .client import XdataapiClient


_USER_ID = re.compile(r"^\d{1,19}$")


def _handle(value: str) -> str:
    return value.strip().lstrip("@")


def _seg(value: Any) -> str:
    """One URL path segment. The value comes from a model, so nothing in it may
    act as a path: a slash is sent percent-encoded, and a segment that is empty
    or only dots ("..") is refused, because encoding does not change a dot."""
    s = str(value).strip()
    if s.strip(".") == "":
        raise ValueError("a handle, user or id must not be empty or only dots")
    return quote(s, safe="")


def _dump(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


class _Base(BaseTool):
    """Shared plumbing: one client, JSON in and JSON out."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    client: XdataapiClient
    response_format: str = "content"

    def _call(self, **kwargs: Any) -> tuple[str, dict[str, Any] | None]:
        raise NotImplementedError

    def _run(self, run_manager: CallbackManagerForToolRun | None = None, **kwargs: Any) -> str:
        path, params = self._call(**kwargs)
        return _dump(self.client.get(path, params))

    async def _arun(self, run_manager: AsyncCallbackManagerForToolRun | None = None, **kwargs: Any) -> str:
        path, params = self._call(**kwargs)
        return _dump(await self.client.aget(path, params))


# --- users ---------------------------------------------------------------


def _one_of(first: Any, second: Any, names: str) -> None:
    """A user is named by handle or by id, never by both and never by neither."""
    if (first is None) == (second is None):
        raise ValueError(f"give {names}, one of the two")


class _UserArgs(BaseModel):
    handle: str | None = Field(default=None, description="X handle, with or without the leading @.")
    id: str | None = Field(
        default=None,
        pattern=r"^\d{1,19}$",
        description="Numeric user id. It stays the same when the user changes the handle.",
    )
    fresh: bool | None = Field(default=None, description="Skip the cache. Costs double.")

    @model_validator(mode="after")
    def _handle_or_id(self) -> "_UserArgs":
        _one_of(self.handle, self.id, "handle or id")
        return self


class GetUser(_Base):
    name: str = "x_get_user"
    description: str = (
        "Public profile of one X (Twitter) user, by handle or by numeric user id (give one of "
        "the two): bio, counts, verified state, created date. The id stays the same when the "
        "user changes the handle. Costs 1 credit."
    )
    args_schema: type[BaseModel] = _UserArgs

    def _call(
        self, handle: str | None = None, id: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        _one_of(handle, id, "handle or id")
        if id is not None:
            if not _USER_ID.match(id.strip()):
                raise ValueError("id must be a numeric user id")
            return f"/v1/users/id/{_seg(id)}", {"fresh": fresh}
        return f"/v1/users/{_seg(_handle(handle or ''))}", {"fresh": fresh}


class _UsersArgs(BaseModel):
    handles: Sequence[str] | None = Field(default=None, description="Up to 100 handles in one call.")
    ids: Sequence[str] | None = Field(
        default=None, description="Up to 100 numeric user ids in one call, in place of handles."
    )
    fresh: bool | None = Field(default=None, description="Skip the cache. Costs double.")

    @model_validator(mode="after")
    def _handles_or_ids(self) -> "_UsersArgs":
        _one_of(self.handles, self.ids, "handles or ids")
        return self


class GetUsers(_Base):
    name: str = "x_get_users"
    description: str = (
        "Profiles of up to 100 X users in ONE call, by handle (handles) or by numeric user id "
        "(ids); give one of the two lists. Prefer this over repeated single reads: "
        "it is one request and one rate-limit slot. Costs 1 credit per profile found; "
        "inputs that do not exist are listed in errors and cost nothing."
    )
    args_schema: type[BaseModel] = _UsersArgs

    def _call(
        self,
        handles: Sequence[str] | None = None,
        ids: Sequence[str] | None = None,
        fresh: bool | None = None,
    ) -> tuple[str, dict[str, Any] | None]:
        _one_of(handles, ids, "handles or ids")
        if ids is not None:
            return "/v1/users/batch", {"ids": ",".join(i.strip() for i in ids), "fresh": fresh}
        return "/v1/users/batch", {"handles": ",".join(_handle(h) for h in handles or []), "fresh": fresh}


def _count(default: int, maximum: int) -> Any:
    # The API answers `default` items when count is left out, and clamps a
    # larger count to `maximum`. Both differ per endpoint, so say them here.
    return Field(
        default=None,
        description=f"Results on this page, 1 to {maximum}. Default {default}; send {maximum} for a full page.",
    )


class _PageArgs(BaseModel):
    user: str = Field(description="X handle (with or without @) or numeric user id.")
    count: int | None = _count(20, 100)
    cursor: str | None = Field(default=None, description="next_cursor from the previous page.")
    fresh: bool | None = Field(default=None, description="Skip the cache. Costs double.")


class _ProfilePageArgs(_PageArgs):
    count: int | None = _count(50, 200)


class _IdPageArgs(_PageArgs):
    count: int | None = _count(200, 200)


class _UserPage(_Base):
    """A page of one user's list, /v1/users/{user}/<suffix>, with count and cursor."""

    suffix: ClassVar[str]

    def _call(
        self, user: str, count: int | None = None, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/users/{_seg(_handle(user))}/{self.suffix}", {
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


def _replies(each_user: bool = False) -> Any:
    whose = "of each user" if each_user else "of the user"
    return Field(
        default=None,
        description=(
            f"True: the Replies tab, the posts, reposts and replies {whose}; only posts by the user. "
            "Default: the Posts tab, with no replies."
            + ("" if each_user else " Send the same value with the cursor of the next page.")
        ),
    )


_POLL = (
    " For a poll, send since_id (the newest post id you have) or since: only newer posts come back. "
    "A poll with no new post is free after the first pack; before it, it counts with the empty "
    "searches (100 in 24 hours free, then 1 credit each). Polls of user timelines that read X are "
    "limited to 10 a minute before the first pack and 30 after; reads from the cache do not count. "
    "To watch many accounts, poll one list with x_get_list_tweets."
)


def _since_id(each_user: bool = False) -> Any:
    return Field(
        default=None,
        pattern=r"^\d{1,19}$",
        description=(
            "Only the posts newer than this post id"
            + (", for every user" if each_user else "")
            + ". Send the newest id you already have to poll for new posts."
        ),
    )


def _since(each_user: bool = False) -> Any:
    return Field(
        default=None,
        description=(
            "Only the posts created at this time or later"
            + (", for every user" if each_user else "")
            + ": RFC 3339 (2026-12-20T14:00:00Z) or Unix seconds."
        ),
    )


class _UserTweetsArgs(_PageArgs):
    replies: bool | None = _replies()
    since_id: str | None = _since_id()
    since: str | None = _since()


class GetUserTweets(_UserPage):
    name: str = "x_get_user_tweets"
    description: str = (
        "Latest posts of one X user, newest first. No replies unless replies is true. Pages with "
        "next_cursor. Costs 1 credit per post." + _POLL
    )
    args_schema: type[BaseModel] = _UserTweetsArgs

    suffix: ClassVar[str] = "tweets"

    def _call(
        self,
        user: str,
        count: int | None = None,
        replies: bool | None = None,
        cursor: str | None = None,
        fresh: bool | None = None,
        since_id: str | None = None,
        since: str | None = None,
    ) -> tuple[str, dict[str, Any] | None]:
        path, params = super()._call(user, count=count, cursor=cursor, fresh=fresh)
        return path, {**(params or {}), "replies": replies, "since_id": since_id, "since": since}


class _UsersTweetsArgs(BaseModel):
    ids: Sequence[str] = Field(
        min_length=1,
        max_length=50,
        description="Up to 50 numeric user ids in one call. x_get_users gives the id of a handle.",
    )
    count: int | None = Field(default=None, ge=1, le=20, description="Posts for each user, 1 to 20. Default 3.")
    replies: bool | None = _replies(each_user=True)
    since_id: str | None = _since_id(each_user=True)
    since: str | None = _since(each_user=True)
    fresh: bool | None = Field(default=None, description="Skip the cache. Costs double.")


class GetUsersTweets(_Base):
    name: str = "x_get_users_tweets"
    description: str = (
        "Latest posts of up to 50 X users in ONE call, by numeric user id: count posts for each "
        "user, newest first, one entry per user. No replies unless replies is true. Prefer this over "
        "repeated x_get_user_tweets calls. Costs 1 credit per post; a user with no public posts is an "
        "empty list and costs nothing. For a poll, send since_id or since: each entry has only the "
        "newer posts, and each user read from X is one poll of the poll limit (10 a minute before the "
        "first pack, 30 after); a user above it is a rate_limited entry in errors, free, to send again."
    )
    args_schema: type[BaseModel] = _UsersTweetsArgs

    def _call(
        self,
        ids: Sequence[str],
        count: int | None = None,
        replies: bool | None = None,
        fresh: bool | None = None,
        since_id: str | None = None,
        since: str | None = None,
    ) -> tuple[str, dict[str, Any] | None]:
        clean = [str(i).strip() for i in ids]
        if not clean or any(not _USER_ID.match(i) for i in clean):
            raise ValueError("ids must be numeric user ids")
        if len(clean) > 50:
            raise ValueError("at most 50 ids in one call")
        # max_results caps the posts for each user, as it caps a page elsewhere.
        per_user = self.client.cap(count if count is not None else 3)
        return "/v1/users/tweets/batch", {
            "ids": ",".join(clean),
            "count": per_user,
            "replies": replies,
            "since_id": since_id,
            "since": since,
            "fresh": fresh,
        }


# --- lists ---------------------------------------------------------------


def _list_id() -> Any:
    return Field(
        pattern=r"^\d{1,19}$",
        description="Numeric list id, the number in x.com/i/lists/<id>.",
    )


def _list_seg(id: str) -> str:
    clean = str(id).strip()
    if not _USER_ID.match(clean):
        raise ValueError("id must be a numeric list id")
    return clean


class _ListTweetsArgs(BaseModel):
    id: str = _list_id()
    count: int | None = _count(20, 100)
    since_id: str | None = _since_id()
    since: str | None = _since()
    cursor: str | None = Field(default=None, description="next_cursor from the previous page.")
    fresh: bool | None = Field(default=None, description="Skip the cache. Costs double.")


class GetListTweets(_Base):
    name: str = "x_get_list_tweets"
    description: str = (
        "Latest posts of an X list, newest first, as the list page on x.com shows them. Costs 1 credit "
        "per post. The best way to watch many accounts: put them in one public list and poll it with "
        "since_id (the newest post id you have); list polls have no per-minute poll limit. A poll with "
        "no new post is free after the first pack; before it, it counts with the empty searches. A "
        "list that does not exist or is private gives an empty page, free. Pages with next_cursor."
    )
    args_schema: type[BaseModel] = _ListTweetsArgs

    def _call(
        self,
        id: str,
        count: int | None = None,
        since_id: str | None = None,
        since: str | None = None,
        cursor: str | None = None,
        fresh: bool | None = None,
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/lists/{_list_seg(id)}/tweets", {
            "count": self.client.cap(count),
            "since_id": since_id,
            "since": since,
            "cursor": cursor,
            "fresh": fresh,
        }


class _ListMembersArgs(BaseModel):
    id: str = _list_id()
    count: int | None = _count(50, 200)
    cursor: str | None = Field(default=None, description="next_cursor from the previous page.")
    fresh: bool | None = Field(default=None, description="Skip the cache. Costs double.")


class GetListMembers(_Base):
    name: str = "x_get_list_members"
    description: str = (
        "Accounts in an X list, as full profiles. Costs 0.1 credit per profile. A list that does not "
        "exist or is private gives an empty page, free. Pages with next_cursor."
    )
    args_schema: type[BaseModel] = _ListMembersArgs

    def _call(
        self, id: str, count: int | None = None, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/lists/{_list_seg(id)}/members", {
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


class GetFollowers(_UserPage):
    name: str = "x_get_followers"
    description: str = (
        "Followers of an X user, as full profiles. Costs 0.1 credit per profile. "
        "Some accounts refuse this read; a 403 is free. Use x_get_follower_ids when ids are enough."
    )
    args_schema: type[BaseModel] = _ProfilePageArgs

    suffix: ClassVar[str] = "followers"


class GetFollowerIds(_UserPage):
    name: str = "x_get_follower_ids"
    description: str = (
        "Numeric ids of an X user's followers, without the profiles. Costs 0.02 credit per id, "
        "five times less than x_get_followers. Use it to size or intersect an audience."
    )
    args_schema: type[BaseModel] = _IdPageArgs

    suffix: ClassVar[str] = "followers/ids"


class GetFollowing(_UserPage):
    name: str = "x_get_following"
    description: str = (
        "Accounts an X user follows. Costs 0.1 credit per profile. Some accounts refuse this read; "
        "a 403 is free."
    )
    args_schema: type[BaseModel] = _ProfilePageArgs

    suffix: ClassVar[str] = "following"


class _TypeaheadArgs(BaseModel):
    q: str = Field(
        min_length=1,
        max_length=50,
        description='Start of a handle or a name, e.g. "elonm" or "open ai". A leading @ is removed.',
    )
    fresh: bool | None = Field(default=None, description="Skip the cache. Costs double.")


class TypeaheadUsers(_Base):
    name: str = "x_typeahead_users"
    description: str = (
        "Accounts whose handle or name starts with a text, as the x.com search box suggests them: "
        "up to about 10 short profiles (id, handle, name, avatar_url, verified, protected, "
        "location), with no counts. Use it to find the handle of a person or a brand from a part "
        "of the name, then x_get_user for the full profile. Costs 1 credit per call, whatever the "
        "number of profiles; an empty result is free."
    )
    args_schema: type[BaseModel] = _TypeaheadArgs

    def _call(self, q: str, fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        text = q.strip()
        if not text.lstrip("@").strip():
            raise ValueError("q must not be empty")
        return "/v1/users/typeahead", {"q": text, "fresh": fresh}


class _MentionsArgs(_PageArgs):
    count: int | None = _count(20, 50)


class GetUserMentions(_UserPage):
    name: str = "x_get_user_mentions"
    description: str = (
        "Posts that mention an X user, newest first; the user's own posts are not in it. Pages with "
        "next_cursor. Costs 1 credit per post."
    )
    args_schema: type[BaseModel] = _MentionsArgs

    suffix: ClassVar[str] = "mentions"


# --- tweets --------------------------------------------------------------


class _SearchArgs(BaseModel):
    q: str = Field(
        description=(
            "Query in x.com search syntax. Operators: from:handle, to:handle, since:YYYY-MM-DD, "
            'until:YYYY-MM-DD, min_faves:N, lang:xx, "exact phrase", OR, and - to exclude. '
            'Example: from:vercel since:2026-09-01 -filter:replies'
        )
    )
    product: Literal["Latest", "Top", "People", "Photos", "Videos"] | None = Field(
        default=None,
        description=(
            "Latest (default, always available), Top (may answer 403, free), People (returns "
            "profiles), Photos, Videos."
        ),
    )
    count: int | None = _count(20, 50)
    cursor: str | None = Field(default=None, description="next_cursor from the previous page.")
    fresh: bool | None = Field(default=None, description="Skip the cache. Costs double.")


class SearchTweets(_Base):
    name: str = "x_search_tweets"
    description: str = (
        "Search public X posts with the x.com operators. The main entry point when you do not "
        "already know a handle or a post id. Costs 1 credit per result returned. An empty result "
        "is free after the first pack; before it, 100 in 24 hours are free, then 1 credit each. "
        "Pages with next_cursor."
    )
    args_schema: type[BaseModel] = _SearchArgs

    def _call(
        self,
        q: str,
        product: str | None = None,
        count: int | None = None,
        cursor: str | None = None,
        fresh: bool | None = None,
    ) -> tuple[str, dict[str, Any] | None]:
        return "/v1/tweets/search", {
            "q": q,
            "product": product,
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


class _TweetArgs(BaseModel):
    id: str = Field(description="Numeric post id, as a string.")
    fresh: bool | None = Field(default=None, description="Skip the cache. Costs double.")


class GetTweet(_Base):
    name: str = "x_get_tweet"
    description: str = "One X post by numeric id, with its author. Costs 1 credit."
    args_schema: type[BaseModel] = _TweetArgs

    def _call(self, id: str, fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/tweets/{_seg(id)}", {"fresh": fresh}


class _TweetsArgs(BaseModel):
    ids: Sequence[str] = Field(description="Up to 100 numeric post ids in one call.")
    fresh: bool | None = Field(default=None, description="Skip the cache. Costs double.")


class GetTweets(_Base):
    name: str = "x_get_tweets"
    description: str = (
        "Up to 100 X posts by id in ONE call. Prefer this over repeated single reads. "
        "Costs 1 credit per post found; deleted or private posts are listed in errors and cost nothing."
    )
    args_schema: type[BaseModel] = _TweetsArgs

    def _call(self, ids: Sequence[str], fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return "/v1/tweets/batch", {"ids": ",".join(str(i) for i in ids), "fresh": fresh}


class _ThreadArgs(BaseModel):
    id: str = Field(description="Numeric post id, as a string.")
    cursor: str | None = Field(default=None, description="next_cursor from the previous page.")
    fresh: bool | None = Field(default=None, description="Skip the cache. Costs double.")


class GetThread(_Base):
    name: str = "x_get_thread"
    description: str = (
        "One X post with its thread and replies, the focal post first. Use it to read a whole "
        "conversation in one call. Costs 1 credit per post returned."
    )
    args_schema: type[BaseModel] = _ThreadArgs

    def _call(
        self, id: str, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/tweets/{_seg(id)}/thread", {"cursor": cursor, "fresh": fresh}


class GetReplies(_Base):
    name: str = "x_get_replies"
    description: str = "Direct replies to one X post, one page. Costs 1 credit per reply."
    args_schema: type[BaseModel] = _ThreadArgs

    def _call(
        self, id: str, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/tweets/{_seg(id)}/replies", {"cursor": cursor, "fresh": fresh}


class _CountedTweetArgs(BaseModel):
    id: str = Field(description="Numeric post id, as a string.")
    count: int | None = _count(20, 50)
    cursor: str | None = Field(default=None, description="next_cursor from the previous page.")
    fresh: bool | None = Field(default=None, description="Skip the cache. Costs double.")


class GetQuotes(_Base):
    name: str = "x_get_quotes"
    description: str = "Posts that quote one X post, newest first. Costs 1 credit per post."
    args_schema: type[BaseModel] = _CountedTweetArgs

    def _call(
        self, id: str, count: int | None = None, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/tweets/{_seg(id)}/quotes", {
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


class _RetweetersArgs(_CountedTweetArgs):
    count: int | None = _count(50, 200)


class GetRetweeters(_Base):
    name: str = "x_get_retweeters"
    description: str = (
        "Accounts that reposted one X post. Costs 0.5 credit per profile. Some accounts refuse "
        "this read; a 403 is free."
    )
    args_schema: type[BaseModel] = _RetweetersArgs

    def _call(
        self, id: str, count: int | None = None, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/tweets/{_seg(id)}/retweeters", {
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


# --- account -------------------------------------------------------------


class _NoArgs(BaseModel):
    pass


class GetBalance(_Base):
    name: str = "x_get_balance"
    description: str = (
        "Credits left on this key and its rate limit. Free. Call it before a large read to check "
        "the budget covers the plan."
    )
    args_schema: type[BaseModel] = _NoArgs

    def _call(self) -> tuple[str, dict[str, Any] | None]:
        return "/v1/me", None


ALL_TOOLS: tuple[type[_Base], ...] = (
    SearchTweets,
    TypeaheadUsers,
    GetUser,
    GetUsers,
    GetUserTweets,
    GetUsersTweets,
    GetListTweets,
    GetListMembers,
    GetUserMentions,
    GetTweet,
    GetTweets,
    GetThread,
    GetReplies,
    GetQuotes,
    GetRetweeters,
    GetFollowers,
    GetFollowerIds,
    GetFollowing,
    GetBalance,
)
