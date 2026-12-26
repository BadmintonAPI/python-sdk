"""One player: record, titles, form and rivals. Needs the Archive plan.

Run: BADMINTON_API_KEY=... python examples/player_profile.py "an se-young"
"""

import sys

from badmintonapi import APIError, Client

name = sys.argv[1] if len(sys.argv) > 1 else "an se-young"
with Client() as badminton:
    try:
        found = badminton.players.list(name)
        if not len(found):
            sys.exit(f"No player found for {name}")
        player = badminton.players.get(found[0]["id"])
        titles = badminton.players.titles(player["id"])
        form = badminton.players.form(player["id"], last=10)
        rivals = badminton.players.opponents(player["id"], limit=5)
    except APIError as e:
        sys.exit(str(e))
    print(f"{player['name']} ({player['country']}), {player['first_year']} to {player['last_year']}")
    print(f"{player['wins']} wins in {player['matches']} matches")
    print(f"{titles.meta['summary']['titles']} titles from {titles.meta['summary']['finals']} finals")
    print(f"Last ten: {''.join(m['result'] for m in form)}\n\nMet most often")
    for r in rivals:
        print(f"  {r['opponent']['name']:<26} {r['wins']} - {r['losses']}")
