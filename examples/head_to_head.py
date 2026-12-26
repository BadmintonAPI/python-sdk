"""Two players and every time they met. Needs the Archive plan.

Run: BADMINTON_API_KEY=... python examples/head_to_head.py axelsen "chou tien-chen"
"""

import sys

from badmintonapi import APIError, Client


def find(badminton: Client, name: str) -> dict:
    return next(iter(badminton.players.list(name)), None) or sys.exit(f"No player found for {name}")


one, two = sys.argv[1:3] if len(sys.argv) > 2 else ("axelsen", "chou tien-chen")
with Client() as badminton:
    try:
        a, b = find(badminton, one), find(badminton, two)
        h = badminton.players.head_to_head(a["id"], b["id"])
    except APIError as e:
        sys.exit(str(e))
    print(f"{a['name']} {h['side1']['wins']} - {h['side2']['wins']} {b['name']} in {h['meetings']} meetings\n")
    for m in h.items(max=20):
        won = " / ".join(p["name"] for p in m[f"side{m['winner']}"]["players"]) if m["winner"] else "not known"
        games = " ".join(f"{x}-{y}" for x, y in m["games"] or [])
        print(f"{m['date'] or '':<10}  {m['tournament']['name']:<34} {m['round_code'] or '':<5} {won:<24} {games}")
