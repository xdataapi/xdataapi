"""Check that the generated Python SDK parses error codes, known or not, without an exception.

Up to 0.4.0 each generated enum raised ValueError on a value it did not know. So the body of a
`busy` 503 (a code that 0.4.0 did not list) made `search_tweets.sync` raise, and the caller got a
crash instead of the error. templates/str_enum.py.jinja keeps an unknown value in every enum.
This script checks that, and checks `busy` and `owner_only` by name, through the real parse path.

generate.sh runs it after each generation. To run it alone, from the repository root:

    uv run --no-project --python '>=3.11' --with ./sdk/python/xdataapi python sdk/python/check_error_codes.py

It makes no network call: every request goes to an httpx.MockTransport.
"""

from __future__ import annotations

import enum
import json
from typing import Any

import httpx

import xdataapi.models
from xdataapi import Client
from xdataapi.api.billing import create_checkout
from xdataapi.api.tweets import search_tweets
from xdataapi.api.users import get_users
from xdataapi.models import (
    BatchErrorCode,
    CreateCheckoutBody,
    CreateCheckoutBodyPack,
    Error,
    ErrorBodyCode,
    GetUsersBody,
    UserBatch,
)

# A code that no release lists, as when the API adds a code after a release of the SDK.
LATER = "a_code_from_a_later_release"
REQUEST_ID = "6f9c2d3e-5b1a-4c8e-9d0f-2a7b3c4d5e6f"


def error_body(code: str) -> dict[str, Any]:
    return {"error": {"code": code, "message": f"test {code}"}, "request_id": REQUEST_ID}


def client_answering(status: int, body: dict[str, Any]) -> Client:
    def answer(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status, json=body)

    return Client(base_url="https://api.xdataapi.io", httpx_args={"transport": httpx.MockTransport(answer)})


def test_busy_and_owner_only_are_named_codes() -> None:
    for code, member in (("busy", ErrorBodyCode.BUSY), ("owner_only", ErrorBodyCode.OWNER_ONLY)):
        body = error_body(code)
        parsed = Error.from_dict(body)
        assert parsed.error.code is member, (code, parsed.error.code)
        assert parsed.to_dict() == body
    assert BatchErrorCode("busy") is BatchErrorCode.BUSY
    assert BatchErrorCode("rate_limited") is BatchErrorCode.RATE_LIMITED


def test_unknown_code_is_kept() -> None:
    assert LATER not in {m.value for m in ErrorBodyCode}
    body = error_body(LATER)
    parsed = Error.from_dict(body)
    code = parsed.error.code
    assert isinstance(code, ErrorBodyCode)
    assert code == LATER and code.value == LATER and str(code) == LATER and f"{code}" == LATER
    assert parsed.to_dict() == body
    assert json.loads(json.dumps(parsed.to_dict())) == body


def test_every_generated_enum_keeps_unknown_values() -> None:
    enums = [
        v
        for v in vars(xdataapi.models).values()
        if isinstance(v, type) and issubclass(v, enum.Enum) and v.__module__.startswith("xdataapi.")
    ]
    assert ErrorBodyCode in enums and BatchErrorCode in enums, enums
    for cls in enums:
        assert cls(LATER).value == LATER, cls.__name__


def test_search_503_busy_is_returned_not_raised() -> None:
    client = client_answering(503, error_body("busy"))
    out = search_tweets.sync(client=client, q="from:x")
    assert isinstance(out, Error) and out.error.code is ErrorBodyCode.BUSY, out


def test_checkout_403_owner_only_is_returned_not_raised() -> None:
    client = client_answering(403, error_body("owner_only"))
    out = create_checkout.sync(client=client, body=CreateCheckoutBody(pack=CreateCheckoutBodyPack.STARTER))
    assert isinstance(out, Error) and out.error.code is ErrorBodyCode.OWNER_ONLY, out


def test_search_503_with_unknown_code_is_returned_not_raised() -> None:
    client = client_answering(503, error_body(LATER))
    out = search_tweets.sync(client=client, q="from:x")
    assert isinstance(out, Error) and out.error.code == LATER, out


def test_batch_item_errors_parse() -> None:
    page = {
        "data": [],
        "errors": [
            {"input": "a", "code": "busy", "message": "test busy"},
            {"input": "b", "code": LATER, "message": f"test {LATER}"},
        ],
        "items": 0,
        "credits_charged": 0,
        "balance_remaining": 10,
        "cache": "miss",
        "cache_hits": 0,
        "request_id": REQUEST_ID,
    }
    out = get_users.sync(client=client_answering(200, page), body=GetUsersBody(handles=["a", "b"]))
    assert isinstance(out, UserBatch), out
    assert [e.code for e in out.errors] == [BatchErrorCode.BUSY, LATER]
    assert out.errors[0].code is BatchErrorCode.BUSY


if __name__ == "__main__":
    checks = [f for name, f in list(globals().items()) if name.startswith("test_") and callable(f)]
    for check in checks:
        check()
    print(f"check_error_codes: {len(checks)} checks passed")
