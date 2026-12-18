"""Bridge Tycoon market-health check.

Runs the test bots in headless Chrome and prints the market-health table for ROADMAP.md.

  python3 dev/bots.py --url http://localhost:8770/index.html --strategies none,cautious,aggressive,fair,gouger --seeds 1,2,3 --years 30

Needs Playwright for Python and a Chrome or Chromium binary (set CHROME=/path/to/chrome).
Serve the game folder first, for example: python3 -m http.server 8770
"""
import argparse, asyncio, json, os, statistics, sys, time
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
BOTS = open(os.path.join(HERE, 'bots.js')).read()
PRICING, NETWORKS = 'saving', True   # set from the command line


async def run_one(browser, url, strat, seed, diff, months, region):
    page = await browser.new_page(viewport={'width': 844, 'height': 390})
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    await page.goto(url)
    await page.wait_for_function('() => window.BT && BT.S')
    await page.evaluate(BOTS)
    t0 = time.time()
    res = await page.evaluate('([s, seed, d, m, r, pr, nw]) => runBot(s, seed, d, m, { region: r, pricing: pr, networks: nw })', [strat, seed, diff, months, region, PRICING, NETWORKS])
    res['secs'] = round(time.time() - t0)
    res['errors'] = errs[:3]
    await page.close()
    return res


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--url', default='http://localhost:8770/index.html')
    ap.add_argument('--strategies', default='none,cautious,aggressive,fair,gouger')
    ap.add_argument('--seeds', default='1,2,3')
    ap.add_argument('--years', type=int, default=30)
    ap.add_argument('--diff', type=int, default=1)
    ap.add_argument('--region', type=int, default=0)
    ap.add_argument('--parallel', type=int, default=2)
    ap.add_argument('--pricing', default='saving')   # saving (the game), savingKm or road (the old rule)
    ap.add_argument('--networks', type=int, default=1)   # 0: test bots and rivals build only town-to-town roads, as before 6.2
    ap.add_argument('--out', default=os.path.join(HERE, 'health-latest.json'))
    a = ap.parse_args()
    global PRICING, NETWORKS
    PRICING, NETWORKS = a.pricing, bool(a.networks)
    jobs = [(s, int(x)) for s in a.strategies.split(',') for x in a.seeds.split(',')]
    chrome = os.environ.get('CHROME', '/usr/bin/google-chrome')
    results = []
    async with async_playwright() as p:
        browsers = [await p.chromium.launch(executable_path=chrome, args=['--no-sandbox']) for _ in range(a.parallel)]
        queue = list(jobs)

        async def worker(b):
            while queue:
                s, seed = queue.pop(0)
                r = await run_one(b, a.url, s, seed, a.diff, a.years * 12, a.region)
                results.append(r)
                print(f"done {s} seed {seed} in {r['secs']}s", file=sys.stderr, flush=True)
        await asyncio.gather(*[worker(b) for b in browsers])
        for b in browsers:
            await b.close()
    results.sort(key=lambda r: (jobs.index((r['strategy'], r['seed']))))
    json.dump(results, open(a.out, 'w'), indent=1)
    print(table(results, a))
    print(nettable(results, a))


def nettable(R, a):
    out = ['', f"Networks: pricing {a.pricing}, network building {'on' if a.networks else 'off'}", '',
           '| Bot | Seed | Your branches | Towns your roads call at | Your bypasses | Junctions on your roads | Rival branches | Towns rivals call at | Rival bypasses | Toll journeys over 2+ roads |', '|---|---|---|---|---|---|---|---|---|---|']
    for r in R:
        n = r.get('net') or {}
        out.append(f"| {r['strategy']} | {r['seed']} | {n.get('branches', 0)} | {n.get('calls', 0)} | {n.get('bypasses', 0)} | {n.get('myJunctions', 0)} | {n.get('rivalBranches', 0)} | {n.get('rivalCalls', 0)} | {n.get('rivalBypasses', 0)} | {round(100 * n.get('multiShare', 0))}% |")
    return '\n'.join(out)


# version 6.3: money and towns
ROCE_LO, ROCE_HI, IR_HI = 0.02, 0.15, 3.0
def money_checks(R):
    chk = []
    fair = [r for r in R if r['strategy'] == 'fair' and r.get('money') and not r['over']]
    if fair:
        bad, worst_lo, worst_hi = [], 9, -9
        for r in fair:
            for dec, d in r['money'].items():
                if int(dec) < 1950 or d['n'] < 8 or d['roce'] is None: continue
                worst_lo, worst_hi = min(worst_lo, d['roce']), max(worst_hi, d['roce'])
                if not (ROCE_LO <= d['roce'] <= ROCE_HI): bad.append(f"seed {r['seed']} {dec}s {d['roce']*100:.1f}%")
        if worst_hi > -9:
            chk.append((f'Fair bot: return on capital at today\'s prices, after tax, {ROCE_LO*100:.0f}% to {ROCE_HI*100:.0f}% in every decade from 1950', not bad, f"{worst_lo*100:.1f}% to {worst_hi*100:.1f}%" + (f" (misses: {', '.join(bad[:4])})" if bad else '')))
        irs = [(r['seed'], dec, d['ir']) for r in fair for dec, d in r['money'].items() if d['ir'] and d['n'] >= 8]
        if irs:
            mx = max(irs, key=lambda x: x[2])
            chk.append((f'Fair bot: income no more than {IR_HI:.0f} times running costs and interest (decade average)', mx[2] <= IR_HI, f"highest {mx[2]:.2f} (seed {mx[0]}, {mx[1]}s)"))
        pts = [(r['seed'], r['money'].get('1960', {}).get('pt'), r['money'].get(max(r['money'], key=int), {}).get('pt'), max(r['money'], key=int)) for r in fair]
        pts = [x for x in pts if x[1] and x[2] and int(x[3]) >= 2000]
        if pts:
            chk.append(('Fair bot: yearly profit after tax, in basic 30 km roads, 1960s against the last decade (report)', True, ', '.join(f"{p1:.0f} to {p2:.0f}" for _, p1, p2, _ in pts)))
        tx = [r['taxShare'] for r in fair if r.get('taxShare')]
        if tx: chk.append(('Fair bot: share of profit paid in tax (report)', True, ', '.join(f"{t*100:.0f}%" for t in tx)))
    tw = [r for r in R if r.get('towns')]
    if tw:
        dev = max(abs(r['towns']['tot'] / r['towns']['table'] - 1) for r in tw)
        chk.append(('Towns together within 5% of the census table', dev <= 0.05, f"worst {dev*100:.1f}%"))
        lon = [(d.get('london'), d.get('londonMin')) for r in tw if r.get('money') for k, d in r['money'].items() if int(k) >= 1940 and d.get('london')]
        if lon:
            hi, lo = max(x[0] for x in lon), min(x[1] for x in lon)
            chk.append(('London between 6.5m and 10.5m from 1940', lo >= 6500 and hi <= 10500, f"{lo/1000:.1f}m to {hi/1000:.1f}m"))
        mb = max(r['towns']['maxBoost'] for r in tw)
        chk.append(('Well-served towns no more than about 60% bigger than with no toll roads', mb <= 1.6, f"largest {mb:.2f}×"))
        late = [r['towns']['lift'] for r in tw if r['year'] >= 2000]
        if late: chk.append(('Roads lift national output by 3% to 20% by 2000 on', all(1.03 <= x <= 1.2 for x in late), f"{(min(late)-1)*100:.0f}% to {(max(late)-1)*100:.0f}%"))
    fails = sum(r.get('failures', 0) for r in R if r['strategy'] in ('fair', 'cautious'))
    chk.append(('No bridge failures for companies that keep up their structures (fair, cautious)', fails == 0, f"{fails}"))
    return chk

def table(R, a):
    out = [f"Market health, {a.years} years from 1905, {['Easy', 'Normal', 'Hard'][a.diff]}, seeds {a.seeds}", '']
    out.append('| Bot | Seed | Your roads / all | Your traffic | Worth vs top rival | Rivals alive | Busts (rescues) | Years >70% | Price level | Opinion | Govt | Notes |')
    out.append('|---|---|---|---|---|---|---|---|---|---|---|---|')
    for r in R:
        y70 = ', '.join(f"{k} {v}" for k, v in r['yearsOver70'].items()) or 'none'
        notes = []
        if r['over']: notes.append('bust')
        if r['champion']: notes.append('champion')
        if r['committees']: notes.append('committees: ' + ', '.join(f"{c['k']} {c['y']}" for c in r['committees']))
        if r['capped']: notes.append('tolls capped')
        if r['nationalised']: notes.append('nationalised: ' + ', '.join(f"{n['k']} (opinion {n['rep']})" for n in r['nationalised']))
        if r.get('rating'): notes.append('rating ' + r['rating'] + (f" (low {r['ratingLow']})" if r.get('ratingLow') else ''))
        if r.get('divests'): notes.append(f"ordered to sell roads {r['divests']}×")
        if r.get('relief'): notes.append(f"{r['relief']} jammed roads upgraded")
        if r['errors']: notes.append('ERRORS ' + '; '.join(r['errors']))
        ratio = f"{r['ratio']:.1f}×" if r['ratio'] is not None else '–'
        price = f"{r['priceAvg']:.2f} ({r['priceMin']:.2f}–{r['priceMax']:.2f})" if r['priceAvg'] else '–'
        mood = ['Calm', 'Watchful', 'Wary', 'Hostile'][r['level']]
        out.append(f"| {r['strategy']} | {r['seed']} | {r['myRoads']}/{r['allRoads']} | {round(r['myShare'] * 100)}% | {ratio} | {r['rivalsAlive']} | {r['busts']} ({r['rescues']}) | {y70} | {price} | {round(r['opinion'])} | {round(r['stance'])} {mood} | {'; '.join(notes)} |")
    out.append('')
    # targets
    chk = []
    alive = min(r['rivalsAlive'] for r in R)
    chk.append(('At least three rivals survive in every run', alive >= 3, f"lowest {alive}"))
    over = max([v for r in R for v in r['yearsOver70'].values()] or [0])
    chk.append(('No company above 70% of toll traffic for more than ten years', over <= 10, f"worst {over} years"))
    best = {}
    for r in R:
        if r['ratio'] is not None and r['strategy'] != 'none':
            best.setdefault(r['strategy'], []).append(r['ratio'])
    if best:
        top = max(best, key=lambda k: statistics.mean(best[k]))
        m = statistics.mean(best[top])
        chk.append(('Best bot ends worth 1.5 to 4 times the biggest rival', 1.5 <= m <= 4, f"{top} averages {m:.1f}×"))
    prices = [r['priceAvg'] for r in R if r['priceAvg']]
    if prices:
        lo, hi = min(prices), max(prices)
        chk.append(('Average tolls 0.6 to 1.3 times the suggested toll', lo >= 0.6 and hi <= 1.3, f"{lo:.2f} to {hi:.2f}"))
    busts = statistics.mean(r['busts'] for r in R)
    chk.append(('No more than one or two rival busts every 30 years', busts * 30 / a.years <= 2, f"average {busts:.1f}"))
    nat = sum(1 for r in R if r['nationalised'])
    natbad = [n for r in R for n in r['nationalised'] if n['champion'] or n['rep'] >= 60]
    chk.append(('Nationalisation in no more than one run in six, never a fair, well-regarded company', nat * 6 <= len(R) and not natbad, f"{nat} of {len(R)} runs"))
    fair = [r for r in R if r['strategy'] == 'fair']
    if fair:
        ok = all(r['opinion'] > 60 and r['level'] <= 1 for r in fair)
        chk.append(('Fair giant: opinion above 60, stance neutral or better', ok, ', '.join(f"{round(r['opinion'])}/{round(r['stance'])}" for r in fair)))
    goug = [r for r in R if r['strategy'] == 'gouger']
    if goug:
        ok = all(r['opinion'] < 35 and (r['capped'] or r['committees']) for r in goug)
        chk.append(('Gouger: opinion below 35, faces caps or a committee', ok, ', '.join(f"{round(r['opinion'])}{' capped' if r['capped'] or r['committees'] else ''}" for r in goug)))
    spl = [r for r in R if r['strategy'] == 'splurge' and r.get('lowNotch') is not None]
    if spl:
        ok = all(r['lowNotch'] <= 2 and r['notch'] >= 3 for r in spl)
        chk.append(('Borrowing to the limit drops to BB or B, then recovers once it stops (splurge bot)', ok, ', '.join(f"low {r['ratingLow']}, ends {r['rating']}" for r in spl)))
    sp = {}
    for r in R:
        for k, v in (r.get('spreads') or {}).items(): sp.setdefault(k, []).append(v)
    if sp:
        order = ['AAA', 'AA', 'A', 'BBB', 'BB', 'B', 'CCC']
        ks = [k for k in order if k in sp]
        vals = [statistics.mean(sp[k]) for k in ks]
        chk.append(('Interest clearly differs between ratings (average spread over Bank Rate paid)', all(vals[i] < vals[i + 1] for i in range(len(vals) - 1)), ', '.join(f"{k} {v:.2f}%" for k, v in zip(ks, vals))))
    chk += money_checks(R)
    out.append('| Target | Met | Result |')
    out.append('|---|---|---|')
    for t, ok, s in chk:
        out.append(f"| {t} | {'yes' if ok else 'NO'} | {s} |")
    return '\n'.join(out)


if __name__ == '__main__':
    asyncio.run(main())
