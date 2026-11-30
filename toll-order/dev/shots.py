"""Phone screenshots of the main screens: python3 dev/shots.py OUTDIR [years]"""
import asyncio, os, sys
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
BOTS = open(os.path.join(HERE, 'bots.js')).read()
async def main():
    out = sys.argv[1]; years = int(sys.argv[2]) if len(sys.argv) > 2 else 14
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8770/index.html'); await pg.wait_for_function('() => window.BT && BT.S')
        await pg.evaluate(BOTS)
        await pg.evaluate('([m]) => runBot("fair", 3, 1, m, {})', [years * 12])
        await pg.evaluate("() => { document.getElementById('start').classList.add('hidden'); BT.UI.running = true; BT.UI.speed = 1; BT.S.tutorialDone = true; applyEra(false); const r = BT.S.roads.find(x => !x.owner && x.status === 'open'); const p = roadMid(r); panTo(p[0], p[1], 3); }")
        await pg.wait_for_timeout(700)
        await pg.screenshot(path=f'{out}/1-map.png')
        await pg.evaluate("() => BT.ACTIONS.office()"); await pg.wait_for_timeout(400)
        await pg.screenshot(path=f'{out}/2-office-roads.png')
        await pg.evaluate("() => { document.getElementById('panelBody').scrollTop = 99999; }"); await pg.wait_for_timeout(200)
        await pg.screenshot(path=f'{out}/2b-office-roads-end.png')
        for t in ['finances', 'contracts', 'companies', 'standing']:
            await pg.evaluate(f"() => BT.ACTIONS.officeTab({{ v: '{t}' }})"); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'{out}/3-office-{t}.png')
        await pg.evaluate("() => { const r = BT.S.roads.find(x => !x.owner && x.status === 'open'); BT.ACTIONS.officeTab({ v: 'roads' }); BT.ACTIONS.selRoad({ id: r.id }); }"); await pg.wait_for_timeout(500)
        await pg.screenshot(path=f'{out}/4-road-panel.png')
        print('speed while office open was', await pg.evaluate("() => { BT.ACTIONS.office(); const s = BT.UI.speed; BT.ACTIONS.closePanel(); return [s, BT.UI.speed]; }"))
        print('errors', errs[:5])
        await b.close()
asyncio.run(main())
