# Движок 2D-иконок 64x64: фигуры в координатах 0..64, три стиля отрисовки.
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
S = 8                      # суперсэмплинг
N = 64
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
M = {   # рампы: тёмный -> светлый
 'steel': '14161e 2c3240 4c5566 77818f a7b0bb d6dce2 fbfdff',
 'iron':  '121318 24262e 3a3d48 555a66 777d8a 9ca2ae',
 'gold':  '2a1606 5a3410 925a16 c8861e eab43c fadc78 fff6c8',
 'bronze':'24120a 4a2614 7a4220 a8642e cc8a46 e8b874',
 'wood':  '1e1008 3a200f 5c3519 7e4c26 a06a38 c48e52',
 'leather':'200e08 3c1c10 5c2e1a 7e4426 a05e34 c07e4c',
 'red':   '220406 4a0a0e 7e1218 b41e22 dc3c34 f8786a',
 'blood': '160204 340608 5c0c10 861418 a8201c',
 'blue':  '080e26 122050 1c3a82 2c5cb8 4a88e0 8cc0ff',
 'green': '06140a 0e2a14 1a4a22 2c6e32 4a9a44 86c868',
 'purple':'12081e 26103e 401c66 62309a 8a4cc8 b886f0',
 'bone':  '2a2218 4a4032 74684e a09276 c8bc9c ece4cc',
 'cloth': '1c1410 3a2c22 5c4836 806650 a68a6c cab296',
 'white': '2a2a34 54566a 8a8ea2 b8bccc dfe2ec ffffff',
 'fur':   '1e140c 3a2818 5c4026 80603c a48458 c8aa7c',
 'glowG': '02140a 06381a 0e6a2c 1ea840 52e070 b8ffc8',
 'glowB': '040c24 0a2460 1450b0 2c8ce8 7cc8ff d8f4ff',
 'glowR': '200400 581000 a02a04 e05a10 ffa040 fff0b0',
 'glowY': '281a00 6a4800 b88a10 f0c830 fff080 ffffe0',
 'glowP': '14041e 3a0c5c 6a20a8 a050e8 d098ff f4e4ff',
 'void':  '06040a 100c18 1c1628 2a2238 3c3250 54486c',
 'glass': '0c1a22 1c3644 2e5a6c 4a8ca0 86c4d4 d8f4fa',
 'stone': '141414 2a2826 46423e 66605a 8a837a b0a89c',
 'flame': '3a0800 8a2000 d04a08 f88a18 ffc844 fff4c0',
 'paper': '2e2418 54442e 806a48 a8906a cebc94 f0e6c8',
 'skin':  '2a140c 4e2a1a 7c4a30 a86e4c cc9670 ecc4a0',
}
M = {k: [hx(c) for c in v.split()] for k, v in M.items()}
OUT = (14, 9, 14)

class Icon:
    def __init__(s, name, title, desc, cls): s.name, s.title, s.desc, s.cls, s.ops = name, title, desc, cls, []
    # ---- примитивы (координаты 0..64)
    def poly(s, pts, mat, **k): s.ops.append(dict(t='poly', pts=pts, mat=mat, **k)); return s
    def ell(s, cx, cy, rx, ry, mat, **k): s.ops.append(dict(t='ell', b=(cx - rx, cy - ry, cx + rx, cy + ry), mat=mat, **k)); return s
    def rect(s, x0, y0, x1, y1, mat, **k): return s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], mat, **k)
    def line(s, pts, w, mat, **k): s.ops.append(dict(t='line', pts=pts, w=w, mat=mat, **k)); return s
    def det(s, pts, w, mat, lv, **k): s.ops.append(dict(t='det', pts=pts, w=w, mat=mat, lv=lv, **k)); return s   # деталь: линия фиксированного тона, без своей тени и контура
    def dot(s, x, y, r, mat, lv, **k): s.ops.append(dict(t='dot', b=(x - r, y - r, x + r, y + r), mat=mat, lv=lv, **k)); return s
    def spark(s, x, y, r, **k): s.ops.append(dict(t='spark', x=x, y=y, r=r, **k)); return s

def _mask(op, sc):
    im = Image.new('L', (N * sc, N * sc), 0); d = ImageDraw.Draw(im)
    if op['t'] == 'poly': d.polygon([(x * sc, y * sc) for x, y in op['pts']], fill=255)
    elif op['t'] in ('ell', 'dot'): d.ellipse([v * sc for v in op['b']], fill=255)
    elif op['t'] in ('line', 'det'):
        p = [(x * sc, y * sc) for x, y in op['pts']]; w = max(1, int(round(op['w'] * sc)))
        d.line(p, fill=255, width=w, joint='curve')
        for x, y in (p[0], p[-1]): d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)
    return np.array(im) > 127

def _shade(m, op, sc):
    """Тон 0..1: свет сверху-слева. Скос по краям (по полю расстояний) + общий градиент + блик."""
    h, w = m.shape
    if not m.any(): return np.zeros(m.shape)
    dist = ndimage.distance_transform_edt(m); bev = op.get('bev', 3.0) * sc
    dd = np.minimum(dist, bev)
    gy, gx = np.gradient(ndimage.gaussian_filter(dd, sc * .7))
    L = np.array([-.62, -.78])   # к свету: влево-вверх
    rim = -(gx * L[0] + gy * L[1]) / (np.hypot(gx, gy) + 1e-6) * (dd < bev)   # >0 на освещённой кромке
    ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    Y, X = np.mgrid[0:h, 0:w]
    lin = 1 - (((X - x0) / max(1, x1 - x0)) * .45 + ((Y - y0) / max(1, y1 - y0)) * .75) / 1.2   # 1 в левом верхнем углу фигуры
    if op.get('round'):   # объёмный шар/цилиндр: радиальный свет со смещением
        cx = x0 + (x1 - x0) * .36; cy = y0 + (y1 - y0) * .32; r = max(x1 - x0, y1 - y0) * .75
        lin = 1 - np.clip(np.hypot(X - cx, Y - cy) / r, 0, 1)
    t = .5 + .28 * (lin - .5) * 2 * op.get('grad', 1) + .32 * rim * op.get('rimk', 1)
    t = t + op.get('lift', 0)
    return np.clip(t, 0, 1)

def build(ic, sc):
    """Слои сверху вниз: возвращает индекс фигуры, тон и маску для каждого пикселя."""
    idx = np.full((N * sc, N * sc), -1, int); tone = np.zeros((N * sc, N * sc)); sparks = []
    for i, op in enumerate(ic.ops):
        if op['t'] == 'spark': sparks.append(op); continue
        m = _mask(op, sc)
        if 'clip' in op: m &= idx == op['clip']
        if op['t'] in ('det', 'dot'):
            if op.get('onobj', True): m &= idx >= 0
            op['_m'] = m; tone[m] = op['lv']; continue
        sh = _shade(m, op, sc); idx[m] = i; tone[m] = sh[m]
    return idx, tone, sparks

def colorize(ic, idx, tone, levels=None):
    """Пиксели -> RGB по рампе материала фигуры (тон квантуется на levels ступеней, если задано)."""
    h, w = idx.shape; rgb = np.zeros((h, w, 3)); a = idx >= 0
    for i, op in enumerate(ic.ops):
        if op['t'] in ('spark',): continue
        if op['t'] in ('det', 'dot'): m = op['_m']
        else: m = idx == i
        if not m.any(): continue
        R = np.array(M[op['mat']], float); n = len(R)
        t = tone[m]
        if levels: f = np.clip(np.floor(t * n), 0, n - 1)
        else: f = np.clip(t * (n - 1), 0, n - 1)
        lo = np.floor(f).astype(int); hi = np.minimum(lo + 1, n - 1); fr = (f - lo)[:, None]
        rgb[m] = R[lo] * (1 - fr) + R[hi] * fr
        a |= m
    return rgb, a

def _nearest(rgb, pal):
    P = np.array(pal, float); d = ((rgb[..., None, :] - P[None, None]) ** 2).sum(-1); return P[d.argmin(-1)]

def r_pixel(ic):
    """Пиксель-арт: 64x64, палитра материалов, контур 1px, внутренние разделители, блики-пиксели."""
    sc = 4; idx, tone, sp = build(ic, sc); rgb, a = colorize(ic, idx, tone)
    cov = a.reshape(N, sc, N, sc).mean((1, 3)); A = cov > .45
    col = (rgb * a[..., None]).reshape(N, sc, N, sc, 3).sum((1, 3)) / np.maximum(a.reshape(N, sc, N, sc).sum((1, 3)), 1)[..., None]
    pal = sorted({c for op in ic.ops if 'mat' in op for c in M[op['mat']]})
    col = _nearest(col, pal)
    # хозяин пикселя: самая частая фигура в блоке
    blk = idx.reshape(N, sc, N, sc).transpose(0, 2, 1, 3).reshape(N, N, -1)
    own = np.array([[np.bincount(b[b >= 0]).argmax() if (b >= 0).any() else -1 for b in row] for row in blk])
    # внутренние границы фигур: нижний/правый пиксель на ступень темнее
    out = col.copy()
    for dy, dx in ((1, 0), (0, 1)):
        nb = np.roll(np.roll(own, dy, 0), dx, 1); edge = A & (nb >= 0) & (nb != own) & np.roll(np.roll(A, dy, 0), dx, 1)
        for y, x in zip(*np.nonzero(edge)):
            op = ic.ops[own[y, x]]
            if op.get('noedge') or ic.ops[nb[y, x]].get('noedge'): continue
            R = M[op['mat']]; c = tuple(int(v) for v in col[y, x]); k = R.index(c) if c in R else 2
            out[y, x] = R[max(0, k - 2)]
    rgba = np.zeros((N, N, 4)); rgba[..., :3] = out; rgba[..., 3] = A * 255
    ring = ndimage.binary_dilation(A) & ~A   # внешний контур
    rgba[ring, :3] = OUT; rgba[ring, 3] = 255
    for p in sp:
        x, y, r = int(round(p['x'])), int(round(p['y'])), int(round(p['r']))
        for k in range(-r, r + 1):
            for xx, yy in ((x + k, y), (x, y + k)):
                if 0 <= xx < N and 0 <= yy < N: c = 255 if abs(k) < r else 200; rgba[yy, xx] = (255, 255, 240 if abs(k) == 0 else 220, c)
    return Image.fromarray(rgba.astype(np.uint8), 'RGBA')

def r_smooth(ic):
    """Гладкий 2D: плавные градиенты, толстый тёмный контур, мягкая тень, сглаживание."""
    sc = 8; idx, tone, sp = build(ic, sc); rgb, a = colorize(ic, idx, tone)
    H = N * sc
    # тонкие тёмные линии между фигурами
    e = np.zeros_like(a)
    for dy, dx in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        nb = np.roll(np.roll(idx, dy, 0), dx, 1); e |= (idx >= 0) & (nb >= 0) & (nb != idx)
    no = np.array([ic.ops[i].get('noedge', False) if i >= 0 else False for i in range(-1, len(ic.ops))])
    e &= ~no[idx + 1]
    e = ndimage.binary_dilation(e, iterations=int(sc * .35))
    # глянцевый блик: серп по левому-верхнему краю каждой крупной фигуры
    for i, op in enumerate(ic.ops):
        if op['t'] in ('det', 'dot', 'spark') or op.get('noedge'): continue
        m = idx == i
        if m.sum() < (sc * 5) ** 2: continue
        k = int(sc * 2.2); sh = np.zeros_like(m); sh[k:, k:] = m[:-k, :-k]
        g = m & ~sh; g = ndimage.binary_erosion(g, iterations=int(sc * .5)) & ndimage.binary_erosion(m, iterations=int(sc * .9))
        ys, xs = np.nonzero(m); cy, cx = ys.mean(), xs.mean(); Y, X = np.mgrid[0:H, 0:H]
        g &= (Y - cy) * .8 + (X - cx) * .6 < 0
        rgb[g] = rgb[g] * .45 + 255 * .55
    # сочнее цвета
    mx = rgb.max(-1, keepdims=True); rgb = np.clip(mx + (rgb - mx) * 1.25, 0, 255); rgb = np.clip(rgb * 1.08, 0, 255)
    rgb[e] = rgb[e] * .4 + np.array(OUT) * .6
    base = Image.new('RGBA', (H, H), (0, 0, 0, 0))
    out = ndimage.binary_dilation(a, iterations=int(sc * 2.0))
    sh = Image.fromarray((ndimage.shift(out.astype(float), (sc * 2.2, sc * 1.2), order=0) * 90).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sc * 1.2))
    base.paste((0, 0, 0, 255), (0, 0), sh)
    base.paste(OUT + (255,), (0, 0), Image.fromarray((out * 255).astype(np.uint8)))
    im = np.zeros((H, H, 4)); im[..., :3] = rgb; im[..., 3] = a * 255
    base.alpha_composite(Image.fromarray(im.astype(np.uint8), 'RGBA'))
    for p in sp:   # мягкая звёздочка
        g = Image.new('RGBA', (H, H)); d = ImageDraw.Draw(g); x, y, r = p['x'] * sc, p['y'] * sc, p['r'] * sc * 1.3
        d.polygon([(x, y - r), (x + r * .18, y - r * .18), (x + r, y), (x + r * .18, y + r * .18), (x, y + r), (x - r * .18, y + r * .18), (x - r, y), (x - r * .18, y - r * .18)], fill=(255, 255, 235, 255))
        gl = g.filter(ImageFilter.GaussianBlur(sc * .9)); base.alpha_composite(gl); base.alpha_composite(g)
    return base.resize((N, N), Image.LANCZOS)

BADGE = {'fighter': 'red', 'paladin': 'gold', 'barbarian': 'flame', 'rogue': 'purple', 'mage': 'blue', 'cleric': 'glowY', 'ranger': 'green', 'necro': 'glowG'}
def r_flat(ic):
    """Плоский значок: светлый силуэт с вырезанными деталями на круглой плашке цвета класса."""
    sc = 8; H = N * sc; idx, tone, sp = build(ic, sc); a = idx >= 0
    for op in ic.ops:
        if op['t'] in ('det', 'dot'): a |= op['_m']
    R = M[BADGE[ic.cls]]
    Y, X = np.mgrid[0:H, 0:H] / sc; r = np.hypot(X - 32, Y - 32)
    disc = r < 30.5; t = np.clip(1 - (Y - 4) / 56, 0, 1)
    bg = np.array(R[1], float) * (1 - t[..., None]) + np.array(R[3], float) * t[..., None]
    im = np.zeros((H, H, 4)); im[disc, :3] = bg[disc]; im[disc, 3] = 255
    ringm = (r >= 28.3) & (r < 30.5); im[ringm, :3] = R[4]
    # силуэт: уменьшаем на 12%, чтобы влез в круг
    def fit(m):
        im2 = Image.fromarray((m * 255).astype(np.uint8)).resize((int(H * .78), int(H * .78)), Image.BILINEAR)
        o = Image.new('L', (H, H)); o.paste(im2, (int(H * .11), int(H * .11))); return np.array(o) > 127
    A = fit(a)
    e = np.zeros_like(idx, bool)
    for dy, dx in ((1, 0), (0, 1)):
        nb = np.roll(np.roll(idx, dy, 0), dx, 1); e |= (idx >= 0) & (nb >= 0) & (nb != idx)
    for op in ic.ops:
        if op['t'] in ('det', 'dot') and op['lv'] < .5: e |= op['_m'] & ~ndimage.binary_erosion(op['_m'], iterations=sc // 2) if op['t'] == 'dot' else op['_m']
    E = fit(ndimage.binary_dilation(e, iterations=int(sc * .5)))
    lightc = np.array((250, 244, 228), float)
    sh = ndimage.shift(A.astype(float), (sc * 1.5, sc * 1.0), order=0) > .5
    im[sh & disc & ~A, :3] = np.array(R[0]) * .8
    im[A, :3] = lightc; im[A, 3] = 255
    im[A & E, :3] = R[1]
    return Image.fromarray(im.astype(np.uint8), 'RGBA').resize((N, N), Image.LANCZOS)

def r_slot(ic):
    """Тёмная ячейка инвентаря: рамка, свечение цвета класса за предметом, сам предмет - пиксель-арт."""
    R = M[BADGE[ic.cls]]; H = N
    Y, X = np.mgrid[0:H, 0:H]; im = np.zeros((H, H, 4)); im[..., 3] = 255
    r = np.hypot(X - 31.5, Y - 31.5) / 34; g = np.clip(1 - r, 0, 1) ** 1.6
    base = np.array((16, 13, 18), float); im[..., :3] = base * (1 - g[..., None] * .9) + np.array(R[2], float) * g[..., None] * .9
    fr = (X < 2) | (Y < 2) | (X > H - 3) | (Y > H - 3); im[fr, :3] = (58, 50, 44); im[(X == 0) | (Y == 0) | (X == H - 1) | (Y == H - 1), :3] = (10, 8, 10)
    im[((X == 2) | (Y == 2)) & ~fr, :3] = (34, 28, 30)
    for cx, cy in ((3, 3), (H - 4, 3), (3, H - 4), (H - 4, H - 4)): im[cy - 1:cy + 2, cx - 1:cx + 2, :3] = R[4]   # уголки
    out = Image.fromarray(im.astype(np.uint8), 'RGBA')
    out.alpha_composite(r_pixel(scaled(ic, .82))); return out
import copy
def scaled(ic, k):   # копия иконки, уменьшенная к центру (для рамок)
    j = copy.deepcopy(ic); f = lambda x, y: (32 + (x - 32) * k, 32 + (y - 32) * k)
    for op in j.ops:
        if 'pts' in op: op['pts'] = [f(x, y) for x, y in op['pts']]
        if 'b' in op: x0, y0 = f(*op['b'][:2]); x1, y1 = f(*op['b'][2:]); op['b'] = (x0, y0, x1, y1)
        if 'w' in op: op['w'] *= k
        if 'x' in op: op['x'], op['y'] = f(op['x'], op['y']); op['r'] *= k
        if 'bev' in op: op['bev'] *= k
    return j
