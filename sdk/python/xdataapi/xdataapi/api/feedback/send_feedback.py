from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.feedback_input import FeedbackInput
from ...models.send_feedback_response_201 import SendFeedbackResponse201
from ...types import Response


def _get_kwargs(
    *,
    body: FeedbackInput,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v1/feedback",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Error | SendFeedbackResponse201 | None:
    if response.status_code == 201:
        response_201 = SendFeedbackResponse201.from_dict(response.json())

        return response_201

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
) -> Response[Error | SendFeedbackResponse201]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: FeedbackInput,
) -> Response[Error | SendFeedbackResponse201]:
    """Report a bug, an idea or a missing capability

     Free, never charged, and it works at a zero balance. 10 requests a minute for the three feedback
    endpoints together, and at most 50 reports a day for one account. Send one report per problem, with
    the
    `request_id` of the failed call. AI agents get the same as the MCP tool `send_feedback`.

    Args:
        body (FeedbackInput):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | SendFeedbackResponse201]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    body: FeedbackInput,
) -> Error | SendFeedbackResponse201 | None:
    """Report a bug, an idea or a missing capability

     Free, never charged, and it works at a zero balance. 10 requests a minute for the three feedback
    endpoints together, and at most 50 reports a day for one account. Send one report per problem, with
    the
    `request_id` of the failed call. AI agents get the same as the MCP tool `send_feedback`.

    Args:
        body (FeedbackInput):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | SendFeedbackResponse201
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: FeedbackInput,
) -> Response[Error | SendFeedbackResponse201]:
    """Report a bug, an idea or a missing capability

     Free, never charged, and it works at a zero balance. 10 requests a minute for the three feedback
    endpoints together, and at most 50 reports a day for one account. Send one report per problem, with
    the
    `request_id` of the failed call. AI agents get the same as the MCP tool `send_feedback`.

    Args:
        body (FeedbackInput):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | SendFeedbackResponse201]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: FeedbackInput,
) -> Error | SendFeedbackResponse201 | None:
    """Report a bug, an idea or a missing capability

     Free, never charged, and it works at a zero balance. 10 requests a minute for the three feedback
    endpoints together, and at most 50 reports a day for one account. Send one report per problem, with
    the
    `request_id` of the failed call. AI agents get the same as the MCP tool `send_feedback`.

    Args:
        body (FeedbackInput):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | SendFeedbackResponse201
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
