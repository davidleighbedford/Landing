# Real river courses from OS Open Rivers (OGL v3): the game's named rivers and canals traced on the network,
# plus smaller rivers ranked by the length of river upstream.
import json, pickle, math, re, collections, sys, warnings
warnings.filterwarnings('ignore')
from shapely.geometry import LineString
from proj import bng
links, into, outof = pickle.load(open('/home/claude/mapdata/osnet.pkl', 'rb'))
into = collections.defaultdict(list, into); outof = collections.defaultdict(list, outof)
hand = json.load(open('hand.json'))   # the game's hand data (lon/lat), dumped from map-uk.js
def km(p): return bng(p[0], p[1])
def d2(a, b): return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
# spatial index of link points in km
cell = 5.0
idx = collections.defaultdict(list)
for k, l in links.items():
    l['km'] = [km(p) for p in l['pts']]
    for i, q in enumerate(l['km'][::2]):
        idx[(int(q[0] // cell), int(q[1] // cell))].append(k)
def near_links(p, r):
    cx, cy = int(p[0] // cell), int(p[1] // cell); n = int(r // cell) + 1; out = set()
    for i in range(cx - n, cx + n + 1):
        for j in range(cy - n, cy + n + 1): out.update(idx.get((i, j), ()))
    return out
def dist_to_link(p, k): return min(d2(p, q) for q in links[k]['km']) ** 0.5
NAMES = {'Thames': 'River Thames', 'Severn': 'River Severn', 'Trent': 'River Trent', 'Yorkshire Ouse': 'River Ouse', 'Great Ouse': 'River Great Ouse',
  'Tyne': 'River Tyne', 'Tees': 'River Tees', 'Wear': 'River Wear', 'Mersey': 'River Mersey', 'Ribble': 'River Ribble', 'Dee': 'River Dee', 'Wye': 'River Wye|Afon Gwy',
  'Bristol Avon': 'River Avon', 'Exe': 'River Exe', 'Tamar': 'River Tamar', 'Eden': 'River Eden', 'Tweed': 'River Tweed', 'Clyde': 'River Clyde', 'Forth': 'River Forth',
  'Tay': 'River Tay', 'Spey': 'River Spey', 'Aberdeen Dee': 'River Dee'}
def snap(p, names, r=6):
    best = None
    for k in near_links(p, r):
        l = links[k]
        if names and not re.fullmatch(names, l['name']): continue
        if l['form'] == 'canal': continue
        dd = dist_to_link(p, k)
        if dd <= r and (best is None or dd < best[0] - 1e-9 or (abs(dd - best[0]) < 0.3 and l['acc'] > links[best[1]]['acc'])): best = (dd, k)
    return best[1] if best else None
def downstream(k):
    allo = outof[links[k]['b']]
    nxt = [o for o in allo if links[o]['form'] != 'canal'] or allo
    return max(nxt, key=lambda o: links[o]['acc']) if nxt else None
used = set()
def trace(src_k, mouth, names=None, stop=None):
    """Follow the river downstream: same name first, then the biggest flow; jump short gaps along the named river."""
    path, k, seen = [], src_k, set()
    while k is not None:
        seen.add(k); path.append(k)
        end = links[k]['km'][-1]
        if mouth is not None and d2(end, mouth) < 1.0: break
        allo = [o for o in outof[links[k]['b']] if o not in seen]
        named = [o for o in allo if names and re.fullmatch(names, links[o]['name'])]
        pool = named or [o for o in allo if links[o]['form'] != 'canal'] or allo
        nxt = max(pool, key=lambda o: links[o]['acc']) if pool else None
        if nxt is None and names:
            best = None
            for o in near_links(end, 10):
                L = links[o]
                if o in seen or not re.fullmatch(names, L['name']): continue
                ds = d2(end, L['km'][0]) ** 0.5
                if ds > 10: continue
                # must lead towards the mouth
                if mouth is not None and d2(L['km'][-1], mouth) >= d2(end, mouth): continue
                if best is None or ds < best[0]: best = (ds, o)
            nxt = best[1] if best else None
        k = nxt
    pts = []
    for k in path: pts += links[k]['km'] if not pts else links[k]['km'][1:]
    if mouth is not None:
        i = min(range(len(pts)), key=lambda i: d2(pts[i], mouth)); pts = pts[:i + 1]
        if d2(pts[-1], mouth) > 0.25: pts.append(mouth)
    return path, pts
def simp(pts, tol): 
    if len(pts) < 3: return pts
    return [tuple(q) for q in LineString(pts).simplify(tol).coords]
def remap(old_km, new_km, i):
    if i is None or i < 0: return i
    i = min(i, len(old_km) - 1); q = old_km[i]
    return min(range(len(new_km)), key=lambda j: d2(new_km[j], q))
main = []
for r in hand['rivers']:
    old = [km(p) for p in r['pts']]
    nm = NAMES.get(r['name'])
    if not nm:
        main.append({**r, 'kmpts': None}); continue   # Northern Ireland: no OS data, smoothed later
    k0 = snap(old[0], nm, 8) or snap(old[0], None, 4)
    path, pts = trace(k0, old[-1], nm)
    # does the trace actually reach the mouth?
    miss = d2(pts[-2] if len(pts) > 1 else pts[-1], old[-1]) ** 0.5
    used.update(path)
    s = simp(pts, 0.06)
    rr = {k: v for k, v in r.items() if k != 'pts'}
    rr['kmpts'] = s
    if r.get('nav') is not None and r['nav'] >= 0: rr['nav'] = remap(old, s, r['nav'])
    if r.get('flood'): rr['flood'] = [remap(old, s, r['flood'][0]), remap(old, s, r['flood'][1])]
    main.append(rr)
    L = sum(d2(a, b) ** 0.5 for a, b in zip(s, s[1:]))
    print(f"{r['name']:15s} {len(r['pts']):3d} -> {len(s):4d} pts, {L:6.1f} km, end gap {miss:5.1f} km, flood {rr.get('flood')}, nav {rr.get('nav')}", file=sys.stderr)
# smaller rivers: links with at least T km of river upstream, as chains from mouth to source (main stem first)
T = float(sys.argv[1]) if len(sys.argv) > 1 else 100
S = {k for k, l in links.items() if l['acc'] >= T and l['form'] in ('inlandRiver', 'tidalRiver', 'lake') and k not in used}
done = set(); chains = []
outlets = [k for k in S if not any(o in S for o in outof[links[k]['b']])]
outlets.sort(key=lambda k: -links[k]['acc'])
stack = [(k, None) for k in outlets]
while stack:
    k, join = stack.pop(0) if False else stack.pop()
    if k in done: continue
    chain = []
    while k is not None and k not in done:
        done.add(k); chain.append(k)
        ups = [u for u in into[links[k]['a']] if u in S and u not in done]
        if not ups: k = None; break
        ups.sort(key=lambda u: -links[u]['acc'])
        for u in ups[1:]: stack.append((u, links[k]['a']))
        k = ups[0]
    chain.reverse()   # source to mouth
    pts = []
    for c in chain: pts += links[c]['km'] if not pts else links[c]['km'][1:]
    # join to the river it flows into
    nxt = [o for o in outof[links[chain[-1]]['b']]]
    if nxt: pts.append(links[max(nxt, key=lambda o: links[o]['acc'])]['km'][min(1, len(links[max(nxt, key=lambda o: links[o]['acc'])]['km']) - 1)])
    if len(pts) < 2: continue
    nm = collections.Counter()
    for c in chain: nm[links[c]['name']] += links[c]['L']
    name = max((n for n in nm if n), key=lambda n: nm[n], default='')
    a0, a1 = links[chain[0]]['acc'], links[chain[-1]]['acc']
    s = simp(pts, 0.08)
    L = sum(d2(a, b) ** 0.5 for a, b in zip(s, s[1:]))
    if L < 3: continue
    chains.append({'name': name, 'acc': [round(a0), round(a1)], 'kmpts': s})
tot = sum(len(c['kmpts']) for c in chains)
print('smaller rivers', len(chains), 'chains', tot, 'points', file=sys.stderr)
# canals: shortest path on the network between the hand-drawn ends, preferring canal and loch links
import heapq
adj = collections.defaultdict(list)
for k, l in links.items():
    if l['form'] not in ('canal', 'lake'): continue
    w = l['L'] * (1 if l['form'] == 'canal' else 1.2)
    adj[l['a']].append((l['b'], k, w)); adj[l['b']].append((l['a'], k, w))
# canal pieces that do not quite meet: join ends within 0.6 km
cend = collections.defaultdict(list)
for k, l in links.items():
    if l['form'] != 'canal': continue
    for n, q in ((l['a'], l['km'][0]), (l['b'], l['km'][-1])): cend[(int(q[0] // 2), int(q[1] // 2))].append((n, q))
for (cx, cy), lst in list(cend.items()):
    for n, q in lst:
        if len(adj[n]) > 1: continue
        best = None
        for i in range(cx - 1, cx + 2):
            for j in range(cy - 1, cy + 2):
                for m, r in cend.get((i, j), ()):
                    if m == n: continue
                    dd = d2(q, r) ** 0.5
                    if dd < 1.2 and (best is None or dd < best[0]): best = (dd, m, r)
        if best:
            gid = 'cgap:' + n + best[1]; links[gid] = dict(a=n, b=best[1], km=[q, best[2]], L=best[0], form='canal', name='', acc=0)
            adj[n].append((best[1], gid, best[0])); adj[best[1]].append((n, gid, best[0]))
def node_near(p, forms):
    best = None
    for k in near_links(p, 6):
        l = links[k]
        if l['form'] not in forms: continue
        for end, q in ((l['a'], l['km'][0]), (l['b'], l['km'][-1])):
            dd = d2(p, q)
            if best is None or dd < best[0]: best = (dd, end)
    return best[1] if best else None
def route(n0, n1):
    dist = {n0: 0}; prev = {}; h = [(0, n0)]
    while h:
        dd, n = heapq.heappop(h)
        if n == n1: break
        if dd > dist.get(n, 1e18): continue
        for m, k, w in adj[n]:
            nd = dd + w
            if nd < dist.get(m, 1e18): dist[m] = nd; prev[m] = (n, k); heapq.heappush(h, (nd, m))
    if n1 not in prev: return None
    seq = []; n = n1
    while n != n0: n, k = prev[n]; seq.append((k, n))
    seq.reverse(); pts = []
    for k, frm in seq:
        q = links[k]['km'] if links[k]['a'] == frm else links[k]['km'][::-1]
        pts += q if not pts else q[1:]
    return pts
canals = []
EXTRA = {'Caledonian Canal': {'Loch Ness', 'Loch Oich', 'Loch Lochy', 'Loch Dochfour'}}
for c in hand['canals']:
    old = [km(p) for p in c['pts']]
    names = {c['name']} | EXTRA.get(c['name'], set())
    sel = [k for k, l in links.items() if l['name'] in names and 'km' in l]
    A = collections.defaultdict(list); ends = {}
    for k in sel:
        l = links[k]; A[l['a']].append((l['b'], k, l['L'])); A[l['b']].append((l['a'], k, l['L']))
        ends[l['a']] = l['km'][0]; ends[l['b']] = l['km'][-1]
    nodes = list(ends)
    # join the pieces: repeatedly link the closest pair of nodes in different pieces (up to 8 km)
    par = {}
    def fnd(x):
        while par.setdefault(x, x) != x: x = par[x]
        return x
    for k in sel: par[fnd(links[k]['a'])] = fnd(links[k]['b'])
    pairs = sorted((d2(ends[n], ends[m]), n, m) for i, n in enumerate(nodes) for m in nodes[i + 1:] if d2(ends[n], ends[m]) < 64)
    for dd, n, m in pairs:
        if fnd(n) == fnd(m): continue
        par[fnd(n)] = fnd(m); dd = dd ** 0.5
        g = 'g:' + n + m; links.setdefault(g, dict(a=n, b=m, km=[ends[n], ends[m]], L=dd, form='canal', name=''))
        A[n].append((m, g, dd * 1.5)); A[m].append((n, g, dd * 1.5))
    s = None
    if nodes:
        n0 = min(nodes, key=lambda n: d2(ends[n], old[0])); n1 = min(nodes, key=lambda n: d2(ends[n], old[-1]))
        dist = {n0: 0}; prev = {}; h = [(0, n0)]
        while h:
            dd, n = heapq.heappop(h)
            if n == n1: break
            if dd > dist.get(n, 1e18): continue
            for m, k, w in A[n]:
                nd = dd + w
                if nd < dist.get(m, 1e18): dist[m] = nd; prev[m] = (n, k); heapq.heappush(h, (nd, m))
        if n1 in prev:
            seq = []; n = n1
            while n != n0: n, k = prev[n]; seq.append((k, n))
            seq.reverse(); pts = []
            for k, frm in seq:
                q = links[k]['km'] if links[k]['a'] == frm else links[k]['km'][::-1]
                pts += q if not pts else q[1:]
            s = simp(pts, 0.05)
            L = sum(d2(a, b) ** 0.5 for a, b in zip(s, s[1:])); L0 = sum(d2(a, b) ** 0.5 for a, b in zip(old, old[1:]))
            if L > L0 * 1.45 or d2(s[0], old[0]) > 25 or d2(s[-1], old[-1]) > 25: print('  rejected', c['name'], round(L), round(L0), file=sys.stderr); s = None
    print(f"canal {c['name']}: {'traced ' + str(len(s)) + ' pts' if s else 'kept hand line'} ({len(sel)} links)", file=sys.stderr)
    canals.append({**{k: v for k, v in c.items() if k != 'pts'}, 'kmpts': s})
json.dump({'rivers': main, 'streams': chains, 'canals': canals}, open('rivers-new.json', 'w'), separators=(',', ':'))
