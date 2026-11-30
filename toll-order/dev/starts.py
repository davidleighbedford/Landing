"""Builds the ready-made companies for starting in a later chapter: python3 dev/starts.py OUTDIR [regions]

For each home region the fair test bot plays from 1905 to 1945, the state is saved, then it plays on to 1975 and
is saved again. A run whose company is too small (it stalled early) is tried again on the next seed.
Files: OUTDIR/1945-<region>.json and OUTDIR/1975-<region>.json, loaded by startLaterGame() in p20.js.
"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
BOTS = open(os.path.join(HERE, 'bots.js')).read()
URL = os.environ.get('URL', 'http://127.0.0.1:8770/index.html')
SAVE = "() => JSON.stringify(BT.S, (k, v) => (k.startsWith('_') ? undefined : v))"
MINE = "() => ({ roads: BT.S.roads.filter((r) => !r.owner && (r.status === 'open' || r.status === 'works')).length, over: !!BT.S.over, year: yearOf(BT.S.m), worth: Math.round(myValue()), grade: ratingOf(null) })"


async def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    regions = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '0,1,2,3,4,5,6,7,8').split(',')]
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for reg in regions:
            done = False
            for seed in (1, 2, 3, 4, 5):
                pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
                await pg.goto(URL); await pg.wait_for_function('() => window.BT && BT.S')
                await pg.evaluate(BOTS)
                await pg.evaluate('([s, r]) => runBot("fair", s, 1, 480, { region: r })', [seed, reg])
                a = await pg.evaluate(MINE)
                if a['over'] or a['roads'] < 8: print(f'region {reg} seed {seed}: 1945 too small {a}', flush=True); await pg.close(); continue
                s45 = await pg.evaluate(SAVE)
                await pg.evaluate('([st, s, r]) => runBot("fair", s, 1, 360, { region: r, state: st })', [s45, seed, reg])
                c = await pg.evaluate(MINE)
                if c['over'] or c['roads'] < 20: print(f'region {reg} seed {seed}: 1975 too small {c}', flush=True); await pg.close(); continue
                s75 = await pg.evaluate(SAVE)
                open(os.path.join(out, f'1945-{reg}.json'), 'w').write(s45)
                open(os.path.join(out, f'1975-{reg}.json'), 'w').write(s75)
                print(f'region {reg} seed {seed}: 1945 {a}, 1975 {c}, sizes {len(s45) // 1024} kB and {len(s75) // 1024} kB, errors {errs[:2]}', flush=True)
                await pg.close(); done = True; break
            if not done: print(f'region {reg}: NO START BUILT', flush=True)
        await b.close()

asyncio.run(main())
