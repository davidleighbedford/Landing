"""The full test run, one file per game so that it can be stopped and picked up again.
  python3 dev/suite.py OUTDIR --url http://127.0.0.1:8773/index.html --tag v69      (runs what is missing, then writes dev/health-TAG-*.md and .json)
  Games already in OUTDIR are not run again: clear it when the game changes."""
import asyncio, json, os, sys, argparse, types
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bots
from playwright.async_api import async_playwright
SETS = {'hard': ('fair,gouger', '1,2,3', 125, 2), '30y': ('none,fair,gouger,splurge', '1,2,3', 30, 1), '2030': ('fair,gouger', '1,2,3,4', 125, 1),
        '70y': ('fair,cautious,aggressive,gouger', '1,2,3,4,5,6', 70, 1), 'easy': ('fair', '1', 125, 0)}
ap = argparse.ArgumentParser(); ap.add_argument('dir'); ap.add_argument('--url', required=True); ap.add_argument('--tag', required=True); ap.add_argument('--parallel', type=int, default=2); a = ap.parse_args()
os.makedirs(a.dir, exist_ok=True); bots.PRICING, bots.NETWORKS = 'saving', True
jobs = [(n, s, int(x), y, d) for n, (ss, sd, y, d) in SETS.items() for s in ss.split(',') for x in sd.split(',')]
F = lambda j: os.path.join(a.dir, f'{j[0]}-{j[1]}-{j[2]}.json')
async def main():
    queue = [j for j in jobs if not os.path.exists(F(j))]; print(len(queue), 'to run', flush=True)
    async with async_playwright() as p:
        async def worker():
            while queue:
                j = queue.pop(0); b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
                try: r = await bots.run_one(b, a.url, j[1], j[2], j[4], j[3] * 12, 0); json.dump(r, open(F(j), 'w'), indent=1); print('done', *j, f"{r['secs']}s", flush=True)
                except Exception as e: print('FAILED', *j, str(e)[:200], flush=True)
                await b.close()
        await asyncio.gather(*[worker() for _ in range(a.parallel)])
    for n, (ss, sd, y, d) in SETS.items():
        R = [json.load(open(F(j))) for j in jobs if j[0] == n and os.path.exists(F(j))]
        q = types.SimpleNamespace(strategies=ss, seeds=sd, years=y, diff=d, region=0, pricing='saving', networks=1)
        json.dump(R, open(os.path.join(HERE, f'health-{a.tag}-{n}.json'), 'w'), indent=1); open(os.path.join(HERE, f'health-{a.tag}-{n}.md'), 'w').write(bots.table(R, q) + '\n' + bots.nettable(R, q) + '\n')
    print('ALL DONE', flush=True)
asyncio.run(main())
