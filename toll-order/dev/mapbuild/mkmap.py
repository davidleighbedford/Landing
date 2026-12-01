# Builds map-uk.js with the finer map: splices encoded detail into the hand-made file.
import json, math, re, sys
from proj import bng
from shapes import chaikin, roughen   # noqa (shapes.py runs on import; it is quick)
hand = json.load(open('hand.json'))
coast = json.load(open('coast-new.json')); rv = json.load(open('rivers-new.json')); rl = json.load(open('rail-new.json'))
sh = json.load(open('shapes-new.json')); inl = json.load(open('inlets-new.json'))
def enc(pts, k=20):
    out = []; px = py = 0
    for x, y in pts:
        X, Y = round(x * k), round(y * k)
        for v in (X - px, Y - py):
            v = ~(v << 1) if v < 0 else v << 1
            while v >= 0x20: out.append(chr((0x20 | (v & 0x1f)) + 63)); v >>= 5
            out.append(chr(v + 63))
        px, py = X, Y
    return ''.join(out)
def dedupe(pts, k=20):
    o = []
    for p in pts:
        q = (round(p[0] * k), round(p[1] * k))
        if not o or q != (round(o[-1][0] * k), round(o[-1][1] * k)): o.append(p)
    return o
flatpairs = lambda f: [(f[i], f[i + 1]) for i in range(0, len(f), 2)]
km = lambda pts: [bng(*p) for p in pts]
def smooth_open(pts, name, amp=0.0):
    p = chaikin(km(pts), 3, closed=False)
    if amp: p = roughen(p, name, amp=amp, wave=max(3, amp * 6), step=0.3, closed=False)
    return p
D = {}
D['coast'] = {'land': [enc(dedupe(flatpairs(f))) for f in coast['land']], 'foreign': [enc(dedupe(flatpairs(f))) for f in coast['foreign']], 'border': [enc(dedupe(flatpairs(f))) for f in coast['border']]}
riv = {}
for r in rv['rivers']:
    if r.get('kmpts'): riv[r['name']] = {'p': enc(dedupe(r['kmpts'])), 'nav': r.get('nav'), 'flood': r.get('flood')}
    else:
        p = smooth_open(r['pts'], r['name'], 0.4); n0 = len(r['pts'])
        f = lambda i: None if i is None else (i if i < 0 else round(i * (len(p) - 1) / max(1, n0 - 1)))
        riv[r['name']] = {'p': enc(dedupe(p)), 'nav': f(r.get('nav')), 'flood': [f(r['flood'][0]), f(r['flood'][1])] if r.get('flood') else None}
D['rivers'] = riv
def tier(a): return 1 if a >= 1000 else 2 if a >= 300 else 3
def wid(a): return max(3, min(60, round(1.2 * math.sqrt(max(1, a)))))
D['streams'] = [[s['name'], wid(s['acc'][0]), wid(s['acc'][1]), tier(s['acc'][1]), enc(dedupe(s['kmpts']))] for s in rv['streams']]
D['rails'] = {}
for r, h in zip(rl, hand['railways']):
    D['rails'][r['name']] = enc(dedupe(r['kmpts'] if r.get('kmpts') else smooth_open(h['pts'], h['name'])))
D['canals'] = {c['name']: enc(dedupe(smooth_open(c['pts'], c['name']))) for c in hand['canals']}
D['borders'] = {b['name']: enc(dedupe(smooth_open(b['pts'], b['name'], 0.7))) for b in hand['borders']}
for cls in ('forest', 'moor', 'hills', 'mountains', 'bog'): D[cls] = {n: enc(dedupe(p)) for n, p in sh[cls]}
D['woods'] = [[n, kind, enc(dedupe(p, 50), 50)] for n, kind, p in sh['woods']]
D['lakes'] = [[n, enc(dedupe(p, 50), 50)] for n, p in sh['lakes']]
D['estX'] = {n: [enc(dedupe(p)) for p in ps] for n, ps in inl['extra'].items()}
D['estN'] = [[n, [enc(dedupe(p)) for p in ps]] for n, ps in sorted(inl['new'].items())]
src = open('../map-uk.js').read() if len(sys.argv) < 2 else open(sys.argv[1]).read()
js = json.dumps(D, separators=(',', ':'), ensure_ascii=True)
sizes = {k: len(json.dumps(v, separators=(',', ':'))) for k, v in D.items()}
print('detail bytes', len(js), sizes, file=sys.stderr)
head = '  // Finer map (version 6.1): coast and lakes from OpenStreetMap (ODbL, via geo-maps) and Natural Earth, rivers and canals from\n  // OS Open Rivers (OGL v3, contains OS data, Crown copyright), railways from Natural Earth; polylines in 50 m (or 20 m) steps.\n  const DETAIL = ' + js + ';\n'
if '  const DETAIL = ' in src:
    i = src.index('  // Finer map (version 6.1)'); j = src.index('\n', src.index('  const DETAIL = ')); src = src[:i] + head + src[j + 1:]
else:
    i = src.index('  const COAST = {'); j = src.index('\n', i); src = src[:i] + head + src[j + 1:]
open('../map-uk.js.new', 'w').write(src)
print('map-uk.js.new', len(src), 'bytes', file=sys.stderr)
