// Panel sweep: after a long bot game, open every panel for every road, company and town,
// press the everyday buttons, and report anything that throws or draws the error note.
// Run with dev/sweep.py. Not part of the game.
window.runSweep = function () {
  const S = BT.S, bad = [], seen = new Set();
  const check = (what) => {
    const html = document.getElementById('panelBody').innerHTML;
    if (/Something went wrong/.test(html) && !seen.has(what)) { seen.add(what); bad.push('panel error: ' + what); }
  };
  const errs = [];
  const oe = console.error; console.error = (...a) => { errs.push(String(a[0] && a[0].stack || a[0]).slice(0, 300)); oe.apply(console, a); };
  const tryDo = (what, f) => { try { f(); } catch (e) { bad.push(what + ': ' + (e.stack || e).toString().slice(0, 300)); } };
  // every panel type
  for (const t of ['companies', 'contracts', 'finances', 'goals', 'menu', 'help', 'regions', 'standing', 'roads']) tryDo('open ' + t, () => { openPanel(t); check(t); });
  for (const co of S.companies) tryDo('company ' + co.id, () => { openPanel('company', co.id); check('company ' + co.id); });
  for (let i = 0; i < S.towns.length; i += 7) tryDo('town ' + i, () => { openPanel('town', i); check('town ' + S.towns[i].name); });
  for (const r of [...S.roads]) tryDo('road ' + r.id, () => { selectRoad(r.id); check(`road ${roadName(r)} (${r.owner || 'mine'}, ${r.status}, ${r.contract ? r.contract.type : 'no contract'})`); });
  // everyday buttons on your own roads
  S.cash += 5e6;
  for (const r of S.roads.filter((x) => !x.owner && (x.status === 'open' || x.status === 'works')).slice(0, 12)) {
    const A = BT.ACTIONS, d = { id: r.id };
    tryDo('toll ' + r.id, () => { A.toll({ ...d, k: 'car', d: 1 }); A.toll({ ...d, k: 'lorry', d: -1 }); });
    tryDo('limit ' + r.id, () => A.limit({ ...d, d: 1 }));
    tryDo('maint ' + r.id, () => { A.maint({ ...d, v: '0' }); A.maint({ ...d, v: '1' }); });
    tryDo('resurface ' + r.id, () => A.resurface(d));
    tryDo('light ' + r.id, () => { if (!r.lighting) A.upLight(d); });
    tryDo('barrier ' + r.id, () => { if (!r.barriers) A.upBarrier(d); });
    tryDo('lanes ' + r.id, () => { if (r.status === 'open' && costLanes(r) != null) A.upLanes(d); });
    if (r.kind === 'road') tryDo('service ' + r.id, () => { if (!r.services.petrol) A.svcAdd({ ...d, k: 'petrol' }); A.svcDel({ ...d, k: 'petrol' }); });
    if (r.kind === 'road') tryDo('realign ' + r.id, () => { A.realign(d); A.cancelMode(); });
    check('after buttons ' + roadName(r));
  }
  tryDo('borrow', () => { BT.ACTIONS.borrow(); BT.ACTIONS.repay(); });
  tryDo('bonds', () => { if (notchOf(null) >= 3) { BT.ACTIONS.bondStep({ d: 1 }); BT.ACTIONS.bondIssue(); const b = S.bonds[0]; if (b) BT.ACTIONS.bondRedeem({ v: b.id }); } openPanel('finances'); check('finances after bonds'); });
  tryDo('sell ask', () => { const r = S.roads.find((x) => !x.owner && x.status === 'open'); if (r) { BT.ACTIONS.roadSellAsk({ id: r.id }); BT.ACTIONS.closeModal(); } });
  for (const k of REG_SORT.map((x) => x[0])) tryDo('register sort ' + k, () => { openPanel('roads'); BT.ACTIONS.regSort({ v: k }); check('register ' + k); });
  // the Office, the tariff, kit and full screen (phases 3 and 4)
  tryDo('office', () => { BT.ACTIONS.office(); for (const [k] of OFFICE_TABS) { BT.ACTIONS.officeTab({ v: k }); check('office ' + k); } if (BT.UI.speed !== 0) throw new Error('office did not pause'); BT.ACTIONS.closePanel(); });
  tryDo('tariff', () => { openPanel('roads'); BT.ACTIONS.tarLv({ d: 1 }); BT.ACTIONS.tarLv({ d: -1 }); BT.ACTIONS.tarLorry({ v: '2.2' }); BT.ACTIONS.tarLorry({ v: '1.8' }); BT.ACTIONS.tarLocal({ v: '1' }); BT.ACTIONS.tarSeason({ v: '1' }); BT.ACTIONS.tarMaint({ v: '1' }); BT.ACTIONS.tarResurf({ v: '50' }); BT.ACTIONS.kitAuto({ v: '1' }); BT.ACTIONS.kitAll(); BT.ACTIONS.tarAll(); check('tariff'); });
  tryDo('road tolls', () => { const r = S.roads.find((x) => !x.owner && x.status === 'open' && !(x.contract && x.contract.type === 'shadow')); if (!r) return; selectRoad(r.id); BT.ACTIONS.toll({ id: r.id, k: 'car', d: 1 }); if (!r.own) throw new Error('toll press did not set own price'); BT.ACTIONS.tollMode({ id: r.id, v: 'tariff' }); BT.ACTIONS.kitRoad({ id: r.id }); check('road ' + r.id); });
  for (const t of ['contracts', 'finances', 'companies']) tryDo('elastic ' + t, () => {
    openPanel(t);
    for (const el of [...document.querySelectorAll('#panelBody .elastic')]) {
      const v0 = +el.dataset.val; ELASTIC.hold(el, 1, 3000); const v1 = +el.dataset.val;
      if (v1 < v0 || v1 > +el.dataset.max) throw new Error('elastic up went wrong ' + el.dataset.el);
      ELASTIC.hold(el, -1, 60000); if (+el.dataset.val !== +el.dataset.min) throw new Error('elastic did not stop at its minimum ' + el.dataset.el);
      ELASTIC.release(el);
    }
    const e2 = document.querySelector('#panelBody .elastic i'); if (e2 && !/translateX\(0px\)|^$/.test(e2.style.transform)) throw new Error('handle did not spring back');
    check('elastic ' + t);
  });
  tryDo('loan slider', () => { openPanel('finances'); BT.ACTIONS.loanStep({ d: 1 }); const l0 = S.loan; BT.ACTIONS.borrow(); if (S.loan < l0) throw new Error('borrow lowered the loan'); BT.ACTIONS.repay(); });
  tryDo('tariff tick', () => { const m = S.m; tariffTick(); techTick(); wtTick(); });
  tryDo('weight letter', () => { const r = S.roads.find((x) => !x.owner && x.kind === 'road' && x.status === 'open'); if (!r) return; r.wtWeak = roadBridges(r); S.wtLetter = { t: 38, at: S.m, roads: [{ id: r.id, ch: null }] }; showWeightLetter(); BT.ACTIONS.wtSet({ id: r.id, v: 'limit' }); BT.ACTIONS.wtDone(); if (!r.wtLim) throw new Error('weight limit not applied'); selectRoad(r.id); check('road with limit'); BT.ACTIONS.wtStrengthen({ id: r.id }); });
  for (const co of activeCos()) tryDo('dd ' + co.id, () => { BT.ACTIONS.coDD({ id: co.id }); });
  for (const lv of [0, 1, 2]) tryDo('report ' + lv, () => { S.cash = Math.max(0, S.cash) + 1e9; openPanel('reports'); BT.ACTIONS.repBuy({ v: lv }); check('reports ' + lv); if (!S.report || !S.report.items.length) throw new Error('empty report');
    S.report.items.forEach((it, k) => { if (it.kind !== 'road' && it.kind !== 'sell') { openPanel('reports'); BT.ACTIONS.repAct({ v: k }); } });
    const k = S.report.items.findIndex((it) => it.kind === 'road'); if (k >= 0) { openPanel('reports'); BT.ACTIONS.repAct({ v: k }); if (!UI.panel || UI.panel.type !== 'buildPreview') throw new Error('plan did not open'); check('plan from report'); BT.ACTIONS.cancelMode(); } });
  tryDo('road stepping', () => { const r = S.roads.find((x) => !x.owner && (x.status === 'open' || x.status === 'works')); if (!r) return; openPanel('roads'); BT.ACTIONS.selRoad({ id: r.id }); for (let k = 0; k < 4; k++) BT.ACTIONS.roadStep({ d: 1 }); BT.ACTIONS.roadStep({ d: -1 }); if (UI.panel.type !== 'road' || UI.panel.back !== 'roads') throw new Error('stepping lost its place'); check('stepped road'); });
  tryDo('stock exchange', () => { openPanel('finances'); check('finances stock'); if (canFloat()) { BT.ACTIONS.floatCo({ v: 0.49 }); check('floated'); const co = activeCos()[0]; if (co) { hostileBid(co, sharePrice() * 1.3); BT.ACTIONS.bidFight(); } stockTick(); openPanel('finances'); check('after bid'); } });
  tryDo('upgrade programme', () => { progInit(); openPanel('roads'); BT.ACTIONS.progShare({ v: '0.3' }); BT.ACTIONS.progWiden({ v: '0.85' }); check('programme'); const j = progJobs()[0]; if (j) { S.cash += j.cost * 2; BT.ACTIONS.progNow({ id: j.r.id }); BT.ACTIONS.progSkip({ id: (progJobs()[0] || j).r.id }); } const r = S.roads.find((x) => !x.owner && x.status === 'open'); if (r) { selectRoad(r.id); BT.ACTIONS.progRoad({ id: r.id, v: '0' }); check('road out of programme'); BT.ACTIONS.progRoad({ id: r.id, v: '1' }); } S.m = Math.ceil(S.m / 12) * 12 + 1; progTick(); });
  for (const v of ['mine', 'problems', 'traffic', 'all']) tryDo('map view ' + v, () => { setMapView(v); draw(); const r = S.roads.find((x) => !x.owner && problemOf(x)); if (r) { selectRoad(r.id); check('problem road ' + v); } });
  tryDo('goals by chapter', () => { openPanel('goals'); check('goals'); });
  tryDo('scorecard', () => { const c = cardScores(chapterNow() > 2 ? 2 : chapterNow()); if (!c || !isFinite(c.total)) throw new Error('bad scorecard'); showModal('test', cardHTML(c), [{ label: 'OK', act: 'closeModal' }]); BT.ACTIONS.closeModal(); });
  tryDo('month after buttons', () => { for (let k = 0; k < 3; k++) BT.monthTick(); });
  tryDo('save and load', () => { if (S.over) return; BT.saveGame(); const s = BT.loadGame(); BT.initState(s); BT.UI.base = assign(); });   // a game that has gone bust has no save to load
  for (const t of ['finances', 'roads', 'standing', 'contracts']) tryDo('reopen ' + t, () => { openPanel(t); check('reopen ' + t); });
  for (const r of S.roads.filter((x) => !x.owner).slice(0, 20)) tryDo('road again ' + r.id, () => { selectRoad(r.id); check('after reload ' + roadName(r)); });
  closePanel(); console.error = oe;
  return { bad, errs: [...new Set(errs)].slice(0, 12), roads: S.roads.length, mine: S.roads.filter((r) => !r.owner).length, contracts: S.roads.filter((r) => !r.owner && r.contract).map((r) => r.contract.type) };
};
