"""Later starts: from each ready-made company (out/starts), run bots for ten years and check the market.
  python3 dev/laterstarts.py [years]"""
import asyncio, json, os, sys, glob
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); BOTS = open(os.path.join(HERE, 'bots.js')).read()
URL = os.environ.get('URL', 'http://127.0.0.1:8770/index.html')
async def main():
    years = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    files = sorted(glob.glob(os.path.join(HERE, '..', 'out', 'starts', '*.json')))
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for f in files:
            st = open(f).read(); name = os.path.basename(f)[:-5]; era, reg = name.split('-')
            for strat in ('none', 'fair'):
                pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
                await pg.goto(URL); await pg.wait_for_function('() => window.BT && BT.S'); await pg.evaluate(BOTS)
                if strat == 'none':   # the company is left alone: the programme at 30% and the tariff run it
                    r = await pg.evaluate('([st, y]) => { BT.initState(JSON.parse(st)); BT.UI.base = assign(); delete BT.S.prog; progInit(); window.BT_TEST = 1; const sh0 = {}; let over70 = 0; for (let m = 0; m < y * 12 && !BT.S.over; m++) { BT.monthTick(); BT.NOTICES.q = []; BT.NOTICES.cur = null; BT.UI.held = null; BT.S.offers = []; if (BT.S.wtLetter) wtDone(); if (BT.S.m % 12 === 0) { const sh = trafficShares(); for (const k in sh) if (sh[k] > 0.7) over70++; } } const sh = trafficShares(), cos = activeCos(), top = Math.max(1, ...cos.map(c => coValue(c, true).value)); return { strategy: "left alone", year: yearOf(BT.S.m), over: !!BT.S.over, myShare: +(sh.me || 0).toFixed(2), ratio: +(myValue() / top).toFixed(1), rivalsAlive: cos.length, over70, opinion: Math.round(BT.S.rep), grade: ratingOf(null), roads: BT.S.roads.filter(r => !r.owner && isOpen(r)).length }; }', [st, years])
                else:
                    r = await pg.evaluate('([st, y]) => { const x = runBot("fair", 1, 1, y * 12, { state: st }); return { strategy: "fair bot", year: x.year, over: x.over, myShare: +x.myShare.toFixed(2), ratio: x.ratio == null ? null : +x.ratio.toFixed(1), rivalsAlive: x.rivalsAlive, over70: Object.values(x.yearsOver70).reduce((a, b) => a + b, 0), opinion: Math.round(x.opinion), grade: x.rating, roads: x.myRoads }; }', [st, years])
                print(era, 'region', reg, json.dumps(r), errs[:2], flush=True)
                await pg.close()
        await b.close()
asyncio.run(main())
