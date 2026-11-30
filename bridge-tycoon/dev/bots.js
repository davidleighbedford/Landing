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
  BT.seedRandom(seed * 7919 + 13);
  localStorage.clear();
  BT.initState(BT.newGameState(opts.region || 0, diff)); BT.S.coName = 'Bot Roads Ltd'; BT.S.v5 = 1;
  BT.settleTraffic(); primeProfits();
  const S = BT.S, T = S.towns, reg = BT.M.regions[opts.region || 0];
  const P = {
    none:       { build: false },
    cautious:   { build: true, every: 3, par: 1, payback: 9,  borrow: 0.5, toll: 1.0, maint: 'good', safety: 'some' },
    aggressive: { build: true, every: 1, par: 3, payback: 15, borrow: 1.0, toll: 1.0, maint: 'good', safety: 'none' },
    fair:       { build: true, every: 1, par: 3, payback: 15, borrow: 0.75, toll: 0.95, maint: 'best', safety: 'some', review: 3, cafes: true },
    gouger:     { build: true, every: 1, par: 3, payback: 15, borrow: 1.0, toll: 1.5, maint: 'min', safety: 'none' },
    splurge:    { build: true, every: 1, par: 3, payback: 15, borrow: 1.0, toll: 1.0, maint: 'good', safety: 'none', stopAt: 156 },
  }[strategy];
  const mine = () => S.roads.filter((r) => !r.owner);
  const limit = () => (typeof loanLimit === 'function' ? loanLimit() : 50000);
  const stats = { built: 0, tenderWon: 0, tenderLost: 0, invites: 0, busts: 0, rescues: 0, nationalised: [], committees: [], yearsOver70: {}, maxShare: {}, priceRatio: [], log: [] };
  const linked = (i, j) => S.roads.some((r) => r.kind === 'road' && ((r.a === i && r.b === j) || (r.a === j && r.b === i))) || S.trunks.some((r) => (r.a === i && r.b === j) || (r.a === j && r.b === i));
  const stdNow = () => (S.m > 180 ? 1 : 0);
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
    let best = null;
    for (const [i, j] of candidates()) {
      const pts = [[T[i].x, T[i].y], [T[j].x, T[j].y]], an = BT.analyseRoute(pts, stdNow(), {});
      if (!an.valid) continue;
      const rk = BT.riskAssess(an, 'target', false, { mine: true, std: stdNow() });
      if (rk.high + exposure() > S.cash + (limit() - S.loan) * P.borrow) continue;
      const hyp = BT.hypRoad(pts, stdNow(), {}, i, j, 'preview', an), sg = BT.suggestTolls(hyp);
      hyp.tollCar = Math.max(1, Math.round(sg.car * P.toll)); hyp.tollLorry = Math.max(1, Math.round(sg.lorry * P.toll));
      const v = BT.assign(hyp).road.preview || { cars: 0, lorries: 0 };
      hyp.cars = v.cars; hyp.lorries = v.lorries; const m = roadMonthly(hyp), net = (m.inc + m.svc - m.run) * 12;
      const pay = rk.upfront / Math.max(1, net);
      if (pay < P.payback && (!best || pay < best.pay)) best = { i, j, pts, an, rk, sg, pay, std: stdNow() };
    }
    if (!best) return;
    while (S.cash < best.rk.high + exposure() + 3000 && S.loan + 10000 <= limit() * P.borrow + 1) { S.loan += 10000; S.cash += 10000; }
    if (S.cash < best.rk.upfront + 2000) return;
    const car = Math.max(1, Math.round(best.sg.car * P.toll)), lorry = Math.max(1, Math.round(best.sg.lorry * P.toll));
    const r = BT.makeRoad({ a: best.i, b: best.j, pts: best.pts, std: best.std, choices: best.an.choices, status: 'act', sm: best.rk.actM, smTotal: best.rk.actM, buildMonths: best.an.months, cost: best.rk.upfront, tollCar: car, tollLorry: lorry });
    r.risk = makeRegister(best.an, 'target', false, { mine: true, std: best.std }); BT.prepRoad(r); r.limit = BT.designSpeed(r);
    if (parliament().capNew) { r.tollCap = Math.max(1, best.sg.car); r.tollCar = Math.min(r.tollCar, r.tollCap); r.tollLorry = Math.min(r.tollLorry, r.tollCap * 2); }
    S.cash -= best.rk.upfront; S.roads.push(r); stats.built++; if (typeof commitCredit === 'function') commitCredit(null, r);
  }
  function look(r, m) {
    if (r.status !== 'open' && r.status !== 'works') return;
    if (P.maint === 'min') { r.maint = false; if (r.cond < 15) { const c = costResurface(r); if (S.cash > c) { S.cash -= c; r.cond = 100; } } }
    else { r.maint = true; if (r.cond < (P.maint === 'best' ? 60 : 45)) { const c = costResurface(r); if (S.cash > c) { S.cash -= c; r.cond = 100; } } }
    if (P.review && m % P.review === 0 && r.lanes < 3 && r.vol / roadCap(r) > 0.95 && S.cash > costLanes(r) * 1.5) { S.cash -= costLanes(r); r.lanes++; r.cost += costLanes(r); }
    if (m % 12 === 0 && P.safety !== 'none') {
      const k = BT.riskOf(r);
      if (P.safety === 'all' && !r.lighting && S.cash > r.len * 150) { S.cash -= Math.round(r.len * CONFIG.lightingPerKm * costIdx()); r.lighting = true; }
      else if (k > (P.safety === 'all' ? 1.1 : 1.5) && !r.barriers && S.cash > r.len * 200) { S.cash -= Math.round(r.len * CONFIG.barriersPerKm * costIdx()); r.barriers = true; }
      else if (k > 1.5 && !r.lighting && S.cash > r.len * 200) { S.cash -= Math.round(r.len * CONFIG.lightingPerKm * costIdx()); r.lighting = true; }
      else if (r.lanes < 3 && r.vol / roadCap(r) > 0.9 && S.cash > costLanes(r) * 2) { S.cash -= costLanes(r); r.lanes++; }
    }
    if ((P.review ? m % P.review === 0 : m % 12 === 6) && r.kind === 'road' && !(r.contract && r.contract.type === 'shadow')) {
      const sg = BT.suggestTolls(r);
      r.tollCar = Math.max(1, Math.min(tollCapOf(r), Math.round(sg.car * P.toll))); r.tollLorry = Math.max(1, Math.min(tollCapOf(r, true), Math.round(sg.lorry * P.toll)));
      // answer a rival road between the same towns by matching its toll (the gouger does not bother)
      const rv = P.toll <= 1 && S.roads.find((q) => q.owner && q.owner !== 'rcv' && q.kind === 'road' && isOpen(q) && ((q.a === r.a && q.b === r.b) || (q.a === r.b && q.b === r.a)));
      if (rv && rv.tollCar < r.tollCar) { r.tollCar = Math.max(1, rv.tollCar); r.tollLorry = Math.max(1, rv.tollLorry); }
    }
  }
  const coName = (k) => (k === 'me' ? 'player' : k);
  const coAlive = () => S.companies.filter((c) => !c.gone && !c.bust);
  const wasBust = new Set(), wasRescued = new Map();
  stats.events = [];
  if (!window.__botToast) { window.__botToast = true; const ot = window.toast; window.toast = function (msg, type, onTap) { if (window.__botEvents && /gone bust|taken over|has taken over|collapse|written off|nationalis|Select Committee/.test(msg)) window.__botEvents.push(fmtDate(BT.S.m) + ' ' + msg); return ot(msg, type, onTap); }; }
  window.__botEvents = stats.events;
  for (let m = 0; m < months; m++) {
    const building = !(P.stopAt && m >= P.stopAt);
    if (P.build && building && m % P.every === 0 && mine().filter((r) => r.status === 'act' || r.status === 'build').length < P.par) tryBuild();
    if (P.stopAt && m >= P.stopAt) while (S.loan >= 10000 && S.cash > 25000) { S.loan -= 10000; S.cash -= 10000; }
    if (P.build) {
      for (const t of [...S.tenders]) {
        if (t.type === 'relet') { const rr = S.roads.find((x) => x.id === t.road); if (rr && !rr.owner && !t.myBid && S.cash > t.fair) { t.bid = t.fair; BT.ACTIONS.submitBid({ id: t.id }); } continue; }
        if (t.invite === 'me') { if (S.cash > tenderNeed({ ...t, bid: t.fair }) + 15000 && acceptInvite(t)) stats.invites++; else declineInvite(t); continue; }
        if (t.myTried) continue;
        if (S.cash > tenderNeed(t) + 20000) { t.myTried = true; BT.ACTIONS.submitBid({ id: t.id }); BT.ACTIONS.closeModal(); if (S.roads.some((r) => !r.owner && r.contract && r.a === t.a && r.b === t.b)) stats.tenderWon++; else stats.tenderLost++; }
      }
      for (const r of mine()) look(r, m);
      while (S.cash < 2000 && S.loan + 10000 <= limit()) { S.loan += 10000; S.cash += 10000; }   // stay out of the red so work carries on
      // in trouble with the bank: sell the weakest road and pay down the loan
      if (typeof notchOf === 'function' && (P.borrow < 1 || !building) && m % 6 === 0 && notchOf(null) <= 1 && debtOf(null) > creditLimit(null) && creditBook(null).cover < 1.2) {
        const open = mine().filter((r) => r.status === 'open' && !(r.contract && r.contract.type === 'dandb'));
        if (open.length >= 2) { const w = open.sort((a, b) => regReturn(a) - regReturn(b))[0], os = askOffers(w, true); if (os.length) { acceptOffer(os[0].id); stats.sold = (stats.sold || 0) + 1; while (S.loan >= 10000 && S.cash > 15000) { S.loan -= 10000; S.cash -= 10000; } } }
      }
      if (typeof notchOf === 'function' && notchOf(null) <= 2 && P.borrow < 1) while (S.loan >= 10000 && S.cash > 12000 + exposure()) { S.loan -= 10000; S.cash -= 10000; }   // pay down debt when the grade slips
      if (P.cafes && m % 12 === 3) for (const r of mine()) if (r.kind === 'road' && isOpen(r) && r.len > 12 && !r.services.cafe && S.cash > svcCost('cafe') * 4) { S.cash -= svcCost('cafe'); r.services.cafe = true; }
      if (S.cash > 150000 && S.loan >= 10000) { S.loan -= 10000; S.cash -= 10000; }
      if (P.borrow >= 1 && building) while (S.loan + 10000 <= limit() && S.cash < 400000) { S.loan += 10000; S.cash += 10000; }   // borrows to the limit
      S.offers = [];
    }
    BT.monthTick();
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
    built: stats.built, sold: stats.sold || 0, tenderWon: stats.tenderWon, tenderLost: stats.tenderLost, invites: stats.invites,
    rating: typeof ratingOf === 'function' ? ratingOf(null) : null, ratingLow: stats.low != null ? RATINGS[stats.low] + ' in ' + stats.lowAt : null, notch: typeof notchOf === 'function' ? notchOf(null) : null, lowNotch: stats.low,
    spreads: stats.rates ? Object.fromEntries(Object.entries(stats.rates).map(([k, v]) => [k, +(v.reduce((a, x) => a + x, 0) / v.length * 100).toFixed(2)])) : null, peakDebt: stats.peakDebt || 0,
    log: stats.log, events: stats.events,
    op: (() => { const o = opinionParts(null); return { safety: +o.safety.toFixed(1), value: +o.value.toFixed(1), price: +o.price.toFixed(1), rel: +o.rel.toFixed(1), local: +o.local.toFixed(1), target: +o.target.toFixed(1), rho: +o.rho.toFixed(2), risk: +o.risk.toFixed(2), cond: Math.round(o.cond), shut: +o.shut.toFixed(3), cong: +o.cong.toFixed(2) }; })(),
  };
};
