from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.trends_page import TrendsPage
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    woeid: int | Unset = UNSET,
    country: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["woeid"] = woeid

    params["country"] = country

    params["fresh"] = fresh

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v1/trends",
        "params": params,
    }

    return _kwargs


def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Error | TrendsPage | None:
    if response.status_code == 200:
        response_200 = TrendsPage.from_dict(response.json())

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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[Error | TrendsPage]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    woeid: int | Unset = UNSET,
    country: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Response[Error | TrendsPage]:
    """Trends of the world, a country or a city

     What trends on X now: up to 50 trends in the order of X, without ads. Send `woeid` or `country`, or
    neither for the whole world. X has lists for 62 countries and about 400 cities:
    `/v1/trends/locations` gives them. A place that is not there gives `404`.

    5 credits per call, whatever the number of trends. A list from the cache is at most 5 minutes old
    and costs half. X has no trends for a few of its places, Athens and Kyiv among them: then `data` is
    empty and the call is free.

    Args:
        woeid (int | Unset):
        country (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | TrendsPage]
    """

    kwargs = _get_kwargs(
        woeid=woeid,
        country=country,
        fresh=fresh,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    woeid: int | Unset = UNSET,
    country: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Error | TrendsPage | None:
    """Trends of the world, a country or a city

     What trends on X now: up to 50 trends in the order of X, without ads. Send `woeid` or `country`, or
    neither for the whole world. X has lists for 62 countries and about 400 cities:
    `/v1/trends/locations` gives them. A place that is not there gives `404`.

    5 credits per call, whatever the number of trends. A list from the cache is at most 5 minutes old
    and costs half. X has no trends for a few of its places, Athens and Kyiv among them: then `data` is
    empty and the call is free.

    Args:
        woeid (int | Unset):
        country (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | TrendsPage
    """

    return sync_detailed(
        client=client,
        woeid=woeid,
        country=country,
        fresh=fresh,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    woeid: int | Unset = UNSET,
    country: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Response[Error | TrendsPage]:
    """Trends of the world, a country or a city

     What trends on X now: up to 50 trends in the order of X, without ads. Send `woeid` or `country`, or
    neither for the whole world. X has lists for 62 countries and about 400 cities:
    `/v1/trends/locations` gives them. A place that is not there gives `404`.

    5 credits per call, whatever the number of trends. A list from the cache is at most 5 minutes old
    and costs half. X has no trends for a few of its places, Athens and Kyiv among them: then `data` is
    empty and the call is free.

    Args:
        woeid (int | Unset):
        country (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | TrendsPage]
    """

    kwargs = _get_kwargs(
        woeid=woeid,
        country=country,
        fresh=fresh,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    woeid: int | Unset = UNSET,
    country: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Error | TrendsPage | None:
    """Trends of the world, a country or a city

     What trends on X now: up to 50 trends in the order of X, without ads. Send `woeid` or `country`, or
    neither for the whole world. X has lists for 62 countries and about 400 cities:
    `/v1/trends/locations` gives them. A place that is not there gives `404`.

    5 credits per call, whatever the number of trends. A list from the cache is at most 5 minutes old
    and costs half. X has no trends for a few of its places, Athens and Kyiv among them: then `data` is
    empty and the call is free.

    Args:
        woeid (int | Unset):
        country (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | TrendsPage
    """

    return (
        await asyncio_detailed(
            client=client,
            woeid=woeid,
            country=country,
            fresh=fresh,
        )
    ).parsed
