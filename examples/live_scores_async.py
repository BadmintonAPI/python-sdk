"""Matches in play, printed as their score changes. Needs the Live plan.

Run: BADMINTON_API_KEY=... python examples/live_scores_async.py
"""

import asyncio

from badmintonapi import AsyncClient


async def main() -> None:
    seen = {}
    async with AsyncClient() as badminton:
        while True:
            for m in await badminton.results.live():
                games = " ".join(f"{a}-{b}" for a, b in m["games"] or [])
                line = f"{m['tournament']}: {m['side1']['name']} v {m['side2']['name']}  {games}"
                if seen.get(m["id"]) != line:
                    seen[m["id"]] = line
                    print(line)
            await asyncio.sleep(15)


try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
