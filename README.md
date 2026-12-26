# Badminton API: Python client

The official Python client for the [Badminton API](https://badmintonapi.com): badminton results with game scores, live scores, tournament draws back to the first All England of 1899, player careers, head to head, world rankings and point by point, in singles, doubles and mixed.

[Website](https://badmintonapi.com) · [Documentation](https://badmintonapi.com/documentation) · [Get a free key](https://badmintonapi.com/login) · [Plans](https://badmintonapi.com/pricing) · [Support](https://badmintonapi.com/support)

```python
from badmintonapi import Client

badminton = Client("your key")

for match in badminton.results.yesterday().items():
    games = " ".join(f"{a}-{b}" for a, b in match["games"])
    print(match["tournament"], match["round"], match["side1"]["name"], "v", match["side2"]["name"], games)
```

That runs on the free key. On a day after no play the list is empty.

## Contents

- [What the data covers](#what-the-data-covers)
- [Install](#install)
- [Quick start](#quick-start)
- [What the free key opens](#what-the-free-key-opens)
- [Recipes](#recipes): [find an id](#find-an-id) · [the calendar](#the-calendar) · [a tournament draw](#a-tournament-draw) · [a player's career](#a-players-career) · [head to head](#head-to-head) · [world rankings](#world-rankings) · [roll of honour](#roll-of-honour) · [team events](#team-events) · [live scores](#live-scores) · [point by point](#point-by-point) · [records](#records-and-seeds) · [odds](#odds) · [keep a copy current](#keep-a-copy-current) · [pandas](#results-into-pandas)
- [Every endpoint](#every-endpoint)
- [Paging](#paging)
- [Async](#async)
- [Errors](#errors)
- [Limits and retries](#limits-and-retries)
- [Settings](#settings)
- [Questions](#questions)

## What the data covers

| | |
|---|---|
| **Draws** | More than 133,000 matches from over 1,100 tournaments, 1899 to now |
| **Results** | More than 65,000 World Tour results since 2009, with every game score |
| **Tournaments** | The Olympics, World Championships, All England, World Tour, Thomas, Uber and Sudirman Cups, with junior and para championships |
| **Players** | Profiles, titles, partners, rivals, form and workload, for players from more than 170 countries |
| **Rankings** | World number ones and weekly lists since October 2009, and the top 500 since September 2026 |
| **Points** | Every rally with the score after it, who won it and who served, for recent matches |
| **Now** | Live scores, and fixtures a day or two ahead |
| **Prices** | Opening and closing odds for more than 46,000 matches since 2012 |

Old draws are not all complete. Each says whether it is `full`, `partial` or `final_only`, and the [coverage page](https://badmintonapi.com/coverage) counts them.

## Install

```bash
pip install git+https://github.com/BadmintonAPI/python-sdk
```

Python 3.9 or newer. The only dependency is [httpx](https://www.python-httpx.org).

## Quick start

1. Get a [free key](https://badmintonapi.com/login). No card is needed.
2. Set it as `BADMINTON_API_KEY`, or pass it to `Client("your key")`.
3. Ask for something:

```python
from badmintonapi import Client

with Client() as badminton:
    for event in badminton.tournaments.calendar(2026, level="senior").items():
        print(event["start"], event["name"], event["city"], event["status"])
```

An answer behaves like the data inside it, and also tells you about the call:

```python
usage = badminton.account.usage()
usage["plan"]                               # "Free key"
usage.data                                  # the plain dict
usage.meta                                  # paging, and notes on the answer
usage.rate_limit.quota_remaining            # calls left
```

There are more ready-to-run scripts in [`examples/`](examples).

## What the free key opens

The calls marked **Free** in [the table below](#every-endpoint), at 50 calls a day and 10 a minute: yesterday's results, the season calendar, every series and country, and search.

A call your plan does not reach raises `UpgradeRequiredError`, and `plan_needed` names the plan that opens it.

## Recipes

### Find an id

```python
for found in badminton.database.search("axelsen"):
    print(found["kind"], found["id"], found["name"])           # player pl_9k1rzjad Viktor Axelsen

badminton.database.search("all england 2026", kind="tournament")
```

### The calendar

```python
for event in badminton.tournaments.calendar(2026):
    if event["status"] == "upcoming":
        print(event["start"], event["end"], event["name"], event["city"], event["country"], event["prize_money"])

badminton.results.fixtures(country="DEN")                       # who from Denmark plays next
```

### A tournament draw

```python
def names(side):
    return " / ".join(p["name"] for p in side["players"])

for m in badminton.tournaments.draw("tr_0574err6", "MS").items():
    games = " ".join(f"{a}-{b}" for a, b in m["games"])
    print(m["round_code"], names(m["side1"]), "v", names(m["side2"]), games)
```

`next_match_id` on each match is the one its winner went on to.

### A player's career

```python
player = badminton.players.get("pl_9k1rzjad")
print(player["name"], player["matches"], "matches,", player["wins"], "won, best ranking", player["career_high"]["rank"])

for final in badminton.players.titles("pl_9k1rzjad").items(max=10):
    print(final["tournament"]["name"], final["result"])

stats = badminton.players.stats("pl_9k1rzjad", "MS", from_year=2015, to_year=2024)
print(stats["win_rate"], stats["deciding_games"], stats["after_losing_first_game"])

form = badminton.players.form("pl_9k1rzjad", last=10)
print(form.meta["summary"], "".join(m["result"] for m in form))
```

### Head to head

```python
h = badminton.players.head_to_head("pl_9k1rzjad", "pl_v5mtd5e0")
print(h["side1"]["wins"], "to", h["side2"]["wins"], "in", h["meetings"], "meetings")
for m in h.items(max=5):
    print(m["date"], m["tournament"]["name"], m["round_code"], m["games"])
```

### World rankings

```python
for row in badminton.rankings.list("WS", per_page=10):
    print(row["rank"], row["name"], row["points"])

badminton.rankings.list("MS", "2017-09-28")                     # as it stood that day

for reign in badminton.rankings.number_ones("MS"):
    print(reign["players"][0]["name"], reign["start"], reign["weeks"], "weeks")
```

`badminton.rankings.ratings("MS")` is the API's own rating, worked out from every senior result.

### Roll of honour

```python
roll = badminton.tournaments.champions("all-england", "MS")
for year in roll:
    print(year["year"], [p["name"] for p in year["champions"].get("MS", [])])
print([(x["player"]["name"], x["titles"]) for x in roll.meta["most_titles"]])
```

### Team events

```python
cup = badminton.tournaments.list("thomas-cup")[0]
for tie in badminton.tournaments.ties(cup["id"]).items():
    print(tie["stage"], tie["team1"]["name"], tie["score"], tie["team2"]["name"])
```

### Live scores

```python
live = badminton.results.live()
for m in live:
    print(m["tournament"], m["side1"]["name"], m["games"], m["side2"]["name"])
print(live.meta["seconds_behind"], "seconds old")
```

### Point by point

```python
match = badminton.results.points("ev_02v8txgg")
for game in match["games"]:
    print("game", game["game"], game["score"], game["rallies"], "rallies")
for side in ("side1", "side2"):
    figures = match["totals"][side]
    print(match["event"][side]["name"], figures["won_on_serve"], "of", figures["served"], "won on serve, longest run", figures["longest_run"])
```

### Records and seeds

```python
for row in badminton.analysis.records("most_titles", "MS", limit=10):
    print(row["player"]["name"], row["count"], row["first_year"], row["last_year"])

for row in badminton.analysis.seeds("MS", from_year=2020)["by_seed"]:
    print("seed", row["seed"], row["reached_final"], row["won_title"])
```

### Odds

```python
prices = badminton.odds.get("mt_c4s670v5")
print(prices["summary"]["open"], prices["summary"]["close"], prices["summary"]["chance"])
for b in prices["bookmakers"]:
    print(b["bookmaker"], b["open"], b["close"])

for band in badminton.odds.market("MS")["favourite_by_price"]:
    print(band["price_from"], band["price_to"], "expected", band["expected"], "won", band["won"])
```

### Keep a copy current

```python
changes = badminton.database.changes("2026-12-24T06:00:00Z")
for change in changes.items():
    print(change["changed_at"], change["type"], change["id"], change["action"])
since = changes.meta["next_since"]                              # ask again from here
```

### Results into pandas

```python
import pandas as pd

df = pd.json_normalize(list(badminton.matches.list(series="all-england", discipline="MS").items()))
df.groupby("tournament.year").size()
```

## Every endpoint

The 45 endpoints here each link to their own page in the documentation, with every parameter. The last column is the smallest plan that opens a call: each plan includes the ones before it, from Free to Archive, Odds and Live.

### Results, fixtures and live scores

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `results.yesterday()` | [`GET /v1/results/yesterday`](https://badmintonapi.com/documentation/results-yesterday) | Every match finished yesterday, in UTC, with its game scores | Free |
| `results.list()` | [`GET /v1/results`](https://badmintonapi.com/documentation/results) | Matches finished on a day | Free |
| `results.get()` | [`GET /v1/events/{id}`](https://badmintonapi.com/documentation/event) | One result or fixture | Free |
| `results.fixtures()` | [`GET /v1/fixtures`](https://badmintonapi.com/documentation/fixtures) | Matches scheduled next and those under way, soonest first | Archive |
| `results.live()` | [`GET /v1/live`](https://badmintonapi.com/documentation/live) | Matches being played now, with the score so far | Live |
| `results.points()` | [`GET /v1/events/{id}/points`](https://badmintonapi.com/documentation/event-points) | Every rally of a match: the score after it, who won it and who served | Archive |

### Tournaments and draws

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `tournaments.calendar()` | [`GET /v1/calendar`](https://badmintonapi.com/documentation/calendar) | A year's tournaments in date order, with city, venue, tier and prize money | Free |
| `tournaments.list()` | [`GET /v1/tournaments`](https://badmintonapi.com/documentation/tournaments) | Tournament editions, newest first, with how complete each draw is | Archive |
| `tournaments.get()` | [`GET /v1/tournaments/{id}`](https://badmintonapi.com/documentation/tournament) | One edition: its dates, venue, rounds and podium | Archive |
| `tournaments.draw()` | [`GET /v1/tournaments/{id}/draw`](https://badmintonapi.com/documentation/draw) | A whole draw with seeds and scores, and the match each winner goes on to | Archive |
| `tournaments.ties()` | [`GET /v1/tournaments/{id}/ties`](https://badmintonapi.com/documentation/ties) | The ties of a team event such as the Thomas Cup, with the matches inside each | Archive |
| `tournaments.series()` | [`GET /v1/series`](https://badmintonapi.com/documentation/series) | Every tournament series, with its first and latest years | Free |
| `tournaments.champions()` | [`GET /v1/series/{slug}/champions`](https://badmintonapi.com/documentation/series-champions) | A series' champions and runners-up, year by year | Archive |

### Draw matches

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `matches.list()` | [`GET /v1/matches`](https://badmintonapi.com/documentation/matches) | Draw matches by player, tournament, series, year, round or dates | Archive |
| `matches.get()` | [`GET /v1/matches/{id}`](https://badmintonapi.com/documentation/match) | One draw match, with its day and start time where known | Archive |

### Players

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `players.list()` | [`GET /v1/players`](https://badmintonapi.com/documentation/players) | Players by name, country or gender, most matches first | Archive |
| `players.get()` | [`GET /v1/players/{id}`](https://badmintonapi.com/documentation/player) | One player: record by discipline, best world ranking, birth date, hand and height | Archive |
| `players.matches()` | [`GET /v1/players/{id}/matches`](https://badmintonapi.com/documentation/player-matches) | A player's draw matches, newest first | Archive |
| `players.partners()` | [`GET /v1/players/{id}/partners`](https://badmintonapi.com/documentation/player-partners) | A player's doubles partners, with wins and titles as a pair | Archive |
| `players.opponents()` | [`GET /v1/players/{id}/opponents`](https://badmintonapi.com/documentation/player-opponents) | The players met most often, with the record against each | Archive |
| `players.titles()` | [`GET /v1/players/{id}/titles`](https://badmintonapi.com/documentation/player-titles) | Every final a player reached, won or lost, newest first | Archive |
| `players.form()` | [`GET /v1/players/{id}/form`](https://badmintonapi.com/documentation/player-form) | A player's latest results, with the record and run in `meta["summary"]` | Archive |
| `players.stats()` | [`GET /v1/players/{id}/stats`](https://badmintonapi.com/documentation/player-stats) | Games and points won, deciding games, extended games and comebacks | Archive |
| `players.schedule()` | [`GET /v1/players/{id}/schedule`](https://badmintonapi.com/documentation/player-schedule) | Each event played, with its rest days, and recent workload in `meta["summary"]` | Archive |
| `players.rankings()` | [`GET /v1/players/{id}/rankings`](https://badmintonapi.com/documentation/player-rankings) | A player's world ranking over time, newest first | Archive |
| `players.head_to_head()` | [`GET /v1/h2h`](https://badmintonapi.com/documentation/head-to-head) | Every meeting of two players, with the wins, games and points of each | Archive |

### Rankings and ratings

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `rankings.list()` | [`GET /v1/rankings`](https://badmintonapi.com/documentation/rankings) | The world ranking, the latest or as it stood on a day | Archive |
| `rankings.number_ones()` | [`GET /v1/rankings/number-ones`](https://badmintonapi.com/documentation/number-ones) | Every reign at number one since October 2009, with its dates and weeks | Archive |
| `rankings.ratings()` | [`GET /v1/ratings`](https://badmintonapi.com/documentation/ratings) | The API's own rating as a table on any day, or one player's history with `player` | Archive |

### Countries

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `countries.list()` | [`GET /v1/countries`](https://badmintonapi.com/documentation/countries) | Every country, with its players and titles by discipline | Free |
| `countries.get()` | [`GET /v1/countries/{code}`](https://badmintonapi.com/documentation/country) | One country: most successful players, recent titles and the tournaments it hosted | Archive |

### Venues

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `venues.list()` | [`GET /v1/venues`](https://badmintonapi.com/documentation/venues) | Arenas by name, country or city, with their height above sea level | Archive |
| `venues.get()` | [`GET /v1/venues/{id}`](https://badmintonapi.com/documentation/venue) | One arena and every tournament it staged | Archive |
| `venues.cities()` | [`GET /v1/locations`](https://badmintonapi.com/documentation/locations) | Host cities, most tournaments first | Archive |

### Analysis

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `analysis.seeds()` | [`GET /v1/analysis/seeds`](https://badmintonapi.com/documentation/seeds) | How often each seed reaches the semi-final and final and wins the title | Archive |
| `analysis.deciders()` | [`GET /v1/analysis/deciders`](https://badmintonapi.com/documentation/deciders) | How often matches go to a third game, by `decade` or `year` | Archive |
| `analysis.records()` | [`GET /v1/analysis/records`](https://badmintonapi.com/documentation/records) | `most_titles`, `most_finals`, `longest_win_streak`, `widest_margin` or `most_points` | Archive |
| `analysis.upsets()` | [`GET /v1/analysis/upsets`](https://badmintonapi.com/documentation/upsets) | The least expected winners, by `price` or `rating` | Odds |

### Odds

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `odds.get()` | [`GET /v1/odds/{id}`](https://badmintonapi.com/documentation/odds) | A match's opening and closing prices, bookmaker by bookmaker | Odds |
| `odds.win_chance()` | [`GET /v1/predict`](https://badmintonapi.com/documentation/predict) | Each side's chance from the API's own rating, on any date | Odds |
| `odds.market()` | [`GET /v1/analysis/market`](https://badmintonapi.com/documentation/market) | How often favourites won against what their closing prices expected | Odds |
| `odds.backtest()` | [`GET /v1/backtest`](https://badmintonapi.com/documentation/backtest) | A simple rule run over every settled match with closing prices | Odds |

### Search and changes

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `database.search()` | [`GET /v1/search`](https://badmintonapi.com/documentation/search) | Players, pairs, tournaments, series, countries, venues and cities by name | Free |
| `database.changes()` | [`GET /v1/changes`](https://badmintonapi.com/documentation/changes) | Everything added, corrected, merged or removed since a time, oldest first | Archive |

### Your key

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `account.usage()` | [`GET /v1/usage`](https://badmintonapi.com/documentation/usage) | The plan, calls used and the limits | Free |

## Paging

Long lists come up to 50 rows a page. `items()` walks all of them, fetching as it goes:

```python
for m in badminton.players.matches("pl_9k1rzjad").items():          # every match
    ...
for m in badminton.players.matches("pl_9k1rzjad").items(max=100):  # the last 100
    ...
for page in badminton.rankings.list("MS").pages():
    print(page.meta["page"], "of", page.meta["total_pages"])
```

Each page is one call. To read only the page you asked for, loop over the answer itself: `for m in badminton.players.form("pl_9k1rzjad", last=5)`.

## Async

`AsyncClient` has the same resources and calls:

```python
import asyncio
from badmintonapi import AsyncClient

async def main():
    async with AsyncClient() as badminton:
        a, b = await asyncio.gather(badminton.players.get("pl_9k1rzjad"), badminton.players.get("pl_v5mtd5e0"))
        print(a["name"], b["name"])
        page = await badminton.results.yesterday()
        async for m in page.items():
            print(m["side1"]["name"], m["games"], m["side2"]["name"])

asyncio.run(main())
```

## Errors

Every error extends `BadmintonAPIError`. Those the API sends also carry `status`, `code` and `docs`, a link that explains it.

| Exception | When |
|---|---|
| `AuthenticationError` | No key, or one the API does not know |
| `UpgradeRequiredError` | The endpoint or the date is on a bigger plan, which `plan_needed` names |
| `NotFoundError` | Nothing has that id |
| `ValidationError` | A parameter is missing, malformed or unknown; the message names it |
| `RateLimitError` | Too many calls this minute, and the retries ran out |
| `QuotaExceededError` | The day's calls are spent. They start again at 00:00 UTC |
| `ServerError` | Something went wrong on the API's side |
| `ConnectionError` | No answer came back |

```python
from badmintonapi import NotFoundError, UpgradeRequiredError

try:
    match = badminton.matches.get("mt_c4s670v5")
except NotFoundError:
    print("No such match")
except UpgradeRequiredError as e:
    print(e, e.plan_needed)
```

The API's own list is on the [errors page](https://badmintonapi.com/documentation/errors).

## Limits and retries

- Over the minute's limit, the client waits as long as the API asks, then tries again.
- Server errors and lost connections are tried twice more, with a growing wait.
- A spent quota, a bad request or a missing plan is raised at once.
- `badminton.last_rate_limit` holds the limits from the last answer, and `badminton.account.usage()` reads them in full without counting as a call.

The limits for each plan are on the [plans page](https://badmintonapi.com/pricing).

## Settings

```python
Client(
    api_key=None,          # or BADMINTON_API_KEY
    timeout=30.0,          # seconds for one call
    max_retries=2,
    max_retry_delay=60.0,  # a longer wait is raised instead
    http_client=None,      # your own httpx.Client, for a proxy
)
```

Any path can also be asked for directly: `badminton.get("/v1/players/{id}/titles", {"id": "pl_9k1rzjad"})`.

## Questions

**Is there a free badminton API?** Yes. A [free key](https://badmintonapi.com/login) reads yesterday's results with game scores, the season calendar, the list of series and countries, and search, with no card.

**Does it have live badminton scores?** Yes, on the Live plan, through `badminton.results.live()`.

**Does it cover the BWF World Tour?** Yes, with results since 2009, draws, seeds and the calendar with prize money. This is an independent API, not one from the Badminton World Federation.

**Does it cover doubles?** Yes. Pass `discipline="MD"`, `"WD"` or `"XD"`. A side then has two players.

**How far back do results go?** Draws start with the All England of 1899. World rankings start in October 2009.

**Can an AI assistant use it?** Yes. The API has its own [MCP server](https://badmintonapi.com/mcp) for Claude and other assistants.

**Something is wrong or missing.** For the data or your account, use the [support page](https://badmintonapi.com/support). For this client, open an [issue](https://github.com/BadmintonAPI/python-sdk/issues).

## Licence

The code is MIT licensed, see [LICENSE](LICENSE). The data is under the [API's terms](https://badmintonapi.com/terms).
