import os, sys, json, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build, model
from model import parts
from catalog import C, COL
build.add_cobbles(364)
S = json.load(open('out/summary.json'))

s = 15.0; C30 = 0.866
def pr(X, Y, Z):
    return ((X + Y) * C30 * s, (X - Y) * 0.5 * s - Z * 0.4 * s)
def shade(hexc, f):
    h = hexc.lstrip('#'); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    if f > 1: r, g, b = (int(v + (255 - v) * (f - 1)) for v in (r, g, b))
    else: r, g, b = (int(v * f) for v in (r, g, b))
    return f'#{r:02x}{g:02x}{b:02x}'
def poly(pts, fill, stroke, sw, op=1):
    d = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    return f'<polygon points="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" fill-opacity="{op}"/>'

def draw_box(b, col, new=False, studs=(), ox=0, oy=0):
    x0, y0, z0, x1, y1, z1 = b
    hexc = COL[col][2]; trans = col.startswith('Trans')
    op = 0.45 if trans else 1
    st = '#d6336c' if new else '#2b2b2b'; sw = 1.6 if new else 0.5
    P = lambda X, Y, Z: (pr(X, Y, Z)[0] + ox, pr(X, Y, Z)[1] + oy)
    out = []
    out.append(poly([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], shade(hexc, 1.25), st, sw, op))
    out.append(poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], hexc, st, sw, op))
    out.append(poly([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], shade(hexc, .72), st, sw, op))
    for (cx, cy) in studs:
        X, Y = P(cx, cy, z1)
        out.append(f'<ellipse cx="{X:.1f}" cy="{Y - 1.5:.1f}" rx="{.3*s*1.2:.1f}" ry="{.3*s*0.6:.1f}" fill="{shade(hexc,1.1)}" stroke="{st}" stroke-width="0.4" fill-opacity="{op}"/>')
    return out

def key(p):
    x0, y0, z0, x1, y1, z1 = p.box
    return ((x0 + x1) / 2 - (y0 + y1) / 2) + 0.02 * z0 + 0.001 * p.idx

W_, H_ = 560, 600; OX, OY = 40, 470
def scene(upto, newstep):
    out = []
    for p in sorted([q for q in parts if q.step <= upto], key=key):
        out += draw_box(p.box, p.color, new=(p.step == newstep), studs=build.stud_pos(p), ox=OX, oy=OY)
    return f'<svg viewBox="0 0 {W_} {H_}" class="scene" xmlns="http://www.w3.org/2000/svg">' + ''.join(out) + '</svg>'

def icon(bl, col, p):
    x0, y0, z0, x1, y1, z1 = p.box
    w, d, h = x1 - x0, y1 - y0, z1 - z0
    sc = 1.0
    ox, oy = 8, 10 + 0.5 * d * s + h * .4 * s
    els = draw_box((0, 0, 0, w, d, h), col, studs=[(c[0] - x0, c[1] - y0) for c in build.stud_pos(p)], ox=ox, oy=oy)
    vw = (w + d) * C30 * s + 16; vh = (w + d) * .5 * s + h * .4 * s + 20
    return f'<svg viewBox="0 0 {vw:.0f} {vh:.0f}" width="{min(vw,110):.0f}" xmlns="http://www.w3.org/2000/svg">' + ''.join(els) + '</svg>'

TITLES = {1: 'Base, layer 1 (dark grey)', 2: 'Base, layer 2 (light grey, seams crossed)', 3: 'Cobblestones',
 4: 'Fish tank: base, first clear course, rock and pebbles', 5: 'Betta fish into the rock, second clear course',
 6: 'Spell books 1 and 2', 7: 'Spell book 3, gold studs, Hedwig', 8: 'Viaduct piers', 9: 'Pointed arches, first step',
 10: 'Pointed arches, second step (the points meet)', 11: 'Viaduct tie course and walkway', 12: 'Golden Snitch on a clear stand',
 13: 'Clock tower, courses 1-2', 14: 'Clock tower, course 3', 15: 'Arch passage and window sill, course 4',
 16: 'Lit window with gold lattice, courses 5-6', 17: 'Clock, courses 7-9', 18: 'Tower ceiling plate',
 19: 'Slate roof, row 1 (tan front gable)', 20: 'Slate roof, row 2 and ridge', 21: 'Conical turrets with gold finials',
 22: 'Flagpole and the Eagles flag', 23: 'Broom in its clip', 24: 'The witch', 25: 'George (tan)',
 26: 'Ruby (black, grey muzzle)', 27: 'Mo (white, black head and ears)', 28: 'Plants'}

steps = sorted(set(p.step for p in parts))
sec = []
for n, st in enumerate(steps, 1):
    new = [p for p in parts if p.step == st]
    grp = collections.OrderedDict()
    for p in new:
        k = (p.bl, p.color); grp.setdefault(k, [0, p]); grp[k][0] += 1
    calls = ''.join(f'<div class="call">{icon(bl, col, p)}<div class="q">{q}x</div><div class="pn">{bl}<br><span>{html.escape(col)}</span></div></div>'
                    for (bl, col), (q, p) in grp.items())
    notes = ''.join(f'<li>{html.escape(C[p.bl][0])}: {html.escape(p.note)}</li>' for p in new if p.note)
    sec.append(f'<section class="step"><div class="sh"><span class="num">{n}</span><span class="tt">{TITLES.get(st, "")}</span></div>'
               f'<div class="calls">{calls}</div>{scene(st, st)}' + (f'<ul class="sn">{notes}</ul>' if notes else '') + '</section>')

rows = ''.join(f'<tr><td>{r["bl"]}</td><td>{html.escape(r["name"])}</td><td>{html.escape(r["color"])} ({r["cid"]})</td><td class="r">{r["qty"]}</td><td class="r">${r["ext"]:.2f}</td></tr>' for r in S['rows'])
conn = ''.join(f'<tr><td>{html.escape(k)}</td><td class="r">{v}</td></tr>' for k, v in S['connections'].items())
open('out/steps.html', 'w').write('\n'.join(sec))
open('out/bom_rows.html', 'w').write(rows)
open('out/conn_rows.html', 'w').write(conn)
open('out/final.svg', 'w').write(scene(99, -1))
print(len(steps), 'steps')
