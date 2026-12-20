import json

import httpx
import pytest
import respx

from langchain_xdataapi import (
    GetBalance,
    GetListMembers,
    GetListTweets,
    GetTweets,
    GetUser,
    GetUserMentions,
    GetUsers,
    GetUsersTweets,
    GetUserTweets,
    SearchTweets,
    TypeaheadUsers,
    XdataapiAuthError,
    XdataapiClient,
    XdataapiError,
    XdataapiToolkit,
)

BASE = "https://api.xdataapi.io"


def client(**kwargs):
    return XdataapiClient("xd_live_test", **kwargs)


@respx.mock
def test_get_user_strips_the_at_sign():
    route = respx.get(f"{BASE}/v1/users/vercel").mock(
        return_value=httpx.Response(200, json={"data": {"handle": "vercel"}, "credits_charged": 1})
    )
    out = GetUser(client=client()).invoke({"handle": "@vercel"})
    assert route.called
    assert json.loads(out)["credits_charged"] == 1


@respx.mock
def test_get_user_by_id_reads_the_id_route():
    route = respx.get(f"{BASE}/v1/users/id/783214").mock(
        return_value=httpx.Response(200, json={"data": {"id": "783214", "handle": "X"}, "credits_charged": 1})
    )
    out = GetUser(client=client()).invoke({"id": "783214"})
    assert route.called
    assert json.loads(out)["data"]["handle"] == "X"


def test_get_user_wants_a_handle_or_an_id_and_not_both():
    tool = GetUser(client=client())
    with pytest.raises(Exception, match="handle or id"):
        tool.invoke({})
    with pytest.raises(Exception, match="handle or id"):
        tool.invoke({"handle": "x", "id": "783214"})
    with pytest.raises(Exception):
        tool.invoke({"id": "not-a-number"})


@respx.mock
def test_a_model_argument_cannot_leave_its_path_segment():
    from langchain_xdataapi import GetTweet, GetUserTweets

    route = respx.route(method="GET", host="api.xdataapi.io").mock(return_value=httpx.Response(404, json={"error": {"code": "not_found"}}))
    GetUser(client=client()).invoke({"handle": "../me"})
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/users/..%2Fme")
    GetUserTweets(client=client()).invoke({"user": "x/../../me"})
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/users/x%2F..%2F..%2Fme/tweets")
    GetTweet(client=client()).invoke({"id": "20/../../me"})
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/tweets/20%2F..%2F..%2Fme")
    # Encoding does not change a dot, so a segment of only dots is refused.
    before = route.call_count
    for bad in ("..", ".", " "):
        with pytest.raises(ValueError, match="only dots"):
            GetUserTweets(client=client()).invoke({"user": bad})
        with pytest.raises(ValueError, match="only dots"):
            GetTweet(client=client()).invoke({"id": bad})
    assert route.call_count == before
    # The id route takes digits only, also when the tool is called without its schema.
    with pytest.raises(ValueError, match="numeric user id"):
        GetUser(client=client())._call(id="1/../../me")


@respx.mock
def test_users_batch_by_ids_sends_ids_and_no_handles():
    route = respx.get(f"{BASE}/v1/users/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    GetUsers(client=client()).invoke({"ids": ["783214", "13334762"]})
    params = route.calls.last.request.url.params
    assert params["ids"] == "783214,13334762"
    assert "handles" not in params
    GetUsers(client=client()).invoke({"handles": ["@x", "github"]})
    params = route.calls.last.request.url.params
    assert params["handles"] == "x,github"
    assert "ids" not in params
    with pytest.raises(Exception, match="handles or ids"):
        GetUsers(client=client()).invoke({"handles": ["x"], "ids": ["1"]})


@respx.mock
def test_search_passes_the_operators_through_untouched():
    route = respx.get(f"{BASE}/v1/tweets/search").mock(
        return_value=httpx.Response(200, json={"data": [], "credits_charged": 0})
    )
    SearchTweets(client=client()).invoke({"q": "from:x since:2026-09-01 -filter:replies", "count": 10})
    assert route.calls.last.request.url.params["q"] == "from:x since:2026-09-01 -filter:replies"
    assert route.calls.last.request.url.params["count"] == "10"


@respx.mock
def test_none_valued_arguments_are_not_sent():
    route = respx.get(f"{BASE}/v1/tweets/search").mock(return_value=httpx.Response(200, json={"data": []}))
    SearchTweets(client=client()).invoke({"q": "hello"})
    params = route.calls.last.request.url.params
    assert "cursor" not in params and "fresh" not in params and "product" not in params


@respx.mock
def test_max_results_caps_a_bigger_request():
    route = respx.get(f"{BASE}/v1/tweets/search").mock(return_value=httpx.Response(200, json={"data": []}))
    SearchTweets(client=client(max_results=25)).invoke({"q": "hello", "count": 50})
    assert route.calls.last.request.url.params["count"] == "25"


@respx.mock
def test_max_results_applies_when_the_model_names_no_count():
    route = respx.get(f"{BASE}/v1/tweets/search").mock(return_value=httpx.Response(200, json={"data": []}))
    SearchTweets(client=client(max_results=5)).invoke({"q": "hello"})
    assert route.calls.last.request.url.params["count"] == "5"


@respx.mock
def test_max_results_never_raises_a_smaller_request():
    route = respx.get(f"{BASE}/v1/tweets/search").mock(return_value=httpx.Response(200, json={"data": []}))
    SearchTweets(client=client(max_results=25)).invoke({"q": "hello", "count": 5})
    assert route.calls.last.request.url.params["count"] == "5"


@respx.mock
def test_batch_sends_one_comma_separated_list():
    route = respx.get(f"{BASE}/v1/tweets/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    GetTweets(client=client()).invoke({"ids": ["20", "21"]})
    assert route.calls.last.request.url.params["ids"] == "20,21"


@respx.mock
def test_no_credits_comes_back_as_data_so_the_model_can_stop():
    respx.get(f"{BASE}/v1/users/x").mock(
        return_value=httpx.Response(402, json={"error": {"code": "no_credits", "message": "balance is zero"}})
    )
    out = json.loads(GetUser(client=client()).invoke({"handle": "x"}))
    assert out["error"]["code"] == "no_credits"


@respx.mock
def test_not_found_comes_back_as_data():
    respx.get(f"{BASE}/v1/users/nope").mock(
        return_value=httpx.Response(404, json={"error": {"code": "not_found", "message": "no such object"}})
    )
    out = json.loads(GetUser(client=client()).invoke({"handle": "nope"}))
    assert out["error"]["code"] == "not_found"


@respx.mock
def test_a_bad_key_raises_because_no_model_can_repair_it():
    respx.get(f"{BASE}/v1/users/x").mock(
        return_value=httpx.Response(401, json={"error": {"code": "invalid_key", "message": "unknown key"}})
    )
    with pytest.raises(XdataapiAuthError) as caught:
        GetUser(client=client()).invoke({"handle": "x"})
    assert caught.value.code == "invalid_key"


@respx.mock
def test_a_rate_limit_raises_so_the_framework_can_retry():
    respx.get(f"{BASE}/v1/users/x").mock(
        return_value=httpx.Response(429, json={"error": {"code": "too_many_requests", "message": "slow down"}})
    )
    with pytest.raises(XdataapiError) as caught:
        GetUser(client=client()).invoke({"handle": "x"})
    assert caught.value.status == 429


@respx.mock
def test_an_upstream_fault_raises():
    respx.get(f"{BASE}/v1/users/x").mock(return_value=httpx.Response(503, json={"error": {"code": "upstream"}}))
    with pytest.raises(XdataapiError):
        GetUser(client=client()).invoke({"handle": "x"})


def test_a_missing_key_is_reported_before_any_request():
    with pytest.raises(XdataapiAuthError):
        XdataapiClient(None, base_url=BASE)


@respx.mock
def test_balance_takes_no_arguments_and_reads_me():
    route = respx.get(f"{BASE}/v1/me").mock(return_value=httpx.Response(200, json={"balance": 4679.87}))
    out = json.loads(GetBalance(client=client()).invoke({}))
    assert route.called and out["balance"] == 4679.87


@respx.mock
def test_users_tweets_batch_sends_ids_and_count():
    route = respx.get(f"{BASE}/v1/users/tweets/batch").mock(
        return_value=httpx.Response(200, json={"data": [], "credits_charged": 0})
    )
    GetUsersTweets(client=client()).invoke({"ids": ["813286", " 783214"], "count": 3})
    params = route.calls.last.request.url.params
    assert params["ids"] == "813286,783214"
    assert params["count"] == "3"
    with pytest.raises(Exception):
        GetUsersTweets(client=client()).invoke({"ids": ["813286"], "count": 21})
    with pytest.raises(ValueError, match="numeric user ids"):
        GetUsersTweets(client=client())._call(ids=["jack"])
    with pytest.raises(Exception):
        GetUsersTweets(client=client()).invoke({"ids": [str(i) for i in range(1, 52)]})
    with pytest.raises(ValueError, match="at most 50"):
        GetUsersTweets(client=client())._call(ids=[str(i) for i in range(1, 52)])
    assert route.call_count == 1
    # max_results caps the posts for each user, also when count is left out.
    GetUsersTweets(client=client(max_results=2)).invoke({"ids": ["1"], "count": 10})
    assert route.calls.last.request.url.params["count"] == "2"
    GetUsersTweets(client=client(max_results=2)).invoke({"ids": ["1"]})
    assert route.calls.last.request.url.params["count"] == "2"
    GetUsersTweets(client=client(max_results=50)).invoke({"ids": ["1"]})
    assert route.calls.last.request.url.params["count"] == "3"


@respx.mock
async def test_the_async_path_calls_the_same_url():
    route = respx.get(f"{BASE}/v1/users/x").mock(return_value=httpx.Response(200, json={"data": {}}))
    await GetUser(client=client()).ainvoke({"handle": "x"})
    assert route.called


def test_the_toolkit_offers_every_tool_once():
    tools = XdataapiToolkit.from_api_key("xd_live_test").get_tools()
    names = [t.name for t in tools]
    assert len(names) == 19
    assert len(set(names)) == 19
    assert "x_search_tweets" in names


def test_include_narrows_the_surface():
    tools = XdataapiToolkit.from_api_key("xd_live_test", include=["x_search_tweets"]).get_tools()
    assert [t.name for t in tools] == ["x_search_tweets"]


def test_exclude_drops_the_expensive_reads():
    tools = XdataapiToolkit.from_api_key("xd_live_test", exclude=["x_get_followers"]).get_tools()
    assert "x_get_followers" not in [t.name for t in tools]


def test_the_toolkit_shares_one_capped_client():
    tools = XdataapiToolkit.from_api_key("xd_live_test", max_results=10).get_tools()
    assert {t.client for t in tools}.__len__() == 1
    assert tools[0].client.max_results == 10


def test_every_tool_describes_what_it_costs():
    for tool in XdataapiToolkit.from_api_key("xd_live_test").get_tools():
        assert "credit" in tool.description.lower() or "free" in tool.description.lower()


@respx.mock
def test_typeahead_sends_the_text_to_the_route():
    route = respx.get(f"{BASE}/v1/users/typeahead").mock(
        return_value=httpx.Response(200, json={"data": [{"handle": "elonmusk"}], "credits_charged": 1})
    )
    out = json.loads(TypeaheadUsers(client=client()).invoke({"q": " @ElonM "}))
    assert route.calls.last.request.url.params["q"] == "@ElonM"
    assert out["data"][0]["handle"] == "elonmusk"


def test_typeahead_refuses_an_empty_text():
    with pytest.raises(Exception):
        TypeaheadUsers(client=client()).invoke({"q": "@"})


@respx.mock
def test_mentions_path_and_count():
    route = respx.get(f"{BASE}/v1/users/vercel/mentions").mock(return_value=httpx.Response(200, json={"data": []}))
    GetUserMentions(client=client()).invoke({"user": "@vercel", "count": 50})
    assert route.calls.last.request.url.params["count"] == "50"


@respx.mock
def test_user_tweets_send_replies_only_when_asked():
    route = respx.get(f"{BASE}/v1/users/x/tweets").mock(return_value=httpx.Response(200, json={"data": []}))
    GetUserTweets(client=client()).invoke({"user": "x"})
    assert "replies" not in route.calls.last.request.url.params
    # The API asks for the same value with the cursor of the next page.
    GetUserTweets(client=client()).invoke({"user": "@x", "replies": True, "cursor": "c1", "count": 100})
    params = route.calls.last.request.url.params
    assert params["replies"] == "true"
    assert params["cursor"] == "c1"
    assert params["count"] == "100"


@respx.mock
def test_users_tweets_batch_sends_replies_only_when_asked():
    route = respx.get(f"{BASE}/v1/users/tweets/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    GetUsersTweets(client=client()).invoke({"ids": ["813286"]})
    assert "replies" not in route.calls.last.request.url.params
    GetUsersTweets(client=client()).invoke({"ids": ["813286"], "replies": True})
    params = route.calls.last.request.url.params
    assert params["replies"] == "true"
    assert params["count"] == "3"


def test_only_the_timeline_tools_take_replies():
    tools = XdataapiToolkit.from_api_key("xd_live_test").get_tools()
    assert sorted(t.name for t in tools if "replies" in t.args) == ["x_get_user_tweets", "x_get_users_tweets"]


def test_search_says_that_only_100_empty_results_a_day_are_free_before_the_first_pack():
    text = SearchTweets(client=client()).description
    assert "An empty result is free after the first pack; before it, 100 in 24 hours are free" in text


@respx.mock
def test_list_tweets_path_count_and_since_id():
    route = respx.get(f"{BASE}/v1/lists/1477950212878618625/tweets").mock(
        return_value=httpx.Response(200, json={"data": [], "credits_charged": 0})
    )
    GetListTweets(client=client()).invoke({"id": "1477950212878618625"})
    params = route.calls.last.request.url.params
    assert "since_id" not in params and "since" not in params
    GetListTweets(client=client()).invoke(
        {"id": "1477950212878618625", "count": 100, "since_id": "2134680241628934623"}
    )
    params = route.calls.last.request.url.params
    assert params["count"] == "100"
    assert params["since_id"] == "2134680241628934623"


@respx.mock
def test_list_members_path_and_count():
    route = respx.get(f"{BASE}/v1/lists/1477950212878618625/members").mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    GetListMembers(client=client()).invoke({"id": "1477950212878618625", "count": 200, "cursor": "c1"})
    params = route.calls.last.request.url.params
    assert params["count"] == "200" and params["cursor"] == "c1"


def test_a_list_id_is_numeric():
    with pytest.raises(Exception):
        GetListTweets(client=client()).invoke({"id": "../me"})
    with pytest.raises(ValueError, match="numeric list id"):
        GetListTweets(client=client())._call(id="../me")
    with pytest.raises(ValueError, match="numeric list id"):
        GetListMembers(client=client())._call(id="abc")


@respx.mock
def test_timelines_send_since_only_when_asked():
    one = respx.get(f"{BASE}/v1/users/x/tweets").mock(return_value=httpx.Response(200, json={"data": []}))
    many = respx.get(f"{BASE}/v1/users/tweets/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    GetUserTweets(client=client()).invoke({"user": "x"})
    assert "since_id" not in one.calls.last.request.url.params
    GetUserTweets(client=client()).invoke({"user": "x", "since_id": "20", "since": "2026-12-20T14:00:00Z"})
    params = one.calls.last.request.url.params
    assert params["since_id"] == "20" and params["since"] == "2026-12-20T14:00:00Z"
    GetUsersTweets(client=client()).invoke({"ids": ["813286"], "since_id": "20"})
    assert many.calls.last.request.url.params["since_id"] == "20"
    with pytest.raises(Exception):
        GetUserTweets(client=client()).invoke({"user": "x", "since_id": "not-an-id"})


def test_only_the_poll_tools_take_since_id():
    tools = XdataapiToolkit.from_api_key("xd_live_test").get_tools()
    assert sorted(t.name for t in tools if "since_id" in t.args) == [
        "x_get_list_tweets",
        "x_get_user_tweets",
        "x_get_users_tweets",
    ]


def test_the_timeline_tool_points_to_a_list_for_many_accounts():
    assert "x_get_list_tweets" in GetUserTweets(client=client()).description
    assert "10 a minute" in GetUserTweets(client=client()).description
