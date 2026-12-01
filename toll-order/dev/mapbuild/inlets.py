# Narrow tidal water the finer coast opens up (harbours, creeks, the upper reaches of estuaries) must stay crossable
# by bridge rather than count as open sea. Find sea cells that open sea cannot reach through water at least
# 2.5 km wide, group them, and name them after the estuary they belong to or the nearest known harbour.
import json, math, sys
import numpy as np
from scipy import ndimage
from skimage.draw import polygon as fillp
from skimage import measure
from shapely.geometry import Polygon
from proj import bng
coast = json.load(open('coast-new.json')); hand = json.load(open('hand.json'))
X0, Y0, RES, W, H = -40, 0, 0.5, 1440, 2480
def raster(polys, shape=(H, W)):
    m = np.zeros(shape, bool)
    for p in polys:
        xs = np.array(p[0::2] if isinstance(p[0], (int, float)) else [q[0] for q in p]); ys = np.array(p[1::2] if isinstance(p[0], (int, float)) else [q[1] for q in p])
        rr, cc = fillp((ys - Y0) / RES - 0.5, (xs - X0) / RES - 0.5, shape)
        m[rr, cc] = True
    return m
land = raster(coast['land']); foreign = raster(coast['foreign']) & ~land
sea = ~land & ~foreign
R = float(sys.argv[1]) if len(sys.argv) > 1 else 1.25
dist = ndimage.distance_transform_edt(sea) * RES        # km to the nearest land
core = sea & (dist >= R)
lab, n = ndimage.label(core)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
big = [i for i, s in enumerate(ndimage.sum(core, lab, range(n + 1))) if s > 20000]   # very large bodies of water count as open sea
open_core = np.isin(lab, list(edge | set(big)))
reach = ndimage.distance_transform_edt(~open_core) * RES
opensea = sea & (reach <= R + 0.01)
inlet = sea & ~opensea
est = [(name, [bng(*p) for p in poly]) for name, poly in hand['estuaries']]
estm = [raster([p]) & sea for _, p in est]
lab2, n2 = ndimage.label(inlet)
print('inlet cells', inlet.sum(), 'pieces', n2, file=sys.stderr)
HARBOURS = [('Poole Harbour', -1.98, 50.70), ('Portsmouth Harbour', -1.12, 50.82), ('Langstone Harbour', -1.03, 50.82), ('Chichester Harbour', -0.88, 50.81),
 ('Plymouth Sound', -4.17, 50.38), ('Fal estuary', -5.03, 50.20), ('Fowey estuary', -4.64, 50.36), ('Salcombe estuary', -3.77, 50.25), ('Dart estuary', -3.58, 50.36),
 ('Exe estuary', -3.43, 50.65), ('Taw and Torridge estuary', -4.15, 51.07), ('Medway estuary', 0.62, 51.43), ('The Swale', 0.85, 51.36), ('Blackwater estuary', 0.85, 51.73),
 ('Colne estuary', 1.00, 51.80), ('Orwell and Stour', 1.20, 51.97), ('Deben estuary', 1.38, 52.03), ('Crouch estuary', 0.75, 51.62), ('Duddon estuary', -3.22, 54.22),
 ('Loughor estuary', -4.10, 51.65), ('Towy estuary', -4.38, 51.75), ('Mawddach estuary', -4.02, 52.73), ('Dovey estuary', -4.00, 52.53), ('Conwy estuary', -3.83, 53.27),
 ('Strangford Lough', -5.60, 54.45), ('Carlingford Lough', -6.20, 54.05), ('Larne Lough', -5.79, 54.83), ('Loch Ryan', -5.05, 54.95), ('Firth of Lorn', -5.6, 56.4),
 ('Beauly Firth', -4.35, 57.48), ('Dornoch Firth', -4.10, 57.85), ('Montrose Basin', -2.50, 56.71), ('Ythan estuary', -2.00, 57.33), ('Tweed estuary', -2.02, 55.77),
 ('Aln estuary', -1.60, 55.38), ('Esk estuary', -3.25, 54.36), ('Christchurch Harbour', -1.75, 50.72), ('Beaulieu River', -1.42, 50.79), ('Hamble', -1.31, 50.86)]
HK = [(n, bng(lo, la)) for n, lo, la in HARBOURS]
groups = {}
for i in range(1, n2 + 1):
    m = lab2 == i; cnt = int(m.sum())
    if cnt < 2: continue
    hit = [(int((m & e).sum()), j) for j, e in enumerate(estm)]
    best = max(hit)
    ys, xs = np.nonzero(m); cx, cy = X0 + (xs.mean() + 0.5) * RES, Y0 + (ys.mean() + 0.5) * RES
    if best[0] > 0: key = ('est', best[1])
    else:
        # touching an estuary polygon (one cell apart)?
        dm = ndimage.binary_dilation(m, iterations=3)
        hit = [(int((dm & e).sum()), j) for j, e in enumerate(estm)]; best = max(hit)
        if best[0] > 0: key = ('est', best[1])
        else:
            nm, d = min(((n, math.dist((cx, cy), q)) for n, q in HK), key=lambda t: t[1])
            key = ('new', nm if d < 25 else 'Tidal creeks')
    groups.setdefault(key, []).append(i)
newnames = sorted({k[1] for k in groups if k[0] == 'new'})
print('joined to estuaries:', sorted({est[k[1]][0] for k in groups if k[0] == 'est'}), file=sys.stderr)
print('new waters:', newnames, file=sys.stderr)
out = {'extra': {}, 'new': {}}
for key, ids in groups.items():
    m = np.isin(lab2, ids)
    m = ndimage.binary_dilation(m, iterations=1) & ~land   # a little generous; the game only fills sea cells
    polys = []
    pad = np.pad(m, 1)
    for c in measure.find_contours(pad.astype(float), 0.5):
        pts = [(round(X0 + (x - 1 + 0.5) * RES, 2), round(Y0 + (y - 1 + 0.5) * RES, 2)) for y, x in c]
        P = Polygon(pts)
        if P.area < 0.3: continue
        P = P.simplify(0.15)
        if P.is_empty or P.geom_type != 'Polygon': continue
        polys.append([(round(x, 2), round(y, 2)) for x, y in P.exterior.coords[:-1]])
    if key[0] == 'est': out['extra'].setdefault(est[key[1]][0], []).extend(polys)
    else: out['new'].setdefault(key[1], []).extend(polys)
print('estuary entries now', len(hand['estuaries']) + len(out['new']), '(max 32)', file=sys.stderr)
json.dump(out, open('inlets-new.json', 'w'), separators=(',', ':'))
# compare with the old coast: cells that were land and are now sea, and the reverse
old = json.load(open('../coast.json'))
oland = raster(old['land'])
print('land cells old', int(oland.sum()), 'new', int(land.sum()), 'now sea', int((oland & ~land).sum()), 'now land', int((~oland & land).sum()), file=sys.stderr)
np.save('/tmp/landmask.npy', land); np.save('/tmp/inletmask.npy', inlet)
