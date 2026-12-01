# Named main lines re-routed along real track (Natural Earth 10m railroads, public domain), via the hand-drawn waypoints.
import json, math, heapq, collections, sys, warnings
warnings.filterwarnings('ignore')
from shapely.geometry import LineString
from proj import bng
hand = json.load(open('hand.json'))
d = json.load(open('/home/claude/mapdata/ne_10m_railroads.geojson'))
box = (-9, 49.8, 2.0, 59.0)
segs = []
for ft in d['features']:
    g = ft['geometry']
    if not g: continue
    lines = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
    for l in lines:
        if any(box[0] <= c[0] <= box[2] and box[1] <= c[1] <= box[3] for c in l): segs.append([bng(*c[:2]) for c in l])
# graph: nodes snapped to 50 m, ends within 300 m joined
key = lambda p: (round(p[0] * 20), round(p[1] * 20))
adj = collections.defaultdict(list); pos = {}
for s in segs:
    for a, b in zip(s, s[1:]):
        ka, kb = key(a), key(b); pos[ka] = a; pos[kb] = b
        w = math.dist(a, b); adj[ka].append((kb, w)); adj[kb].append((ka, w))
ends = [k for k in adj if len(adj[k]) == 1]
grid = collections.defaultdict(list)
for k in pos: grid[(int(pos[k][0]), int(pos[k][1]))].append(k)
for k in ends:
    p = pos[k]; best = None
    for i in range(int(p[0]) - 1, int(p[0]) + 2):
        for j in range(int(p[1]) - 1, int(p[1]) + 2):
            for m in grid.get((i, j), ()):
                if m == k or any(m == n for n, _ in adj[k]): continue
                dd = math.dist(p, pos[m])
                if dd < 0.3 and (best is None or dd < best[0]): best = (dd, m)
    if best: adj[k].append((best[1], best[0])); adj[best[1]].append((k, best[0]))
def nearest(p):
    best = None
    for i in range(int(p[0]) - 3, int(p[0]) + 4):
        for j in range(int(p[1]) - 3, int(p[1]) + 4):
            for m in grid.get((i, j), ()):
                dd = math.dist(p, pos[m])
                if best is None or dd < best[0]: best = (dd, m)
    return best
def route(a, b):
    dist = {a: 0}; prev = {}; h = [(0, a)]
    while h:
        dd, n = heapq.heappop(h)
        if n == b: break
        if dd > dist[n]: continue
        for m, w in adj[n]:
            nd = dd + w
            if nd < dist.get(m, 1e18): dist[m] = nd; prev[m] = n; heapq.heappush(h, (nd, m))
    if b not in prev and a != b: return None, None
    seq = [b]
    while seq[-1] != a: seq.append(prev[seq[-1]])
    return [pos[k] for k in reversed(seq)], dist.get(b, 0)
out = []
for r in hand['railways']:
    raw = [bng(*p) for p in r['pts']]
    near = [nearest(p) for p in raw]
    skip = [i for i, n in enumerate(near) if not n or n[0] > 4]
    way = [(p, n[1]) for p, n in zip(raw, near) if n and n[0] <= 4]
    pts = []; ok = len(way) >= 2; why = 'too few waypoints near track'
    for (a, na), (b, nb) in zip(way, way[1:]):
        seg, L = route(na, nb)
        if not seg: ok = False; why = 'no route'; break
        straight = math.dist(a, b)
        if L > straight * 1.45 + 3: ok = False; why = f'detour {L:.0f} vs {straight:.0f} km'; break
        pts += seg if not pts else seg[1:]
    if ok:
        if 0 in skip: pts = [raw[0]] + pts
        else: pts = [raw[0]] + pts
        pts = pts + [raw[-1]]
        s = [tuple(q) for q in LineString(pts).simplify(0.06).coords]
        out.append({**{k: v for k, v in r.items() if k != 'pts'}, 'kmpts': s})
        print(f"{r['name']:32s} traced, {len(s)} pts; waypoints off track: {[(i, round(near[i][0],1) if near[i] else None) for i in skip]}", file=sys.stderr)
    else:
        out.append({**{k: v for k, v in r.items() if k != 'pts'}, 'kmpts': None})
        print(f"{r['name']:32s} kept hand line: {why}; off track: {[(i, round(near[i][0],1) if near[i] else None) for i in skip]}", file=sys.stderr)
json.dump(out, open('rail-new.json', 'w'), separators=(',', ':'))
