from __future__ import annotations

import pytest

from badmintonapi import QuotaExceededError


@pytest.mark.asyncio
async def test_pages_and_filters(abadminton, q):
    q.page([1], next_cursor="c_2")
    q.page([2], next_cursor=None)
    page = await abadminton.matches.list(discipline="WS")
    assert [m async for m in page.items()] == [1, 2]
    assert q.query() == {"discipline": "WS", "cursor": "c_2"}


@pytest.mark.asyncio
async def test_items_stop_at_max_without_fetching_more(abadminton, q):
    q.page([1, 2, 3], next_cursor="c_2")
    page = await abadminton.results.yesterday()
    assert [m async for m in page.items(max=2)] == [1, 2] and len(q.requests) == 1
    assert page.has_more


@pytest.mark.asyncio
async def test_waits_out_the_minute_but_not_the_quota(abadminton, q, slept):
    q.error(429, "rate_limited", {"retry-after": "2"})
    q.page({"name": "Viktor Axelsen"})
    assert (await abadminton.players.get("pl_9k1rzjad"))["name"] == "Viktor Axelsen"
    q.error(429, "quota_exceeded", {"retry-after": "2"})
    with pytest.raises(QuotaExceededError):
        await abadminton.players.get("pl_9k1rzjad")
    assert slept == [2.0]
