from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import httpx
import pytest

import badmintonapi
from badmintonapi import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    BadmintonAPIError,
    UpgradeRequiredError,
    ValidationError,
)


def test_sends_the_key_as_a_bearer_token_and_never_in_the_address(badminton, q):
    q.page({})
    badminton.account.usage()
    r = q.requests[0]
    assert r.headers["Authorization"] == "Bearer key_test"
    assert str(r.url) == "https://api.badmintonapi.com/v1/usage"
    assert "key_test" not in repr(badminton)


def test_a_missing_key_is_refused_before_any_call(monkeypatch):
    monkeypatch.delenv("BADMINTON_API_KEY", raising=False)
    for key in (None, "", "  "):
        with pytest.raises(BadmintonAPIError, match="free key"):
            badmintonapi.Client(key)


def test_the_key_can_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("BADMINTON_API_KEY", " key_env ")
    assert badmintonapi.Client()._headers["Authorization"] == "Bearer key_env"


def test_values_are_sent_as_the_api_reads_them(badminton, q):
    q.page([])
    late = datetime(2026, 12, 21, 1, 0, tzinfo=timezone(timedelta(hours=7)))
    badminton.matches.list(date_from=date(2026, 12, 1), date_to=late, per_page=10)
    assert q.query() == {"date_from": "2026-12-01", "date_to": "2026-12-20", "per_page": "10"}
    q.page([])
    badminton.database.changes(datetime(2026, 12, 24, 16, 0, tzinfo=timezone(timedelta(hours=7))), type="match")
    assert (q.path(), q.query()) == ("/v1/changes", {"since": "2026-12-24T09:00:00Z", "type": "match"})
    q.page({})
    badminton.players.stats("pl_1", "MS", from_year=2015, to_year=2024)
    assert q.query() == {"discipline": "MS", "from": "2015", "to": "2024"}


def test_ids_are_escaped_and_required(badminton, q):
    q.page({})
    badminton.players.get("a/b c?")
    assert q.path() == "/v1/players/a%2Fb%20c%3F"
    with pytest.raises(ValueError, match="id is required"):
        badminton.players.get("")


def test_an_answer_behaves_like_its_data(badminton, q):
    q.json(200, {"data": {"name": "Viktor Axelsen", "record": None}, "meta": {"plan": "Free"}},
           {"x-ratelimit-limit": "10", "x-ratelimit-remaining": "9", "x-ratelimit-reset": "12", "x-quota-remaining": "49"})
    p = badminton.players.get("pl_9k1rzjad")
    assert p["name"] == "Viktor Axelsen" and p.get("umpire", "-") == "-" and "name" in p
    assert p.rate_limit == badmintonapi.RateLimit(10, 9, 12, 49) == badminton.last_rate_limit
    assert p.to_dict()["meta"] == {"plan": "Free"}
    assert list(p.items()) == []


def test_an_empty_meta_comes_as_a_list_and_is_read_as_nothing(badminton, q):
    q.json(200, {"data": {"id": "mt_1"}, "meta": []})
    m = badminton.matches.get("mt_1")
    assert m.meta == {} and not m.has_more
    assert m.rate_limit == badmintonapi.RateLimit(None, None, None, None)


def test_items_walk_every_page_with_the_same_filters(badminton, q):
    q.page([1, 2], next_cursor="c_2")
    q.page([3], next_cursor=None)
    assert list(badminton.matches.list(discipline="WS").items()) == [1, 2, 3]
    assert q.query() == {"discipline": "WS", "cursor": "c_2"}


def test_a_page_number_is_dropped_once_a_cursor_takes_over(badminton, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(badminton.players.list("axelsen", page=3).items()) == [1, 2]
    assert q.query() == {"q": "axelsen", "cursor": "c_2"}


def test_a_path_keeps_its_ids_on_the_next_page(badminton, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(badminton.players.opponents("pl_1").items()) == [1, 2]
    assert (q.path(), q.query()) == ("/v1/players/pl_1/opponents", {"cursor": "c_2"})


def test_items_stop_at_max_without_fetching_more(badminton, q):
    q.page([1, 2, 3], next_cursor="c_2")
    assert list(badminton.results.yesterday().items(max=3)) == [1, 2, 3]
    assert list(badmintonapi.Response([1], {}, httpx.Response(200)).items(max=0)) == []
    assert len(q.requests) == 1


def test_a_list_that_only_counts_its_pages_is_walked_by_number(badminton, q):
    q.page([1], page=1, total_pages=2, next_page=2)
    q.page([2], page=2, total_pages=2, next_page=None)
    assert list(badminton.rankings.ratings().items()) == [1, 2]
    assert q.query() == {"page": "2"}


def test_the_last_page_ends_the_walk_whatever_the_page_numbers_say(badminton, q):
    q.page([1], next_cursor=None, page=1, next_page=2)
    assert list(badminton.results.yesterday().items()) == [1] and len(q.requests) == 1


def test_rows_beside_other_details_are_found(badminton, q):
    q.page({"meetings": 2, "side1": {"wins": 2}, "matches": [1, 2]})
    h = badminton.players.head_to_head("pl_1", "pl_2")
    assert h["meetings"] == 2 and list(h.items()) == [1, 2]
    assert q.query() == {"player1": "pl_1", "player2": "pl_2"}


def test_a_count_named_matches_is_not_taken_for_rows(badminton, q):
    q.page({"id": "tr_1", "matches": 155})
    assert list(badminton.tournaments.get("tr_1").items()) == []


def test_a_cursor_that_never_moves_cannot_loop_for_ever(badminton, q):
    for _ in range(3):
        q.page([], next_cursor="c_same")
    assert list(badminton.matches.list().items()) == []
    assert len(q.requests) == 2


@pytest.mark.parametrize("status,code,cls", [
    (400, "bad_request", ValidationError),
    (401, "unauthorized", AuthenticationError),
    (403, "upgrade_required", UpgradeRequiredError),
    (404, "not_found", NotFoundError),
    (405, "bad_request", APIError),
    (422, "unknown_parameter", ValidationError),
    (429, "quota_exceeded", QuotaExceededError),
])
def test_errors_become_exceptions_at_once(badminton, q, slept, status, code, cls):
    q.error(status, code, {"retry-after": "5"}, plan="archive")
    with pytest.raises(cls) as e:
        badminton.matches.get("mt_1")
    assert (type(e.value), e.value.status, e.value.code) == (cls, status, code)
    assert str(e.value) == "Said plainly." and e.value.docs.endswith("/errors")
    if isinstance(e.value, UpgradeRequiredError):
        assert e.value.plan_needed == "archive"
    assert slept == [] and len(q.requests) == 1


def test_an_error_page_that_is_not_json_is_still_an_error(badminton, q):
    q.answers = [httpx.Response(502, text="<html>") for _ in range(3)]
    with pytest.raises(ServerError):
        badminton.account.usage()
    q.answers = [httpx.Response(200, text="<html>")]
    with pytest.raises(APIError) as e:
        badminton.account.usage()
    assert e.value.code == "bad_response"


def test_the_minutes_limit_waits_as_long_as_the_api_says(badminton, q, slept):
    q.error(429, "rate_limited", {"retry-after": "7"})
    q.page([])
    badminton.results.yesterday()
    assert slept == [7.0]


def test_a_wait_longer_than_allowed_is_raised_not_slept(badminton, q, slept):
    q.error(429, "rate_limited", {"retry-after": "3600"})
    with pytest.raises(RateLimitError) as e:
        badminton.results.yesterday()
    assert e.value.retry_after == 3600 and slept == []


def test_server_errors_and_lost_connections_are_retried_then_raised(badminton, q, slept):
    q.error(503, "server_error")
    q.answers.append(httpx.ConnectError("reset"))
    q.page([5])
    assert badminton.results.yesterday().data == [5] and len(slept) == 2
    q.answers = [httpx.ConnectError("down")] * 3
    with pytest.raises(ConnectionError):
        badminton.results.yesterday()


def test_any_path_can_be_asked_for_directly(badminton, q):
    q.page({})
    badminton.get("v1/players/{id}/form", {"id": "pl_1", "last": 5})
    assert (q.path(), q.query()) == ("/v1/players/pl_1/form", {"last": "5"})
