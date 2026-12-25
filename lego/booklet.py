"""LEGO-style instruction booklet (PDF) for the Hillary Potter clock tower.
Small wordless steps, parts callout per step, new parts in full colour, earlier parts faded."""
import sys, os, collections, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build, model
from model import parts
from catalog import C, COL
import ldrender as R
import vtk
from vtk.util import numpy_support as ns
from PIL import Image, ImageChops

build.add_cobbles(364)
build.PART_TAGS = True
LDR = 'out/booklet/model_tagged.ldr'
os.makedirs('out/booklet/steps', exist_ok=True); os.makedirs('out/booklet/icons', exist_ok=True)
build.export_ldr(LDR)

# ---- map part idx -> LDraw items ----
items_of = collections.defaultdict(list); cur = None
for line in open(LDR):
    t = line.split()
    if t[:2] == ['0', 'PART']: cur = int(t[2]); continue
    if t and t[0] == '1':
        c = int(t[1]); m = list(map(float, t[2:14]))
        if t[14] == '2335.dat': c = 288  # flag shown dark green (custom print)
        items_of[cur].append((c, np.array(m[:3]), np.array(m[3:]).reshape(3, 3), t[14]))
P = {p.idx: p for p in parts}

# ---- sub-steps ----
MAXN = 8
def chunks(ps):
    ps = sorted(ps, key=lambda p: (round(p.box[2], 2), p.box[1], p.box[0]))
    layers = collections.OrderedDict()
    for p in ps: layers.setdefault(round(p.box[2], 2), []).append(p)
    out = []
    for z, L in layers.items():
        L = sorted(L, key=lambda p: (p.box[0], p.box[1]))
        n = max(1, -(-len(L) // (12 if all(q.bl in ('98138', '4073') for q in L) else MAXN)))
        k = -(-len(L) // n)
        for i in range(0, len(L), k): out.append(L[i:i + k])
    merged = []  # merge tiny neighbouring groups
    for g in out:
        if merged and len(merged[-1]) + len(g) <= 5: merged[-1] = merged[-1] + g
        else: merged.append(g)
    return merged

SUB = []
bystep = collections.defaultdict(list)
for p in parts: bystep[p.step].append(p)
for s in sorted(bystep):
    ps = [p for p in bystep[s] if items_of.get(p.idx) or p.bl in C]
    if s in (24,):  # the witch: one step (minifig)
        SUB.append(ps); continue
    SUB.extend(chunks(ps))
order = {}
for i, g in enumerate(SUB):
    for p in g: order[p.idx] = i

# ---- build-order sanity: every part must rest on something already placed ----
EPS = 1e-6
bad = []
for p in parts:
    if p.conn == 'base': continue
    if p.conn == 'stud':
        sup = [q for q in parts if q is not p and abs(q.box[5] - p.box[2]) < EPS and q.studs and
               any(abs(s[0] - a[0]) < .01 and abs(s[1] - a[1]) < .01 for s in build.stud_pos(q) for a in build.anti_pos(p))]
        if not any(order[q.idx] <= order[p.idx] for q in sup): bad.append((p.idx, p.bl, p.step))
    elif p.partner is not None and order[p.partner] > order[p.idx]:
        bad.append((p.idx, p.bl, p.step, 'partner later'))
print('substeps', len(SUB), 'order problems', bad[:10])

# ---- rendering ----
def actors(groups_spec, fade_edges=False):
    acts = []
    for (rgb, op, edge_op), tris, edges in groups_spec:
        if len(tris):
            T = np.concatenate(tris).reshape(-1, 3); n = len(T) // 3
            pts = vtk.vtkPoints(); pts.SetData(ns.numpy_to_vtk(T.astype(np.float32), deep=1))
            cells = np.hstack([np.full((n, 1), 3), np.arange(3 * n).reshape(n, 3)]).astype(np.int64).ravel()
            ca = vtk.vtkCellArray(); ca.SetCells(n, ns.numpy_to_vtkIdTypeArray(cells, deep=1))
            pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca)
            cl = vtk.vtkCleanPolyData(); cl.SetInputData(pd); cl.SetTolerance(0.0)
            nm = vtk.vtkPolyDataNormals(); nm.SetInputConnection(cl.GetOutputPort()); nm.SetFeatureAngle(35); nm.SplittingOn()
            mp = vtk.vtkPolyDataMapper(); mp.SetInputConnection(nm.GetOutputPort())
            a = vtk.vtkActor(); a.SetMapper(mp); pr = a.GetProperty()
            pr.SetColor(*rgb); pr.SetOpacity(op); pr.SetAmbient(.28); pr.SetDiffuse(.75); pr.SetSpecular(.2); pr.SetSpecularPower(30)
            acts.append(a)
        if len(edges):
            E = np.concatenate(edges).reshape(-1, 3); n = len(E) // 2
            pts = vtk.vtkPoints(); pts.SetData(ns.numpy_to_vtk(E.astype(np.float32), deep=1))
            cells = np.hstack([np.full((n, 1), 2), np.arange(2 * n).reshape(n, 2)]).astype(np.int64).ravel()
            ca = vtk.vtkCellArray(); ca.SetCells(n, ns.numpy_to_vtkIdTypeArray(cells, deep=1))
            pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetLines(ca)
            mp = vtk.vtkPolyDataMapper(); mp.SetInputData(pd); mp.SetResolveCoincidentTopologyToPolygonOffset()
            a = vtk.vtkActor(); a.SetMapper(mp); a.GetProperty().SetColor(.1, .1, .1); a.GetProperty().SetLineWidth(1.3)
            a.GetProperty().SetOpacity(edge_op); a.GetProperty().LightingOff(); acts.append(a)
    return acts

def colour(cc, faded):
    rgb, alpha = R.COLS.get(cc, ((.6, .6, .6), 1))
    op = (.16 if cc == 47 else max(alpha, .35)) if alpha < 1 else 1.0
    if faded:
        rgb = tuple(.42 * v + .58 for v in rgb)
    return rgb, op

def spec_for(entries, faded, xray=False):
    groups = {}
    edges = []
    for c, pos, M, f in entries:
        T, TC, E = R.flat(f)
        if len(T):
            W = T @ M.T + pos; cols = np.where(TC == 16, c, TC)
            for cc in np.unique(cols):
                key = cc if cc in R.COLS else 71
                groups.setdefault(key, []).append(W[cols == cc])
        if len(E): edges.append(E @ M.T + pos)
    out = []
    first = True
    for cc, tris in groups.items():
        rgb, op = colour(cc, faded)
        if xray and faded: op = min(op, .22)
        out.append(((rgb, op, (.18 if faded else .6) * (.4 if xray and faded else 1)), tris, edges if first else []))
        first = False
    if not groups and edges: out.append((((0, 0, 0), 1, .6), [], edges))
    return out

def bbox_of(entries):
    A = [R.flat(f)[0].reshape(-1, 3) @ M.T + pos for c, pos, M, f in entries if len(R.flat(f)[0])]
    A = np.concatenate(A); return A.min(0), A.max(0)

ALL = [e for p in parts for e in items_of.get(p.idx, [])]
FMIN, FMAX = bbox_of(ALL)
FULL = FMAX - FMIN
VIEW = np.array((1.0, -0.75, -1.35)); VIEW /= np.linalg.norm(VIEW)

def shot(old, new, out, xray=False, size=(1500, 1000), ss=2, minfrac=.55):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1); ren.SetTwoSidedLighting(True)
    for a in actors(spec_for(old, True, xray) + spec_for(new, False)): ren.AddActor(a)
    for d in [(1, -2, -1.5), (-1.5, -1, -0.5)]:
        L = vtk.vtkLight(); L.SetLightTypeToSceneLight(); L.SetPosition(*d); L.SetFocalPoint(0, 0, 0)
        L.SetIntensity(.55 if d[0] > 0 else .3); ren.AddLight(L)
    hl = vtk.vtkLight(); hl.SetLightTypeToHeadlight(); hl.SetIntensity(.45); ren.AddLight(hl)
    rw = vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.AddRenderer(ren); rw.SetSize(size[0] * ss, size[1] * ss)
    mn, mx = bbox_of(new)
    c = (mn + mx) / 2; half = np.maximum((mx - mn) / 2, FULL * minfrac / 2)
    b = (c[0] - half[0], c[0] + half[0], c[1] - half[1], c[1] + half[1], c[2] - half[2], c[2] + half[2])
    cam = ren.GetActiveCamera(); cam.SetFocalPoint(*c); cam.SetPosition(*(c + VIEW * 3000)); cam.SetViewUp(0, -1, 0)
    cam.ParallelProjectionOn(); ren.ResetCamera(b); cam.SetParallelScale(cam.GetParallelScale() * .62)
    ren.ResetCameraClippingRange()
    rw.Render()
    w = vtk.vtkWindowToImageFilter(); w.SetInput(rw); w.Update()
    a = ns.vtk_to_numpy(w.GetOutput().GetPointData().GetScalars()).reshape(size[1] * ss, size[0] * ss, -1)[::-1, :, :3]
    im = Image.fromarray(a.copy()).resize(size, Image.LANCZOS)
    bg = Image.new('RGB', im.size, (255, 255, 255)); bb = ImageChops.difference(im, bg).getbbox()
    if bb: im = im.crop((max(0, bb[0] - 12), max(0, bb[1] - 12), min(im.width, bb[2] + 12), min(im.height, bb[3] + 12)))
    im.save(out, optimize=True)

# ---- icons at one consistent scale ----
ICONF = {'981982': '3818', '983': '3820', '970c00': '3815c01', '973': '973', '522': '50231c01'}
ICON_K = 70.0  # half-height of the view in LDU (fixed => same scale for every part)
def icon(bl, color):
    out = f'out/booklet/icons/{bl}_{COL[color][0]}.png'
    if os.path.exists(out): return out
    f = ICONF.get(bl) or C[bl][1]
    code = 288 if bl == '2335' else COL[color][1]
    ent = [(code, np.zeros(3), np.eye(3), f + '.dat')]
    mn, mx = bbox_of(ent); ext = (mx - mn).max()
    k = max(ICON_K, ext * .62)
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1); ren.SetTwoSidedLighting(True)
    for a in actors(spec_for(ent, False)): ren.AddActor(a)
    for d in [(1, -2, -1.5), (-1.5, -1, -0.5)]:
        L = vtk.vtkLight(); L.SetLightTypeToSceneLight(); L.SetPosition(*d); L.SetFocalPoint(0, 0, 0)
        L.SetIntensity(.55 if d[0] > 0 else .3); ren.AddLight(L)
    hl = vtk.vtkLight(); hl.SetLightTypeToHeadlight(); hl.SetIntensity(.45); ren.AddLight(hl)
    rw = vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.AddRenderer(ren); rw.SetSize(800, 800)
    c = (mn + mx) / 2
    cam = ren.GetActiveCamera(); cam.SetFocalPoint(*c); cam.SetPosition(*(c + VIEW * 3000)); cam.SetViewUp(0, -1, 0)
    cam.ParallelProjectionOn(); cam.SetParallelScale(k); ren.ResetCameraClippingRange()
    rw.Render()
    w = vtk.vtkWindowToImageFilter(); w.SetInput(rw); w.Update()
    a = ns.vtk_to_numpy(w.GetOutput().GetPointData().GetScalars()).reshape(800, 800, -1)[::-1, :, :3]
    im = Image.fromarray(a.copy()).resize((400, 400), Image.LANCZOS)
    bg = Image.new('RGB', im.size, (255, 255, 255)); bb = ImageChops.difference(im, bg).getbbox()
    im = im.crop((max(0, bb[0] - 3), max(0, bb[1] - 3), min(400, bb[2] + 3), min(400, bb[3] + 3)))
    im.save(out); return out, k
SCALEK = {}
def icon_scaled(bl, color):
    out = icon(bl, color)
    if isinstance(out, tuple): out, k = out; SCALEK[(bl, color)] = k
    return out

if __name__ == '__main__':
    only = sys.argv[1] if len(sys.argv) > 1 else 'all'
    placed = []
    TOWER = lambda p: 13 < (p.box[0] + p.box[3]) / 2 < 22 and 3 < (p.box[1] + p.box[4]) / 2 < 8
    meta = []
    for i, g in enumerate(SUB):
        new = [e for p in g for e in items_of.get(p.idx, [])]
        xray = all(TOWER(p) for p in g) and g[0].step in (12.5, 18) and False
        if only in ('all', 'steps'):
            shot(placed, new, f'out/booklet/steps/{i + 1:03d}.png', xray=xray)
        cnt = collections.Counter((p.bl, p.color) for p in g)
        meta.append(dict(n=i + 1, step=g[0].step, parts=[(bl, col, q) for (bl, col), q in cnt.items()]))
        placed += new
    import json
    for (bl, col) in {(p.bl, p.color) for p in parts}:
        icon_scaled(bl, col)
    json.dump(dict(sub=meta), open('out/booklet/meta.json', 'w'))
    print('rendered', len(SUB))
