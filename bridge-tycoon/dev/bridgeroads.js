// Road by road: at the 1964 rise, what each choice costs over the next 25 years on each road at risk,
// in the game's own numbers (expected values, no dice).
window.runBridgeRoads = function (seed) {
  runBot('fair', seed, 1, 707, {});
  S.m = 711; const rows = [];
  for (const r of S.roads) {
    if (r.owner || r.kind !== 'road' || r.status !== 'open' || (r.wtOk || 24) >= 32) continue;
    const weak = roadBridges(r).filter((b) => bridgeRisk(b.cls, builtYear(r), r.cond) >= 0.3); if (!weak.length) continue;
    r.wtWeak = weak;
    const C = strengthenCost(r), monthInc = r.inc + r.svc, lorryYear = r.lorries * r.tollLorry / 240 * 365, Y = 25;
    const strengthen = C + 3 * monthInc * 0.35;                             // three months at 30 mph
    const limit = lorryYear * Y * WT_LIMIT_KEEP + WT_LIMIT_OPINION * monthInc * 12 * Y;   // lorries gone, and what the villages think
    let pNot = 1, risk = 0; for (let y = 0; y < Y; y++) { risk += pNot * WT_RISK_P * (C * WT_RISK_COST + 3 * monthInc); pNot *= 1 - WT_RISK_P; }
    const best = Object.entries({ strengthen, limit, risk }).sort((a, b) => a[1] - b[1])[0][0];
    const smart = r.lorries > 100 ? 'strengthen' : 'limit';
    rows.push({ road: roadName(r), lorries: Math.round(r.lorries), C, strengthen: Math.round(strengthen), limit: Math.round(limit), risk: Math.round(risk), best, smart });
  }
  return rows;
};
