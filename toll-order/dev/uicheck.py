"""Toll Order: press every kind of button, as a player would, and fail on any error.

The test bots call the game's functions directly, so they never notice a button that does nothing (the bypass button
broke in 6.7 that way). This opens each page of the game from a new company and from saved later starts, presses one
button of every kind on it, and checks that building a road, a bypass, a branch and a road with a call really build.

  python3 dev/uicheck.py --url http://127.0.0.1:8770/index.html --starts ../out/starts/1945-3.json,../out/starts/1975-4.json
"""
import argparse, asyncio
from playwright.async_api import async_playwright

LOAD = """(st) => { document.querySelector('#start').classList.add('hidden'); hideModal(); closePanel();
  BT.initState(st ? JSON.parse(st) : BT.newGameState(3, 1)); if (st) BT.UI.base = assign(); else { BT.settleTraffic(); Object.assign(BT.S, { coName: 'Test Roads Ltd', v5: 1, v5p: 5, v6: 1, v62: 1, v63: 1, chapter: 0 }); }
  BT.S.tutorialDone = true; BT.UI.speed = 0; BT.UI.running = false; delete BT.S.prog; progInit(); BT.S.cash = 5e8;
  for (const [k] of NEWS) localStorage.setItem('tollOrder.seen' + k, '1'); }"""
# one of each kind of button on the page that is showing
CRAWL = """async (skip) => {
  const tick = () => new Promise((r) => setTimeout(r, 15)), seen = new Set(), done = [];
  const root = () => (document.querySelector('#modal').classList.contains('hidden') ? document.querySelector('#panel') : document.querySelector('#modalCard'));
  const P = BT.UI.panel ? { ...BT.UI.panel } : null;
  for (let guard = 0; guard < 80; guard++) {
    const b = [...root().querySelectorAll('[data-act]')].find((e) => !e.disabled && !skip.includes(e.dataset.act) && !seen.has(e.dataset.act + '|' + (e.dataset.k || '')));
    if (!b) break;
    const key = b.dataset.act + '|' + (b.dataset.k || ''); seen.add(key); window.__last = (P ? P.type : '') + ' > ' + key; b.click(); done.push(key); await tick();
    let g = 0; while (!document.querySelector('#modal').classList.contains('hidden') && g++ < 6) {   // answer whatever it opened, first button that is not a cancel
      const bs = [...document.querySelectorAll('#modalCard [data-act]')].filter((e) => !e.disabled && !skip.includes(e.dataset.act)), m = bs[bs.length - 1];
      if (!m) { hideModal(); break; } window.__last += ' > ' + m.dataset.act; m.click(); await tick();
    }
    if (P) { if (BT.UI.mode) setMode(null); if (P.type === 'road' && !findRoad(P.id)) break; openPanel(P.type, P.id); await tick(); }
  }
  return done;
}"""
SKIP = ['newGame', 'askNewGame', 'startNew', 'finishGame', 'full', 'cancelMode', 'closePanel', 'closeModal', 'tutNext', 'tutDone', 'rename', 'nameSave', 'soundToggle', 'jump', 'cancelNew', 'continueGame']


async def main(a):
    bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for start in [None] + [x for x in a.starts.split(',') if x]:
            cx = await b.new_context(viewport={'width': 844, 'height': 390}, has_touch=True)
            pg = await cx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e).split('\n')[0])); pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
            await pg.goto(a.url); await pg.wait_for_function('() => window.BT && BT.S'); st = open(start).read() if start else None
            name = start.split('/')[-1] if start else 'new game'
            async def note(what):
                if errs:
                    last = await pg.evaluate('() => window.__last'); bad.append(f'{name}: {what}: {last}: {errs[0]}'); errs.clear()
            # 1. the four ways of building, by the same taps a player makes
            for what, code in {
                'road': "() => { setMode('build'); const B = BT.UI.build; B.a = 12; B.b = 15; BT.UI.edit = { pts: buildPts(), an: null, kind: 'build' }; updatePreview(); openPanel('buildPreview'); fitPlan(); }",
                'bypass': "() => { setMode('bypass'); const i = [4, 12, 28, 34, 42, 44, 45, 47].find((k) => !BT.S.roads.some((r) => r.kind === 'bypass' && r.a === k)); bypassPreview(i); }",
                'branch': "() => { const r = BT.S.roads.find((x) => !x.owner && x.kind === 'road' && !x.link && canJoin(x)), m = pointAt(r.pts, cumLen(r.pts), cumLen(r.pts).pop() * 0.45), q = nearestOnLine(r.pts, m[0], m[1]); setMode('build'); BT.UI.build.a = { road: r.id, x: q.x, y: q.y, rn: roadName(r) }; let best = null; BT.S.towns.forEach((t, i) => { if (i === r.a || i === r.b) return; const d = Math.hypot(t.x - q.x, t.y - q.y); if (d > 12 && (!best || d < best[1])) best = [i, d]; }); BT.UI.build.b = best[0]; BT.UI.edit = { pts: buildPts(), an: null, kind: 'build' }; updatePreview(); openPanel('buildPreview'); }",
                'call': "() => { setMode('build'); const B = BT.UI.build; B.a = 0; B.b = 35; BT.UI.edit = { pts: buildPts(), an: null, kind: 'build' }; updatePreview(); openPanel('buildPreview'); fitPlan(); BT.ACTIONS.carryOn(); B.b = 42; BT.UI.edit = { pts: buildPts(), an: null, kind: 'build' }; updatePreview(); openPanel('buildPreview'); }",
            }.items():
                await pg.evaluate(LOAD, st)
                if what == 'branch' and not start: await pg.evaluate("() => { const r = BT.makeRoad({ a: 12, b: 15, pts: [[BT.S.towns[12].x, BT.S.towns[12].y], [BT.S.towns[15].x, BT.S.towns[15].y]], std: 0, status: 'open' }); BT.prepRoad(r); BT.S.roads.push(r); BT.refreshLinks(); }")
                n0 = await pg.evaluate('() => BT.S.roads.length'); await pg.evaluate("(w) => { window.__last = 'plan a ' + w; }", what); await pg.evaluate(code); await pg.wait_for_timeout(120)
                txt = await pg.evaluate("() => document.querySelector('#panelBody').innerText")
                if 'PAYS BACK' not in txt.upper(): bad.append(f'{name}: {what}: no payback on the plan: {txt[:120]!r}')
                await pg.evaluate("() => { const e = document.querySelector('#panel [data-act=\"confirmBuild\"],#panel [data-act=\"confirmBypass\"]'); if (e) e.click(); }"); await pg.wait_for_timeout(120)
                n1 = await pg.evaluate('() => BT.S.roads.length'); await note(what)
                if n1 <= n0: bad.append(f'{name}: {what} was not built')
            # 2. one button of every kind on every page
            await pg.evaluate(LOAD, st); total = 0
            pages = ['roads', 'contracts', 'finances', 'companies', 'standing', 'reports', 'goals', 'menu', 'help', 'regions']
            for t in pages:
                await pg.evaluate("(t) => { hideModal(); BT.NOTICES.q = []; BT.NOTICES.cur = null; if (BT.UI.mode) setMode(null); openPanel(t); }", t); await pg.wait_for_timeout(40); await note(t)
                total += len(await pg.evaluate(CRAWL, SKIP)); await note(t)
            for pick in ["() => { const r = BT.S.roads.find((x) => !x.owner && x.kind === 'road' && x.status === 'open'); return r && ['road', r.id]; }", "() => { const r = BT.S.roads.find((x) => !x.owner && x.kind === 'bypass' && x.status === 'open'); return r && ['road', r.id]; }",
                         "() => { const r = BT.S.roads.find((x) => x.owner && x.status === 'open'); return r && ['road', r.id]; }", "() => ['town', 4]", "() => ['town', 0]", "() => { const c = activeCos()[0]; return c && ['company', c.id]; }"]:
                await pg.evaluate(LOAD, st); q = await pg.evaluate(pick)
                if not q: continue
                await pg.evaluate("([t, id]) => { if (t === 'road') selectRoad(id); else openPanel(t, id); }", q); await pg.wait_for_timeout(40)
                total += len(await pg.evaluate(CRAWL, SKIP)); await note(q[0])
            # 3. two years with letters answered, the review of the year, save and carry on
            await pg.evaluate(LOAD, st); await pg.evaluate("() => { window.__last = 'two years'; for (let i = 0; i < 26; i++) { BT.monthTick(); hideModal(); BT.NOTICES.q = []; if (BT.S.wtLetter) wtDone(); } if (BT.S.yrec) showReview(); }"); await pg.wait_for_timeout(150); await note('two years')
            await pg.evaluate("() => { hideModal(); BT.UI.running = true; saveGame(); }"); await pg.reload(); await pg.wait_for_function('() => window.BT && BT.S'); await pg.wait_for_timeout(300)
            ok = await pg.evaluate("() => { const b = document.querySelector('#startBtns [data-act=continueGame]'); if (!b) return false; b.click(); return BT.S.roads.length; }"); await pg.wait_for_timeout(400); await note('continue')
            if ok is False: bad.append(f'{name}: the saved game does not offer Continue')
            # 4. the map drawn at every distance over several places, in three periods
            await pg.evaluate(LOAD, st)
            for zoom in (0.5, 1.2, 2.2, 3.5, 6, 10, 16, 26):
                await pg.evaluate("(z) => { window.__last = 'draw at ' + z; const m0 = BT.S.m; for (const y of [0, 480, 1100]) { BT.S.m = Math.max(m0, y); for (const n of ['London', 'Cardiff', 'Newcastle', 'Inverness', 'Ipswich', 'Stoke', 'Belfast']) { const t = BT.S.towns.find((q) => q.name === n); BT.cam.x = t.x; BT.cam.y = t.y; BT.cam.z = z; draw(); } } BT.S.m = m0; }", zoom); await note('map')
            # 5. the late game: every letter answered each way, the round and project pages pressed (7.0)
            if start and '1975' in start:
                for ans in range(3):
                    await pg.evaluate(LOAD, st)
                    left = await pg.evaluate("""async (ans) => { const tick = () => new Promise((r) => setTimeout(r, 15)), S = BT.S, seen = []; try { localStorage.removeItem('bridgeTycoon.notices'); } catch (e) {} S.rep = 75; S.gov = 60;
                      const answer = async (w) => { for (let g = 0; g < 8 && !document.querySelector('#modal').classList.contains('hidden'); g++) { const bs = [...document.querySelectorAll('#modalCard [data-act]')].filter((e) => !e.disabled), b = bs[Math.min(ans, bs.length - 1)]; window.__last = w + ' > ' + document.querySelector('#modalCard').innerText.slice(0, 60) + ' > ' + b.dataset.act; seen.push(b.dataset.act); b.click(); await tick(); } hideModal(); BT.NOTICES.cur = null; BT.NOTICES.q = []; setBanner(null); setMode(null); closePanel(); };
                      const at = (y, mo) => { S.m = (y - 1905) * 12 + mo; };
                      at(1980, 3); lateState().order = null; actLetter(); await answer('act');
                      at(1985, 3); openRound(0); await answer('round'); openPanel('contracts'); for (const v of ['0', '1', '1.2']) { const e = document.querySelector(`#panel [data-act=lotBid][data-v="${v}"]`); if (e) e.click(); await tick(); }
                      if (ans === 1 && S.late.round) for (const l of S.late.round.lots) l.x = l.co ? 1.45 : 0; if (S.late.round) { at(1985, 9); resolveRound(); await answer('results'); }
                      const ex = S.roads.find((r) => r.exMe && r.owner); if (ex) { selectRoad(ex.id); if (!/ran this road/.test(document.querySelector('#panelBody').innerText)) return 'no word that the road was once ours'; } const my = S.roads.find((r) => !r.owner && r.status === 'open' && !r.contract); selectRoad(my.id); if (!/until/i.test(document.querySelector('#panelBody').innerText)) return 'no end date on our road'; closePanel();
                      at(1987, 6); priceReview(); await answer('review'); openPanel('standing');
                      for (const P of PROJECTS) { at(P.y, 3); if (S.late.tender) S.late.tender = null; projOpen(P); await answer(P.id); openPanel('contracts'); const e = document.querySelectorAll('#panel [data-act=projBid]'); if (e.length < 5) return 'no bids for ' + P.id; e[1 + ans].click(); await tick(); S.cash = 9e9; projResolve(); await answer(P.id + ' result'); const r = S.roads.find((q) => q.big === P.id); if (r) { r.status = 'open'; r.sm = 0; r.opened = S.m; r.bigMid = 1; projectsTick(); await answer(P.id + ' opens'); selectRoad(r.id); const m = roadMid(r); BT.cam.x = m[0]; BT.cam.y = m[1]; for (const z of [1.5, 3, 8, 14]) { BT.cam.z = z; draw(); } closePanel(); } }
                      at(1993, 2); S.diff = 2; fundTick(); await answer('fund'); S.lastWhole = null; const rr = window.Math.random; for (let i = 0; i < 60 && !S.bid; i++) { at(1994 + i, 7); wholeBidTick(); } if (S.bid && ans) await answer('whole bid'); return S.over ? 'over' : ''; }""", ans); await note(f'late game {ans}')
                    if left and left != 'over': bad.append(f'{name}: late game {ans}: {left}')
            print(f'{name}: {total} kinds of button pressed'); await cx.close()
        await b.close()
    print('\n'.join(bad) if bad else 'No errors.')

ap = argparse.ArgumentParser(); ap.add_argument('--url', default='http://127.0.0.1:8770/index.html'); ap.add_argument('--starts', default='../out/starts/1945-3.json,../out/starts/1975-4.json')
asyncio.run(main(ap.parse_args()))
