"""Bridge Tycoon panel sweep: plays a long bot game, then opens every panel and presses the everyday buttons.

  python3 dev/sweep.py --url http://127.0.0.1:8770/index.html --strategies aggressive,fair --seeds 1,2 --years 25
"""
import argparse, asyncio, os, sys
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
BOTS = open(os.path.join(HERE, 'bots.js')).read()
SWEEP = open(os.path.join(HERE, 'sweep.js')).read()


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--url', default='http://127.0.0.1:8770/index.html')
    ap.add_argument('--strategies', default='aggressive,fair')
    ap.add_argument('--seeds', default='1,2')
    ap.add_argument('--years', type=int, default=25)
    a = ap.parse_args()
    failed = 0
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        for s in a.strategies.split(','):
            for seed in a.seeds.split(','):
                page = await b.new_page(viewport={'width': 667, 'height': 375})
                errs = []
                page.on('pageerror', lambda e: errs.append(str(e)))
                await page.goto(a.url)
                await page.wait_for_function('() => window.BT && BT.S')
                await page.evaluate(BOTS)
                await page.evaluate(SWEEP)
                await page.evaluate('([s, seed, m]) => runBot(s, seed, 1, m, {})', [s, int(seed), a.years * 12])
                r = await page.evaluate('() => runSweep()')
                ok = not r['bad'] and not r['errs'] and not errs
                failed += 0 if ok else 1
                print(f"{s} seed {seed}: {r['mine']} of {r['roads']} roads mine, contracts {r['contracts']} -> {'OK' if ok else 'PROBLEMS'}")
                for x in r['bad'] + r['errs'] + errs:
                    print('   ', x[:300])
                await page.close()
        await b.close()
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    asyncio.run(main())
