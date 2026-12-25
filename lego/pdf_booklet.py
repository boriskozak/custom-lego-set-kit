import json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.utils import ImageReader
from PIL import Image
import booklet as B
from catalog import C, COL

W, H = letter
M = 30
RED, GOLD, INK = HexColor('#6b1d24'), HexColor('#d4a72c'), HexColor('#1d1d1f')
CALL_BG, CALL_LINE = HexColor('#dbeaf6'), HexColor('#9fc3e3')
meta = json.load(open('out/booklet/meta.json'))['sub']
PT_PER_LDU = 1.05
MAXDIM = 92

def icon_size(bl, col):
    f = B.ICONF.get(bl) or C[bl][1]
    mn, mx = B.bbox_of([(COL[col][1], np.zeros(3), np.eye(3), f + '.dat')])
    k = max(B.ICON_K, (mx - mn).max() * .62)
    path = f'out/booklet/icons/{bl}_{COL[col][0]}.png'
    im = Image.open(path); ppl = 400 / (2 * k)
    w, h = im.width / ppl * PT_PER_LDU, im.height / ppl * PT_PER_LDU
    s = min(1, MAXDIM / max(w, h))
    return path, w * s, h * s

def callout_layout(lots, maxw=210):
    cells = []
    for bl, col, q in sorted(lots, key=lambda t: (-t[2], t[0])):
        path, w, h = icon_size(bl, col)
        cells.append((path, w, h, q))
    rows, row, rw = [], [], 0
    for c in cells:
        cw = max(c[1], 22) + 10
        if row and rw + cw > maxw: rows.append(row); row, rw = [], 0
        row.append(c); rw += cw
    if row: rows.append(row)
    boxw = max(sum(max(c[1], 22) + 10 for c in r) for r in rows) + 10
    rowh = [max(c[2] for c in r) + 16 for r in rows]
    return rows, rowh, boxw, sum(rowh) + 8

def draw_callout(cv, x, ytop, lots):
    rows, rowh, bw, bh = callout_layout(lots)
    cv.setFillColor(CALL_BG); cv.setStrokeColor(CALL_LINE); cv.setLineWidth(1.2)
    cv.roundRect(x, ytop - bh, bw, bh, 7, fill=1, stroke=1)
    y = ytop - 4
    for r, rh in zip(rows, rowh):
        cx = x + 8
        for path, w, h, q in r:
            cv.drawImage(ImageReader(path), cx, y - rh + 14 + (rh - 16 - h), w, h, mask='auto')
            cv.setFillColor(INK); cv.setFont('Helvetica-Bold', 10)
            cv.drawString(cx, y - rh + 3, f'{q}x')
            cx += max(w, 22) + 10
        y -= rh
    return bw, bh

def fit(cv, path, x, y, w, h):
    im = Image.open(path); s = min(w / im.width, h / im.height)
    iw, ih = im.width * s, im.height * s
    cv.drawImage(ImageReader(path), x + (w - iw) / 2, y + (h - ih) / 2, iw, ih)

def page_no(cv, n):
    cv.setFillColor(HexColor('#8a8a8a')); cv.setFont('Helvetica-Bold', 9)
    cv.drawRightString(W - M, 18, str(n))

def step_band(cv, s, x, y, w, h):
    cv.setFillColor(INK); cv.setFont('Helvetica-Bold', 34)
    cv.drawString(x, y + h - 34, str(s['n']))
    bw, bh = draw_callout(cv, x, y + h - 44, s['parts'])
    gx = x + bw + 14
    fit(cv, f"out/booklet/steps/{s['n']:03d}.png", gx, y, x + w - gx, h - 4)

def cover(cv):
    cv.setFillColor(RED); cv.rect(0, 0, W, H, fill=1, stroke=0)
    cv.setFillColor(GOLD); cv.rect(0, H - 168, W, 3, fill=1, stroke=0); cv.rect(0, 112, W, 3, fill=1, stroke=0)
    cv.setFont('Times-Bold', 54); cv.drawCentredString(W / 2, H - 98, 'Hillary Potter')
    cv.setFillColor(white); cv.setFont('Helvetica', 17); cv.drawCentredString(W / 2, H - 134, 'Hogwarts Clock Tower Edition')
    cv.setFillColor(white); cv.roundRect(M + 6, 132, W - 2 * M - 12, H - 168 - 152, 14, fill=1, stroke=0)
    fit(cv, 'out/site/hero.png', M + 22, 146, W - 2 * M - 44, H - 168 - 180)
    cv.setFillColor(GOLD); cv.setFont('Helvetica-Bold', 30); cv.drawString(M + 10, 58, str(len(B.parts)))
    cv.setFont('Helvetica', 11); cv.setFillColor(white); cv.drawString(M + 10, 42, 'pieces')
    cv.setFont('Times-Italic', 15); cv.drawRightString(W - M - 10, 50, 'Christmas 2026')

def cast(cv, imgs):
    cv.setFillColor(RED); cv.rect(0, H - 70, W, 70, fill=1, stroke=0)
    cv.setFillColor(GOLD); cv.setFont('Times-Bold', 30); cv.drawCentredString(W / 2, H - 48, 'Meet the cast')
    slots = [(M, H - 380, 260, 280), (W / 2 + 10, H - 380, 260, 280),
             (M, 80, 170, 250), (M + 185, 80, 170, 250), (M + 370, 80, 170, 250)]
    for (name, path), (x, y, w, h) in zip(imgs, slots):
        fit(cv, path, x, y + 26, w, h - 30)
        cv.setFillColor(INK); cv.setFont('Times-Bold', 20); cv.drawCentredString(x + w / 2, y, name)

def inventory(cv, lots, start_page):
    pg = start_page
    cols, cw, rh = 6, (W - 2 * M) / 6, 92
    def header():
        cv.setFillColor(INK); cv.setFont('Helvetica-Bold', 16); cv.drawString(M, H - M - 10, 'All the pieces')
    header(); y = H - M - 34; i = 0
    for bl, col, q in lots:
        if i == cols: i = 0; y -= rh
        if y - rh < 40:
            page_no(cv, pg); cv.showPage(); pg += 1; header(); y = H - M - 34; i = 0
        x = M + i * cw
        path, w, h = icon_size(bl, col)
        s = min(1, 52 / max(w, h)); w, h = w * s, h * s
        cv.drawImage(ImageReader(path), x + (cw - w) / 2, y - 58 + (52 - h) / 2, w, h, mask='auto')
        cv.setFillColor(INK); cv.setFont('Helvetica-Bold', 10); cv.drawString(x + 6, y - 72, f'{q}x')
        cv.setFillColor(HexColor('#777777')); cv.setFont('Helvetica', 7)
        num = {'3062b': '3062', '3069b': '3069', '3070b': '3070'}.get(bl, bl)
        cv.drawString(x + 6, y - 82, f'{num}  {col}'[:34])
        i += 1
    page_no(cv, pg); cv.showPage(); return pg + 1

if __name__ == '__main__':
    os.makedirs('out/booklet/cast', exist_ok=True)
    # cast portraits from the model itself
    def ents(pred): return [e for p in B.parts if pred(p) for e in B.items_of.get(p.idx, [])]
    portraits = [('The witch', ents(lambda p: p.step == 24)), ('Hedwig', ents(lambda p: p.bl == '67632pb01')),
                 ('George', ents(lambda p: p.bl == '69962pb01')), ('Ruby', ents(lambda p: p.bl == '53075pb02')),
                 ('Mo', ents(lambda p: p.bl == '3168pb02'))]
    imgs = []
    for name, e in portraits:
        out = f'out/booklet/cast/{name.split()[-1].lower()}.png'
        B.shot([], e, out, minfrac=0, size=(900, 900)); imgs.append((name, out))
    cv = canvas.Canvas('out/booklet/Hillary_Potter_Instructions.pdf', pagesize=letter)
    cv.setTitle('Hillary Potter - Hogwarts Clock Tower Edition - Building Instructions')
    cover(cv); cv.showPage()
    cast(cv, imgs); page_no(cv, 2); cv.showPage()
    pg = 3
    bandh = (H - 2 * M - 24) / 2
    for i in range(0, len(meta), 2):
        cv.setStrokeColor(HexColor('#e2e2e2')); cv.setLineWidth(1)
        step_band(cv, meta[i], M, M + 10 + bandh + 12, W - 2 * M, bandh)
        if i + 1 < len(meta):
            cv.line(M, M + 10 + bandh + 6, W - M, M + 10 + bandh + 6)
            step_band(cv, meta[i + 1], M, M + 10, W - 2 * M, bandh)
        page_no(cv, pg); cv.showPage(); pg += 1
    # finished model
    fit(cv, 'out/site/hero.png', M, 90, W - 2 * M, H - 180)
    page_no(cv, pg); cv.showPage(); pg += 1
    import collections
    tot = collections.Counter((p.bl, p.color) for p in B.parts)
    order_c = sorted(tot.items(), key=lambda kv: (COL[kv[0][1]][0], kv[0][0]))
    pg = inventory(cv, [(bl, col, q) for (bl, col), q in order_c], pg)
    cv.save(); print('pages', pg - 1)
