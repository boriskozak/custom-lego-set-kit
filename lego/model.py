"""Hillary Potter - Hogwarts Clock Tower Edition. Stud-grid model.
Units: X right, Y back (studs); Z up (plates). Base = 24 x 10 studs. Floor top at Z=2.
"""
import math
from catalog import C, COL

parts = []
STEP = [0]
def step(n): STEP[0] = n

class P:
    def __init__(s, bl, color, x, y, z, rot=0, box=None, conn='stud', partner=None, ld=None,
                 asm=None, note='', bom=True, studs=None):
        s.bl, s.color, s.x, s.y, s.z, s.rot = bl, color, x, y, z, rot
        s.step = STEP[0]; s.conn = conn; s.partner = partner; s.ld = ld; s.asm = asm; s.note = note; s.bom = bom
        if box is None:
            w, d, h = C[bl][2]
            if rot in (90, 270): w, d = d, w
            box = (x, y, z, x + w, y + d, z + h)
        s.box = box
        s.studs = C[bl][3] if studs is None and bl in C else bool(studs)
        s.idx = len(parts); parts.append(s)

def add(*a, **k): return P(*a, **k)

# ---------------- BASE ----------------
step(1)
for x in (0, 6, 12, 18): add('3033', 'Dark Bluish Gray', x, 0, 0, rot=90, conn='base')
step(2)
add('3832', 'Light Bluish Gray', 0, 0, 1, rot=90)
for x in (2, 8, 14): add('3033', 'Light Bluish Gray', x, 0, 1, rot=90)
add('3030', 'Light Bluish Gray', 20, 0, 1, rot=90)
F = 2  # floor level

# ---------------- FISH TANK (x1..6, y0..3) ----------------
step(4)
add('3795', 'Black', 1, 0, F); add('3795', 'Black', 1, 2, F)
T = F + 1
for yy in (0, 3):
    add('3066', 'Trans-Clear', 1, yy, T); add('3065', 'Trans-Clear', 5, yy, T)
for xx in (1, 6): add('3065', 'Trans-Clear', xx, 1, T, rot=90)
rock = add('6541', 'Dark Bluish Gray', 2, 1, T, rot=90, note='aquarium rock; Technic hole points +X')
for xx, c in ((3, 'Pearl Gold'), (4, 'Tan'), (5, 'Pearl Gold')): add('98138', c, xx, 2, T)
step(5)
hz = T + 14/8  # technic hole axis height
add('64648', 'Medium Azure', 0, 0, 0, box=(3.0, 1.125, hz - 11/8, 5.85, 1.875, hz + 14/8), conn='stud-in-technic-hole',
    partner=rock.idx, ld=('64648', 90, (60, -hz*8, 30)), note='betta: mouth stud pressed into rock\'s pin hole')
for yy in (0, 3):
    add('3065', 'Trans-Clear', 1, yy, T+3); add('3066', 'Trans-Clear', 3, yy, T+3)
for xx in (1, 6): add('3065', 'Trans-Clear', xx, 1, T+3, rot=90)

# ---------------- SPELL BOOKS + HEDWIG (x1..4, y4..6) ----------------
def book(z, col):
    add('3710', col, 1, 4, z); add('3020', col, 1, 5, z)              # bottom cover
    add('3710', col, 1, 4, z+1); add('3020', 'Tan', 1, 5, z+1)          # spine (front) + pages
    add('3020', col, 1, 4, z+2); add('3710', col, 1, 6, z+2)            # top cover (seam crosses)
step(6); book(F, 'Dark Red'); book(F+3, 'Dark Blue')
step(7); book(F+6, 'Dark Red')
TB = F + 9
add('98138', 'Pearl Gold', 4, 4, TB); add('98138', 'Pearl Gold', 4, 6, TB)
add('92084pb03', 'White', 0, 0, 0, box=(1.65, 4.65, TB, 3.35, 6.9, TB + 59/8), conn='stud', studs=False,
    ld=('92084', 0, (50, -TB*8, 110)), note='Hedwig on one stud (anti-stud underside)')
parts[-1].anti = [(2, 5)]

# ---------------- VIADUCT (x0..12, y7..8) ----------------
def vz(k): return F + 3*k
step(8)
for k in range(3):
    add('3003', 'Tan', 0, 7, vz(k)); add('3003', 'Tan', 6, 7, vz(k)); add('3004', 'Tan', 12, 7, vz(k), rot=90)
step(9)
k = 3
add('3004', 'Tan', 0, 7, vz(k), rot=90)
for yy in (7, 8):
    add('3665', 'Tan', 1, yy, vz(k), rot=270); add('3665', 'Tan', 5, yy, vz(k), rot=90)
    add('3665', 'Tan', 7, yy, vz(k), rot=270); add('3665', 'Tan', 11, yy, vz(k), rot=90)
step(10)
k = 4
add('3003', 'Tan', 0, 7, vz(k)); add('3003', 'Tan', 6, 7, vz(k)); add('3004', 'Tan', 12, 7, vz(k), rot=90)
for yy in (7, 8):
    add('3665', 'Tan', 2, yy, vz(k), rot=270); add('3665', 'Tan', 4, yy, vz(k), rot=90)
    add('3665', 'Tan', 8, yy, vz(k), rot=270); add('3665', 'Tan', 10, yy, vz(k), rot=90)
step(11)
k = 5
add('3003', 'Tan', 0, 7, vz(k)); add('3001', 'Tan', 2, 7, vz(k)); add('3001', 'Tan', 6, 7, vz(k))
add('3003', 'Tan', 10, 7, vz(k)); add('3004', 'Tan', 12, 7, vz(k), rot=90)
VD = vz(6)
add('3795', 'Dark Bluish Gray', 0, 7, VD); add('3795', 'Dark Bluish Gray', 6, 7, VD); add('3023', 'Dark Bluish Gray', 12, 7, VD, rot=90)
step(12)
s1 = add('3062b', 'Trans-Clear', 9, 7, VD+1); s2 = add('3062b', 'Trans-Clear', 9, 7, VD+4)
add('37704', 'Pearl Gold', 0, 0, 0, box=(8.15, 7.05, VD+7, 10.85, 7.95, VD+10), conn='bar-in-open-stud', partner=s2.idx,
    ld=('37704', 0, (190, -(VD+7)*8, 150)), note='Snitch stub bar in the open stud of a clear round brick')

# ---------------- CLOCK TOWER (x13..22, y3..8) ----------------
X0, X1, Y0, Y1 = 13, 22, 3, 8
def cz(c): return F + 3*c
taken = {}  # (c, x, y) -> True
def take(c, cells):
    for xy in cells: taken[(c,) + xy] = True
special = []
# arch passage
for c in range(3): take(c, [(x, Y0) for x in range(16, 20)])
for c in (3, 4): take(c, [(x, Y0) for x in range(15, 21)])
take(3, [(X1, y) for y in range(4, 8)])           # window sill brick
for c in (4, 5, 6): take(c, [(X1, 5), (X1, 6)])  # window
take(6, [(17, Y0)])                              # clock mount

def sides(c):
    if c % 2 == 0:
        return [('x', Y0, list(range(X0, X1+1))), ('x', Y1, list(range(X0, X1+1))),
                ('y', X0, list(range(Y0+1, Y1))), ('y', X1, list(range(Y0+1, Y1)))]
    return [('x', Y0, list(range(X0+1, X1))), ('x', Y1, list(range(X0+1, X1))),
            ('y', X0, list(range(Y0, Y1+1))), ('y', X1, list(range(Y0, Y1+1)))]

PIECE = {1: '3005', 2: '3004', 3: '3622', 4: '3010'}
MAS = {2: '98283', 4: '15533'}
def fill_course(c):
    for axis, fixed, cells in sides(c):
        runs, cur = [], []
        for v in cells:
            xy = (v, fixed) if axis == 'x' else (fixed, v)
            if taken.get((c,) + xy):
                if cur: runs.append(cur); cur = []
            else: cur.append(v)
        if cur: runs.append(cur)
        for run in runs:
            n = len(run); lens = []
            first = 2 if (c % 2 == 1 and n >= 4) else 0
            if first: lens.append(2); n -= 2
            while n > 0:
                L = 4 if n >= 4 and n != 5 else (3 if n in (3, 5) else (2 if n == 2 else 1))
                if n == 5: L = 3
                lens.append(L); n -= L
            v = run[0]
            for L in lens:
                bl = MAS.get(L, PIECE[L]) if c % 2 == 1 else PIECE[L]
                if axis == 'x': add(bl, 'Tan', v, fixed, cz(c))
                else: add(bl, 'Tan', fixed, v, cz(c), rot=90)
                v += L

step(13); fill_course(0); fill_course(1)
step(14); fill_course(2)
step(15)
add('15254', 'Tan', 15, Y0, cz(3))
add('3001', 'Tan', X1, 4, cz(3), rot=90, note='window sill, overhangs 1 stud outward')
fill_course(3)
SILL = cz(4)
clip = add('61252', 'Tan', X1+1, 4, SILL, box=(23, 3.3, SILL, 24, 5, SILL+1), note='clip holds broom handle')
add('63864', 'Tan', X1+1, 5, SILL, rot=90)
step(16)
win = add('30044', 'Tan', X1, 5, cz(4), rot=90)
add('30046', 'Pearl Gold', 0, 0, 0, box=(22.4, 5.05, cz(4)+0.5, 22.6, 6.95, cz(4)+7.5), conn='pane-in-window', partner=win.idx,
    ld=('30046', 90, (450, -(cz(4)*8) - 64 + 24, 120)), note='lattice pane clips into window frame')
fill_course(4); fill_course(5)
step(17)
add('3023', 'Tan', X1, 5, cz(4)+8, rot=90)
mount = add('87087', 'Tan', 17, Y0, cz(6), note='side stud faces front for the clock')
cyc = cz(6) + 14/8
add('67095pb085', 'White', 0, 0, 0, box=(16, 2.6, cyc - 3.75, 19, 3.0, cyc + 3.75), conn='side-stud', partner=mount.idx,
    ld=('67095p04', 'face-front', (350, -cyc*8, 52)), note='3x3 round clock tile on the side stud')
fill_course(6); fill_course(7); fill_course(8)
DK = cz(9)
step(18)
add('3033', 'Tan', X0, Y0, DK)
R = DK + 1
step(19)
add('3040', 'Tan', 15, Y0, R, rot=90); add('3040', 'Tan', 19, Y0, R, rot=270); add('3004', 'Tan', 17, Y0, R)
add('3037', 'Dark Bluish Gray', 15, 4, R, rot=90); add('3040', 'Dark Bluish Gray', 15, 8, R, rot=90)
add('3037', 'Dark Bluish Gray', 19, 4, R, rot=270); add('3040', 'Dark Bluish Gray', 19, 8, R, rot=270)
add('3001', 'Dark Bluish Gray', 17, 4, R, rot=90); add('3004', 'Dark Bluish Gray', 17, 8, R)
step(20)
add('3040', 'Tan', 16, Y0, R+3, rot=90); add('3040', 'Tan', 18, Y0, R+3, rot=270)
add('3037', 'Dark Bluish Gray', 16, 4, R+3, rot=90); add('3040', 'Dark Bluish Gray', 16, 8, R+3, rot=90)
add('3037', 'Dark Bluish Gray', 18, 4, R+3, rot=270); add('3040', 'Dark Bluish Gray', 18, 8, R+3, rot=270)
for yy in (3, 5, 7): add('3043', 'Dark Bluish Gray', 17, yy, R+6, rot=90)
step(21)
for tx in (13, 21):
    add('3941', 'Tan', tx, Y0, R); add('3941', 'Tan', tx, Y0, R+3)
    add('3942c', 'Dark Bluish Gray', tx, Y0, R+6)
    add('4073', 'Pearl Gold', tx+0.5, Y0+0.5, R+12); add('4589', 'Pearl Gold', tx+0.5, Y0+0.5, R+13)
step(22)
p1 = add('3062b', 'Black', 21, 7, R); p2 = add('3062b', 'Black', 21, 7, R+3)
bar = add('30374', 'Black', 0, 0, 0, box=(21.4, 7.4, R+5.5, 21.6, 7.6, R+15.5), conn='bar-in-open-stud', partner=p2.idx,
          ld=('30374', 0, (430, -(R+15.5)*8, 150)), note='flagpole')
add('4073', 'Pearl Gold', 21, 7, R+15, conn='bar-in-underside', partner=bar.idx)
add('4589', 'Pearl Gold', 21, 7, R+16)
add('2335', 'White', 0, 0, 0, box=(21.6, 7.33, R+10, 24.0, 7.67, R+15), conn='clip-on-bar', partner=bar.idx,
    ld=('2335', 90, (430, -(R+15)*8, 150)), note='CUSTOM PRINT: dark green field, white eagle')
step(23)
hb = 3.65
add('4332', 'Reddish Brown', 0, 0, 0, box=(23.15, 1.7, F, 23.85, 4.0, F + 17.5), conn='clip', partner=clip.idx,
    ld=('4332', 0, (470, -(F + 17.5)*8, hb*20)), note='broom stands on the floor, handle held by the clip')

# ---------------- WITCH (legs on studs x8..9, y4) ----------------
step(24)
mx, my = 9.0, 4.5; TT = F + 9  # torso top Z
W = 'witch'
legs = add('970c00', 'Black', 0, 0, 0, box=(8, 4, F, 10, 5, F+5), asm=W, studs=False, ld=('legs', 0, None))
legs.anti = [(8, 4), (9, 4)]
add('973', 'Black', 0, 0, 0, box=(8.1, 4.0, F+5, 9.9, 5.0, TT), conn='minifig', asm=W, partner=legs.idx, ld=('torso', 0, None),
    note='CUSTOM PRINT blank: Gryffindor crest on black robe')
add('981982', 'Black', 0, 0, 0, box=(7.45, 3.9, F+5.5, 10.55, 5.0, TT), conn='minifig', asm=W, partner=legs.idx, ld=None)
add('983', 'Yellow', 0, 0, 0, box=(7.6, 3.4, F+5.5, 8.1, 4.0, F+6.8), conn='minifig', asm=W, partner=legs.idx, ld=None)
add('983', 'Yellow', 0, 0, 0, box=(9.9, 3.4, F+5.5, 10.4, 4.0, F+6.8), conn='minifig', asm=W, partner=legs.idx, ld=None)
add('3626pb1358', 'Yellow', 0, 0, 0, box=(8.5, 4.0, TT, 9.5, 5.0, TT+3.5), conn='minifig', asm=W, partner=legs.idx, ld=('head', 0, None))
add('20606pb07', 'Orange', 0, 0, 0, box=(7.5, 3.05, TT-1.1, 10.5, 5.95, TT+6.6), conn='minifig', asm=W, partner=legs.idx, ld=('hair', 0, None),
    note='hair colour fixed by the part; see notes')
add('522', 'Black', 0, 0, 0, box=(8.0, 5.0, F+3, 10.0, 5.3, TT), conn='minifig', asm=W, partner=legs.idx, ld=('cape', 0, None))
add('36752a', 'Reddish Brown', 0, 0, 0, box=(10.0, 3.6, F+5.5, 10.5, 4.4, F+11.1), conn='hand', asm=W, partner=legs.idx, ld=('wand', 0, None))

# ---------------- DOGS (brick-built) ----------------
SN = 10/8
def dog(a, b, face, body, head, snout, ears, back, tail):
    """face: '+x', '-x', '-y'. a,b = min corner of the 3-long footprint."""
    if face in ('+x', '-x'):
        rear, front = (a, a+2) if face == '+x' else (a+2, a)
        add('3062b', body, rear, b, F); add('3062b', body, front, b, F)
        add('3623', body, a, b, F+3)
        add('3004', body, a if face == '+x' else a+1, b, F+4)
        h = add('87087', head, front, b, F+4, rot=270 if face == '+x' else 90)
        zc = F + 4 + 14/8
        if face == '+x':
            add('98138', snout, 0, 0, 0, box=(front+1, b, zc-SN, front+1.4, b+1, zc+SN), conn='side-stud', partner=h.idx,
                ld=('98138', 'face+x', ((front+1)*20 + 8, -zc*8, (b+0.5)*20)))
        else:
            add('98138', snout, 0, 0, 0, box=(front-0.4, b, zc-SN, front, b+1, zc+SN), conn='side-stud', partner=h.idx,
                ld=('98138', 'face-x', (front*20 - 8, -zc*8, (b+0.5)*20)))
        add('54200', ears, front, b, F+7, rot=90 if face == '+x' else 270)
        add('3070b', back, a+1, b, F+7)
        add('15070', tail, rear, b, F+7)
    else:  # facing -y: head at y=b
        add('3062b', body, a, b+2, F); add('3062b', body, a, b, F)
        add('3623', body, a, b, F+3, rot=90)
        add('3004', body, a, b+1, F+4, rot=90)
        h = add('87087', head, a, b, F+4)
        zc = F + 4 + 14/8
        add('98138', snout, 0, 0, 0, box=(a, b-0.4, zc-SN, a+1, b, zc+SN), conn='side-stud', partner=h.idx,
            ld=('98138', 'face-front', ((a+0.5)*20, -zc*8, b*20 - 8)))
        add('54200', ears, a, b, F+7, rot=180)
        add('3070b', back, a, b+1, F+7)
        add('15070', tail, a, b+2, F+7)
step(25); dog(7, 1, '+x', 'Tan', 'Tan', 'Black', 'Tan', 'Tan', 'Tan')                                  # George
step(26); dog(11, 1, '-y', 'Black', 'Black', 'Light Bluish Gray', 'Black', 'Black', 'Black')          # Ruby
step(27); dog(14, 1, '-x', 'White', 'Black', 'White', 'Black', 'Black', 'White')                       # Mo

# ---------------- PLANTS ----------------
def plant(x, y, z, rot, col='Green'):
    # leaves extend +1.4 stud along local +x and 1.3 stud along local -z of the LDraw part
    cx, cy = x + .5, y + .5
    ex = {0: (1.4, 0), 90: (0, -1.4), 180: (-1.4, 0), 270: (0, 1.4)}[rot]
    ez = {0: (0, -1.3), 90: (-1.3, 0), 180: (0, 1.3), 270: (1.3, 0)}[rot]
    xs = [cx - .5, cx + .5, cx + ex[0], cx + ez[0]]; ys = [cy - .5, cy + .5, cy + ex[1], cy + ez[1]]
    add('32607', col, x, y, z, rot=rot, box=(min(xs), min(ys), z, max(xs), max(ys), z + 0.6))
step(28)
for (x, y, r) in ((0, 1, 180), (0, 5, 180)):
    plant(x, y, F, r); plant(x, y, F+1, r, 'Bright Green')
for (x, y, r) in ((21, 1, 0), (19, 0, 90)):
    plant(x, y, F, r); plant(x, y, F+1, r, 'Bright Green')

# ---------------- COBBLESTONES (added last, only on free floor) ----------------
step(3)
COBBLE = []  # filled by build.py after collision-free test
