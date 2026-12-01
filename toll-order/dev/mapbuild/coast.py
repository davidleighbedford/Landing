# Finer coastline from OpenStreetMap land (geo-maps countries-land-100m, ODbL), projected to game km.
import json, sys, warnings
warnings.filterwarnings('ignore')
from shapely.geometry import Polygon, MultiPolygon, box, LineString
from shapely.ops import transform, unary_union, linemerge
from proj import bng
TOL = float(sys.argv[1]) if len(sys.argv) > 1 else 0.1
d = json.load(open('/home/claude/mapdata/package/map.geo.json'))
want = {'GBR': 'land', 'IMN': 'land', 'IRL': 'foreign', 'FRA': 'foreign', 'BEL': 'foreign', 'NLD': 'foreign', 'GGY': 'foreign', 'JEY': 'foreign'}
BB = box(-260, -10, 760, 1260)
LL = box(-11.5, 48.5, 5.0, 61.5)
proj = lambda x, y, z=None: tuple(zip(*[bng(a, b) for a, b in zip(x, y)]))
out = {'land': [], 'foreign': []}; polys = {}
for f in d['features']:
    tag = f['properties']['A3']
    if tag not in want: continue
    g = f['geometry']; parts = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    keep = []
    for p in parts:
        ring = p[0]
        P = Polygon(ring)
        if not P.intersects(LL): continue
        Q = transform(proj, Polygon(ring).buffer(0))
        for q in (Q.geoms if hasattr(Q, 'geoms') else [Q]): keep.append(Polygon(q.exterior))
    polys[tag] = keep
total = 0
for tag, keep in polys.items():
    for P in keep:
        if want[tag] == 'foreign': P = P.intersection(BB)
        if P.is_empty: continue
        for q in (P.geoms if hasattr(P, 'geoms') else [P]):
            if q.geom_type != 'Polygon': continue
            if q.area < (0.4 if want[tag] == 'land' else 4): continue
            s = q.simplify(TOL, preserve_topology=True)
            if s.is_empty or s.geom_type != 'Polygon' or s.area < 0.2: continue
            c = list(s.exterior.coords)[:-1]
            total += len(c)
            flat = []
            for x, y in c: flat += [round(x, 2), round(y, 2)]
            out[want[tag]].append(flat)
# land border between Northern Ireland and Ireland: the part of the NI outline that touches Ireland
ni = [P for P in polys['GBR'] if P.centroid.x < 190 and P.area > 5000]
irl = unary_union(polys['IRL']).buffer(0.05)
lines = []
for P in ni:
    shared = P.exterior.intersection(irl)
    if shared.is_empty: continue
    m = linemerge(shared) if shared.geom_type == 'MultiLineString' else shared
    for l in (m.geoms if hasattr(m, 'geoms') else [m]):
        if l.geom_type != 'LineString' or l.length < 2: continue
        l = l.simplify(TOL)
        flat = []
        for x, y in l.coords: flat += [round(x, 2), round(y, 2)]
        lines.append(flat)
out['border'] = lines
out['land'].sort(key=lambda a: -len(a))
json.dump(out, open('coast-new.json', 'w'), separators=(',', ':'))
print('tol', TOL, 'points', total, 'land polys', len(out['land']), 'foreign', len(out['foreign']), 'border lines', len(lines), [round(len(l)/2) for l in lines], 'bytes', len(json.dumps(out, separators=(',', ':'))))
