"""Bridge choices, road by road: at the 1964 rise, the expected cost over 25 years of each choice on every
road at risk, in the game's own numbers. Passes when strengthening is cheapest on at least 80% of roads
carrying over 600 lorries a day and accepting the risk is never cheapest there. python3 dev/bridgeroads.py"""
import asyncio, os
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        rows = []
        for seed in [1, 2, 3]:
            pg = await b.new_page(); await pg.goto('http://127.0.0.1:8770/index.html'); await pg.wait_for_function('() => window.BT && BT.S')
            await pg.evaluate(open(os.path.join(HERE, 'bots.js')).read()); await pg.evaluate(open(os.path.join(HERE, 'bridgeroads.js')).read())
            rows += await pg.evaluate('([s]) => runBridgeRoads(s)', [seed]); await pg.close()
        await b.close()
    busy = [r for r in rows if r['lorries'] > 600]
    s = sum(1 for r in busy if r['best'] == 'strengthen'); rk = sum(1 for r in busy if r['best'] == 'risk')
    for r in rows: print(f"{r['road']}: {r['lorries']} lorries/day, strengthen {r['strengthen']:,}, weight limit {r['limit']:,}, accept risk {r['risk']:,} -> {r['best']}")
    print(f"{len(rows)} roads at risk; busy roads: strengthen cheapest on {s} of {len(busy)}, risk cheapest on {rk}. Risk costs {sum(r['risk'] for r in rows) / max(1, sum(r['strengthen'] for r in rows)):.1f} times strengthening overall.")
    print('PASS' if busy and s >= 0.8 * len(busy) and rk == 0 else 'FAIL')
asyncio.run(main())
