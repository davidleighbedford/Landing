// Bridge Tycoon test bots. Run with dev/bots.py, which loads the game in headless Chrome
// and calls runBot() for each strategy and seed. Not part of the game itself.
//
// Strategies:
//   none        no player at all, just the rivals
//   cautious    builds only roads that pay back within 9 years, borrows little
//   aggressive  borrows to the limit and builds three at a time
//   fair        expands fast, prices at or below the suggested toll, keeps roads safe and in good repair
//   gouger      expands fast, prices at 1.5 times the suggested toll, minimal maintenance
//
// Returns yearly snapshots and end-of-run metrics for the market-health table.
window.runBot = function (strategy, seed, diff, months, opts) {
  opts = opts || {};
  window.BT_TEST = 1;
  CONFIG.pricing = opts.pricing || 'saving'; CONFIG.rivalNetworks = opts.networks === false ? 0 : 0.5; if (opts.networks == null) opts.networks = true;   // version 6.2: the game's rules unless a test says otherwise
  BT.seedRandom(seed * 7919 + 13);
  localStorage.clear();
  if (opts.state) { BT.initState(JSON.parse(opts.state)); BT.UI.base = assign(); BT.seedRandom(seed * 104729 + 7); }   // carry on from a saved moment (the bridge test branches here)
  else { BT.initState(BT.newGameState(opts.region || 0, diff)); BT.S.coName = 'Bot Roads Ltd'; BT.S.v5 = 1; BT.S.v5p = 5; BT.S.v6 = 1; BT.S.v62 = 1; BT.S.v63 = 1; BT.S.chapter = 0;
  BT.settleTraffic(); primeProfits(); }
  const S = BT.S, T = S.towns, reg = BT.M.regions[opts.region || 0];
  const P = {
    none:       { build: false },
    cautious:   { build: true, every: 3, par: 1, payback: 9,  borrow: 0.5, toll: 1.0, maint: 'good', safety: 'some' },
    aggressive: { build: true, every: 1, par: 3, payback: 15, borrow: 1.0, toll: 1.0, maint: 'good', safety: 'none' },
    fair:       { build: true, every: 1, par: 3, payback: 15, borrow: 0.75, toll: 0.95, maint: 'best', safety: 'some', review: 3, cafes: true },
    gouger:     { build: true, every: 1, par: 3, payback: 15, borrow: 1.0, toll: 1.5, maint: 'min', safety: 'none' },
    splurge:    { build: true, every: 1, par: 3, payback: 15, borrow: 1.0, toll: 1.0, maint: 'good', safety: 'none', stopAt: 156 },
    reader:     { build: true, every: 1, par: 2, payback: 99, borrow: 0.75, toll: 1.0, maint: 'good', safety: 'none', reader: true },
  }[strategy];
  if (!P) return null;   // page.evaluate calls the function once when the script loads
  const mine = () => S.roads.filter((r) => !r.owner);
  // version 7.0: area rounds, big projects and price reviews. [own lots, other lots, project ask, review answer]
  const LB = { none: [0, 0, null, ''], cautious: [1, 0, null, ''], fair: [1.2, 1, 0, ''], aggressive: [1.45, 1.2, -0.004, 'invest'], gouger: [1, 0, null, 'appeal'], splurge: [1, 0, null, ''], reader: [1.2, 0, null, 'invest'] }[strategy] || [1, 0, null, ''];
  function lateBot() {
    const L = S.late; if (!L) return;
    if (L.round && !L.round.bot) { L.round.bot = 1; let can = canRaise(null) * 0.7; for (const l of L.round.lots) if (!l.co) { l.x = LB[0]; if (l.x > 1) { l.x = BID_X.slice(1).find((x) => winChance(l, x) >= 0.8) || BID_X[3]; } if (l.x) { if (l.fair * l.x > can) l.x = l.fair <= can ? 1 : 0.99; can -= l.fair * l.x; } } for (const l of L.round.lots) if (l.co && LB[1] && l.prof > 0 && S.cash > l.fair * LB[1] * 1.5 && l.fair * LB[1] < can * 0.5) { l.x = LB[1]; can -= l.fair * l.x; } }
    if (L.tender && !L.tender.bot) { L.tender.bot = 1; if (LB[2] != null && canRaise(null) * 0.6 > L.tender.cost && S.cash > L.tender.cost * (P.toll > 1 ? 0.3 : 0.6)) L.tender.x = LB[2]; }
    if (L.ask && L.ask.m === S.m) { if (LB[3] === 'invest') reviewInvest(); else if (LB[3] === 'appeal') reviewAppeal(); }
  }
  const limit = () => (typeof loanLimit === 'function' ? loanLimit() : 50000);
  const stats = { built: 0, tenderWon: 0, tenderLost: 0, invites: 0, busts: 0, rescues: 0, nationalised: [], committees: [], yearsOver70: {}, maxShare: {}, priceRatio: [], log: [] };
  const linked = (i, j) => S.roads.some((r) => r.kind === 'road' && ((r.a === i && r.b === j) || (r.a === j && r.b === i))) || S.trunks.some((r) => (r.a === i && r.b === j) || (r.a === j && r.b === i));
  const K = () => costIdx();
  const stdNow = () => { const y = yearOf(S.m); return y < 1920 ? (S.m > 180 ? 1 : 0) : y < 1945 ? 1 : y < 1960 ? 2 : y < 1968 ? 3 : 4; };
  // the company tariff and upkeep standard
  const TP = { cautious: [0.5, 0, 0, 50, 1], aggressive: [0.5, 0, 0, 50, 0], fair: [0.5, 1, 1, 60, 1], gouger: [0.75, 0, 0, 0, 0], splurge: [0.5, 0, 0, 50, 0] }[strategy] || [0.5, 0, 0, 50, 0];
  // version 6.3: each bot's structures policy (0 patch, 1 planned, 2 thorough); a test may set it
  S.strPol = opts.strPol != null ? opts.strPol : { gouger: 0, cautious: 2, splurge: 1, aggressive: 1, fair: 1 }[strategy] != null ? { gouger: 0, cautious: 2, splurge: 1, aggressive: 1, fair: 1 }[strategy] : 1;
  if (typeof progInit === 'function') { progInit(); if (!opts.prog) Object.assign(S.prog, { share: 0, bridges: false }); else Object.assign(S.prog, opts.prog); }   // the bots run their own upgrades unless a test asks for the programme
  Object.assign(S.tariff, { lv: opts.lv || TP[0], local: !!TP[1], season: !!TP[2], resurf: TP[3], kit: !!TP[4], maint: P.maint !== 'min' });
  function candidates() {
    const anchors = [[reg.x, reg.y], ...mine().flatMap((r) => [nodeXY(r.a), nodeXY(r.b)])], reach = 110 + S.m / 3, out = [];
    for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) {
      const d = PAIR_D[i][j]; if (d < 10 || d > 90) continue;
      const mx = (T[i].x + T[j].x) / 2, my = (T[i].y + T[j].y) / 2;
      if (!anchors.some((a) => Math.hypot(a[0] - mx, a[1] - my) < reach) || linked(i, j)) continue;
      out.push([i, j, demand(i, j) / (d + 15)]);
    }
    return out.sort((p, q) => q[2] - p[2]).slice(0, 8);
  }
  // money still at risk on roads being built: what they could reach, less what has been paid
  const exposure = () => mine().filter((r) => (r.status === 'act' || r.status === 'build') && r.risk).reduce((s, r) => s + Math.max(0, r.risk.high - r.risk.upfront - r.risk.overrun), 0);
  function tryBuild() {
    if (typeof monopolyBlocked === 'function' && monopolyBlocked(null)) return;
    let best = null;
    const cl = P.reader ? (S.report ? S.report.items.filter((it) => it.kind === 'road' && !it.done && !linked(it.i, it.j)).map((it) => [it.i, it.j]) : []) : candidates();
    for (const [i, j] of cl) {
      const pts0 = [[T[i].x, T[i].y], [T[j].x, T[j].y]], pts = opts.straight || typeof alignRoute !== 'function' ? pts0 : alignRoute(pts0, stdNow()), an = BT.analyseRoute(pts, stdNow(), {});
      if (!an.valid) continue;
      const rk = BT.riskAssess(an, 'target', false, { mine: true, std: stdNow() });
      if (rk.high + exposure() > S.cash + (limit() - S.loan) * P.borrow) continue;
      const hyp = BT.hypRoad(pts, stdNow(), {}, i, j, 'preview', an), sg = BT.suggestTolls(hyp);
      hyp.tollCar = Math.max(1, Math.round(sg.car * P.toll)); hyp.tollLorry = Math.max(1, Math.round(sg.lorry * P.toll));
      const v = BT.assign(hyp).road.preview || { cars: 0, lorries: 0 };
      if (typeof setFlow === 'function') setFlow(hyp, v); else { hyp.cars = v.cars; hyp.lorries = v.lorries; } const m = roadMonthly(hyp), net = (m.inc + m.svc - m.run) * 12;
      const pay = rk.upfront / Math.max(1, net);
      if (P.reader) { best = { i, j, pts, an, rk, sg, pay, std: stdNow() }; break; }   // trusts the report's order
      if (pay < P.payback && (!best || pay < best.pay)) best = { i, j, pts, an, rk, sg, pay, std: stdNow() };
    }
    // networks (version 6.2 test): a branch off one of the bot's roads, or a bypass where its roads meet
    if (opts.networks && !P.reader && typeof networkCands === 'function') {
      for (const c of networkCands(null).slice(0, 3)) {
        const std = stdNow();
        if (c.kind === 'branch') {
          if (S.junctions.length >= CONFIG.maxJunctions - 2) continue;
          const pts0 = [c.p, [T[c.j].x, T[c.j].y]], pts = opts.straight || typeof alignRoute !== 'function' ? pts0 : alignRoute(pts0, std), an = BT.analyseRoute(pts, std, {}, { endJ: [{ x: c.p[0], y: c.p[1], rn: roadName(c.host) }] });
          if (!an.valid || an.runs.length) continue;
          const rk = BT.riskAssess(an, 'target', false, { mine: true, std });
          if (rk.high + exposure() > S.cash + (limit() - S.loan) * P.borrow) continue;
          const undo = tempJunctions([{ x: c.p[0], y: c.p[1], on: [c.host.id] }]); let pay, sg;
          try {
            const hyp = BT.hypRoad(pts, std, {}, S.towns.length + S.junctions.length - 1, c.j, 'preview', an); sg = BT.suggestTolls(hyp);
            hyp.tollCar = Math.max(1, Math.round(sg.car * P.toll)); hyp.tollLorry = Math.max(1, Math.round(sg.lorry * P.toll));
            const v = BT.assign(hyp).road.preview || { cars: 0, lorries: 0 }; setFlow(hyp, v);
            const m = roadMonthly(hyp); pay = rk.upfront / Math.max(1, (m.inc + m.svc - m.run) * 12);
          } finally { undo(); }
          if (pay < P.payback && (!best || pay < best.pay)) best = { i: null, j: c.j, host: c.host, pts, an, rk, sg, pay, std };
        } else {
          const an = analyseBypass(c.t, std); if (!an.valid) continue;
          const rk = BT.riskAssess(an, 'target', false, { mine: true, std });
          if (rk.high + exposure() > S.cash + (limit() - S.loan) * P.borrow) continue;
          const hyp = BT.makeRoad({ id: 'preview', kind: 'bypass', a: c.t, b: c.t, R: an.R, len: an.len, std, status: 'open' }); S.nextId--; hyp._an = an; hyp.limit = BT.designSpeed(hyp);
          const car = clamp(niceToll(Math.max(0, centreDelay(c.t) - bypassTime(hyp, 0)) * vot(0) * S.tariff.lv * 1.2 * P.toll), 1, maxToll(false) / 2);
          hyp.tollCar = car; hyp.tollLorry = niceToll(car * 1.8); setFlow(hyp, BT.assign(hyp).road.preview);
          const m = roadMonthly(hyp), pay = rk.upfront / Math.max(1, (m.inc + m.svc - m.run) * 12);
          if (pay < P.payback && (!best || pay < best.pay)) best = { bypass: c.t, an, rk, pay, std, car, lorry: hyp.tollLorry };
        }
      }
    }
    if (!best) return;
    while (S.cash < best.rk.high + exposure() + (3000 * K()) && S.loan + (10000 * K()) <= limit() * P.borrow + 1) { S.loan += (10000 * K()); S.cash += (10000 * K()); }
    if (S.cash < best.rk.upfront + (2000 * K())) return;
    if (best.bypass != null) {
      const r = BT.makeRoad({ kind: 'bypass', a: best.bypass, b: best.bypass, R: best.an.R, len: best.an.len, std: best.std, status: 'act', sm: best.rk.actM, smTotal: best.rk.actM, buildMonths: best.an.months, cost: best.rk.upfront, tollCar: best.car, tollLorry: best.lorry });
      r.risk = makeRegister(best.an, 'target', false, { mine: true, std: best.std }); BT.prepRoad(r); r.limit = BT.designSpeed(r);
      S.cash -= best.rk.upfront; S.roads.push(r); stats.built++; stats.bypasses = (stats.bypasses || 0) + 1; return;
    }
    if (best.host) {
      S.junctions.push({ x: best.pts[0][0], y: best.pts[0][1], on: [best.host.id], name: junctionName(best.pts[0][0], best.pts[0][1], [best.j]) });
      best.i = S.towns.length + S.junctions.length - 1; stats.branches = (stats.branches || 0) + 1;
    }
    // version 6.7: a road that passes close by another town calls at it (a junction and a link road into the centre)
    let spurs = [];
    if (!best.host && opts.calls !== false && typeof callPoint === 'function' && best.i != null && best.i < T.length) {
      const A = T[best.i], Bt = T[best.j], dx = Bt.x - A.x, dy = Bt.y - A.y, L2 = dx * dx + dy * dy || 1;
      const near = T.map((t, k) => { if (k === best.i || k === best.j) return null; const u = ((t.x - A.x) * dx + (t.y - A.y) * dy) / L2; if (u < 0.15 || u > 0.85) return null;
        const d = Math.abs((t.x - A.x) * dy - (t.y - A.y) * dx) / Math.sqrt(L2); return d < townR(t) * 1.6 + 1 ? [k, u] : null; }).filter(Boolean).sort((p, q) => p[1] - q[1]).slice(0, 2);
      if (near.length && S.junctions.length + near.length < CONFIG.maxJunctions - 2) {
        const ctrl = [[A.x, A.y]]; for (const [k] of near) ctrl.push(callPoint(k, ctrl[ctrl.length - 1], [Bt.x, Bt.y])); ctrl.push([Bt.x, Bt.y]);
        const pts2 = opts.straight || typeof alignRoute !== 'function' ? ctrl : alignRoute(ctrl, best.std), an2 = BT.analyseRoute(pts2, best.std, {});
        if (an2.valid && !an2.runs.length) {
          const rk2 = BT.riskAssess(an2, 'target', false, { mine: true, std: best.std }), sp = planSpurs({ calls: near.map((x) => x[0]), std: best.std }, pts2), extra = spursCost(sp);
          if (rk2.upfront + extra < best.rk.upfront * 1.35 && S.cash >= rk2.upfront + extra + (2000 * K()) && best.pay != null) {
            // only if calling there pays: forecast the road with its junctions and link roads, as the plan panel does
            const J0 = S.towns.length + S.junctions.length, undo = tempJunctions(sp.map((c) => ({ x: c.P[0], y: c.P[1], on: ['preview'] }))), tmp = [];
            let pay2 = Infinity, sg2 = null;
            try {
              const hyp = BT.hypRoad(pts2, best.std, {}, best.i, best.j, 'preview', an2); sg2 = BT.suggestTolls(hyp);
              hyp.tollCar = Math.max(1, Math.round(sg2.car * P.toll)); hyp.tollLorry = Math.max(1, Math.round(sg2.lorry * P.toll));
              sp.forEach((c, k) => { const q = BT.hypRoad(c.pts, best.std, {}, J0 + k, c.T, 'previewS' + k, c.an), g = BT.suggestTolls(q); q.tollCar = Math.max(1, Math.round(g.car * 0.6 * P.toll)); q.tollLorry = Math.max(1, Math.round(g.lorry * 0.6 * P.toll)); tmp.push(q); S.roads.push(q); });
              const A2 = BT.assign(hyp); setFlow(hyp, A2.road.preview); let m = roadMonthly(hyp), net = m.inc + m.svc - m.run;
              for (const q of tmp) { setFlow(q, A2.road[q.id]); m = roadMonthly(q); net += m.inc + m.svc - m.run; }
              pay2 = (rk2.upfront + extra) / Math.max(1, net * 12);
            } finally { for (const q of tmp) { const ix = S.roads.indexOf(q); if (ix >= 0) S.roads.splice(ix, 1); } undo(); }
            if (pay2 < best.pay) { best.pts = pts2; best.an = an2; best.rk = rk2; best.sg = sg2; spurs = sp; }
          }
        }
      }
    }
    const car = Math.max(1, Math.round(best.sg.car * P.toll)), lorry = Math.max(1, Math.round(best.sg.lorry * P.toll));
    const r = BT.makeRoad({ a: best.i, b: best.j, pts: best.pts, std: best.std, choices: best.an.choices, status: 'act', sm: best.rk.actM, smTotal: best.rk.actM, buildMonths: best.an.months, cost: best.rk.upfront, tollCar: car, tollLorry: lorry });
    r.risk = makeRegister(best.an, 'target', false, { mine: true, std: best.std }); BT.prepRoad(r); r.limit = BT.designSpeed(r);
    if (parliament().capNew) { r.tollCap = Math.max(1, best.sg.car); r.tollCar = Math.min(r.tollCar, r.tollCap); r.tollLorry = Math.min(r.tollLorry, r.tollCap * 2); }
    S.cash -= best.rk.upfront; S.roads.push(r); stats.built++; if (typeof commitCredit === 'function') commitCredit(null, r);
    if (spurs.length) { S.cash -= spursCost(spurs); buildCalls(r, spurs, best.rk, null); stats.calls = (stats.calls || 0) + spurs.length; for (const q of S.roads.slice(-spurs.length)) { q.tollCar = Math.max(1, Math.round(q.tollCar * P.toll)); q.tollLorry = Math.max(1, Math.round(q.tollLorry * P.toll)); } }
    if (best.host) prepLinks(best.host);
  }
  function look(r, m) {
    if (r.status !== 'open' && r.status !== 'works') return;
    if (P.maint === 'min') { r.maint = false; if (r.cond < 15) { const c = costResurface(r); if (S.cash > c) { S.cash -= c; r.cond = 100; } } }
    else { r.maint = true; }
    if (m % 12 === 2 && P.maint !== 'min' && r.status === 'open' && r.std < expStd() && (r.vol || 0) > 800) { const c = costStd(r); if (c != null && S.cash > c * 2) { S.cash -= c; r.cost += c; raiseStd(r, stdPlan(r)); r.limit = designSpeed(r); stats.works = (stats.works || 0) + 1; } }
    if (P.review && m % 12 === 2 && r.status === 'open' && r.lanes >= maxLanes(r) && (r.vol || 0) / roadCap(r) > 1 && r.std < STANDARDS.length - 1) {   // full and still jammed: a higher standard (a good player's congestion relief)
      const c = costStd(r); if (c != null && S.cash + Math.max(0, limit() - S.loan) * 0.5 > c * 1.2) { while (S.cash < c * 1.1 && S.loan + 10000 * K() <= limit()) { S.loan += 10000 * K(); S.cash += 10000 * K(); } if (S.cash > c) { S.cash -= c; r.cost += c; raiseStd(r, stdPlan(r)); r.limit = BT.designSpeed(r); stats.relief = (stats.relief || 0) + 1; } } }
    if (P.review && m % P.review === 0 && r.status === 'open' && r.lanes < maxLanes(r) && r.vol / roadCap(r) > 0.95 && S.cash > costLanes(r) * 1.5) { const p = lanePlan(r); S.cash -= p.total; r.cost += p.total; addLane(r, p); }
    if (m % 12 === 0 && P.safety !== 'none') {
      const k = BT.riskOf(r);
      if (P.safety === 'all' && !r.lighting && S.cash > r.len * 150 * K()) { S.cash -= Math.round(r.len * CONFIG.lightingPerKm * costIdx()); r.lighting = true; }
      else if (k > (P.safety === 'all' ? 1.1 : 1.5) && !r.barriers && S.cash > r.len * 200 * K()) { S.cash -= Math.round(r.len * CONFIG.barriersPerKm * costIdx()); r.barriers = true; }
      else if (k > 1.5 && !r.lighting && S.cash > r.len * 200 * K()) { S.cash -= Math.round(r.len * CONFIG.lightingPerKm * costIdx()); r.lighting = true; }
      else if (r.lanes < maxLanes(r) && r.vol / roadCap(r) > 0.9 && S.cash > costLanes(r) * 2) { const p = lanePlan(r); S.cash -= p.total; r.cost += p.total; addLane(r, p); }
    }
    if ((P.review ? m % P.review === 0 : m % 12 === 6) && r.kind === 'road' && !(r.contract && r.contract.type === 'shadow')) {
      // tolls follow the tariff; answer a rival road between the same towns by matching its toll (the gouger does not bother)
      const rv = P.toll <= 1 && S.roads.find((q) => q.owner && q.owner !== 'rcv' && q.kind === 'road' && isOpen(q) && ((q.a === r.a && q.b === r.b) || (q.a === r.b && q.b === r.a)));
      const tgt = tariffTolls(r).car;
      if (rv && rv.tollCar < tgt) { r.own = true;   // answer a rival on the same route by matching its toll
 r.tollCar = Math.max(1, rv.tollCar); r.tollLorry = Math.max(1, rv.tollLorry); }
      else { r.own = false; applyTariff(r, false); }   // the bot re-applies its tariff in full at each review, as a player can from the Office   // back on the tariff in one step, as the road's page does
    }
  }
  const coName = (k) => (k === 'me' ? 'player' : k);
  const coAlive = () => S.companies.filter((c) => !c.gone && !c.bust);
  const wasBust = new Set(), wasRescued = new Map();
  stats.events = [];
  if (!window.__botToast) { window.__botToast = true; const ot = window.toast; window.toast = function (msg, type, onTap) { if (window.__botEvents && /gone bust|taken over|has taken over|collapse|written off|nationalis|Select Committee|Monopolies Commission has ordered/.test(msg)) window.__botEvents.push(fmtDate(BT.S.m) + ' ' + msg); return ot(msg, type, onTap); }; }
  window.__botEvents = stats.events;
  for (let m = 0; m < months; m++) {
    const building = !(P.stopAt && m >= P.stopAt);
    if (P.build && building && m % P.every === 0 && mine().filter((r) => r.status === 'act' || r.status === 'build').length < P.par) tryBuild();
    if (P.stopAt && m >= P.stopAt) while (S.loan >= (10000 * K()) && S.cash > (25000 * K())) { S.loan -= (10000 * K()); S.cash -= (10000 * K()); }
    if (P.build) {
      for (const t of [...S.tenders]) {
        if (t.type === 'relet') { const rr = S.roads.find((x) => x.id === t.road); if (rr && !rr.owner && !t.myBid && S.cash > t.fair) { t.bid = t.fair; BT.ACTIONS.submitBid({ id: t.id }); } continue; }
        if (t.invite === 'me') { if (S.cash > tenderNeed({ ...t, bid: t.fair }) + (15000 * K()) && acceptInvite(t)) stats.invites++; else declineInvite(t); continue; }
        if (t.myTried) continue;
        if (S.cash > tenderNeed(t) + (20000 * K())) { t.myTried = true; BT.ACTIONS.submitBid({ id: t.id }); BT.ACTIONS.closeModal(); if (S.roads.some((r) => !r.owner && r.contract && r.a === t.a && r.b === t.b)) stats.tenderWon++; else stats.tenderLost++; }
      }
      for (const r of mine()) look(r, m);
      while (S.cash < (2000 * K()) && S.loan + (10000 * K()) <= limit()) { S.loan += (10000 * K()); S.cash += (10000 * K()); }   // stay out of the red so work carries on
      // in trouble with the bank: sell the weakest road and pay down the loan
      if (typeof notchOf === 'function' && (P.borrow < 1 || !building) && m % 6 === 0 && notchOf(null) <= 1 && debtOf(null) > creditLimit(null) && creditBook(null).cover < 1.2) {
        const open = mine().filter((r) => r.status === 'open' && !(r.contract && r.contract.type === 'dandb'));
        if (open.length >= 2) { const w = open.sort((a, b) => regReturn(a) - regReturn(b))[0], os = askOffers(w, true); if (os.length) { acceptOffer(os[0].id); stats.sold = (stats.sold || 0) + 1; while (S.loan >= (10000 * K()) && S.cash > (15000 * K())) { S.loan -= (10000 * K()); S.cash -= (10000 * K()); } } }
      }
      if (typeof notchOf === 'function' && notchOf(null) <= 2 && P.borrow < 1) while (S.loan >= (10000 * K()) && S.cash > (12000 * K()) + exposure()) { S.loan -= (10000 * K()); S.cash -= (10000 * K()); }   // pay down debt when the grade slips
      if (P.cafes && m % 12 === 3) for (const r of mine()) if (r.kind === 'road' && isOpen(r) && r.len > 12 && !r.services.cafe && S.cash > svcCost('cafe') * 4) { S.cash -= svcCost('cafe'); r.services.cafe = true; }
      if (S.cash > (150000 * K()) && S.loan >= (10000 * K())) { S.loan -= (10000 * K()); S.cash -= (10000 * K()); }
      if (P.borrow >= 1 && building) while (S.loan + (10000 * K()) <= limit() && S.cash < (400000 * K())) { S.loan += (10000 * K()); S.cash += (10000 * K()); }   // borrows to the limit
      S.offers = [];
    }
    if (opts.report != null && m % 24 === 0) {   // commission a report and act on what it says (not new roads: tryBuild takes those)
      const L = REPORT_LEVELS[opts.report];
      if (S.cash > reportCost(L) * 3 || P.reader) { commissionReport(opts.report); stats.reports = (stats.reports || 0) + 1; stats.reportSpend = (stats.reportSpend || 0) + reportCost(L);
        S.report.items.forEach((it, k) => { if (['tariff', 'lanes', 'std', 'resurface', 'bridge'].includes(it.kind)) repAct(k); else if (it.kind === 'safety') { const r = S.roads.find((q) => q.id === it.id); if (r && !r.barriers && S.cash > r.len * CONFIG.barriersPerKm * costIdx() * 2) { S.cash -= Math.round(r.len * CONFIG.barriersPerKm * costIdx()); r.barriers = true; } } }); }
    }
    if (opts.float && !S.listed && canFloat() && yearOf(S.m) >= (opts.floatYear || 0)) { floatCo(opts.float); stats.floatAt = yearOf(S.m); stats.floatCash = S.listed ? floatCash(opts.float) : 0; }
    lateBot();
    BT.monthTick(); lateBot();
    if (S.bid && S.bid.whole) { stats.bids = (stats.bids || 0) + 1; wholeBidResolve('fight'); if (S.bid && S.bid.deal) { wholeDeal(); stats.deals = (stats.deals || 0) + 1; } }
    if (S.bid) { stats.bids = (stats.bids || 0) + 1; bidResolve(opts.bid !== 'accept'); }
    if (S.wtLetter) {   // heavier lorries: strengthen busy roads, weight-limit quiet ones (or opts.wt for the bridge test)
      for (const x of S.wtLetter.roads) { const r = S.roads.find((q) => q.id === x.id); if (!r) continue; const pol = opts.wt || (P.maint === 'min' ? 'risk' : 'smart');
        x.ch = pol === 'smart' ? (r.lorries > 100 || S.cash > strengthenCost(r) * 3 ? 'strengthen' : 'limit') : pol; }
      wtDone(); stats.wt = (stats.wt || 0) + 1;
    }
    BT.NOTICES.q = []; BT.NOTICES.cur = null; BT.UI.held = null;
    if (!document.getElementById('modal').classList.contains('hidden')) BT.ACTIONS.closeModal();
    for (const c of S.companies) { if (c.bust && !wasBust.has(c.id)) { wasBust.add(c.id); stats.busts++; } if (c.rescuedAt != null && wasRescued.get(c.id) !== c.rescuedAt) { wasRescued.set(c.id, c.rescuedAt); stats.rescues++; } }
    if (S.flags.nationalised && !stats.nationalised.some((x) => x.k === 'me' && x.m === S.natAt)) stats.nationalised.push({ k: 'me', m: S.natAt, champion: !!S.champion, rep: Math.round(S.rep) });
    for (const c of S.companies) if (c.natAt != null && !stats.nationalised.some((x) => x.k === c.id)) stats.nationalised.push({ k: c.id, m: c.natAt, champion: !!c.champion, rep: Math.round(c.rep) });
    for (const [id, e] of standingEnts()) if (e.committee && e.committee.from === S.m) stats.committees.push({ k: id || 'me', y: yearOf(S.m), why: e.committee.why });
    if (S.over) { stats.log.push('PLAYER BANKRUPT in ' + fmtDate(S.m)); break; }
    if (typeof notchOf === 'function') {
      const n = notchOf(null); if (stats.low == null || n < stats.low) { stats.low = n; stats.lowAt = yearOf(S.m); }
      if (S.loan > 0) { stats.rates = stats.rates || {}; const k = RATINGS[n]; stats.rates[k] = stats.rates[k] || []; stats.rates[k].push(loanRateNow() - bankRate()); }
      stats.peakDebt = Math.max(stats.peakDebt || 0, debtOf(null));
    }
    if (S.m % 12 === 0 && typeof capitalNow === 'function' && S.m > 0) {   // version 6.3: money and towns, by decade
      const H = S.history.slice(-12), pt = H.reduce((s, h) => s + h.inc - h.exp - (h.tax || 0), 0), inc = H.reduce((s, h) => s + h.inc, 0), ex = H.reduce((s, h) => s + h.exp, 0);
      const cap = capitalNow(null), y = Math.floor(yearOf(S.m)) - 1, dec = Math.floor(y / 10) * 10, M = stats.money || (stats.money = {}), d = M[dec] || (M[dec] = { roce: [], ir: [], pt: [], cash: [], london: [] });
      const ref = bcpk() * 30, lon = S.towns.find((t) => t.name === 'London');
      if (cap > 0) d.roce.push(pt / cap); if (ex > 0) d.ir.push(inc / ex); d.pt.push(pt / ref); d.cash.push(S.cash / ref); if (lon) d.london.push(lon.pop);
      stats.tax = (stats.tax || 0) + H.reduce((s, h) => s + (h.tax || 0), 0) / ref; stats.ptSum = (stats.ptSum || 0) + Math.max(0, pt + H.reduce((s, h) => s + (h.tax || 0), 0)) / ref;
    }
    if (S.m % 12 === 0) {
      const sh = trafficShares();
      for (const k in sh) { stats.maxShare[k] = Math.max(stats.maxShare[k] || 0, sh[k]); if (sh[k] > 0.7) stats.yearsOver70[k] = (stats.yearsOver70[k] || 0) + 1; }
      // market price level: vehicle-weighted toll against the suggested toll
      let w = 0, x = 0;
      for (const r of S.roads) { if (r.kind !== 'road' || !isOpen(r) || (r.contract && r.contract.type === 'shadow')) continue; const v = r.cars + r.lorries, sg = BT.suggestTolls(r).car; w += v; x += v * r.tollCar / Math.max(1, sg); }
      if (w) stats.priceRatio.push(x / w);
      if (S.m % 60 === 0) {
        const open = S.roads.filter((r) => r.kind === 'road' && (r.status === 'open' || r.status === 'works'));
        const cos = coAlive(), top = cos.map((c) => coValue(c, true).value).sort((a, b) => b - a);
        stats.log.push(`${yearOf(S.m)}: you ${open.filter((r) => !r.owner).length}/${open.length} roads, share ${Math.round((sh.me || 0) * 100)}%, worth £${Math.round(myValue() / 1000)}k vs top rival £${Math.round((top[0] || 0) / 1000)}k, rivals ${cos.length}, opinion ${Math.round(S.rep)}, govt ${Math.round(S.gov)} (${partyNow().short}), loan £${Math.round(S.loan / 1000)}k`);
      }
    }
  }
  const sh = trafficShares(), cos = coAlive(), top = cos.map((c) => coValue(c, true).value).sort((a, b) => b - a);
  const open = S.roads.filter((r) => r.kind === 'road' && (r.status === 'open' || r.status === 'works'));
  return {
    strategy, seed, diff, year: yearOf(S.m), over: !!S.over,
    myRoads: open.filter((r) => !r.owner).length, allRoads: open.length, myShare: sh.me || 0,
    myValue: myValue(), topRival: top[0] || 0, ratio: (top[0] || 0) > 0 ? myValue() / top[0] : null,
    rivalsAlive: cos.length, busts: stats.busts, rescues: stats.rescues,
    yearsOver70: stats.yearsOver70, maxShare: stats.maxShare,
    priceAvg: stats.priceRatio.length ? stats.priceRatio.reduce((a, b) => a + b, 0) / stats.priceRatio.length : null,
    priceMin: stats.priceRatio.length ? Math.min(...stats.priceRatio) : null, priceMax: stats.priceRatio.length ? Math.max(...stats.priceRatio) : null,
    opinion: S.rep, stance: S.gov, level: stanceLevel(S.gov), champion: !!S.champion, committee: !!S.committee, capped: S.roads.some((r) => !r.owner && (r.tollCap || r.comCap)),
    party: partyNow().name, committees: stats.committees, nationalised: stats.nationalised,
    rivals: S.companies.map((c) => ({ id: c.id, alive: !c.gone && !c.bust, roads: roadsOf(c).length, rep: Math.round(c.rep), gov: Math.round(c.gov), champion: !!c.champion, rating: typeof ratingOf === 'function' ? ratingOf(c) : null })),
    relief: stats.relief || 0, divests: S.divests || 0, rivalDivests: stats.rivalDivests || 0,
    cards: (S.cards || []).map((c) => ({ ch: c.ch, grade: c.grade, total: Math.round(c.total), worth: Math.round(c.worth), opinion: Math.round(c.opinion), safety: Math.round(c.safety), reach: Math.round(c.reach), towns: c.towns, want: c.want })),
    reports: stats.reports || 0, reportSpend: stats.reportSpend || 0, listed: S.listed ? { frac: S.listed.frac, price: sharePrice(), price0: S.listed.price0, at: stats.floatAt, raised: stats.floatCash, lastDiv: S.listed.lastDiv || 0 } : null, bids: stats.bids || 0, takenOver: !!S.over && !!S.listed,
    built: stats.built, sold: stats.sold || 0, tenderWon: stats.tenderWon, tenderLost: stats.tenderLost, invites: stats.invites,
    rating: typeof ratingOf === 'function' ? ratingOf(null) : null, ratingLow: stats.low != null ? RATINGS[stats.low] + ' in ' + stats.lowAt : null, notch: typeof notchOf === 'function' ? notchOf(null) : null, lowNotch: stats.low,
    spreads: stats.rates ? Object.fromEntries(Object.entries(stats.rates).map(([k, v]) => [k, +(v.reduce((a, x) => a + x, 0) / v.length * 100).toFixed(2)])) : null, peakDebt: stats.peakDebt || 0,
    log: stats.log, events: stats.events,
    late: S.late ? { log: S.late.log, proj: S.late.proj, rev: S.rev ? { g: S.rev.g, r: S.rev.r } : null, fund: S.companies.some((c) => c.id === 'mf'), deals: stats.deals || 0, bids: stats.bids || 0, lost: S.roads.filter((r) => r.exMe).length } : null,
    money: stats.money ? Object.fromEntries(Object.entries(stats.money).map(([k, d]) => { const mean = (a) => (a.length ? a.reduce((s, x) => s + x, 0) / a.length : null); return [k, { roce: mean(d.roce), ir: mean(d.ir), pt: mean(d.pt), cash: mean(d.cash), london: d.london.length ? Math.max(...d.london) : null, londonMin: d.london.length ? Math.min(...d.london) : null, n: d.roce.length }]; })) : null,
    taxShare: stats.ptSum ? stats.tax / stats.ptSum : 0, windfall: (S.flags.windfall || 0) / (bcpk() * 30), failures: S.flags.failures || 0,
    str: typeof strStats === 'function' ? (() => { const st = strStats(); return { health: Math.round(st.health), poor: st.poor, limited: st.limited, pol: S.strPol }; })() : null,
    towns: typeof townPopNoRoads === 'function' ? (() => { const T = S.towns, r = T.map((t, i) => t.pop / townPopNoRoads(i)); return { tot: Math.round(T.reduce((s, t) => s + t.pop, 0)), table: Math.round(S.pop0Tot * tabAt(CONFIG.popIndex, yNow())), maxBoost: +Math.max(...r).toFixed(2), minBoost: +Math.min(...r).toFixed(2), lift: +nationalOutputLift().toFixed(3), econMax: +Math.max(...T.map((t) => t.econ || 1)).toFixed(2) }; })() : null,
    net: (() => {   // how far the networks have grown: junctions and bypasses, and journeys using two or more toll roads
      UI.netStats = true; const A = assign(); UI.netStats = false; const N = S.towns.length;
      const jMine = S.junctions.filter((j) => j.on && j.on.some((id) => { const r = S.roads.find((q) => q.id === id); return r && !r.owner; })).length;
      return { pricing: CONFIG.pricing, networks: !!opts.networks, branches: stats.branches || 0, calls: stats.calls || 0, rivalCalls: S.companies.reduce((t, c) => t + (c.calls || 0), 0), bypasses: stats.bypasses || 0, junctions: S.junctions.length, myJunctions: jMine,
        rivalBranches: S.companies.reduce((s, c) => s + (c.branches || 0), 0), rivalBypasses: S.companies.reduce((s, c) => s + (c.bypasses || 0), 0),
        multiShare: A.stats && A.stats.trips ? +(A.stats.multi / A.stats.trips).toFixed(3) : 0, tollTrips: A.stats ? Math.round(A.stats.trips) : 0 };
    })(),
    op: (() => { const o = opinionParts(null); return { safety: +o.safety.toFixed(1), value: +o.value.toFixed(1), price: +o.price.toFixed(1), rel: +o.rel.toFixed(1), local: +o.local.toFixed(1), target: +o.target.toFixed(1), rho: +o.rho.toFixed(2), risk: +o.risk.toFixed(2), cond: Math.round(o.cond), shut: +o.shut.toFixed(3), cong: +o.cong.toFixed(2) }; })(),
  };
};
