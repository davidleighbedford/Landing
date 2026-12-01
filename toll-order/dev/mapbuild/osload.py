# Load OS Open Rivers (via River-Watch tiles, OGL v3) into a directed network with upstream length.
# Links cut at tile edges are joined again; gaps left by the simplified tiles are bridged to the nearest source nearby.
import json, glob, pickle, collections, sys, math
parts = collections.defaultdict(list); props = {}
for f in glob.glob('/home/claude/mapdata/osrivers/*.geojson'):
    for ft in json.load(open(f))['features']:
        p = ft['properties']; c = ft['geometry']['coordinates']
        segs = c if ft['geometry']['type'] == 'MultiLineString' else [c]
        for s in segs: parts[p['id']].append(s)
        props[p['id']] = p
def chain(segs):
    if len(segs) == 1: return segs[0]
    segs = [list(s) for s in segs]; out = segs.pop(0)
    while segs:
        for i, s in enumerate(segs):
            if s[0] == out[-1]: out += s[1:]; segs.pop(i); break
            if s[-1] == out[0]: out = s + out[1:]; segs.pop(i); break
        else:
            out += segs.pop(0)
    return out
links = {}
for k, p in props.items():
    c = chain(parts[k]); a, b = p['start_node'], p['end_node']
    if p['flow_direction'] == 'in opposite direction': a, b, c = b, a, c[::-1]
    links[k] = dict(a=a, b=b, pts=c, L=(p['length'] or 0) / 1000, name=p['watercourse_name'] or '', form=p['form'])
def build():
    into = collections.defaultdict(list); outof = collections.defaultdict(list)
    for k, l in links.items(): into[l['b']].append(k); outof[l['a']].append(k)
    return into, outof
into, outof = build()
# bridge gaps: a dead end that is not at the sea joins the nearest river source within 1.5 km
pos = {}
for l in links.values(): pos.setdefault(l['a'], l['pts'][0]); pos.setdefault(l['b'], l['pts'][-1])
def kmd(p, q): return math.hypot((p[0] - q[0]) * 111.3 * math.cos(math.radians(p[1])), (p[1] - q[1]) * 111.3)
heads = [n for n in outof if not into.get(n)]
grid = collections.defaultdict(list)
for n in heads: q = pos[n]; grid[(int(q[0] * 40), int(q[1] * 60))].append(n)
added = 0
for n in list(into):
    if outof.get(n): continue
    if any(links[k]['form'] == 'tidalRiver' for k in into[n]) and False: continue
    q = pos[n]; best = None; names = {links[k]['name'] for k in into[n]}
    gx, gy = int(q[0] * 40), int(q[1] * 60)
    for i in range(gx - 4, gx + 5):
        for j in range(gy - 4, gy + 5):
            for m in grid.get((i, j), ()):
                if m == n: continue
                d = kmd(q, pos[m])
                same = any(links[o]['name'] in names and links[o]['name'] for o in outof[m])
                if d > (6 if same else 1.5): continue
                score = d - (1.0 if same else 0)
                if best is None or score < best[0]: best = (score, m)
    if best:
        m = best[1]; kid = 'gap:' + n
        links[kid] = dict(a=n, b=m, pts=[q, pos[m]], L=kmd(q, pos[m]), name=next(iter(names)), form='inlandRiver'); added += 1
into, outof = build()
print('bridged', added, 'gaps')
acc = {}; order = []; state = {}
for k0 in links:
    if k0 in state: continue
    stack = [(k0, 0)]
    while stack:
        k, i = stack.pop()
        if i == 0:
            if k in state: continue
            state[k] = 1
        ups = into[links[k]['a']]
        if i < len(ups):
            stack.append((k, i + 1)); u = ups[i]
            if u not in state: stack.append((u, 0))
        else: state[k] = 2; order.append(k)
for k in order:
    node = links[k]['a']; nout = max(1, len(outof[node]))
    acc[k] = links[k]['L'] + sum(acc.get(u, 0) for u in into[node] if u in acc and u != k) / nout
for k, l in links.items(): l['acc'] = acc.get(k, l['L'])
pickle.dump((links, dict(into), dict(outof)), open('/home/claude/mapdata/osnet.pkl', 'wb'))
big = sorted(((l['acc'], l['name']) for l in links.values()), reverse=True)[:8]
print(len(links), 'links'); print([(round(a), n) for a, n in big])
for T in (40, 100, 200, 400):
    sel = [l for l in links.values() if l['acc'] >= T]
    print(T, 'km upstream:', len(sel), 'links', round(sum(l['L'] for l in sel)), 'km')
