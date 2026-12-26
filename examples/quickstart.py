"""Yesterday's badminton results, tournament by tournament, and what comes next. Works on the free key.

Run: BADMINTON_API_KEY=... python examples/quickstart.py
"""

from datetime import date

from badmintonapi import Client

with Client() as badminton:
    by_tournament = {}
    for m in badminton.results.yesterday().items():
        by_tournament.setdefault(m["tournament"], []).append(m)
    for name, matches in by_tournament.items():
        print(name)
        for m in matches:
            games = " ".join(f"{a}-{b}" for a, b in m["games"])
            print(f"  {m['round'] or '':<14} {m['side1']['name']:>40} v {m['side2']['name']:<40} {games}")
    if not by_tournament:
        print("No matches were finished yesterday.")

    today = date.today()
    ahead = [e for year in (today.year, today.year + 1) for e in badminton.tournaments.calendar(year) if (e["start"] or "") > str(today)]
    print("\nComing up")
    for e in ahead[:5]:
        print(f"  {e['start']}  {e['name']}, {e['city'] or e['country'] or 'place not set'}")
