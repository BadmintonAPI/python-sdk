"""Every endpoint, grouped as resources. Each is written once and serves both clients: on
:class:`~badmintonapi.Client` a call returns a :class:`~badmintonapi.Response`, on
:class:`~badmintonapi.AsyncClient` an awaitable :class:`~badmintonapi.AsyncResponse`.

Each description ends with the smallest plan that opens it: https://badmintonapi.com/pricing

Ids start with what they name: ``pl_`` a player, ``tr_`` one edition of a tournament, ``mt_`` a match in a draw, ``ev_`` a
result, fixture or live match, and ``vn_`` a venue. A result's ``match`` is the ``mt_`` id of the same match in its draw.
``discipline`` is ``MS``, ``WS``, ``MD``, ``WD`` or ``XD``, ``round`` is ``R128`` to ``R16``, ``QF``, ``SF``, ``3P`` or
``F``, and ``country`` is three letters, such as ``DEN``. ``from_year`` and ``to_year`` are years, both included. A page
holds up to 50 rows.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Generic, Mapping, Optional, Sequence, TypeVar, Union

R = TypeVar("R")

Day = Union[str, date]
"""``YYYY-MM-DD``, or a date."""


class _Resource(Generic[R]):
    def __init__(self, client: Any) -> None:
        self._c = client

    def _get(self, path: str, /, **params: Any) -> R:
        # "from" is a word Python keeps for itself, so the methods say from_year and to_year.
        named = {{"from_year": "from", "to_year": "to"}.get(k, k): v for k, v in params.items()}
        return self._c.get(path, named)  # type: ignore[no-any-return]


class Results(_Resource[R]):
    """Results day by day, fixtures, live scores and points."""

    def yesterday(self) -> R:
        """``GET /v1/results/yesterday``: every match finished yesterday, in UTC, with its game scores. Plan:
        Free."""
        return self._get("/v1/results/yesterday")

    def list(self, date: Day, *, discipline: Optional[str] = None, player: Optional[str] = None,
             tournament: Optional[str] = None, country: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results``: matches finished on a day. The free key reads yesterday, and the paid plans
        every day held. Plan: Free."""
        return self._get("/v1/results", date=date, discipline=discipline, player=player, tournament=tournament,
                         country=country, per_page=per_page, page=page, cursor=cursor)

    def get(self, event_id: str) -> R:  # noqa: A002
        """``GET /v1/events/{id}``: one result or fixture. The free key reads yesterday's. Plan: Free."""
        return self._get("/v1/events/{id}", id=event_id)

    def fixtures(self, *, discipline: Optional[str] = None, player: Optional[str] = None,
                 tournament: Optional[str] = None, country: Optional[str] = None, date_from: Optional[Day] = None,
                 date_to: Optional[Day] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                 cursor: Optional[str] = None) -> R:
        """``GET /v1/fixtures``: matches scheduled next and those under way, soonest first. Most appear a day
        or two ahead. Plan: Archive."""
        return self._get("/v1/fixtures", discipline=discipline, player=player, tournament=tournament, country=country,
                         date_from=date_from, date_to=date_to, per_page=per_page, page=page, cursor=cursor)

    def live(self, *, discipline: Optional[str] = None, player: Optional[str] = None,
             tournament: Optional[str] = None, country: Optional[str] = None) -> R:
        """``GET /v1/live``: matches being played now, with the score so far. Plan: Live."""
        return self._get("/v1/live", discipline=discipline, player=player, tournament=tournament, country=country)

    def points(self, event_id: str) -> R:  # noqa: A002
        """``GET /v1/events/{id}/points``: every rally of a match: the score after it, who won it and who
        served. A match in play needs the Live plan. Plan: Archive."""
        return self._get("/v1/events/{id}/points", id=event_id)


class Tournaments(_Resource[R]):
    """Tournaments, draws, team ties and rolls of honour."""

    def calendar(self, year: Optional[int] = None, *, series: Optional[str] = None, level: Optional[str] = None,
                 tier: Optional[str] = None) -> R:
        """``GET /v1/calendar``: a year's tournaments in date order, with city, venue, tier and prize money.
        This year when left out. Plan: Free."""
        return self._get("/v1/calendar", year=year, series=series, level=level, tier=tier)

    def list(self, series: Optional[str] = None, *, year: Optional[int] = None, from_year: Optional[int] = None,
             to_year: Optional[int] = None, level: Optional[str] = None, completeness: Optional[str] = None,
             discipline: Optional[str] = None, country: Optional[str] = None, city: Optional[str] = None,
             tier: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/tournaments``: tournament editions, newest first, with how complete each draw is. Plan:
        Archive."""
        return self._get("/v1/tournaments", series=series, year=year, from_year=from_year, to_year=to_year,
                         level=level, completeness=completeness, discipline=discipline, country=country, city=city,
                         tier=tier, per_page=per_page, page=page, cursor=cursor)

    def get(self, tournament_id: str) -> R:  # noqa: A002
        """``GET /v1/tournaments/{id}``: one edition: its dates, venue, rounds and podium. Plan: Archive."""
        return self._get("/v1/tournaments/{id}", id=tournament_id)

    def draw(self, tournament_id: str, discipline: str, *, sport_class: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/tournaments/{id}/draw``: a whole draw with seeds and scores, and the match each winner
        goes on to. Plan: Archive."""
        return self._get("/v1/tournaments/{id}/draw", id=tournament_id, discipline=discipline,
                         sport_class=sport_class)

    def ties(self, tournament_id: str, stage: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/tournaments/{id}/ties``: the ties of a team event such as the Thomas Cup, with the
        matches inside each. Plan: Archive."""
        return self._get("/v1/tournaments/{id}/ties", id=tournament_id, stage=stage)

    def series(self) -> R:
        """``GET /v1/series``: every tournament series, with its first and latest years. Plan: Free."""
        return self._get("/v1/series")

    def champions(self, series: str, discipline: Optional[str] = None) -> R:
        """``GET /v1/series/{slug}/champions``: a series' champions and runners-up, year by year.
        ``meta["most_titles"]`` has the players who won it most. Plan: Archive."""
        return self._get("/v1/series/{slug}/champions", slug=series, discipline=discipline)


class Matches(_Resource[R]):
    """Matches in tournament draws."""

    def list(self, *, player: Optional[str] = None, tournament: Optional[str] = None, series: Optional[str] = None,
             year: Optional[int] = None, discipline: Optional[str] = None, round: Optional[str] = None,
             with_odds: Optional[bool] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
             sort: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/matches``: draw matches by player, tournament, series, year, round or dates. Plan:
        Archive."""
        return self._get("/v1/matches", player=player, tournament=tournament, series=series, year=year,
                         discipline=discipline, round=round, with_odds=with_odds, date_from=date_from,
                         date_to=date_to, sort=sort, per_page=per_page, page=page, cursor=cursor)

    def get(self, match_id: str) -> R:  # noqa: A002
        """``GET /v1/matches/{id}``: one draw match, with its day and start time where known. Plan:
        Archive."""
        return self._get("/v1/matches/{id}", id=match_id)


class Players(_Resource[R]):
    """Players: profiles, careers, form and head to head."""

    def list(self, q: Optional[str] = None, *, country: Optional[str] = None, gender: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players``: players by name, country or gender, most matches first. Plan: Archive."""
        return self._get("/v1/players", q=q, country=country, gender=gender, per_page=per_page, page=page,
                         cursor=cursor)

    def get(self, player_id: str) -> R:  # noqa: A002
        """``GET /v1/players/{id}``: one player: record by discipline, best world ranking, birth date, hand
        and height. Plan: Archive."""
        return self._get("/v1/players/{id}", id=player_id)

    def matches(self, player_id: str, *, year: Optional[int] = None, discipline: Optional[str] = None,  # noqa: A002
                date_from: Optional[Day] = None, date_to: Optional[Day] = None, sort: Optional[str] = None,
                partner: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/matches``: a player's draw matches, newest first. Plan: Archive."""
        return self._get("/v1/players/{id}/matches", id=player_id, year=year, discipline=discipline,
                         date_from=date_from, date_to=date_to, sort=sort, partner=partner, per_page=per_page,
                         page=page, cursor=cursor)

    def partners(self, player_id: str, discipline: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/players/{id}/partners``: a player's doubles partners, with wins and titles as a pair.
        Plan: Archive."""
        return self._get("/v1/players/{id}/partners", id=player_id, discipline=discipline)

    def opponents(self, player_id: str, discipline: Optional[str] = None, *, per_page: Optional[int] = None,
                  limit: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/opponents``: the players met most often, with the record against each.
        ``limit`` is the page size. Plan: Archive."""
        return self._get("/v1/players/{id}/opponents", id=player_id, discipline=discipline, per_page=per_page,
                         limit=limit, page=page, cursor=cursor)

    def titles(self, player_id: str, discipline: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/players/{id}/titles``: every final a player reached, won or lost, newest first. Plan:
        Archive."""
        return self._get("/v1/players/{id}/titles", id=player_id, discipline=discipline)

    def form(self, player_id: str, discipline: Optional[str] = None, *, last: Optional[int] = None,  # noqa: A002
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/form``: a player's latest results, with the record and run in
        ``meta["summary"]``. ``last`` is the page size. Plan: Archive."""
        return self._get("/v1/players/{id}/form", id=player_id, discipline=discipline, last=last, per_page=per_page,
                         page=page, cursor=cursor)

    def stats(self, player_id: str, discipline: Optional[str] = None, *, from_year: Optional[int] = None,
              to_year: Optional[int] = None) -> R:
        """``GET /v1/players/{id}/stats``: games and points won, deciding games, extended games and comebacks.
        Plan: Archive."""
        return self._get("/v1/players/{id}/stats", id=player_id, discipline=discipline, from_year=from_year,
                         to_year=to_year)

    def schedule(self, player_id: str, discipline: Optional[str] = None, *, date: Optional[Day] = None,  # noqa: A002
                 last: Optional[int] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                 cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/schedule``: each event played, with its rest days, and recent workload in
        ``meta["summary"]``. ``last`` is the page size. Plan: Archive."""
        return self._get("/v1/players/{id}/schedule", id=player_id, discipline=discipline, date=date, last=last,
                         per_page=per_page, page=page, cursor=cursor)

    def rankings(self, player_id: str, discipline: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/players/{id}/rankings``: a player's world ranking over time, newest first. Plan:
        Archive."""
        return self._get("/v1/players/{id}/rankings", id=player_id, discipline=discipline)

    def head_to_head(self, player1: str, player2: str, *, partner1: Optional[str] = None,
                     partner2: Optional[str] = None, discipline: Optional[str] = None) -> R:
        """``GET /v1/h2h``: every meeting of two players, with the wins, games and points of each. For a
        doubles pair, name the partners in ``partner1`` and ``partner2``. Plan: Archive."""
        return self._get("/v1/h2h", player1=player1, player2=player2, partner1=partner1, partner2=partner2,
                         discipline=discipline)


class Rankings(_Resource[R]):
    """World rankings, number ones and ratings."""

    def list(self, discipline: str, date: Optional[Day] = None, *, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/rankings``: the world ranking, the latest or as it stood on a day. Plan: Archive."""
        return self._get("/v1/rankings", discipline=discipline, date=date, per_page=per_page, page=page,
                         cursor=cursor)

    def number_ones(self, discipline: Optional[str] = None, *, date: Optional[Day] = None,
                    player: Optional[str] = None) -> R:
        """``GET /v1/rankings/number-ones``: every reign at number one since October 2009, with its dates and
        weeks. Plan: Archive."""
        return self._get("/v1/rankings/number-ones", discipline=discipline, date=date, player=player)

    def ratings(self, discipline: Optional[str] = None, date: Optional[Day] = None, *, player: Optional[str] = None,
                active: Optional[bool] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/ratings``: the API's own rating as a table on any day, or one player's history with
        ``player``. Plan: Archive."""
        return self._get("/v1/ratings", discipline=discipline, date=date, player=player, active=active,
                         per_page=per_page, page=page, cursor=cursor)


class Countries(_Resource[R]):
    """Countries."""

    def list(self) -> R:
        """``GET /v1/countries``: every country, with its players and titles by discipline. Plan: Free."""
        return self._get("/v1/countries")

    def get(self, code: str) -> R:
        """``GET /v1/countries/{code}``: one country: most successful players, recent titles and the
        tournaments it hosted. Plan: Archive."""
        return self._get("/v1/countries/{code}", code=code)


class Venues(_Resource[R]):
    """Arenas and host cities."""

    def list(self, q: Optional[str] = None, *, country: Optional[str] = None, city: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/venues``: arenas by name, country or city, with their height above sea level. Plan:
        Archive."""
        return self._get("/v1/venues", q=q, country=country, city=city, per_page=per_page, page=page, cursor=cursor)

    def get(self, venue_id: str) -> R:  # noqa: A002
        """``GET /v1/venues/{id}``: one arena and every tournament it staged. Plan: Archive."""
        return self._get("/v1/venues/{id}", id=venue_id)

    def cities(self, q: Optional[str] = None, *, country: Optional[str] = None, per_page: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/locations``: host cities, most tournaments first. Plan: Archive."""
        return self._get("/v1/locations", q=q, country=country, per_page=per_page, page=page, cursor=cursor)


class Analysis(_Resource[R]):
    """Questions asked of the whole archive."""

    def seeds(self, discipline: Optional[str] = None, *, from_year: Optional[int] = None,
              to_year: Optional[int] = None) -> R:
        """``GET /v1/analysis/seeds``: how often each seed reaches the semi-final and final and wins the
        title. Plan: Archive."""
        return self._get("/v1/analysis/seeds", discipline=discipline, from_year=from_year, to_year=to_year)

    def deciders(self, by: Optional[str] = None, *, discipline: Optional[str] = None, from_year: Optional[int] = None,
                 to_year: Optional[int] = None) -> R:
        """``GET /v1/analysis/deciders``: how often matches go to a third game, by ``decade`` or ``year``.
        Plan: Archive."""
        return self._get("/v1/analysis/deciders", by=by, discipline=discipline, from_year=from_year, to_year=to_year)

    def records(self, type: str, discipline: Optional[str] = None, *, from_year: Optional[int] = None,  # noqa: A002
                to_year: Optional[int] = None, per_page: Optional[int] = None, limit: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/analysis/records``: ``most_titles``, ``most_finals``, ``longest_win_streak``,
        ``widest_margin`` or ``most_points``. Plan: Archive."""
        return self._get("/v1/analysis/records", type=type, discipline=discipline, from_year=from_year,
                         to_year=to_year, per_page=per_page, limit=limit, page=page, cursor=cursor)

    def upsets(self, by: Optional[str] = None, *, discipline: Optional[str] = None, from_year: Optional[int] = None,
               to_year: Optional[int] = None, per_page: Optional[int] = None, limit: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/analysis/upsets``: the least expected winners, by ``price`` or ``rating``. Plan: Odds."""
        return self._get("/v1/analysis/upsets", by=by, discipline=discipline, from_year=from_year, to_year=to_year,
                         per_page=per_page, limit=limit, page=page, cursor=cursor)


class Odds(_Resource[R]):
    """Prices held for past matches, and what they say."""

    def get(self, match_id: str) -> R:  # noqa: A002
        """``GET /v1/odds/{id}``: a match's opening and closing prices, bookmaker by bookmaker. Takes an
        ``mt_`` or ``ev_`` id. Plan: Odds."""
        return self._get("/v1/odds/{id}", id=match_id)

    def win_chance(self, player1: str, player2: str, *, partner1: Optional[str] = None,
                   partner2: Optional[str] = None, discipline: Optional[str] = None, date: Optional[Day] = None,
                   host: Optional[str] = None, games: Optional[str] = None) -> R:
        """``GET /v1/predict``: each side's chance from the API's own rating, on any date. Plan: Odds."""
        return self._get("/v1/predict", player1=player1, player2=player2, partner1=partner1, partner2=partner2,
                         discipline=discipline, date=date, host=host, games=games)

    def market(self, discipline: Optional[str] = None, *, from_year: Optional[int] = None,
               to_year: Optional[int] = None) -> R:
        """``GET /v1/analysis/market``: how often favourites won against what their closing prices expected.
        Plan: Odds."""
        return self._get("/v1/analysis/market", discipline=discipline, from_year=from_year, to_year=to_year)

    def backtest(self, strategy: str, *, discipline: Optional[str] = None, round: Optional[str] = None,  # noqa: A002
                 from_year: Optional[int] = None, to_year: Optional[int] = None, min_price: Optional[float] = None,
                 max_price: Optional[float] = None) -> R:
        """``GET /v1/backtest``: a simple rule run over every settled match with closing prices. Plan:
        Odds."""
        return self._get("/v1/backtest", strategy=strategy, discipline=discipline, round=round, from_year=from_year,
                         to_year=to_year, min_price=min_price, max_price=max_price)


class Database(_Resource[R]):
    """Search, and what changed."""

    def search(self, q: str, *, kind: Optional[str] = None, limit: Optional[int] = None) -> R:
        """``GET /v1/search``: players, pairs, tournaments, series, countries, venues and cities by name.
        Plan: Free."""
        return self._get("/v1/search", q=q, kind=kind, limit=limit)

    def changes(self, since: Union[str, datetime], *, type: Optional[str] = None, per_page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/changes``: everything added, corrected, merged or removed since a time, oldest first.
        Kept for 90 days. Plan: Archive."""
        return self._get("/v1/changes", since=since, type=type, per_page=per_page, cursor=cursor)


class Account(_Resource[R]):
    """Your key."""

    def usage(self) -> R:
        """``GET /v1/usage``: the plan, calls used and the limits. Not counted as a call. Plan: Free."""
        return self._get("/v1/usage")
