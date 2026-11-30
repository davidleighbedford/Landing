// Valley or direct: on hill crossings, compare a straight road with the best route that winds round by a
// valley (one waypoint offset to either side), early on (1910, macadam) and later (1965, motor road).
window.runValley = function (n, lateM) {
  const LATE_M = lateM || 720;
  localStorage.clear(); BT.initState(BT.newGameState(0, 1)); BT.S.v5 = 1; BT.S.v5p = 4; BT.settleTraffic();
  const T = S.towns, pairs = [], rnd = mulberry(11);
  for (let k = 0; k < 40000 && pairs.length < n; k++) {
    const i = Math.floor(rnd() * T.length), j = Math.floor(rnd() * T.length); if (i >= j) continue;
    const d = PAIR_D[i][j]; if (d < 25 || d > 80 || T[i].pop < 8 || T[j].pop < 8) continue;
    const an = analyseRoute([[T[i].x, T[i].y], [T[j].x, T[j].y]], 0); if (!an.valid || an.runs.length) continue;
    if ((an.km.hills + an.km.mountains + an.km.moor) / an.len < 0.2) continue;
    if (pairs.some(([a, b]) => Math.hypot((T[a].x + T[b].x) / 2 - (T[i].x + T[j].x) / 2, (T[a].y + T[b].y) / 2 - (T[i].y + T[j].y) / 2) < 15)) continue;
    pairs.push([i, j]);
  }
  const evalRoute = (pts, i, j, std) => {
    const an = analyseRoute(pts, std); if (!an.valid) return null;
    const hyp = hypRoad(pts, std, {}, i, j, 'preview', an), sg = suggestTolls(hyp); hyp.tollCar = sg.car; hyp.tollLorry = sg.lorry;
    const v = assign(hyp).road.preview || { cars: 0, lorries: 0 }, inc = (v.cars * sg.car + v.lorries * sg.lorry) / 240 * 365;
    return { cost: an.total, len: an.len, climb: an.climb, structs: an.structs.length, inc, pay: an.total / Math.max(1, inc * 0.7) };
  };
  const rows = [];
  for (const [i, j] of pairs) {
    const A = [T[i].x, T[i].y], Bp = [T[j].x, T[j].y], dx = Bp[0] - A[0], dy = Bp[1] - A[1], L = Math.hypot(dx, dy), nx = -dy / L, ny = dx / L, mid = [(A[0] + Bp[0]) / 2, (A[1] + Bp[1]) / 2];
    const cands = [[A, Bp]]; for (const o of [-24, -16, -9, 9, 16, 24]) cands.push([A, [mid[0] + nx * o, mid[1] + ny * o], Bp]);
    const row = { from: T[i].name, to: T[j].name };
    for (const [era, m, std] of [['early', 60, 0], ['late', LATE_M, 3]]) {
      S.m = m; S.events.recession = 0;
      const res = cands.map((p) => evalRoute(p, i, j, std));
      const direct = res[0], valley = res.slice(1).filter((x) => x && x.climb < direct.climb * 0.8).sort((p, q) => p.pay - q.pay)[0];
      row[era] = { direct, valley, valleyWins: valley && direct ? valley.pay < direct.pay : null, costRatio: valley && direct ? valley.cost / direct.cost : null };
    }
    rows.push(row);
  }
  return rows;
};
