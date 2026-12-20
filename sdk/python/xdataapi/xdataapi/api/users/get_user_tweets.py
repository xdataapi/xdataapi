from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.tweet_page import TweetPage
from ...types import UNSET, Response, Unset


def _get_kwargs(
    user: str,
    *,
    count: int | Unset = 20,
    replies: bool | Unset = False,
    since_id: str | Unset = UNSET,
    since: str | Unset = UNSET,
    cursor: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["count"] = count

    params["replies"] = replies

    params["since_id"] = since_id

    params["since"] = since

    params["cursor"] = cursor

    params["fresh"] = fresh

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v1/users/{user}/tweets".format(
            user=quote(str(user), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Error | TweetPage | None:
    if response.status_code == 200:
        response_200 = TweetPage.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        try:
            response_400 = Error.from_dict(response.json())

            return response_400

        except (TypeError, ValueError, AttributeError, KeyError):
            pass  # Not an Error body of the API (no body, the page of a proxy): handled below as an unlisted status.

    if response.status_code == 401:
        try:
            response_401 = Error.from_dict(response.json())

            return response_401

        except (TypeError, ValueError, AttributeError, KeyError):
            pass  # Not an Error body of the API (no body, the page of a proxy): handled below as an unlisted status.

    if response.status_code == 402:
        try:
            response_402 = Error.from_dict(response.json())

            return response_402

        except (TypeError, ValueError, AttributeError, KeyError):
            pass  # Not an Error body of the API (no body, the page of a proxy): handled below as an unlisted status.

    if response.status_code == 403:
        try:
            response_403 = Error.from_dict(response.json())

            return response_403

        except (TypeError, ValueError, AttributeError, KeyError):
            pass  # Not an Error body of the API (no body, the page of a proxy): handled below as an unlisted status.

    if response.status_code == 404:
        try:
            response_404 = Error.from_dict(response.json())

            return response_404

        except (TypeError, ValueError, AttributeError, KeyError):
            pass  # Not an Error body of the API (no body, the page of a proxy): handled below as an unlisted status.

    if response.status_code == 429:
        try:
            response_429 = Error.from_dict(response.json())

            return response_429

        except (TypeError, ValueError, AttributeError, KeyError):
            pass  # Not an Error body of the API (no body, the page of a proxy): handled below as an unlisted status.

    if response.status_code == 500:
        try:
            response_500 = Error.from_dict(response.json())

            return response_500

        except (TypeError, ValueError, AttributeError, KeyError):
            pass  # Not an Error body of the API (no body, the page of a proxy): handled below as an unlisted status.

    if response.status_code == 502:
        try:
            response_502 = Error.from_dict(response.json())

            return response_502

        except (TypeError, ValueError, AttributeError, KeyError):
            pass  # Not an Error body of the API (no body, the page of a proxy): handled below as an unlisted status.

    if response.status_code == 503:
        try:
            response_503 = Error.from_dict(response.json())

            return response_503

        except (TypeError, ValueError, AttributeError, KeyError):
            pass  # Not an Error body of the API (no body, the page of a proxy): handled below as an unlisted status.

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[Error | TweetPage]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    user: str,
    *,
    client: AuthenticatedClient | Client,
    count: int | Unset = 20,
    replies: bool | Unset = False,
    since_id: str | Unset = UNSET,
    since: str | Unset = UNSET,
    cursor: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Response[Error | TweetPage]:
    """Latest tweets of a user

     Newest first, retweets included. A pinned tweet is in its place by date. 1 credit per tweet. `user`
    is a
    numeric id or a handle. Replies are not included; add `replies=true` for the tweets and the replies
    of
    the user. For a poll, add `since_id` or `since`: only the newer tweets come back.

    Args:
        user (str):
        count (int | Unset):  Default: 20.
        replies (bool | Unset):  Default: False.
        since_id (str | Unset):
        since (str | Unset):
        cursor (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | TweetPage]
    """

    kwargs = _get_kwargs(
        user=user,
        count=count,
        replies=replies,
        since_id=since_id,
        since=since,
        cursor=cursor,
        fresh=fresh,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    user: str,
    *,
    client: AuthenticatedClient | Client,
    count: int | Unset = 20,
    replies: bool | Unset = False,
    since_id: str | Unset = UNSET,
    since: str | Unset = UNSET,
    cursor: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Error | TweetPage | None:
    """Latest tweets of a user

     Newest first, retweets included. A pinned tweet is in its place by date. 1 credit per tweet. `user`
    is a
    numeric id or a handle. Replies are not included; add `replies=true` for the tweets and the replies
    of
    the user. For a poll, add `since_id` or `since`: only the newer tweets come back.

    Args:
        user (str):
        count (int | Unset):  Default: 20.
        replies (bool | Unset):  Default: False.
        since_id (str | Unset):
        since (str | Unset):
        cursor (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | TweetPage
    """

    return sync_detailed(
        user=user,
        client=client,
        count=count,
        replies=replies,
        since_id=since_id,
        since=since,
        cursor=cursor,
        fresh=fresh,
    ).parsed


async def asyncio_detailed(
    user: str,
    *,
    client: AuthenticatedClient | Client,
    count: int | Unset = 20,
    replies: bool | Unset = False,
    since_id: str | Unset = UNSET,
    since: str | Unset = UNSET,
    cursor: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Response[Error | TweetPage]:
    """Latest tweets of a user

     Newest first, retweets included. A pinned tweet is in its place by date. 1 credit per tweet. `user`
    is a
    numeric id or a handle. Replies are not included; add `replies=true` for the tweets and the replies
    of
    the user. For a poll, add `since_id` or `since`: only the newer tweets come back.

    Args:
        user (str):
        count (int | Unset):  Default: 20.
        replies (bool | Unset):  Default: False.
        since_id (str | Unset):
        since (str | Unset):
        cursor (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | TweetPage]
    """

    kwargs = _get_kwargs(
        user=user,
        count=count,
        replies=replies,
        since_id=since_id,
        since=since,
        cursor=cursor,
        fresh=fresh,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    user: str,
    *,
    client: AuthenticatedClient | Client,
    count: int | Unset = 20,
    replies: bool | Unset = False,
    since_id: str | Unset = UNSET,
    since: str | Unset = UNSET,
    cursor: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Error | TweetPage | None:
    """Latest tweets of a user

     Newest first, retweets included. A pinned tweet is in its place by date. 1 credit per tweet. `user`
    is a
    numeric id or a handle. Replies are not included; add `replies=true` for the tweets and the replies
    of
    the user. For a poll, add `since_id` or `since`: only the newer tweets come back.

    Args:
        user (str):
        count (int | Unset):  Default: 20.
        replies (bool | Unset):  Default: False.
        since_id (str | Unset):
        since (str | Unset):
        cursor (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | TweetPage
    """

    return (
        await asyncio_detailed(
            user=user,
            client=client,
            count=count,
            replies=replies,
            since_id=since_id,
            since=since,
            cursor=cursor,
            fresh=fresh,
        )
    ).parsed
