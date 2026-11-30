"""Bridge choices pay off: grow a fair company to the end of 1963, then branch it three ways (strengthen busy
roads and limit quiet ones; accept every risk; limit everything) with the same dice, and run each to 1995.
python3 dev/bridges.py --seeds 1,2,3,4,5,6"""
import argparse, asyncio, os
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
POLS = ['smart', 'risk', 'limit']
async def seed_run(b, url, seed, out):
    pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(url); await pg.wait_for_function('() => window.BT && BT.S')
    await pg.evaluate(open(os.path.join(HERE, 'bots.js')).read())
    snap = await pg.evaluate('([s]) => { runBot("fair", s, 1, 707, {}); return JSON.stringify(BT.S, (k, v) => (k.startsWith("_") ? undefined : v)); }', [seed])
    for pol in POLS:
        r = await pg.evaluate('([s, st, w]) => { const r = runBot("fair", s, 1, 384, { wt: w, state: st }); return { v: myValue() / costIdx(), lim: BT.S.roads.filter((x) => !x.owner && x.wtLim).length, risk: BT.S.roads.filter((x) => !x.owner && x.wtRisk).length, op: Math.round(r.opinion), over: r.over }; }', [seed, snap, pol])
        out[(seed, pol)] = r; print(seed, pol, {k: (round(v) if isinstance(v, float) else v) for k, v in r.items()}, errs[:1], flush=True)
    await pg.close()
async def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--url', default='http://127.0.0.1:8770/index.html'); ap.add_argument('--seeds', default='1,2,3,4,5,6')
    a = ap.parse_args(); out = {}; seeds = [int(s) for s in a.seeds.split(',')]
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        for k in range(0, len(seeds), 2): await asyncio.gather(*[seed_run(b, a.url, s, out) for s in seeds[k:k + 2]])
        await b.close()
    avg = {pol: sum(out[(s, pol)]['v'] for s in seeds) / len(seeds) for pol in POLS}
    wins = {pol: sum(1 for s in seeds if out[(s, 'smart')]['v'] > out[(s, pol)]['v']) for pol in ['risk', 'limit']}
    print('average worth in 1995, 1905 money:', {k: round(v / 1000) for k, v in avg.items()})
    print(f"smart ahead of accept-every-risk in {wins['risk']} of {len(seeds)} seeds; ahead of limit-everything in {wins['limit']} of {len(seeds)}")
    print('smart beats risk:', avg['smart'] > avg['risk'], '| smart well ahead of limit-all:', avg['smart'] > avg['limit'] * 1.05)
asyncio.run(main())
