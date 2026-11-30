"""Phase 6 screenshots and click-through checks: python3 dev/shots6.py OUTDIR"""
import asyncio, os, sys, json
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
BOTS = open(os.path.join(HERE, 'bots.js')).read()


async def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8770/index.html'); await pg.wait_for_function('() => window.BT && BT.S')
        await pg.evaluate(BOTS)
        await pg.evaluate('() => runBot("fair", 2, 1, 240, {})')
        await pg.evaluate("() => { window.BT_TEST = 0; document.getElementById('start').classList.add('hidden'); BT.UI.running = true; BT.UI.speed = 0; BT.S.tutorialDone = true; applyEra(false); BT.S.cash += 200000 * costIdx(); }")
        res = {}
        async def shot(name, wait=350):
            await pg.wait_for_timeout(wait); await pg.screenshot(path=f'{out}/{name}.png')
        # Reports
        await pg.evaluate("() => BT.ACTIONS.officeTab({ v: 'reports' })"); await shot('1-reports-empty')
        await pg.evaluate("() => BT.ACTIONS.repBuy({ v: 1 })"); await shot('2-reports-full')
        res['items'] = await pg.evaluate("() => BT.S.report.items.map(i => i.kind + ': ' + i.text)")
        res['officeOpen'] = await pg.evaluate("() => !!BT.UI.office")
        # act on a road suggestion: the plan opens on the map
        k = await pg.evaluate("() => BT.S.report.items.findIndex(i => i.kind === 'road')")
        if k >= 0:
            await pg.evaluate(f"() => BT.ACTIONS.repAct({{ v: {k} }})"); await shot('3-plan-from-report', 600)
            res['planPanel'] = await pg.evaluate("() => BT.UI.panel && BT.UI.panel.type")
            res['planValid'] = await pg.evaluate("() => !!(BT.UI.edit && BT.UI.edit.an && BT.UI.edit.an.valid)")
            await pg.evaluate("() => BT.ACTIONS.cancelMode()")
        # road panel: previous and next
        await pg.evaluate("() => { BT.ACTIONS.officeTab({ v: 'roads' }); const r = BT.S.roads.find(x => !x.owner && x.status === 'open'); BT.ACTIONS.selRoad({ id: r.id }); }"); await shot('4-road-panel', 500)
        ids = [await pg.evaluate("() => BT.UI.panel.id")]
        for _ in range(3):
            await pg.click('.rnav .btn:last-child'); await pg.wait_for_timeout(250); ids.append(await pg.evaluate("() => BT.UI.panel.id"))
        await pg.click('.rnav .btn:first-child'); await pg.wait_for_timeout(250); ids.append(await pg.evaluate("() => BT.UI.panel.id"))
        res['stepIds'] = ids; res['backKept'] = await pg.evaluate("() => BT.UI.panel.back")
        await shot('5-road-next')
        # Stock Exchange
        await pg.evaluate("() => BT.ACTIONS.officeTab({ v: 'finances' })"); await shot('6a-finances-top')
        await pg.evaluate("() => { const el = document.querySelector('.elastic'); el && el.scrollIntoView({ block: 'center' }); }"); await shot('6b-elastic')
        await pg.evaluate("() => { const el = [...document.querySelectorAll('#panelBody h4')].find(h => /Stock/.test(h.textContent)); el && el.scrollIntoView(); }"); await shot('6-stock-before')
        res['canFloat'] = await pg.evaluate("() => canFloat()")
        res['cashBefore'] = await pg.evaluate("() => Math.round(BT.S.cash)")
        await pg.evaluate("() => BT.ACTIONS.floatCo({ v: 0.6 })")
        res['cashAfter'] = await pg.evaluate("() => Math.round(BT.S.cash)")
        await pg.evaluate("() => { const el = [...document.querySelectorAll('#panelBody h4')].find(h => /Stock/.test(h.textContent)); el && el.scrollIntoView(); }"); await shot('7-stock-after')
        # a hostile bid notice
        await pg.evaluate("() => { BT.ACTIONS.closePanel(); const co = activeCos()[0]; hostileBid(co, sharePrice() * 1.3); }"); await shot('8-hostile-bid', 600)
        res['modal'] = await pg.evaluate("() => document.querySelector('#modal:not(.hidden) h3, #modal:not(.hidden) .mt') ? document.querySelector('#modal').innerText.slice(0, 120) : null")
        await pg.evaluate("() => BT.ACTIONS.bidAccept()"); await shot('9-taken-over', 500)
        res['over'] = await pg.evaluate("() => !!BT.S.over")
        print(json.dumps(res, indent=1)); print('errors', errs[:5])
        await b.close()
asyncio.run(main())
