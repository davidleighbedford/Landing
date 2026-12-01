import json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from proj import bng
coast = json.load(open('coast-new.json')); sh = json.load(open('shapes-new.json')); hand = json.load(open('hand.json'))
un = lambda f: (f[0::2], f[1::2])
COL = {'moor': '#b9a27a', 'hills': '#c9b48a', 'mountains': '#9a8a7a', 'bog': '#9fb39a', 'forest': '#6f9a5a'}
def fig(name, box, size=(10, 10)):
    f, ax = plt.subplots(figsize=size, dpi=110)
    for p in coast['land']: x, y = un(p); ax.fill(x + x[:1], y + y[:1], color='#efe6cf', lw=0.4, ec='#6a8a9a')
    for cls in ('moor', 'hills', 'mountains', 'bog', 'forest'):
        for n, poly in sh[cls]: x, y = zip(*poly); ax.fill(x, y, color=COL[cls], alpha=0.6, lw=0.5, ec='k')
        for n, poly in hand[cls]: x, y = zip(*[bng(*p) for p in poly]); ax.plot(x + x[:1], y + y[:1], color='red', lw=0.5)
    for n, kind, poly in sh['woods']: x, y = zip(*poly); ax.fill(x, y, color='#3f7a3a' if kind == 'wood' else '#8fbf6a', lw=0.3, ec='k')
    for n, poly in sh['lakes']: x, y = zip(*poly); ax.fill(x, y, color='#6aa0d0', lw=0.3, ec='#235')
    ax.set_xlim(box[0], box[2]); ax.set_ylim(box[3], box[1]); ax.set_aspect('equal')
    f.savefig(f'/tmp/pv2-{name}.png', bbox_inches='tight'); plt.close(f)
fig('england', (150, 650, 660, 1230), (11, 13))
fig('scotland', (0, 250, 450, 700), (11, 11))
fig('south', (380, 1000, 600, 1150))
