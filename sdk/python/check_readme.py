"""Check the README of the Python SDK: it is the PyPI page of the package, and its examples work.

openapi-python-client writes its own template README.md into the package on each run, with a fake host
(api.example.com) and a Bearer token. pyproject.toml makes that file the long description of the package,
so PyPI showed the template up to 0.5.0. generate.sh copies python/README.md over it. This script checks:

1. The installed package has python/README.md as its long description, which is what PyPI shows.
2. Each ```python block of the README runs, in order, against a fake API on 127.0.0.1. The fake API checks
   each request (method, path, query, body, the key in `x-api-key`) and gives a fixed answer.
3. Each ```json block is a body that `Error` parses.
4. What the README says in its text: a search with product=People gives a UserPage, and a page with no items
   a TweetPage; a 400 and a 502 give an Error; a status that the API document does not list (504) gives
   None, or UnexpectedStatus. An error status with a body that is not an Error (no body, an HTML page, other
   JSON) gives the same as a 504, through templates/endpoint_module.py.jinja.

The examples run with an empty environment (only a fake key), and they can reach 127.0.0.1 only: no call to
the real API, no key, no secret of the caller. That is a guard against a mistake in an example, not a sandbox:
the README is reviewed code of this repository, like this script. It refuses to run under -O or
PYTHONOPTIMIZE, because those remove each assert. generate.sh runs it with the wheel that it builds.
To run it alone, from the repository root:

    (cd sdk/python/xdataapi && rm -rf dist && uv build)
    uv run --no-project --python '>=3.11' --with sdk/python/xdataapi/dist/*.whl python sdk/python/check_readme.py

When you change an example in the README, change its entry in BLOCKS too.
"""

from __future__ import annotations

import contextlib
import importlib.metadata
import io
import json
import os
import re
import socket
import sys
import threading
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

from xdataapi import AuthenticatedClient
from xdataapi.api.tweets import get_tweet, search_tweets
from xdataapi.errors import UnexpectedStatus
from xdataapi.models import Error, SearchTweetsProduct, TweetPage, UserPage

README = Path(__file__).with_name("README.md")
HOST = "https://api.xdataapi.io"
KEY = "xd_live_" + "f" * 32  # not a real key; the fake API checks that it comes in `x-api-key`
REQUEST_ID = "6f9c2d3e-5b1a-4c8e-9d0f-2a7b3c4d5e6f"
WHEN = "2026-12-05T10:00:00Z"
META = {"credits_charged": 1, "balance_remaining": 99, "cache": "miss", "request_id": REQUEST_ID}

Want = tuple[str, str, dict[str, str | None], Any]  # method, path, query (None: not sent), JSON body
Answer = tuple[int, dict[str, Any] | bytes, dict[str, str]]  # status, body (a dict goes as JSON), headers


def get(path: str, **query: str | None) -> Want:
    return "GET", path, query, None


def post(path: str, body: Any) -> Want:
    return "POST", path, {}, body


def user(handle: str) -> dict[str, Any]:
    return {
        "id": str(len(handle)),
        "handle": handle,
        "name": handle.title(),
        "followers": 100,
        "following": 1,
        "tweets": 10,
        "created_at": WHEN,
        "collected_at": WHEN,
    }


def tweets(*ids: int, cursor: str | None = None) -> Answer:
    data = [
        {"id": str(i), "text": f"tweet {i}", "author_id": "1", "created_at": WHEN, "collected_at": WHEN} for i in ids
    ]
    body: dict[str, Any] = {**META, "items": len(ids), "data": data}
    if cursor:
        body["next_cursor"] = cursor
    return 200, body, {}


def error(status: int, code: str, headers: dict[str, str] | None = None, **extra: str) -> Answer:
    return (
        status,
        {"error": {"code": code, "message": f"test {code}", **extra}, "request_id": REQUEST_ID},
        headers or {},
    )


def foreign(status: int, body: bytes, content_type: str | None = None) -> Answer:
    """An answer that the API does not send: the body of a proxy between the client and the API."""
    return status, body, {"content-type": content_type} if content_type else {}


miss = {"input": "vercel", "code": "not_found", "message": "test not_found", "reason": "nonexistent"}

# The ```python blocks of the README, in order: a text that the block has, the requests that it must make
# (with the answer to each), and what must be true after it ran (its namespace, and what it printed).
BLOCKS: list[tuple[str, list[tuple[Want, Answer]], Callable[[dict[str, Any], str], bool]]] = [
    ("client = AuthenticatedClient(", [], lambda ns, out: isinstance(ns["client"], AuthenticatedClient)),
    (
        'get_user.sync(client=client, handle="x")',
        [(get("/v1/users/x"), (200, {**META, "items": 1, "data": user("x")}, {}))],
        lambda ns, out: out.splitlines() == ["X 100", "1 99"],
    ),
    (
        "get_users.sync(",
        [
            (
                post("/v1/users/batch", {"handles": ["x", "github", "vercel"]}),
                (200, {**META, "cache_hits": 0, "items": 2, "data": [user("x"), user("github")], "errors": [miss]}, {}),
            )
        ],
        lambda ns, out: out.splitlines() == ["x 100", "github 100", "vercel not_found"],
    ),
    (
        'q="from:x since:2026-09-01"',
        [(get("/v1/tweets/search", q="from:x since:2026-09-01", count="20"), tweets(1, 2))],
        lambda ns, out: [line.split()[0] for line in out.splitlines()] == ["1", "2"],
    ),
    (
        "cursor=cursor",
        [
            (get("/v1/tweets/search", q="from:x", cursor=None), tweets(1, 2, cursor="c2")),
            (get("/v1/tweets/search", q="from:x", cursor="c2"), tweets(3, 4, cursor="c3")),
            (get("/v1/tweets/search", q="from:x", cursor="c3"), tweets(5)),
        ],
        lambda ns, out: [t.id for t in ns["tweets"]] == ["1", "2", "3", "4", "5"],
    ),
    (
        'handle="no_such_user_123"',
        [(get("/v1/users/no_such_user_123"), error(404, "not_found", reason="nonexistent"))],
        lambda ns, out: out.splitlines() == [f"not_found test not_found {REQUEST_ID}", "reason: nonexistent"],
    ),
    (
        "sync_detailed(",
        [
            (get("/v1/tweets/search", q="from:x"), error(429, "rate_limited", {"retry-after": "1"})),
            (get("/v1/tweets/search", q="from:x"), tweets(6)),
        ],
        lambda ns, out: isinstance(ns["page"], TweetPage) and ns["page"].data[0].id == "6",
    ),
]

pending: list[tuple[Want, Answer]] = []  # what the fake API expects next, in order
problems: list[str] = []  # what the fake API saw that it did not expect


class FakeApi(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self.answer()

    def do_POST(self) -> None:
        self.answer()

    def answer(self) -> None:
        url = urlsplit(self.path)
        query = {k: v[0] for k, v in parse_qs(url.query, keep_blank_values=True).items()}
        sent = self.rfile.read(int(self.headers.get("content-length") or 0))
        seen = f"{self.command} {self.path}"
        if self.headers.get("x-api-key") != KEY:
            problems.append(f"{seen}: x-api-key is {self.headers.get('x-api-key')!r}")
        if self.headers.get("authorization") is not None:
            problems.append(f"{seen}: an Authorization header was sent")
        if not pending:
            problems.append(f"{seen}: no request was expected")
            status, body, headers = error(500, "internal")
        else:
            (method, path, want_query, want_body), (status, body, headers) = pending.pop(0)
            if (self.command, url.path) != (method, path):
                problems.append(f"{seen}: expected {method} {path}")
            for name, value in want_query.items():
                if query.get(name) != value:
                    problems.append(f"{seen}: query {name} is {query.get(name)!r}, expected {value!r}")
            if want_body is not None and json.loads(sent or b"null") != want_body:
                problems.append(f"{seen}: body is {sent!r}, expected {want_body!r}")
        if isinstance(body, bytes):
            data = body
        else:
            data = json.dumps(body).encode()
            headers = {"content-type": "application/json", **headers}
        self.send_response(status)
        self.send_header("content-length", str(len(data)))
        for name, value in headers.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args: Any) -> None:
        pass


def loopback_only() -> None:
    """From now on, refuse each name lookup and each connection that is not to 127.0.0.1. The examples run in
    this process, so no example can reach the real API or another host, also with a URL made of parts."""
    lookup = socket.getaddrinfo

    def refuse(target: object) -> OSError:
        return OSError(f"check_readme: the README examples can reach 127.0.0.1 only, not {target!r}")

    def guarded_lookup(host: Any, *args: Any, **kwargs: Any) -> Any:
        if host != "127.0.0.1":
            raise refuse(host)
        return lookup(host, *args, **kwargs)

    def guard(method: Callable[..., Any]) -> Callable[..., Any]:
        def guarded(sock: socket.socket, address: Any) -> Any:
            if not (isinstance(address, tuple) and address[0] == "127.0.0.1"):
                raise refuse(address)
            return method(sock, address)

        return guarded

    socket.getaddrinfo = guarded_lookup
    socket.socket.connect = guard(socket.socket.connect)  # type: ignore[method-assign]
    socket.socket.connect_ex = guard(socket.socket.connect_ex)  # type: ignore[method-assign]


def main() -> None:
    if sys.flags.optimize:  # -O and PYTHONOPTIMIZE remove each assert: then this script would check nothing
        raise SystemExit("check_readme: run it without -O and without PYTHONOPTIMIZE")
    text = README.read_text()
    assert "api.example.com" not in text and "SuperSecretToken" not in text, "README.md is the generator template"
    # What PyPI shows: the long description in the metadata of the installed build.
    shipped = importlib.metadata.metadata("xdataapi").get("Description")
    assert (shipped or "").strip() == text.strip(), "the long description of the package is not python/README.md"

    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeApi)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    fake = f"http://127.0.0.1:{server.server_port}"
    # The examples see nothing of the caller's environment (no publish token, no real key): only a fake key,
    # and NO_PROXY, so that httpx uses no proxy for 127.0.0.1, also not a proxy from the system settings.
    os.environ.clear()
    os.environ.update(XDATAAPI_KEY=KEY, NO_PROXY="127.0.0.1", no_proxy="127.0.0.1")
    loopback_only()

    blocks = re.findall(r"^```python\n(.*?)^```$", text, flags=re.S | re.M)
    assert len(blocks) == len(BLOCKS), f"README.md has {len(blocks)} python blocks, BLOCKS has {len(BLOCKS)}"
    ns: dict[str, Any] = {"__name__": "readme"}
    for n, (code, (marker, exchanges, holds)) in enumerate(zip(blocks, BLOCKS, strict=True), 1):
        assert marker in code, f"python block {n} has no {marker!r}: change BLOCKS to match README.md"
        if n == 1:
            assert f'base_url="{HOST}"' in code, f"python block 1 does not use {HOST}"
            code = code.replace(HOST, fake)
        assert "api.xdataapi.io" not in code, f"python block {n} would call the real API"
        pending[:] = exchanges
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                exec(compile(code, f"README.md python block {n}", "exec"), ns)
        except SystemExit as e:
            raise AssertionError(f"python block {n} exited: {e}") from None
        assert not problems, f"python block {n}: {problems}"
        assert not pending, f"python block {n} did not send {len(pending)} expected request(s)"
        assert holds(ns, out.getvalue()), f"python block {n}: wrong result; it printed {out.getvalue()!r}"
        print(f"python block {n}: {len(exchanges)} request(s) as expected")
        for line in out.getvalue().splitlines():
            print(f"    | {line}")

    for n, raw in enumerate(re.findall(r"^```json\n(.*?)^```$", text, flags=re.S | re.M), 1):
        body = json.loads(raw)
        assert Error.from_dict(body).error.code == body["error"]["code"], f"json block {n}"
        print(f"json block {n}: parses as Error")

    # The README says: with product=People the call gives a UserPage, and a page with no items is a TweetPage.
    # Up to 0.5.0 a page of profiles raised KeyError: 'text', because the document said TweetPage.
    people = (200, {**META, "items": 1, "data": [user("python")]}, {})
    nobody = (200, {**META, "items": 0, "data": []}, {})
    pending[:] = [(get("/v1/tweets/search", q="python", product="People"), answer) for answer in (people, nobody)]
    page = search_tweets.sync(client=ns["client"], q="python", product=SearchTweetsProduct.PEOPLE)
    assert isinstance(page, UserPage) and [u.handle for u in page.data] == ["python"], page
    page = search_tweets.sync(client=ns["client"], q="python", product=SearchTweetsProduct.PEOPLE)
    assert isinstance(page, TweetPage) and page.data == [], page
    assert not problems and not pending, (problems, pending)
    print("product=People: a UserPage; a page with no items: a TweetPage")

    # The README says: a 400 and a 502 give an Error. Up to 0.5.0 a 400 of a tweet read and every 502 gave
    # None, because the document did not list them. A status that the API document does not list (504) gives
    # None, and with raise_on_unexpected_status=True it raises UnexpectedStatus.
    pending[:] = [(get("/v1/tweets/abc"), error(400, "bad_request"))]
    failed = get_tweet.sync(client=ns["client"], id="abc")
    assert isinstance(failed, Error) and failed.error.code == "bad_request", failed
    pending[:] = [(get("/v1/tweets/search", q="from:x"), error(502, "query_id_stale"))]
    failed = search_tweets.sync(client=ns["client"], q="from:x")
    assert isinstance(failed, Error) and failed.error.code == "query_id_stale", failed
    pending[:] = [(get("/v1/tweets/search", q="from:x"), error(504, "upstream_error"))] * 2
    assert search_tweets.sync(client=ns["client"], q="from:x") is None
    strict = AuthenticatedClient(
        base_url=fake, token=KEY, auth_header_name="x-api-key", prefix="", raise_on_unexpected_status=True
    )
    try:
        search_tweets.sync(client=strict, q="from:x")
        raise AssertionError("a 504 did not raise UnexpectedStatus")
    except UnexpectedStatus as e:
        assert e.status_code == 504, e.status_code
    assert not problems and not pending, (problems, pending)
    print("status 400 and 502: an Error; 504: None, or UnexpectedStatus with raise_on_unexpected_status=True")

    # The README says: an error status with a body that is not an Error gives what a 504 gives. Caddy answers
    # its own 502 with no body, and a proxy between the client and the API can send an HTML page or its own
    # JSON. Without templates/endpoint_module.py.jinja, sync() and sync_detailed() raise JSONDecodeError or
    # KeyError on these, and the retry loop of the README stops with an exception.
    others = [
        foreign(502, b""),
        foreign(502, b"<html><body><h1>502 Bad Gateway</h1></body></html>", "text/html"),
        foreign(503, b'{"message": "Service Unavailable"}', "application/json"),
        foreign(400, b"[]", "application/json"),
    ]
    for answer in others:
        pending[:] = [(get("/v1/tweets/search", q="from:x"), answer)] * 3
        assert search_tweets.sync(client=ns["client"], q="from:x") is None, answer
        response = search_tweets.sync_detailed(client=ns["client"], q="from:x")
        assert response.status_code == answer[0] and response.parsed is None, (answer, response)
        try:
            search_tweets.sync(client=strict, q="from:x")
            raise AssertionError(f"{answer} did not raise UnexpectedStatus")
        except UnexpectedStatus as e:
            assert (e.status_code, e.content) == answer[:2], (e.status_code, e.content)
    assert not problems and not pending, (problems, pending)
    print("an error status with no body, an HTML page or other JSON: None, or UnexpectedStatus")

    server.shutdown()
    print(f"check_readme: the long description is python/README.md; {len(blocks)} python blocks ran")


if __name__ == "__main__":
    main()
