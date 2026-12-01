# Natural outlines: hand-drawn terrain polygons smoothed and roughened with seeded noise; woods and parks of the
# period as irregular blobs; real lake shores from OpenStreetMap (geo-maps earth-lakes-100m, ODbL).
import json, math, random, sys, warnings, zlib
warnings.filterwarnings('ignore')
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import transform
from proj import bng
hand = json.load(open('hand.json'))
def seed(s): return zlib.crc32(s.encode())
def chaikin(pts, n=2, closed=True):
    for _ in range(n):
        out = []; m = len(pts)
        rng = range(m) if closed else range(m - 1)
        for i in rng:
            a, b = pts[i], pts[(i + 1) % m]
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        if not closed: out = [pts[0]] + out + [pts[-1]]
        pts = out
    return pts
def resample(pts, step, closed=True):
    ring = pts + [pts[0]] if closed else pts
    L = [0]
    for a, b in zip(ring, ring[1:]): L.append(L[-1] + math.dist(a, b))
    n = max(8, int(L[-1] / step)); out = []; j = 0
    for i in range(n if closed else n + 1):
        t = L[-1] * i / n
        while j < len(L) - 2 and L[j + 1] < t: j += 1
        a, b = ring[j], ring[j + 1]; f = (t - L[j]) / ((L[j + 1] - L[j]) or 1)
        out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    return out, L[-1]
def pnoise(n, rnd):   # periodic smooth noise with n control values
    v = [rnd.uniform(-1, 1) for _ in range(n)]
    def f(u):   # u in [0,1)
        x = u * n; i = int(math.floor(x)) % n; t = x - math.floor(x)
        p0, p1, p2, p3 = v[(i - 1) % n], v[i], v[(i + 1) % n], v[(i + 2) % n]
        return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    return f
def roughen(pts, name, amp, wave, step=0.35, rough=1.0, closed=True):
    pts = chaikin(pts, 3, closed)
    pts, P = resample(pts, step, closed)
    rnd = random.Random(seed(name))
    octs = []
    a, w = amp, wave
    while w > step * 2.5 and len(octs) < 6:
        octs.append((a, pnoise(max(3, round(P / w)), rnd))); a *= 0.5 * rough + 0.05; w /= 2.1
    m = len(pts); out = []
    area = 0
    for i in range(m):
        a_, b_ = pts[i - 1], pts[(i + 1) % m]; area += pts[i][0] * b_[1] - b_[0] * pts[i][1]
    sgn = 1 if area > 0 else -1
    for i, p in enumerate(pts):
        if not closed and (i == 0 or i == m - 1): out.append(p); continue
        a_, b_ = pts[i - 1], pts[(i + 1) % m]; dx, dy = b_[0] - a_[0], b_[1] - a_[1]; L = math.hypot(dx, dy) or 1
        nx, ny = dy / L * sgn, -dx / L * sgn
        u = i / m; d = sum(A * f(u) for A, f in octs)
        if not closed: d *= min(1, i / 6, (m - 1 - i) / 6)
        out.append((p[0] + nx * d, p[1] + ny * d))
    return out
def clean(pts, tol=0.08):
    P = Polygon(pts).buffer(0)
    if P.geom_type == 'MultiPolygon': P = max(P.geoms, key=lambda q: q.area)
    P = P.simplify(tol, preserve_topology=True)
    return [(round(x, 3), round(y, 3)) for x, y in P.exterior.coords[:-1]]
out = {}
for cls, amp_k, wave_k, rough in (('moor', 0.11, 0.18, 1.15), ('hills', 0.11, 0.18, 1.15), ('mountains', 0.08, 0.14, 1.15), ('bog', 0.09, 0.2, 1.0), ('forest', 0.12, 0.2, 1.25)):
    lst = []
    for name, poly in hand[cls]:
        k = [bng(*p) for p in poly]; A = Polygon(k).area ** 0.5
        q = roughen(k, cls + name, amp=min(7.0, max(0.8, A * amp_k)), wave=min(30, max(3, A * wave_k)), step=0.4, rough=rough)
        lst.append([name, clean(q)])
    out[cls] = lst
# woods and parks of about 1905: name, lon, lat, length km, width km, kind
WOODS = [
 ('Epping Forest', 0.04, 51.665, 10, 2.6, 'wood', 160), ('Hainault Forest', 0.12, 51.62, 3, 2, 'wood', 0), ('Ashdown Forest', 0.05, 51.06, 9, 6, 'wood', 70),
 ('St Leonard\'s Forest', -0.25, 51.06, 7, 4, 'wood', 80), ('Worth Forest', -0.15, 51.08, 5, 3, 'wood', 90), ('The Weald woods', 0.40, 51.04, 12, 6, 'wood', 75),
 ('Savernake Forest', -1.66, 51.38, 6, 4, 'wood', 120), ('Wyre Forest', -2.37, 52.39, 7, 5, 'wood', 30), ('Cannock Chase', -1.98, 52.75, 9, 6, 'wood', 140),
 ('Delamere Forest', -2.68, 53.23, 5, 3.5, 'wood', 20), ('Charnwood Forest', -1.27, 52.73, 8, 5, 'wood', 160), ('Rockingham Forest', -0.62, 52.52, 14, 5, 'wood', 55),
 ('Salcey Forest', -0.85, 52.15, 4, 3, 'wood', 10), ('Whittlewood Forest', -0.95, 52.07, 7, 4, 'wood', 120), ('Bernwood', -1.05, 51.82, 5, 3, 'wood', 100),
 ('Wychwood', -1.53, 51.86, 6, 4, 'wood', 40), ('Windsor Forest', -0.63, 51.43, 9, 5, 'wood', 15), ('Burnham Beeches', -0.63, 51.56, 3, 2, 'wood', 0),
 ('Chiltern beechwoods', -0.85, 51.66, 22, 6, 'wood', 45), ('Alice Holt Forest', -0.84, 51.17, 5, 3, 'wood', 160), ('Woolmer Forest', -0.86, 51.10, 5, 3.5, 'wood', 20),
 ('Forest of Bere', -1.10, 50.90, 7, 4, 'wood', 80), ('Hatfield Forest', 0.22, 51.86, 3, 2.2, 'wood', 30), ('Cranborne Chase', -2.03, 50.95, 10, 5, 'wood', 55),
 ('Grovely Wood', -1.95, 51.11, 7, 2, 'wood', 100), ('Selwood Forest', -2.33, 51.16, 6, 3.5, 'wood', 165), ('Grizedale', -3.03, 54.33, 7, 4, 'wood', 175),
 ('Gwydir Forest', -3.82, 53.10, 7, 4, 'wood', 160), ('Rothiemurchus and Abernethy pinewoods', -3.72, 57.16, 16, 8, 'wood', 40), ('Glen Affric pinewoods', -4.92, 57.27, 12, 4, 'wood', 75),
 ('Black Wood of Rannoch', -4.35, 56.67, 6, 3, 'wood', 85), ('Ballochbuie Forest', -3.30, 56.98, 6, 4, 'wood', 100), ('Glen Tanar', -2.86, 57.03, 7, 4, 'wood', 65),
 ('Tollymore Forest', -5.94, 54.22, 4, 2.5, 'wood', 120), ('Dalby Forest', -0.68, 54.29, 5, 3, 'wood', 30),
 ('Richmond Park', -0.27, 51.443, 3.4, 2.4, 'park', 20), ('Blenheim Park', -1.36, 51.84, 3.5, 2.6, 'park', 160), ('Woburn Park', -0.60, 51.98, 4, 3, 'park', 40),
 ('Chatsworth Park', -1.61, 53.23, 4, 2.5, 'park', 170), ('Tatton Park', -2.38, 53.33, 3, 2.2, 'park', 30), ('Petworth Park', -0.62, 51.00, 3, 2, 'park', 0),
 ('Knole Park', 0.20, 51.27, 2.4, 1.8, 'park', 70), ('Hatfield Park', -0.21, 51.76, 3, 2.2, 'park', 120), ('Clumber Park', -1.06, 53.27, 4, 2.6, 'park', 90),
 ('Studley Royal', -1.57, 54.11, 2.5, 1.8, 'park', 40), ('Castle Howard', -0.91, 54.12, 4, 3, 'park', 60), ('Longleat', -2.27, 51.19, 4.5, 3, 'park', 120),
 ('Badminton Park', -2.28, 51.55, 4, 3, 'park', 30), ('Cirencester Park', -2.02, 51.72, 6, 2.6, 'park', 115), ('Holkham Park', 0.81, 52.95, 4, 3, 'park', 0),
 ('Sandringham', 0.51, 52.83, 4.5, 3, 'park', 160), ('Burghley Park', -0.46, 52.64, 3, 2.2, 'park', 80), ('Belvoir', -0.78, 52.89, 3, 2.4, 'park', 20),
 ('Arundel Park', -0.57, 50.87, 3, 2.2, 'park', 140), ('Lyme Park', -2.05, 53.34, 3, 2.2, 'park', 60), ('Dunham Massey', -2.40, 53.38, 2, 1.6, 'park', 0),
 ('Wentworth Park', -1.41, 53.47, 3, 2.2, 'park', 110), ('Harewood Park', -1.52, 53.90, 3.2, 2.4, 'park', 80), ('Hulne Park', -1.73, 55.42, 4.5, 3, 'park', 150),
 ('Dalkeith Park', -3.06, 55.90, 3, 2.2, 'park', 30), ('Scone Park', -3.43, 56.42, 3, 2.2, 'park', 120), ('Powis Park', -3.16, 52.65, 2.6, 1.8, 'park', 50),
]
woods = []
for name, lo, la, Lk, Wk, kind, ang in WOODS:
    cx, cy = bng(lo, la); rnd = random.Random(seed(name)); n = 28; a = math.radians(ang)
    base = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = Lk / 2 * math.cos(t), Wk / 2 * math.sin(t)
        base.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    q = roughen(base, name, amp=max(0.25, 0.16 * Wk), wave=max(1.2, 0.5 * Wk), step=0.15, rough=1.25 if kind == 'wood' else 0.9)
    woods.append([name, kind, clean(q, 0.03)])
out['woods'] = woods
# lakes: real shores for the hand lakes, and the larger natural lakes of the period
lk = json.load(open('/home/claude/mapdata/lakes/package/map.geo.json'))
cand = []
for g in lk['geometries']:
    for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
        ring = p[0]
        if not (-8.8 < ring[0][0] < 2 and 49.8 < ring[0][1] < 61): continue
        P = Polygon(ring).buffer(0)
        if P.geom_type == "MultiPolygon": P = max(P.geoms, key=lambda q: q.area)
        if not P.is_empty: cand.append(P)
print(len(cand), 'lake shapes in the UK box', file=sys.stderr)
LAKES = [(n, None, None) for n, _ in hand['lakes']] + [
 ('Ullswater', -2.87, 54.58), ('Derwentwater', -3.14, 54.58), ('Bassenthwaite Lake', -3.21, 54.65), ('Coniston Water', -3.07, 54.33), ('Thirlmere', -3.06, 54.54),
 ('Loch Katrine', -4.43, 56.24), ('Loch Tay', -4.15, 56.52), ('Loch Awe', -5.20, 56.30), ('Loch Earn', -4.20, 56.39), ('Loch Rannoch', -4.30, 56.69),
 ('Loch Ericht', -4.40, 56.80), ('Loch Shiel', -5.60, 56.82), ('Loch Morar', -5.70, 56.95), ('Loch Maree', -5.48, 57.68), ('Loch Shin', -4.55, 58.10),
 ('Loch Lochy', -4.95, 56.95), ('Loch Leven', -3.38, 56.20), ('Loch Arkaig', -5.15, 56.97), ('Loch Quoich', -5.30, 57.06), ('Loch Laggan', -4.47, 56.94),
 ('Bala Lake', -3.62, 52.88), ('Lake Vyrnwy', -3.48, 52.77), ('Lough Melvin', -8.08, 54.42), ('Lough Macnean', -7.85, 54.29), ('Loch Doon', -4.38, 55.25), ('Loch Ken', -4.07, 55.02)]
hl = {n: [tuple(p) for p in poly] for n, poly in hand['lakes']}
lakes = []
# where the OpenStreetMap extract cuts a long loch into pieces, Natural Earth's single outline is used instead
from shapely.geometry import shape
NE = {}
for f in ('ne_10m_lakes', 'ne_10m_lakes_europe'):
    for ft in json.load(open(f'/home/claude/mapdata/{f}.geojson'))['features']:
        if ft['geometry'] and ft['properties'].get('name'):
            s = shape(ft['geometry']); NE[ft['properties']['name']] = s if s.geom_type == 'Polygon' else max(s.geoms, key=lambda q: q.area)
NE_USE = {'Loch Ness': 'Loch Ness', 'Loch Lochy': 'Loch Lochy', 'Loch Maree': 'Loch Maree', 'Loch Rannoch': 'Loch Rannoch', 'Loch Awe': 'Loch Awe', 'Loch Lomond': 'Loch Lomond North Basin'}
for name, lo, la in LAKES:
    if name in NE_USE:
        c = NE[NE_USE[name]]
    elif lo is None:
        H = Polygon(hl[name]).buffer(0).buffer(0.01)
        HB = H.buffer(0.03)
        parts = [c for c in cand if HB.contains(c.centroid) and c.area > 0.00004]
        if not parts: print('no shape for', name, file=sys.stderr); continue
        from shapely.ops import unary_union
        c = unary_union([q.buffer(0.003) for q in parts]).buffer(-0.003)
    else:
        pt = Point(lo, la); near = [c for c in cand if c.distance(pt) < 0.03]
        if not near: print('no shape near', name, file=sys.stderr); continue
        c = max(near, key=lambda c: c.area)
    pieces = list(c.geoms) if c.geom_type == 'MultiPolygon' else [c]
    tot = 0
    for c in pieces:
        k = Polygon(chaikin([bng(*p) for p in c.exterior.coords[:-1]], 2)).buffer(0).simplify(0.03, preserve_topology=True)
        if k.geom_type != 'Polygon' or k.area < (0.4 if len(pieces) > 1 else 1.0): continue
        tot += k.area
        lakes.append([name, [(round(x, 3), round(y, 3)) for x, y in k.exterior.coords[:-1]]])
    if not tot: print('too small', name, file=sys.stderr)
out['lakes'] = lakes
print('lakes', [(n, len(p)) for n, p in lakes], file=sys.stderr)
print({k: sum(len(p[-1]) for p in v) for k, v in out.items()}, file=sys.stderr)
json.dump(out, open('shapes-new.json', 'w'), separators=(',', ':'))
