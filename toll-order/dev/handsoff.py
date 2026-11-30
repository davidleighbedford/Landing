"""Hands-off test: python3 dev/handsoff.py --seeds 1,2 --grow 55 --idle 15 [--policies tariff,frozen,programme]"""
import argparse, asyncio, json, os
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
BOTS = open(os.path.join(HERE, 'bots.js')).read(); HO = open(os.path.join(HERE, 'handsoff.js')).read()
async def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--url', default='http://127.0.0.1:8770/index.html')
    ap.add_argument('--seeds', default='1,2'); ap.add_argument('--grow', type=int, default=55); ap.add_argument('--idle', type=int, default=15); ap.add_argument('--policies', default='tariff,frozen')
    a = ap.parse_args(); res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        for seed in a.seeds.split(','):
            for pol in a.policies.split(','):
                pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
                await pg.goto(a.url); await pg.wait_for_function('() => window.BT && BT.S')
                await pg.evaluate(BOTS); await pg.evaluate(HO)
                r = await pg.evaluate('([s, g, i, p]) => runHandsOff(s, g, i, p)', [int(seed), a.grow, a.idle, pol])
                res[f'{pol} {seed}'] = r
                f, l = r[0], r[-1]
                print(f"seed {seed} {pol:9}: {f['year']} {f['roads']} roads, opinion {f['opinion']}, tolls {f['vr']} of time saved, real profit {f['realProfit']}"
                      f" -> {l['year']}: opinion {l['opinion']}, tolls {l['vr']}, min condition {l['minCond']}%, worn {l['worn']}, behind on kit {l['behind']}, real profit {l['realProfit']}, use of capacity {l.get('cap')}, jammed {l.get('jammed')} (fixable {l.get('fixable')}), max works {max(x.get('works', 0) for x in r)}, {l['rating']}{' COMMITTEE' if l['committee'] else ''}{' BUST' if l['over'] else ''} {errs[:2]}")
                await pg.close()
        await b.close()
    json.dump(res, open(os.path.join(HERE, 'handsoff-latest.json'), 'w'), indent=1)
asyncio.run(main())
