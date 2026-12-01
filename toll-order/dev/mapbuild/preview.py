import json, sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from proj import bng
coast = json.load(open('coast-new.json')); rv = json.load(open('rivers-new.json')); rl = json.load(open('rail-new.json')); hand = json.load(open('hand.json'))
un = lambda f: (f[0::2], f[1::2])
def fig(name, box, size=(10, 10)):
    f, ax = plt.subplots(figsize=size, dpi=110)
    for p in coast['land']: x, y = un(p); ax.fill(x + x[:1], y + y[:1], color='#efe6cf', lw=0.4, ec='#6a8a9a')
    for p in coast['foreign']: x, y = un(p); ax.fill(x + x[:1], y + y[:1], color='#ddd', lw=0.4, ec='#999')
    for b in coast['border']: x, y = un(b); ax.plot(x, y, color='purple', lw=0.8, ls=':')
    for s in rv['streams']:
        x, y = zip(*s['kmpts']); a = s['acc'][1]; ax.plot(x, y, color='#5a9bd5', lw=0.4 + 0.6 * (a > 300) + 0.6 * (a > 1000))
    for r in rv['rivers']:
        if r.get('kmpts'): x, y = zip(*r['kmpts']); ax.plot(x, y, color='#1f5fa8', lw=1.8)
    for r in hand['rivers']: x, y = zip(*[bng(*p) for p in r['pts']]); ax.plot(x, y, color='red', lw=0.6, alpha=0.6)
    for c in rv['canals']:
        if c.get('kmpts'): x, y = zip(*c['kmpts']); ax.plot(x, y, color='teal', lw=1.2)
    for r in rl:
        if r.get('kmpts'): x, y = zip(*r['kmpts']); ax.plot(x, y, color='k', lw=1.4)
    for r in hand['railways']: x, y = zip(*[bng(*p) for p in r['pts']]); ax.plot(x, y, color='orange', lw=0.8, alpha=0.8)
    ax.set_xlim(box[0], box[2]); ax.set_ylim(box[3], box[1]); ax.set_aspect('equal'); ax.set_title(name)
    f.savefig(f'/tmp/pv-{name}.png', bbox_inches='tight'); plt.close(f)
fig('england', (150, 650, 660, 1230), (11, 13))
fig('north', (250, 780, 480, 950))
fig('solent', (380, 1100, 520, 1180))
