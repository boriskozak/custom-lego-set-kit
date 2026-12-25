import os, sys, json, math, itertools, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model
from model import parts, add, P, F
from catalog import C, COL
try:
    from ldbbox import allpts  # LDraw geometry helper, only needed for export_ldr (not in this repo, see lego/README.md)
except ImportError:
    allpts = None

EPS = 1e-6
SPECIAL_OVERLAP = {'bar-in-open-stud', 'clip', 'clip-on-bar', 'pane-in-window', 'bar-in-underside',
                   'stud-in-technic-hole', 'hand', 'side-stud', 'minifig'}

def overlap(a, b, tol=0.02):
    return all(min(a[i+3], b[i+3]) - max(a[i], b[i]) > tol for i in range(3))

def touching(a, b, tol=0.05):
    return all(min(a[i+3], b[i+3]) - max(a[i], b[i]) > -tol for i in range(3))

def allowed(p, q):
    if p.asm and p.asm == q.asm: return True
    if p.partner == q.idx and p.conn in SPECIAL_OVERLAP: return True
    if q.partner == p.idx and q.conn in SPECIAL_OVERLAP: return True
    return False

# ---- stud geometry ----
SLOPES = {'3040', '3039', '3037'}
def cells(p):
    x0, y0, _, x1, y1, _ = p.box
    return [(x + .5, y + .5) for x in np.arange(x0, x1 - 1e-6) for y in np.arange(y0, y1 - 1e-6)]
def stud_pos(p):
    if not p.studs: return []
    x0, y0, _, x1, y1, _ = p.box
    if p.bl in ('3942c',): return [((x0 + x1) / 2, (y0 + y1) / 2)]
    cs = cells(p)
    if p.bl in SLOPES:  # studs only on the high row (opposite the sloped face)
        if p.rot == 0:   cs = [c for c in cs if c[1] > y1 - 1]
        if p.rot == 180: cs = [c for c in cs if c[1] < y0 + 1]
        if p.rot == 90:  cs = [c for c in cs if c[0] > x1 - 1]
        if p.rot == 270: cs = [c for c in cs if c[0] < x0 + 1]
    return cs
def anti_pos(p):
    if hasattr(p, 'anti'): return [(a + .5, b + .5) for a, b in p.anti]
    cs = cells(p)
    if p.bl == '3665':  # only the supported half engages studs
        x0, _, _, x1, _, _ = p.box
        if p.rot == 270: cs = [c for c in cs if c[0] < x0 + 1]
        if p.rot == 90:  cs = [c for c in cs if c[0] > x1 - 1]
    return cs

def add_cobbles(target):
    order = []
    for y in range(10):
        for x in range(24):
            order.append(((x * 7 + y * 11) % 13, x, y))
    order.sort()
    n = 0
    for _, x, y in order:
        if len(parts) >= target: break
        if (x + 2 * y) % 3 == 0:  # leave plenty of bare studs, like the concept
            continue
        box = (x, y, F, x + 1, y + 1, F + 1)
        if any(overlap(box, q.box) or (q.box[2] < F + 1 + 1e-6 and q.box[5] > F and
               min(q.box[3], box[3]) - max(q.box[0], box[0]) > 0.02 and min(q.box[4], box[4]) - max(q.box[1], box[1]) > 0.02)
               for q in parts if q.box[5] > F + EPS):
            continue
        col = ['Light Bluish Gray', 'Dark Bluish Gray'][(x + y) % 2]
        bl = '98138' if (x * y) % 4 else '4073'
        model.STEP[0] = 3
        add(bl, col, x, y, F); n += 1
    return n

def run_checks():
    rep = {'collisions': [], 'unsupported': [], 'connections': collections.Counter(), 'floating': []}
    N = len(parts)
    for i in range(N):
        for j in range(i + 1, N):
            a, b = parts[i], parts[j]
            if overlap(a.box, b.box) and not allowed(a, b):
                rep['collisions'].append((i, j, a.bl, b.bl, a.box, b.box))
    adj = collections.defaultdict(set)
    for p in parts:
        if p.conn == 'base':
            rep['connections']['rests on table'] += 1; continue
        if p.conn == 'stud':
            hits = 0
            for q in parts:
                if q is p or abs(q.box[5] - p.box[2]) > EPS or not q.studs: continue
                sp = stud_pos(q); ap = anti_pos(p)
                m = sum(1 for s in sp for a in ap if abs(s[0] - a[0]) < .01 and abs(s[1] - a[1]) < .01)
                if m:
                    hits += m; adj[p.idx].add(q.idx); adj[q.idx].add(p.idx)
            if hits == 0: rep['unsupported'].append((p.idx, p.bl, p.box))
            else: rep['connections']['stud / anti-stud (clutch)'] += 1
        else:
            q = parts[p.partner] if p.partner is not None else None
            if q is None or not touching(p.box, q.box):
                rep['unsupported'].append((p.idx, p.bl, p.box, p.conn))
            else:
                adj[p.idx].add(q.idx); adj[q.idx].add(p.idx)
                rep['connections'][p.conn] += 1
    seen = set(i for i, p in enumerate(parts) if p.conn == 'base'); st = list(seen)
    while st:
        i = st.pop()
        for j in adj[i]:
            if j not in seen: seen.add(j); st.append(j)
    rep['floating'] = [(i, parts[i].bl) for i in range(N) if i not in seen]
    return rep

SPECIAL_MASS = {'92084pb03': .6, '37704': .35, '4332': .6, '64648': .3, '2335': .6, '30374': .2, '3626pb1358': .4,
                '20606pb07': .9, '973': .6, '981982': .3, '983': .1, '970c00': .9, '522': .3, '36752a': .05,
                '67095pb085': 1.3, '30046': .4}
def mass(p):
    if p.bl in SPECIAL_MASS: return SPECIAL_MASS[p.bl]
    x0, y0, z0, x1, y1, z1 = p.box
    return 0.1 * (x1 - x0) * (y1 - y0) * (z1 - z0)

def com():
    M = sum(mass(p) for p in parts)
    c = sum(np.array([(p.box[0] + p.box[3]) / 2, (p.box[1] + p.box[4]) / 2, (p.box[2] + p.box[5]) / 2]) * mass(p) for p in parts) / M
    return M, c

# ---------------- LDraw export ----------------
def yaw(deg):
    t = math.radians(deg); c, s = round(math.cos(t), 6), round(math.sin(t), 6)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
FACE = {'face-front': np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]),
        'face+x': np.array([[0, -1, 0], [0, 0, -1], [1, 0, 0]]),
        'face-x': np.array([[0, 1, 0], [0, 0, -1], [-1, 0, 0]])}
_cache = {}
def ldpts(f):
    if f not in _cache: _cache[f] = allpts(f + '.dat')
    return _cache[f]
def ldline(color, M, pos, f):
    m = ' '.join(f'{v:g}' for v in M.flatten())
    return f'1 {COL[color][1]} {pos[0]:g} {pos[1]:g} {pos[2]:g} {m} {f}.dat'

def export_ldr(path):
    L = ['0 Hillary Potter - Hogwarts Clock Tower Edition', '0 Name: hillary_potter_clock_tower.ldr', '0 Author: Claude', '0 !LDRAW_ORG Unofficial_Model']
    cur = None
    mx, my, TT = model.mx, model.my, model.TT
    ty = -TT * 8  # torso top
    tx, tz = mx * 20, my * 20
    for p in sorted(parts, key=lambda q: q.step):
        if p.step != cur:
            if cur is not None: L.append('0 STEP')
            cur = p.step
        if p.ld is None and p.bl not in C: continue
        if p.ld is None and C[p.bl][1] is None: continue
        if p.ld is None:  # regular part: align rotated LDraw bbox with grid box
            f = C[p.bl][1]; M = yaw(p.rot)
            P_ = ldpts(f) @ M.T
            mn, mx_ = P_.min(0), P_.max(0)
            x0, y0, z0, x1, y1, z1 = p.box
            pos = (x0 * 20 - mn[0], -z0 * 8 - mx_[1], y0 * 20 - mn[2])
            if p.bl in ('3062b', '4073', '4589', '3942c', '3941', '98138', '32607'):  # centre round parts
                pos = ((x0 + x1) / 2 * 20, pos[1], (y0 + y1) / 2 * 20)
                if p.bl == '32607':
                    xs = [c for c in (p.x + .5,)]; pos = ((p.x + .5) * 20, pos[1], (p.y + .5) * 20)
            L.append(ldline(p.color, M, pos, f)); continue
        f, r, pos = p.ld
        if f == 'legs':
            L.append(ldline('Black', np.eye(3), (tx, ty + 32, tz), '3815'))
            L.append(ldline('Black', np.eye(3), (tx, ty + 44, tz), '3816'))
            L.append(ldline('Black', np.eye(3), (tx, ty + 44, tz), '3817')); continue
        if f == 'torso': L.append(ldline('Black', np.eye(3), (tx, ty, tz), '973c01')); continue
        if f == 'head': L.append(ldline('Yellow', np.eye(3), (tx, ty - 24, tz), '3626cp81')); continue
        if f == 'hair': L.append(ldline(p.color, np.eye(3), (tx, ty - 24, tz), '20606p01')); continue
        if f == 'cape': L.append(ldline('Black', np.eye(3), (tx, ty, tz), '50231')); continue
        if f == 'wand':
            H = np.array([[0.985, 0.1202, -0.1202], [-0.17, 0.6964, -0.6964], [0, 0.707, 0.707]])
            L.append(ldline('Reddish Brown', H, (tx + 23.69, ty + 26.774, tz - 9.898), '36752a')); continue
        M = FACE[r] if isinstance(r, str) else yaw(r)
        L.append(ldline(p.color, M, pos, f))
    open(path, 'w').write('\n'.join(L) + '\n')
    return len([l for l in L if l.startswith('1 ')])

if __name__ == '__main__':
    target = int(sys.argv[1]) if len(sys.argv) > 1 else 364
    n = add_cobbles(target)
    rep = run_checks()
    M, c = com()
    print('parts', len(parts), 'cobbles', n)
    print('collisions', len(rep['collisions']))
    for x in rep['collisions'][:40]: print('  C', x)
    print('unsupported', len(rep['unsupported']))
    for x in rep['unsupported'][:40]: print('  U', x)
    print('floating', rep['floating'][:20])
    print('connections', dict(rep['connections']))
    print('mass %.1f g  COM (%.2f, %.2f, %.2f)' % (M, *c))
