from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.typeahead_page import TypeaheadPage
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    q: str,
    fresh: bool | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["q"] = q

    params["fresh"] = fresh

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v1/users/typeahead",
        "params": params,
    }

    return _kwargs


def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Error | TypeaheadPage | None:
    if response.status_code == 200:
        response_200 = TypeaheadPage.from_dict(response.json())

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


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Error | TypeaheadPage]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    q: str,
    fresh: bool | Unset = False,
) -> Response[Error | TypeaheadPage]:
    """Handle typeahead

     The accounts whose handle or name starts with `q`, as the search box of x.com suggests them: up to
    about 10 short profiles, in the order of X. Use it to find a handle from a part of a name, for
    example in a sign-up form, at each key press.

    1 credit per call, whatever the number of profiles. A call with no match is free. A call from cache
    (24 hours) is half price. `q` is matched with no regard to case, with a leading `@` removed, so
    `@ElonM` and `elonm` are one cache entry.

    Typeahead calls that read X have their own limit per minute, with the numbers of the search limit:
    6 calls before the first pack, 30 after it (`429`). Calls served from cache do not count. X gives
    the typeahead only to some of our reading sessions; when none of them is free, the answer is
    `403 access_denied` and nothing is charged.

    The account whose handle is `typeahead` is at `/v1/users/@typeahead`.

    Args:
        q (str):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | TypeaheadPage]
    """

    kwargs = _get_kwargs(
        q=q,
        fresh=fresh,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    q: str,
    fresh: bool | Unset = False,
) -> Error | TypeaheadPage | None:
    """Handle typeahead

     The accounts whose handle or name starts with `q`, as the search box of x.com suggests them: up to
    about 10 short profiles, in the order of X. Use it to find a handle from a part of a name, for
    example in a sign-up form, at each key press.

    1 credit per call, whatever the number of profiles. A call with no match is free. A call from cache
    (24 hours) is half price. `q` is matched with no regard to case, with a leading `@` removed, so
    `@ElonM` and `elonm` are one cache entry.

    Typeahead calls that read X have their own limit per minute, with the numbers of the search limit:
    6 calls before the first pack, 30 after it (`429`). Calls served from cache do not count. X gives
    the typeahead only to some of our reading sessions; when none of them is free, the answer is
    `403 access_denied` and nothing is charged.

    The account whose handle is `typeahead` is at `/v1/users/@typeahead`.

    Args:
        q (str):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | TypeaheadPage
    """

    return sync_detailed(
        client=client,
        q=q,
        fresh=fresh,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    q: str,
    fresh: bool | Unset = False,
) -> Response[Error | TypeaheadPage]:
    """Handle typeahead

     The accounts whose handle or name starts with `q`, as the search box of x.com suggests them: up to
    about 10 short profiles, in the order of X. Use it to find a handle from a part of a name, for
    example in a sign-up form, at each key press.

    1 credit per call, whatever the number of profiles. A call with no match is free. A call from cache
    (24 hours) is half price. `q` is matched with no regard to case, with a leading `@` removed, so
    `@ElonM` and `elonm` are one cache entry.

    Typeahead calls that read X have their own limit per minute, with the numbers of the search limit:
    6 calls before the first pack, 30 after it (`429`). Calls served from cache do not count. X gives
    the typeahead only to some of our reading sessions; when none of them is free, the answer is
    `403 access_denied` and nothing is charged.

    The account whose handle is `typeahead` is at `/v1/users/@typeahead`.

    Args:
        q (str):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | TypeaheadPage]
    """

    kwargs = _get_kwargs(
        q=q,
        fresh=fresh,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    q: str,
    fresh: bool | Unset = False,
) -> Error | TypeaheadPage | None:
    """Handle typeahead

     The accounts whose handle or name starts with `q`, as the search box of x.com suggests them: up to
    about 10 short profiles, in the order of X. Use it to find a handle from a part of a name, for
    example in a sign-up form, at each key press.

    1 credit per call, whatever the number of profiles. A call with no match is free. A call from cache
    (24 hours) is half price. `q` is matched with no regard to case, with a leading `@` removed, so
    `@ElonM` and `elonm` are one cache entry.

    Typeahead calls that read X have their own limit per minute, with the numbers of the search limit:
    6 calls before the first pack, 30 after it (`429`). Calls served from cache do not count. X gives
    the typeahead only to some of our reading sessions; when none of them is free, the answer is
    `403 access_denied` and nothing is charged.

    The account whose handle is `typeahead` is at `/v1/users/@typeahead`.

    Args:
        q (str):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | TypeaheadPage
    """

    return (
        await asyncio_detailed(
            client=client,
            q=q,
            fresh=fresh,
        )
    ).parsed
