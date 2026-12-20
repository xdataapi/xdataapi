from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.feedback_list import FeedbackList
from ...models.list_feedback_status import ListFeedbackStatus
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    status: ListFeedbackStatus | Unset = UNSET,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_status: str | Unset = UNSET
    if not isinstance(status, Unset):
        json_status = status.value

    params["status"] = json_status

    params["limit"] = limit

    params["cursor"] = cursor

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v1/feedback",
        "params": params,
    }

    return _kwargs


def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Error | FeedbackList | None:
    if response.status_code == 200:
        response_200 = FeedbackList.from_dict(response.json())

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

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Error | FeedbackList]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    status: ListFeedbackStatus | Unset = UNSET,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
) -> Response[Error | FeedbackList]:
    """Your feedback reports

     The reports of your account (all its keys), newest first. Free, never charged; 10 requests a minute
    for
    the three feedback endpoints together. Use it to find the `id` of a report you sent before.

    Args:
        status (ListFeedbackStatus | Unset):
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | FeedbackList]
    """

    kwargs = _get_kwargs(
        status=status,
        limit=limit,
        cursor=cursor,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    status: ListFeedbackStatus | Unset = UNSET,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
) -> Error | FeedbackList | None:
    """Your feedback reports

     The reports of your account (all its keys), newest first. Free, never charged; 10 requests a minute
    for
    the three feedback endpoints together. Use it to find the `id` of a report you sent before.

    Args:
        status (ListFeedbackStatus | Unset):
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | FeedbackList
    """

    return sync_detailed(
        client=client,
        status=status,
        limit=limit,
        cursor=cursor,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    status: ListFeedbackStatus | Unset = UNSET,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
) -> Response[Error | FeedbackList]:
    """Your feedback reports

     The reports of your account (all its keys), newest first. Free, never charged; 10 requests a minute
    for
    the three feedback endpoints together. Use it to find the `id` of a report you sent before.

    Args:
        status (ListFeedbackStatus | Unset):
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | FeedbackList]
    """

    kwargs = _get_kwargs(
        status=status,
        limit=limit,
        cursor=cursor,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    status: ListFeedbackStatus | Unset = UNSET,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
) -> Error | FeedbackList | None:
    """Your feedback reports

     The reports of your account (all its keys), newest first. Free, never charged; 10 requests a minute
    for
    the three feedback endpoints together. Use it to find the `id` of a report you sent before.

    Args:
        status (ListFeedbackStatus | Unset):
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | FeedbackList
    """

    return (
        await asyncio_detailed(
            client=client,
            status=status,
            limit=limit,
            cursor=cursor,
        )
    ).parsed
