// Bridge Tycoon "hands-off" test: grow a big company with the fair bot, then leave it alone for years
// and see whether the company tariff and upkeep standard keep it in order without a single tap.
// policy 'tariff': every road on the company tariff, resurfacing below 50%, new kit fitted automatically.
// policy 'frozen': every road keeps the toll it had, no automatic resurfacing or kit (no company policy).
window.runHandsOff = function (seed, growYears, idleYears, policy) {
  if (!policy) return null;   // page.evaluate calls the function once when the script loads
  runBot('fair', seed, 1, growYears * 12, {});
  const S = BT.S, mine = () => S.roads.filter((r) => !r.owner && (r.status === 'open' || r.status === 'works'));
  const tolled = () => mine().filter((r) => !(r.contract && r.contract.type === 'shadow'));
  if (policy.startsWith('programme')) { Object.assign(S.tariff, { lv: 0.5, resurf: 50, kit: true, maint: true }); for (const r of mine()) { r.own = false; r.maint = true; r.maintOwn = false; } applyTariffAll(false); delete S.prog; progInit(); const sh = +policy.split(':')[1]; if (sh) { S.prog.share = sh; S.prog.budget = Math.max(0, lastYearProfit()) * sh; S.prog.left = S.prog.budget; } }   // version 6: the upgrade programme at 30% as well
  else if (policy === 'tariff') { Object.assign(S.tariff, { lv: 0.5, resurf: 50, kit: true, maint: true }); for (const r of mine()) { r.own = false; r.maint = true; r.maintOwn = false; } applyTariffAll(false); }
  else { Object.assign(S.tariff, { resurf: 0, kit: false }); for (const r of mine()) r.own = true; }
  const snap = () => {
    const t = tolled(), live = mine(), W = t.reduce((s, r) => s + r.cars + r.lorries, 0) || 1;
    const prof = live.reduce((s, r) => s + (r.inc + r.svc - r.run), 0) * 12;
    return { year: yearOf(S.m), roads: live.length, opinion: Math.round(S.rep), vr: +(t.reduce((s, r) => s + valueRatio(r) * (r.cars + r.lorries), 0) / W).toFixed(2),
      minCond: Math.round(Math.min(...live.map((r) => r.cond))), worn: live.filter((r) => r.cond < 35).length, behind: live.filter((r) => kitMissing(r, true).length).length,
      cap: +(live.reduce((s, r) => s + Math.min(2, (r.vol || 0) / roadCap(r)) * (r.cars + r.lorries), 0) / Math.max(1, live.reduce((s, r) => s + r.cars + r.lorries, 0))).toFixed(2), jammed: live.filter((r) => (r.vol || 0) / roadCap(r) > 1).length, fixable: live.filter((r) => (r.vol || 0) / roadCap(r) > 1 && (costLanes(r) != null || (r.kind === 'road' && costStd(r) != null))).length, works: live.filter((r) => r.status === 'works').length,
      realProfit: Math.round(prof / priceIdx()), committee: !!S.committee, rating: RATINGS[notchOf(null)], over: !!S.over };
  };
  const out = [snap()];
  for (let m = 0; m < idleYears * 12 && !S.over; m++) {
    BT.monthTick(); BT.NOTICES.q = []; BT.NOTICES.cur = null; BT.UI.held = null; S.offers = [];
    if (!document.getElementById('modal').classList.contains('hidden')) BT.ACTIONS.closeModal();
    if (S.m % 12 === 0) out.push(snap());
  }
  return out;
};
