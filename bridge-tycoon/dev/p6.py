"""Phase 6 checks: reports and the Stock Exchange.

  python3 dev/p6.py reports   reader bots at each report level (does spending more give better advice?)
  python3 dev/p6.py stock     the fair bot floating 25%, 49% and 60%, fighting or accepting bids
  python3 dev/p6.py stock2    the aggressive bot with and without a float; a gouger floating 60%

Serve the game first: python3 -m http.server 8770 (from the built folder).
"""
import asyncio, json, os, statistics, sys, time
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
BOTS = open(os.path.join(HERE, 'bots.js')).read()
URL = os.environ.get('URL', 'http://127.0.0.1:8770/index.html')


async def run(b, job):
    s, seed, diff, months, opts = job
    pg = await b.new_page(viewport={'width': 844, 'height': 390})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(URL); await pg.wait_for_function('() => window.BT && BT.S')
    await pg.evaluate(BOTS)
    t0 = time.time()
    r = await pg.evaluate('([s, seed, d, m, o]) => runBot(s, seed, d, m, o)', [s, seed, diff, months, opts])
    r['secs'] = round(time.time() - t0); r['errors'] = errs[:3]; r['opts'] = opts
    await pg.close(); return r


async def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'reports'
    seeds = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '1,2,3,4,5,6').split(',')]
    years = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    if mode == 'reports':
        jobs = [('reader', sd, 1, years * 12, {'report': lv}) for lv in (0, 1, 2) for sd in seeds]
    elif mode == 'stock2':   # does floating help a company short of money, and do weak companies get bid for?
        jobs = [(s, sd, 1, years * 12, o) for s, o in (('aggressive', {}), ('aggressive', {'float': 0.49, 'floatYear': 1910}), ('gouger', {'float': 0.6, 'floatYear': 1910, 'bid': 'fight'})) for sd in seeds]
    else:
        jobs = [('fair', sd, 1, years * 12, {'float': f, 'floatYear': fy, 'bid': bid}) for f, fy, bid in ((0.49, 0, 'fight'), (0.25, 1925, 'fight'), (0.49, 1925, 'fight'), (0.6, 1925, 'fight'), (0.6, 1925, 'accept')) for sd in seeds]
        jobs += [('fair', sd, 1, years * 12, {}) for sd in seeds]
    out = []
    async with async_playwright() as p:
        bs = [await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']) for _ in range(3)]
        q = list(jobs)
        async def worker(b):
            while q:
                j = q.pop(0); r = await run(b, j); out.append(r)
                print(j[0], j[1], json.dumps(j[4]), 'value', round(r['myValue']), 'roads', r['myRoads'], 'over', r['over'], 'listed', r.get('listed'), 'bids', r.get('bids'), 'err', r['errors'], flush=True)
        await asyncio.gather(*[worker(b) for b in bs])
        for b in bs: await b.close()
    json.dump(out, open(os.path.join(HERE, f'p6-{mode}-latest.json'), 'w'), indent=1)
    groups = {}
    for r in out: groups.setdefault(json.dumps(r['opts'], sort_keys=True), []).append(r)
    print('\n| Setting | Mean value £k | Median £k | Roads | Bust or taken over | Report spend £k | Opinion |')
    print('|---|---|---|---|---|---|---|')
    for k, rs in groups.items():
        v = [r['myValue'] / 1000 for r in rs]
        print(f"| {k} | {statistics.mean(v):.0f} | {statistics.median(v):.0f} | {statistics.mean([r['myRoads'] for r in rs]):.1f} | {sum(r['over'] for r in rs)}/{len(rs)} | {statistics.mean([r.get('reportSpend', 0) for r in rs]) / 1000:.0f} | {statistics.mean([r['opinion'] for r in rs]):.0f} |")

asyncio.run(main())
