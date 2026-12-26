"""A whole draw, round by round. Needs the Archive plan.

Run: BADMINTON_API_KEY=... python examples/draw.py all-england 2026 MS
"""

import sys

from badmintonapi import APIError, Client


def names(side: dict) -> str:
    seed = f" [{side['seed']}]" if side["seed"] else ""
    return " / ".join(p["name"] for p in side["players"]) + seed


series, year, discipline = sys.argv[1:4] if len(sys.argv) > 3 else ("all-england", "2026", "MS")
with Client() as badminton:
    try:
        found = badminton.tournaments.list(series, year=int(year))
        if not len(found):
            sys.exit(f"No tournament found for {series} {year}")
        draw = list(badminton.tournaments.draw(found[0]["id"], discipline).items())
    except APIError as e:
        sys.exit(str(e))
    print(found[0]["name"])
    shown = None
    for m in draw:
        if m["round"] != shown:
            shown = m["round"]
            print(f"\n{shown}")
        games = " ".join(f"{a}-{b}" for a, b in m["games"] or [])
        print(f"  {names(m['side1']):>36} v {names(m['side2']):<36} {games}")
