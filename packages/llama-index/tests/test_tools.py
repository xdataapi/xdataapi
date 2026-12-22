import httpx
import pytest
import respx
from llama_index.core.tools.tool_spec.base import BaseToolSpec

from llama_index.tools.xdataapi import XdataapiAuthError, XdataapiError, XdataapiToolSpec

BASE = "https://api.xdataapi.io"


def spec(**kwargs):
    return XdataapiToolSpec("xd_live_test", **kwargs)


def test_it_is_a_tool_spec():
    assert isinstance(spec(), BaseToolSpec)


def test_every_named_function_exists():
    s = spec()
    for name in s.spec_functions:
        assert callable(getattr(s, name)), name


def test_the_tool_list_carries_all_of_them():
    tools = spec().to_tool_list()
    assert len(tools) == 19
    assert {t.metadata.name for t in tools} == set(XdataapiToolSpec.spec_functions)


def test_every_tool_describes_what_it_costs():
    for tool in spec().to_tool_list():
        text = (tool.metadata.description or "").lower()
        assert "credit" in text or "free" in text, tool.metadata.name


@respx.mock
def test_get_user_strips_the_at_sign():
    route = respx.get(f"{BASE}/v1/users/vercel").mock(
        return_value=httpx.Response(200, json={"data": {"handle": "vercel"}, "credits_charged": 1})
    )
    assert spec().get_user("@vercel")["credits_charged"] == 1
    assert route.called


@respx.mock
def test_get_user_by_id_reads_the_id_route():
    route = respx.get(f"{BASE}/v1/users/id/783214").mock(
        return_value=httpx.Response(200, json={"data": {"id": "783214", "handle": "X"}})
    )
    out = spec().get_user(id="783214")
    assert route.called
    assert out["data"]["handle"] == "X"


def test_a_user_is_named_by_handle_or_by_id_and_the_model_can_repair_the_call():
    s = spec()
    assert s.get_user()["error"]["code"] == "bad_request"
    assert s.get_user(handle="x", id="1")["error"]["code"] == "bad_request"
    assert s.get_users()["error"]["code"] == "bad_request"
    assert s.get_users(handles=["x"], ids=["1"])["error"]["code"] == "bad_request"


@respx.mock
def test_a_model_argument_cannot_leave_its_path_segment():
    route = respx.route(method="GET", host="api.xdataapi.io").mock(
        return_value=httpx.Response(404, json={"error": {"code": "not_found"}})
    )
    s = spec()
    s.get_user(handle="../me")
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/users/..%2Fme")
    s.get_user_tweets("x/../../me")
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/users/x%2F..%2F..%2Fme/tweets")
    s.get_tweet("20/../../me")
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/tweets/20%2F..%2F..%2Fme")
    # A user id is digits only; anything else never becomes a request.
    before = route.call_count
    # Encoding does not change a dot, so a segment of only dots is refused, as data.
    for bad in ("..", ".", " "):
        assert s.get_user_tweets(bad)["error"]["code"] == "bad_request"
        assert s.get_tweet(bad)["error"]["code"] == "bad_request"
        assert s.get_user(handle=bad)["error"]["code"] == "bad_request"
    assert s.get_user(id="1/../../me")["error"]["code"] == "bad_request"
    assert s.get_users(ids=["1", "2/../me"])["error"]["code"] == "bad_request"
    assert route.call_count == before


@respx.mock
def test_users_batch_by_ids_sends_ids_and_no_handles():
    route = respx.get(f"{BASE}/v1/users/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_users(ids=["783214", "13334762"])
    params = route.calls.last.request.url.params
    assert params["ids"] == "783214,13334762"
    assert "handles" not in params


@respx.mock
def test_users_tweets_batch_sends_ids_and_count():
    route = respx.get(f"{BASE}/v1/users/tweets/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_users_tweets(ids=["813286", " 783214"], count=3)
    params = route.calls.last.request.url.params
    assert params["ids"] == "813286,783214"
    assert params["count"] == "3"
    s = spec()
    assert s.get_users_tweets(ids=["jack"])["error"]["code"] == "bad_request"
    assert s.get_users_tweets(ids=["1"], count=21)["error"]["code"] == "bad_request"
    assert s.get_users_tweets(ids=[str(i) for i in range(1, 52)])["error"]["code"] == "bad_request"
    assert route.call_count == 1
    # max_results caps the posts for each user, also when count is left out.
    spec(max_results=2).get_users_tweets(ids=["1"], count=10)
    assert route.calls.last.request.url.params["count"] == "2"
    spec(max_results=2).get_users_tweets(ids=["1"])
    assert route.calls.last.request.url.params["count"] == "2"
    spec(max_results=50).get_users_tweets(ids=["1"])
    assert route.calls.last.request.url.params["count"] == "3"


@respx.mock
def test_search_passes_the_operators_through_untouched():
    route = respx.get(f"{BASE}/v1/tweets/search").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().search_tweets(q="from:x since:2026-09-01 -filter:replies", count=10)
    assert route.calls.last.request.url.params["q"] == "from:x since:2026-09-01 -filter:replies"


@respx.mock
def test_none_valued_arguments_are_not_sent():
    route = respx.get(f"{BASE}/v1/tweets/search").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().search_tweets(q="hello")
    params = route.calls.last.request.url.params
    assert "cursor" not in params and "product" not in params


@respx.mock
def test_max_results_caps_a_bigger_request():
    route = respx.get(f"{BASE}/v1/tweets/search").mock(return_value=httpx.Response(200, json={"data": []}))
    spec(max_results=25).search_tweets(q="hello", count=50)
    assert route.calls.last.request.url.params["count"] == "25"


@respx.mock
def test_batch_sends_one_comma_separated_list():
    route = respx.get(f"{BASE}/v1/users/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_users(["@x", "github"])
    assert route.calls.last.request.url.params["handles"] == "x,github"


@respx.mock
def test_no_credits_comes_back_as_data_so_the_model_can_stop():
    respx.get(f"{BASE}/v1/users/x").mock(
        return_value=httpx.Response(402, json={"error": {"code": "no_credits", "message": "balance is zero"}})
    )
    assert spec().get_user("x")["error"]["code"] == "no_credits"


@respx.mock
def test_a_bad_key_raises_because_no_model_can_repair_it():
    respx.get(f"{BASE}/v1/users/x").mock(
        return_value=httpx.Response(401, json={"error": {"code": "invalid_key", "message": "unknown key"}})
    )
    with pytest.raises(XdataapiAuthError):
        spec().get_user("x")


@respx.mock
def test_a_rate_limit_raises_so_the_framework_can_retry():
    respx.get(f"{BASE}/v1/users/x").mock(
        return_value=httpx.Response(429, json={"error": {"code": "too_many_requests"}})
    )
    with pytest.raises(XdataapiError):
        spec().get_user("x")


@respx.mock
def test_balance_reads_me():
    route = respx.get(f"{BASE}/v1/me").mock(return_value=httpx.Response(200, json={"balance": 4679.87}))
    assert spec().get_balance()["balance"] == 4679.87
    assert route.called


@respx.mock
def test_typeahead_sends_the_text_to_the_route():
    route = respx.get(f"{BASE}/v1/users/typeahead").mock(
        return_value=httpx.Response(200, json={"data": [{"handle": "elonmusk"}], "credits_charged": 1})
    )
    out = spec().typeahead_users(" @ElonM ")
    assert route.calls.last.request.url.params["q"] == "@ElonM"
    assert out["data"][0]["handle"] == "elonmusk"


def test_typeahead_gives_a_bad_text_back_as_data():
    assert spec().typeahead_users("@")["error"]["code"] == "bad_request"
    assert spec().typeahead_users("a" * 51)["error"]["code"] == "bad_request"


@respx.mock
def test_mentions_path_and_count():
    route = respx.get(f"{BASE}/v1/users/vercel/mentions").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_user_mentions("@vercel", count=50)
    assert route.calls.last.request.url.params["count"] == "50"


def test_every_tool_fits_the_function_calling_limit():
    # LlamaIndex refuses a tool description over 1024 characters when it builds the
    # function-calling schema, so a long docstring would break the tool for every model.
    for tool in spec().to_tool_list():
        schema = tool.metadata.to_openai_tool()
        assert len(tool.metadata.description) <= 1024, tool.metadata.name
        assert schema["function"]["name"] == tool.metadata.name


# One valid call of each read tool. get_balance takes no arguments and has no cache.
READS = {
    "search_tweets": {"q": "hello"},
    "typeahead_users": {"q": "ver"},
    "get_user": {"handle": "vercel"},
    "get_users": {"handles": ["vercel"]},
    "get_user_tweets": {"user": "vercel"},
    "get_users_tweets": {"ids": ["783214"]},
    "get_list_tweets": {"id": "1477950212878618625"},
    "get_list_members": {"id": "1477950212878618625"},
    "get_user_mentions": {"user": "vercel"},
    "get_tweet": {"id": "20"},
    "get_tweets": {"ids": ["20"]},
    "get_thread": {"id": "20"},
    "get_replies": {"id": "20"},
    "get_quotes": {"id": "20"},
    "get_retweeters": {"id": "20"},
    "get_followers": {"user": "vercel"},
    "get_follower_ids": {"user": "vercel"},
    "get_following": {"user": "vercel"},
}


def test_every_read_tool_takes_fresh():
    assert set(READS) == set(XdataapiToolSpec.spec_functions) - {"get_balance"}
    for tool in spec().to_tool_list():
        properties = tool.metadata.get_parameters_dict()["properties"]
        assert ("fresh" in properties) == (tool.metadata.name != "get_balance"), tool.metadata.name


@respx.mock
def test_fresh_is_sent_only_when_the_model_asks_for_it():
    route = respx.route(method="GET", host="api.xdataapi.io").mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    s = spec()
    for name, kwargs in READS.items():
        getattr(s, name)(**kwargs)
        assert "fresh" not in route.calls.last.request.url.params, name
        getattr(s, name)(**kwargs, fresh=True)
        assert route.calls.last.request.url.params["fresh"] == "true", name
    s.get_user(id="783214", fresh=True)
    assert route.calls.last.request.url.path == "/v1/users/id/783214"
    assert route.calls.last.request.url.params["fresh"] == "true"
    s.get_users(ids=["783214"], fresh=True)
    assert route.calls.last.request.url.params["fresh"] == "true"


def test_only_the_timeline_tools_take_replies():
    takes = {
        t.metadata.name
        for t in spec().to_tool_list()
        if "replies" in t.metadata.get_parameters_dict()["properties"]
    }
    assert takes == {"get_user_tweets", "get_users_tweets"}


@respx.mock
def test_replies_is_sent_only_when_the_model_asks_for_it():
    one = respx.get(f"{BASE}/v1/users/vercel/tweets").mock(return_value=httpx.Response(200, json={"data": []}))
    many = respx.get(f"{BASE}/v1/users/tweets/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    s = spec()
    s.get_user_tweets("@vercel")
    assert "replies" not in one.calls.last.request.url.params
    s.get_user_tweets("@vercel", replies=True, cursor="c1")
    params = one.calls.last.request.url.params
    assert params["replies"] == "true" and params["cursor"] == "c1"
    s.get_users_tweets(ids=["783214"])
    assert "replies" not in many.calls.last.request.url.params
    s.get_users_tweets(ids=["783214"], replies=True)
    assert many.calls.last.request.url.params["replies"] == "true"


def test_search_says_what_an_empty_result_costs():
    # openapi.yaml: only 100 empty search calls in 24 hours are free, for every account.
    (search,) = [t for t in spec().to_tool_list() if t.metadata.name == "search_tweets"]
    text = " ".join(search.metadata.description.split())
    assert "100 empty results in 24 hours are free, then 1 credit each" in text
    assert "first pack" not in text


@respx.mock
def test_list_reads_path_count_and_since_id():
    tweets = respx.get(f"{BASE}/v1/lists/1477950212878618625/tweets").mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    members = respx.get(f"{BASE}/v1/lists/1477950212878618625/members").mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    s = spec()
    s.get_list_tweets("1477950212878618625")
    assert "since_id" not in tweets.calls.last.request.url.params
    s.get_list_tweets(" 1477950212878618625", count=100, since_id="2134680241628934623")
    params = tweets.calls.last.request.url.params
    assert params["count"] == "100" and params["since_id"] == "2134680241628934623"
    s.get_list_members("1477950212878618625", count=200, cursor="c1")
    params = members.calls.last.request.url.params
    assert params["count"] == "200" and params["cursor"] == "c1"


@respx.mock
def test_a_bad_list_id_or_since_id_comes_back_as_data():
    route = respx.route(method="GET", host="api.xdataapi.io").mock(return_value=httpx.Response(200, json={"data": []}))
    s = spec()
    assert s.get_list_tweets("../me")["error"]["code"] == "bad_request"
    assert s.get_list_members("abc")["error"]["code"] == "bad_request"
    assert s.get_user_tweets("x", since_id="nope")["error"]["code"] == "bad_request"
    assert route.call_count == 0


@respx.mock
def test_timelines_send_since_only_when_asked():
    one = respx.get(f"{BASE}/v1/users/x/tweets").mock(return_value=httpx.Response(200, json={"data": []}))
    many = respx.get(f"{BASE}/v1/users/tweets/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    s = spec()
    s.get_user_tweets("x")
    assert "since_id" not in one.calls.last.request.url.params
    s.get_user_tweets("x", since_id="20", since="2026-12-20T14:00:00Z")
    params = one.calls.last.request.url.params
    assert params["since_id"] == "20" and params["since"] == "2026-12-20T14:00:00Z"
    s.get_users_tweets(ids=["783214"], since_id="20")
    assert many.calls.last.request.url.params["since_id"] == "20"


def test_only_the_poll_tools_take_since_id():
    takes = {
        t.metadata.name
        for t in spec().to_tool_list()
        if "since_id" in t.metadata.get_parameters_dict()["properties"]
    }
    assert takes == {"get_user_tweets", "get_users_tweets", "get_list_tweets"}
