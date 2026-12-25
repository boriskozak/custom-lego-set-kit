#!/usr/bin/env python3
"""
petfig.py - turn a textured AI-generated GLB (Meshy, etc.) into a small,
printable, colour-painted Bambu Studio 3MF.

    python pipeline/petfig.py configs/mo.json

What it does, in order:
  1. Load the GLB (mesh + UVs + base-colour texture).
  2. Rotate glTF Y-up to Z-up, apply an optional extra yaw, scale to a target
     size in millimetres.
  3. Rebuild a clean, watertight solid by voxelising it (fills holes and
     self-intersections that AI meshes are full of), cut a flat base, and
     optionally thicken anything thinner than your nozzle can print.
  4. Colour every face from the texture at FULL texture resolution, snapping
     each colour to the nearest filament in your palette (in CIELAB space).
  5. Subdivide faces along colour borders and re-sample, so eyes, noses and
     tongues get crisp edges instead of jaggy triangles.
  6. Clean up: colour islands smaller than the nozzle can draw get absorbed
     into their surroundings (each one would cost a filament swap and print
     as nothing), the bottom layers are forced to the base colour, and
     optional white catchlights are added to the eyes.
  7. Write a 3MF whose triangles carry Bambu/Orca "paint_color" codes, plus
     a preview PNG and a JSON report (sizes, swap-layer counts, etc.).

Everything is driven by a small JSON config; see configs/*.json.
"""
import json, sys, zipfile, math, warnings
warnings.filterwarnings('ignore')
from pathlib import Path
import numpy as np
import trimesh
from scipy import ndimage
from scipy.spatial import cKDTree
from skimage import measure

# Bambu Studio / OrcaSlicer per-triangle paint codes for filament slots 1..8.
# Unpainted triangles use the object's own filament (slot 1 here).
PAINT_CODE = {1: '4', 2: '8', 3: '0C', 4: '1C', 5: '2C', 6: '3C', 7: '4C', 8: '5C'}


# ------------------------------------------------------------------ helpers
def log(*a):
    print('[petfig]', *a, flush=True)


def srgb_to_lab(rgb):
    """rgb in 0..1, shape (n,3) -> CIELAB (D65)."""
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.c_[116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])]


def load_glb(path):
    """Return (mesh with uv, texture as float RGB array)."""
    scene = trimesh.load(path, force='scene')
    geoms = [g for g in scene.dump() if isinstance(g, trimesh.Trimesh)]
    if not geoms:
        raise SystemExit(f'no mesh in {path}')
    g = max(geoms, key=lambda m: len(m.faces))          # Meshy GLBs have one mesh
    uv = getattr(g.visual, 'uv', None)
    mat = getattr(g.visual, 'material', None)
    tex = None
    if mat is not None:
        tex = getattr(mat, 'baseColorTexture', None) or getattr(mat, 'image', None)
    if uv is None or tex is None:
        raise SystemExit(f'{path} has no UV texture. Use the textured GLB from Meshy, not the "generate" one.')
    img = np.asarray(tex.convert('RGB'), dtype=np.float32) / 255.0
    m = trimesh.Trimesh(g.vertices.copy(), g.faces.copy(), process=False)
    return m, np.asarray(uv, dtype=np.float64), img


def orient_and_scale(m, cfg):
    m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]))  # Y-up -> Z-up
    yaw = cfg.get('yaw_deg', 0)
    if yaw:
        m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(yaw), [0, 0, 1]))
    axis = {'x': 0, 'y': 1, 'z': 2, 'length': None, 'height': 2}[cfg.get('size_axis', 'height')]
    ext = m.extents
    a = int(np.argmax(ext[:2])) if axis is None else axis
    s = cfg['size_mm'] / ext[a]
    m.apply_scale(s)
    m.apply_translation([-m.bounds.mean(0)[0], -m.bounds.mean(0)[1], -m.bounds[0][2]])
    return m, s


def solidify(src, cfg):
    """Voxel rebuild -> watertight, flat-based, optionally thickened mesh."""
    pitch = cfg.get('voxel_mm', 0.06)
    log(f'voxelising at {pitch} mm ...')
    vg = src.voxelized(pitch).fill()
    solid = vg.matrix.copy()
    origin = vg.transform[:3, 3].copy()
    solid = ndimage.binary_fill_holes(solid)
    # flat base: drop the lowest slice(s) so the figure stands on a flat face
    cut = max(1, int(round(cfg.get('base_cut_mm', 0.25) / pitch)))
    solid[:, :, :cut] = False

    min_feat = cfg.get('min_feature_mm', 0)  # 0 = don't thicken
    if min_feat > 0:
        r = int(round(min_feat / 2 / pitch))
        g = np.mgrid[-r:r + 1, -r:r + 1, -r:r + 1]
        ball = (g ** 2).sum(0) <= r * r
        thin = solid & ~ndimage.binary_opening(solid, structure=ball)
        grow = cfg.get('thicken_mm', min_feat / 3)
        d_out = ndimage.distance_transform_edt(~solid) * pitch
        d_thin = ndimage.distance_transform_edt(~thin) * pitch
        solid = solid | ((d_out <= grow) & (d_thin <= grow + pitch * 4))
        log(f'thickened {thin.sum()} thin voxels')

    v, f, _, _ = measure.marching_cubes(np.pad(solid, 1).astype(np.float32), 0.5, spacing=(pitch,) * 3)
    m = trimesh.Trimesh(v + origin - pitch, f[:, ::-1], process=True)
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    keep = max(m.split(only_watertight=False), key=lambda p: p.volume if p.is_watertight else len(p.faces))
    m = keep
    trimesh.smoothing.filter_taubin(m, iterations=cfg.get('smooth_iters', 10))
    target = cfg.get('target_faces', 120000)
    if len(m.faces) > target:
        try:
            d = m.simplify_quadric_decimation(face_count=target)
            d.merge_vertices(); d.update_faces(d.nondegenerate_faces()); trimesh.repair.fill_holes(d)
            if d.is_watertight:
                m = d
            else:
                log('decimated mesh not watertight: keeping full-resolution mesh')
        except Exception as e:  # pip install fast_simplification
            log('decimation skipped:', e)
    m.apply_translation([0, 0, -m.bounds[0][2]])
    log(f'solid: {len(m.faces)} faces, watertight={m.is_watertight}, size={np.round(m.extents, 2).tolist()} mm')
    return m


class TextureSampler:
    """Colour at any point = texture lookup at the closest point on the source mesh."""

    def __init__(self, src, uv, img):
        self.src, self.uv, self.img = src, uv, img
        self.h, self.w = img.shape[:2]
        self.prox = trimesh.proximity.ProximityQuery(src)

    def __call__(self, pts, chunk=40000):
        out = np.empty((len(pts), 3), np.float32)
        for i in range(0, len(pts), chunk):
            p = pts[i:i + chunk]
            cp, _, tri = self.prox.on_surface(p)
            bary = trimesh.triangles.points_to_barycentric(self.src.triangles[tri], cp)
            UV = (self.uv[self.src.faces[tri]] * bary[:, :, None]).sum(1)
            x = np.clip(((UV[:, 0] % 1) * (self.w - 1)).astype(int), 0, self.w - 1)
            y = np.clip(((1 - UV[:, 1] % 1) * (self.h - 1)).astype(int), 0, self.h - 1)
            out[i:i + chunk] = self.img[y, x]
        return out


class Palette:
    def __init__(self, cfg):
        refs, slots = [], []
        for p in cfg['palette']:
            for rgb in [p['rgb']] + p.get('also', []):
                refs.append(np.array(rgb, np.float32) / 255.0)
                slots.append(p['slot'])
        self.lab = srgb_to_lab(np.array(refs))
        self.slots = np.array(slots)
        self.tree = cKDTree(self.lab)
        self.names = {p['slot']: p['name'] for p in cfg['palette']}
        self.base = cfg.get('base_slot', cfg['palette'][0]['slot'])

    def classify(self, rgb):
        _, i = self.tree.query(srgb_to_lab(rgb))
        return self.slots[i]


def subdivide(V, F, mask):
    """Split every edge of masked faces at its midpoint (with neighbours fixed up)."""
    E = np.sort(np.c_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]].reshape(-1, 2), 1)
    key = E[:, 0].astype(np.int64) * len(V) + E[:, 1]
    split_keys = np.unique(key[np.repeat(mask, 3)])
    mid = {k: len(V) + i for i, k in enumerate(split_keys)}
    V2 = np.vstack([V, (V[split_keys // len(V)] + V[split_keys % len(V)]) / 2])
    out, parent = [], []
    for fi, (f, kk) in enumerate(zip(F, key.reshape(-1, 3))):
        m = [mid.get(k) for k in kk]
        a, b, c = f
        n = sum(x is not None for x in m)
        if n == 0:
            new = [f]
        elif n == 3:
            ab, bc, ca = m
            new = [[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]]
        elif n == 1:
            if m[0] is not None: new = [[a, m[0], c], [m[0], b, c]]
            elif m[1] is not None: new = [[a, b, m[1]], [a, m[1], c]]
            else: new = [[a, b, m[2]], [m[2], b, c]]
        else:
            if m[0] is None: bc, ca = m[1], m[2]; new = [[a, b, bc], [a, bc, ca], [ca, bc, c]]
            elif m[1] is None: ab, ca = m[0], m[2]; new = [[a, ab, ca], [ab, b, c], [ab, c, ca]]
            else: ab, bc = m[0], m[1]; new = [[a, ab, c], [ab, bc, c], [ab, b, bc]]
        out += new
        parent += [fi] * len(new)
    return V2, np.array(out), np.array(parent)


def border_faces(m, lab):
    adj = m.face_adjacency
    diff = lab[adj[:, 0]] != lab[adj[:, 1]]
    b = np.zeros(len(lab), bool)
    b[adj[diff].ravel()] = True
    return b


def islands(m, mask):
    """Connected components (by shared edge) of the faces in mask."""
    idx = np.flatnonzero(mask)
    if len(idx) == 0:
        return []
    adj = m.face_adjacency
    sel = mask[adj[:, 0]] & mask[adj[:, 1]]
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    n = len(mask)
    g = sp.coo_matrix((np.ones(sel.sum()), (adj[sel, 0], adj[sel, 1])), shape=(n, n))
    _, comp = connected_components(g, directed=False)
    comp = comp[idx]
    order = np.argsort(comp)
    comp, idx = comp[order], idx[order]
    cuts = np.flatnonzero(np.diff(comp)) + 1
    return np.split(idx, cuts)


def absorb_small(m, lab, min_area, protect=()):
    """Islands smaller than min_area take the most common neighbouring colour."""
    A = m.area_faces
    adj = m.face_adjacency
    nbrs = [[] for _ in range(len(lab))]
    for a, b in adj:
        nbrs[a].append(b); nbrs[b].append(a)
    changed = 0
    for k in np.unique(lab):
        if k in protect:
            continue
        for isl in islands(m, lab == k):
            if A[isl].sum() >= min_area:
                continue
            around = [lab[j] for i in isl for j in nbrs[i] if lab[j] != k]
            if around:
                lab[isl] = np.bincount(around).argmax(); changed += 1
    return changed


def add_catchlights(m, lab, sample, cfg):
    """Put a printable white dot in each eye, at the brightest texel."""
    c = cfg.get('catchlights')
    if not c:
        return 0
    eye, white, r = c['eye_slot'], c['white_slot'], c.get('radius_mm', 0.22)
    lo, hi = c.get('eye_area_mm2', [0.3, 3.0])
    zmin = c.get('min_height_frac', 0.5) * m.bounds[1][2]
    C, A = m.triangles_center, m.area_faces
    n = 0
    for isl in islands(m, lab == eye):
        a = A[isl].sum()
        if not (lo <= a <= hi) or C[isl][:, 2].mean() < zmin:
            continue
        P = C[isl]
        L = sample(P).mean(1)
        top = P[np.argsort(L)[-max(8, len(L) // 40):]].mean(0)
        ctr = P.mean(0)
        rim = np.linalg.norm(P - ctr, axis=1).max()
        v = top - ctr
        d = np.linalg.norm(v)
        if d > rim - r - 0.05:
            top = ctr + v / max(d, 1e-9) * max(rim - r - 0.05, 0)
        lab[isl[np.linalg.norm(P - top, axis=1) < r]] = white
        n += 1
    return n


def swap_layers(m, lab, layer, first, base):
    """Approximate number of layers on which each non-base colour appears."""
    Z = m.vertices[m.faces][:, :, 2]
    res = {}
    for k in np.unique(lab):
        if k == base:
            continue
        lo, hi = Z[lab == k].min(1), Z[lab == k].max(1)
        s = set()
        for a, b in zip(lo, hi):
            i0 = 1 if a < first else int((a - first) // layer) + 2
            i1 = 1 if b <= first else int(math.ceil((b - first) / layer)) + 1
            s.update(range(i0, i1 + 1))
        res[int(k)] = len(s)
    total = int(math.ceil((m.bounds[1][2] - first) / layer)) + 1
    return res, total


def write_3mf(path, m, lab, name):
    V, F = m.vertices, m.faces
    vs = ''.join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in V)
    ts = []
    for (a, b, c), k in zip(F, lab):
        pc = '' if k == 1 else f' paint_color="{PAINT_CODE[int(k)]}"'
        ts.append(f'<triangle v1="{a}" v2="{b}" v3="{c}"{pc}/>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>'
             '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<metadata name="Title">{name}</metadata><resources><object id="1" type="model" name="{name}"><mesh>'
             f'<vertices>{vs}</vertices><triangles>{"".join(ts)}</triangles></mesh></object></resources>'
             '<build><item objectid="1"/></build></model>')
    ct = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', ct); z.writestr('_rels/.rels', rels); z.writestr('3D/3dmodel.model', model)


def preview(path, m, lab, cfg):
    try:
        import vtk
        from vtk.util import numpy_support as ns
        from PIL import Image
    except Exception:
        log('vtk not installed: skipping preview PNG'); return
    pal = {p['slot']: np.array(p.get('preview_rgb', p['rgb'])) for p in cfg['palette']}
    col = np.array([pal[int(k)] for k in lab], np.uint8)
    pts = vtk.vtkPoints(); pts.SetData(ns.numpy_to_vtk(m.vertices.astype(np.float32), deep=1))
    cells = np.hstack([np.full((len(m.faces), 1), 3), m.faces]).astype(np.int64).ravel()
    ca = vtk.vtkCellArray(); ca.SetCells(len(m.faces), ns.numpy_to_vtkIdTypeArray(cells, deep=1))
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca)
    c = ns.numpy_to_vtk(col, deep=1); c.SetName('c'); pd.GetCellData().SetScalars(c)
    tiles = []
    ctr = m.bounds.mean(0); R = max(m.extents)
    for d in ([0, -1, 0.15], [0.8, -0.8, 0.35], [-1, 0, 0.1]):
        mp = vtk.vtkPolyDataMapper(); mp.SetInputData(pd); mp.SetColorModeToDirectScalars(); mp.SetScalarModeToUseCellData()
        ac = vtk.vtkActor(); ac.SetMapper(mp); ac.GetProperty().SetAmbient(0.25); ac.GetProperty().SetSpecular(0.1)
        ren = vtk.vtkRenderer(); ren.SetBackground(.94, .94, .94); ren.AddActor(ac)
        rw = vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.AddRenderer(ren); rw.SetSize(500, 500)
        cam = ren.GetActiveCamera(); cam.SetFocalPoint(*ctr); cam.SetPosition(*(ctr + np.array(d) * R * 4)); cam.SetViewUp(0, 0, 1)
        cam.ParallelProjectionOn(); cam.SetParallelScale(R * 0.6); ren.ResetCameraClippingRange(); rw.Render()
        w = vtk.vtkWindowToImageFilter(); w.SetInput(rw); w.Update()
        a = ns.vtk_to_numpy(w.GetOutput().GetPointData().GetScalars()).reshape(500, 500, -1)[::-1, :, :3]
        tiles.append(Image.fromarray(a.copy()))
    out = Image.new('RGB', (1500, 500)); [out.paste(t, (i * 500, 0)) for i, t in enumerate(tiles)]
    out.save(path)


# --------------------------------------------------------------------- main
def run(cfg_path):
    cfg_path = Path(cfg_path)
    cfg = json.loads(cfg_path.read_text())
    root = cfg_path.parent
    src_path = (root / cfg['glb']).resolve()
    outdir = (root / cfg.get('out_dir', '../out')).resolve(); outdir.mkdir(parents=True, exist_ok=True)
    name = cfg['name']
    log(f'== {name}: {src_path.name}')

    src, uv, img = load_glb(src_path)
    src, scale = orient_and_scale(src, cfg)
    m = solidify(src, cfg)
    sample = TextureSampler(src, uv, img)
    pal = Palette(cfg)

    lab = pal.classify(sample(m.triangles_center))
    # refine along colour borders so small features get clean edges
    for lvl in range(cfg.get('refine_levels', 2)):
        b = border_faces(m, lab)
        # only refine borders that touch a non-base colour (eyes, nose, patches)
        V, F, parent = subdivide(m.vertices, m.faces, b)
        m = trimesh.Trimesh(V, F, process=False)
        lab = lab[parent]
        redo = b[parent]
        lab[redo] = pal.classify(sample(m.triangles_center[redo]))
        log(f'refine {lvl + 1}: {b.sum()} border faces -> {len(m.faces)} faces')

    # bottom of the figure is always the base colour (stray paint there = a swap on layer 1)
    base_h = cfg.get('force_base_below_mm', 0.6)
    lab[m.triangles_center[:, 2] < base_h] = pal.base

    # slot remaps (e.g. tongue -> white for painting later)
    for frm, to in cfg.get('remap', {}).items():
        lab[lab == int(frm)] = int(to)

    # islands too small to print, plus optional per-slot minimums
    min_area = cfg.get('min_island_mm2', cfg.get('line_width_mm', 0.22) ** 2 * 1.2)
    n = absorb_small(m, lab, min_area)
    log(f'absorbed {n} specks smaller than {min_area:.3f} mm2')
    n_cl = add_catchlights(m, lab, sample, cfg)
    if n_cl:
        log(f'added {n_cl} catchlights')

    used = sorted(int(k) for k in np.unique(lab))
    layers, total = swap_layers(m, lab, cfg.get('layer_mm', 0.14), cfg.get('first_layer_mm', 0.15), pal.base)

    out3 = outdir / f'{name}.3mf'
    write_3mf(out3, m, lab, name)
    m.export(outdir / f'{name}.stl')
    preview(outdir / f'{name}_preview.png', m, lab, cfg)
    rep = dict(name=name, size_mm=np.round(m.extents, 2).tolist(), faces=len(m.faces), watertight=bool(m.is_watertight),
               slots_used={k: pal.names.get(k, str(k)) for k in used},
               faces_per_slot={pal.names.get(k, str(k)): int((lab == k).sum()) for k in used},
               layers_total=total, layers_with_colour=layers,
               approx_filament_changes=int(sum(layers.values())),
               note='Changes are an estimate (one per colour per layer). Set up these filament slots in Bambu Studio BEFORE importing the 3MF, or the paint is dropped.')
    (outdir / f'{name}_report.json').write_text(json.dumps(rep, indent=2))
    log(json.dumps(rep, indent=2))
    return rep


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    for p in sys.argv[1:]:
        run(p)
