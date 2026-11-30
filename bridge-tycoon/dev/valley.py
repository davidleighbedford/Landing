"""Valley or direct check: python3 dev/valley.py"""
import asyncio, json, os
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8770/index.html'); await pg.wait_for_function('() => window.BT && BT.S')
        await pg.evaluate(open(os.path.join(HERE, 'valley.js')).read())
        rows = await pg.evaluate('([m]) => runValley(20, m)', [int(os.environ.get('LATE_M', '720'))])
        e = [r for r in rows if r['early']['valleyWins'] is not None]; l = [r for r in rows if r['late']['valleyWins'] is not None]
        for r in rows:
            E, Lt = r['early'], r['late']
            f = lambda x: f"{x['cost']//1000}k {x['len']:.0f}km pay {x['pay']:.0f}y" if x else '-'
            print(f"{r['from']}-{r['to']}: 1910 direct {f(E['direct'])} | valley {f(E['valley'])} ratio {E['costRatio'] and round(E['costRatio'],2)} | 1965 direct {f(Lt['direct'])} | valley {f(Lt['valley'])}")
        ew = sum(1 for r in e if r['early']['valleyWins']); ld = sum(1 for r in l if not r['late']['valleyWins'])
        print(f"valley better payback in 1910: {ew} of {len(e)}; direct better in 1965: {ld} of {len(l)}; errors {errs[:2]}")
        json.dump(rows, open(os.path.join(HERE, 'valley-latest.json'), 'w'))
        await b.close()
asyncio.run(main())
