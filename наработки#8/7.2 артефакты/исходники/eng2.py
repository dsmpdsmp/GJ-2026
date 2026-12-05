# Движок v2: «живописный» реализм. Материалы с фактурой (металл с отражением, дерево с волокнами, кожа, кость),
# тени от наложения, сдвиг оттенка в тенях/светах, без мультяшного чёрного контура. Рендер 512 -> 64.
import numpy as np, colorsys, math
from PIL import Image, ImageFilter
from scipy import ndimage
from eng import Icon, _mask, _shade, N
S = 8; H = N * S
def ramp(hexc, n=9, hs=(-.06, .05), vlo=.07, vhi=1.0, slo=1.15, shi=.45):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4)); h, s, v = colorsys.rgb_to_hsv(r, g, b); out = []
    for k in range(n):
        t = k / (n - 1)
        hh = (h + hs[0] * (1 - t) + hs[1] * t) % 1; ss = min(1, s * (slo * (1 - t) + shi * t) if t > .55 else s * slo * (1 - .3 * t)); vv = vlo + (vhi - vlo) * t ** .9
        out.append(np.array(colorsys.hsv_to_rgb(hh, ss, vv)) * 255)
    return np.array(out)
MAT = {   # тип фактуры, базовый цвет, параметры рампы
 'steel': ('metal', '8a94a6', dict(vhi=1, shi=.15)), 'iron': ('metal', '5a5e68', dict(vhi=.85, shi=.2)),
 'gold': ('metal', 'c8922a', dict(hs=(-.04, .03), shi=.5)), 'bronze': ('metal', 'a06a36', dict(shi=.5, vhi=.95)),
 'wood': ('wood', '7a4a28', dict(vhi=.82)), 'leather': ('leather', '6e3c22', dict(vhi=.78)),
 'red': ('cloth', '9a1c1c', dict(vhi=.9)), 'blood': ('cloth', '6a0c10', dict(vhi=.7)), 'blue': ('leather', '1e3e86', dict(vhi=.85)),
 'green': ('cloth', '2e5e2a', dict(vhi=.8)), 'purple': ('cloth', '4a2a70', dict(vhi=.85)), 'bone': ('bone', 'b0a284', dict(vhi=.97, shi=.35)),
 'cloth': ('cloth', '7a6248', dict()), 'white': ('cloth', 'c8c8cc', dict(vhi=1, shi=.2)), 'fur': ('leather', '7a5a38', dict()),
 'glowG': ('glow', '3ec85a', dict(vhi=1, shi=.1)), 'glowB': ('glow', '3a8ee8', dict(vhi=1, shi=.1)), 'glowR': ('glow', 'e04a14', dict(vhi=1, shi=.2)),
 'glowY': ('glow', 'f0c030', dict(vhi=1, shi=.15)), 'glowP': ('glass', '6a34b0', dict(vhi=1, shi=.25)), 'void': ('leather', '262032', dict(vhi=.42, vlo=.03)),
 'glass': ('glass', '4a8aa0', dict(vhi=1, shi=.2)), 'stone': ('bone', '6a645c', dict()), 'flame': ('glow', 'f07a18', dict(vhi=1, shi=.1)),
 'paper': ('bone', 'c4b08a', dict(vhi=.95, shi=.4)), 'smoke': ('smoke', 'a8a4b0', dict(vhi=.95, shi=.1)), 'silver': ('metal', 'b8bcc8', dict(vhi=1, shi=.1)), 'ruby': ('gem', 'c0182a', dict(vhi=1, shi=.3)), 'sapph': ('gem', '1a4ad0', dict(vhi=1, shi=.3)), 'emer': ('gem', '18a050', dict(vhi=1, shi=.3)), 'skin': ('leather', 'b07a58', dict()),
}
R = {k: ramp(v[1], **v[2]) for k, v in MAT.items()}
rng = np.random.default_rng(7)
def _noise(scale, oct=3):
    o = np.zeros((H, H)); a = 1
    for k in range(oct): z = rng.standard_normal((H, H)); o += a * ndimage.gaussian_filter(z, scale / 2 ** k); a *= .55
    return o / (o.std() + 1e-9)
NZ = {'f': _noise(3, 3), 'c': _noise(18, 2)}
def _axis(m):   # главное направление фигуры (для волокон и полос)
    ys, xs = np.nonzero(m); ys = ys - ys.mean(); xs = xs - xs.mean(); c = np.cov(np.vstack([xs, ys])); w, v = np.linalg.eigh(c); return v[:, 1]
def _tex(kind, m, t, op):
    Y, X = np.mgrid[0:H, 0:H]
    if kind == 'metal':   # хром/золото: отражение неба и земли с резким тёмным «горизонтом»
        t2 = ndimage.gaussian_filter(t, S * .4) + .015 * NZ['c']
        xp = [0, .3, .42, .5, .58, .72, .86, 1]; fp = [.30, .38, .16, .10, .55, .78, .95, 1]
        return np.clip(np.interp(t2, xp, fp), 0, 1)
    if kind == 'wood':
        ax = _axis(m); u = X * ax[0] + Y * ax[1]; v = -X * ax[1] + Y * ax[0]
        grain = np.sin(v / S * 3.2 + NZ['c'] * 2.2 + NZ['f'] * .4)
        return np.clip(t - .08 + .07 * grain + .02 * NZ['f'], 0, 1)
    if kind == 'leather': return np.clip(t - .04 + .025 * NZ['f'] + .04 * NZ['c'], 0, 1)
    if kind == 'cloth':
        ax = _axis(m); v = -X * ax[1] + Y * ax[0]
        return np.clip(t - .04 + .015 * NZ['f'] + .08 * np.sin(v / S * 1.1 + NZ['c']), 0, 1)
    if kind == 'bone': return np.clip(t + .03 * NZ['f'] - .06 * np.clip(NZ['c'] - 1.1, 0, 2), 0, 1)
    if kind in ('glow', 'glass'): return t
    return t

def render(ic, sc=S):
    idx = np.full((H, H), -1, int); tone = np.zeros((H, H)); rgb = np.zeros((H, H, 3)); A = np.zeros((H, H), bool)
    glow = np.zeros((H, H, 3)); sparks = []; sal = np.zeros((H, H))
    for i, op in enumerate(ic.ops):
        if op['t'] == 'spark': sparks.append(op); continue
        m = _mask(op, sc)
        if 'clip' in op: m &= idx == op['clip']
        if op['t'] in ('det', 'dot'):
            if op.get('onobj', True): m &= A
            kind = MAT[op['mat']][0]; tt = np.full((H, H), op['lv'])
            
            c = _col(op['mat'], tt)
            if op.get('onobj', True) and op['lv'] < .5: rgb[m] = rgb[m] * .35 + c[m] * .65   # тёмные детали - врезка
            else: rgb[m] = c[m]
            A |= m
            if kind == 'glow': glow[m] += c[m]
            continue
        kind = MAT[op['mat']][0]
        sop = dict(op); sop['bev'] = op.get('bev', 3) * .8; sop['rimk'] = op.get('rimk', 1) * .75
        t = _shade(m, sop, sc); t = _tex(kind, m, t, op)
        # контактная тень на то, что уже нарисовано
        if not op.get('noedge') and A.any():
            d = ndimage.distance_transform_edt(~m); near = (d < 2.2 * sc) & A & ~m
            sh = np.zeros((H, H), bool); k = int(1.4 * sc); sh[k:, k // 2:] = m[:-k, :-(k // 2) or None]
            f = np.clip(1 - d / (2.2 * sc), 0, 1) * .5 + (sh & A & ~m) * .25
            rgb[near | (sh & A & ~m)] *= (1 - f[near | (sh & A & ~m)])[:, None]
        if kind == 'gem':   # огранка: светлая грань сверху-слева, искра
            t = np.clip(t * 1.15 - .05, 0, 1)
        c = _col(op['mat'], t)
        if kind == 'smoke':
            a_ = op.get('a', .45) * np.clip(ndimage.gaussian_filter(m.astype(float), sc * 1.2) * 1.4, 0, 1)
            rgb = rgb * (1 - a_[..., None]) + c * a_[..., None]; sal = np.maximum(sal, a_ * ~A); continue
        if kind == 'glass':   # полупрозрачно: видно то, что под ним
            under = np.where(A[..., None], rgb, c * .4); a_ = .55
            c = under * (1 - a_) + c * a_
            edge = m & ~ndimage.binary_erosion(m, iterations=int(sc * .8)); c[edge] = c[edge] * .5 + 255 * .5 * (t[edge] > .45)[:, None] + c[edge] * 0
        rgb[m] = c[m]; idx[m] = i; A |= m
        if kind == 'glow': glow[m] += c[m] * .8
    # свечение
    if glow.any():
        gl = np.stack([ndimage.gaussian_filter(glow[..., k], sc * 2.5) for k in range(3)], -1)
        out_a = np.clip(gl.max(-1) / 255 * 1.6, 0, .85)
        rgb = np.where(A[..., None] | (sal[..., None] > .05), np.clip(rgb + gl * .5, 0, 255), gl / np.maximum(out_a[..., None], 1e-3))
        A2 = A | (out_a > .03)
    else: out_a = np.zeros((H, H)); A2 = A
    alpha = np.where(A, 1.0, np.maximum(out_a, sal))
    # искры: тонкие крестики со свечением
    for p in sparks:
        x, y, r = p['x'] * sc, p['y'] * sc, p['r'] * sc * 1.2
        Y, X = np.mgrid[0:H, 0:H]; dx, dy = np.abs(X - x), np.abs(Y - y)
        st = np.clip(1 - (np.minimum(dx, dy) / (sc * .35)), 0, 1) * np.clip(1 - np.maximum(dx, dy) / r, 0, 1) + np.clip(1 - np.hypot(dx, dy) / (sc * 1.8), 0, 1) * .6
        st = np.clip(st, 0, 1); rgb = rgb * (1 - st[..., None]) + np.array((255, 248, 225)) * st[..., None]; alpha = np.maximum(alpha, st)
    return rgb, alpha, A
def _col(mat, t):
    r = R[mat]; n = len(r); f = np.clip(t, 0, 1) * (n - 1); lo = np.floor(f).astype(int); hi = np.minimum(lo + 1, n - 1); fr = (f - lo)[..., None]
    return r[lo] * (1 - fr) + r[hi] * fr

def _down(rgb, alpha):
    pm = rgb * alpha[..., None]
    a = alpha.reshape(N, S, N, S).mean((1, 3)); c = pm.reshape(N, S, N, S, 3).mean((1, 3)) / np.maximum(a[..., None], 1e-4)
    return c, a
def r_paint(ic):
    """Живописный реализм 64x64: плавный свет, фактуры, тонкий тёмный кант того же оттенка."""
    rgb, alpha, A = render(ic); c, a = _down(rgb, alpha)
    im = Image.fromarray(np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8), 'RGBA')
    im = im.filter(ImageFilter.UnsharpMask(1.0, 60, 1))
    arr = np.array(im).astype(float)
    solid = arr[..., 3] > 140; ring = ndimage.binary_dilation(solid) & ~solid
    nb = ndimage.maximum_filter(np.where(solid[..., None], arr[..., :3], 0), size=(3, 3, 1))
    arr[ring, :3] = nb[ring] * .18 + np.array((8, 6, 12)) * .5; arr[ring, 3] = np.maximum(arr[ring, 3], 200)
    return Image.fromarray(arr.astype(np.uint8), 'RGBA')
def r_pix2(ic, ncol=28):
    """Детальный пиксель-арт: тот же рендер, сведённый к 28 цветам, жёсткая альфа, кант 1px."""
    rgb, alpha, A = render(ic); c, a = _down(rgb, alpha)
    solid = a > .5
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); q = im.quantize(ncol, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    arr = np.zeros((N, N, 4)); arr[..., :3] = np.array(q); arr[..., 3] = solid * 255
    glowpx = (a > .12) & ~solid
    arr[glowpx, :3] = np.array(q)[glowpx]; arr[glowpx, 3] = np.round(a[glowpx] * 3) / 3 * 255
    ring = ndimage.binary_dilation(solid) & ~solid & ~glowpx
    nb = ndimage.maximum_filter(np.where(solid[..., None], arr[..., :3], 0), size=(3, 3, 1))
    arr[ring, :3] = nb[ring] * .2 + np.array((10, 7, 14)) * .6; arr[ring, 3] = 255
    return Image.fromarray(arr.astype(np.uint8), 'RGBA')

# ---------------- стиль игры: чистый пиксель-арт как у товаров аукциона (it_*.png)
import eng
def _gr(k):   # 5 тонов на материал: ярче и сочнее, как у товаров игры
    out = []
    for j in (2, 4, 5, 7, 8):
        r, g, b = R[k][j] / 255; h, s_, v = colorsys.rgb_to_hsv(r, g, b); s_ = min(1, s_ * 1.2); v = min(1, v * 1.12 + .03)
        out.append(tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h, s_, v)))
    return out
GAME = {k: _gr(k) for k in R}
GAME['glass'] = [(40, 70, 88), (86, 130, 150), (150, 190, 204), (206, 228, 234), (250, 252, 252)]
GAME['white'] = [(70, 72, 86), (128, 132, 148), (182, 186, 198), (222, 224, 232), (252, 252, 255)]
def r_game(ic, k=.86, out=64):
    """Пиксель-арт под игру: 4-5 тонов на материал, свет слева-сверху, контур - самым тёмным тоном своего материала, без шума и искр."""
    old = eng.M; eng.M = {**old, **GAME}
    try:
        j = eng.scaled(ic, k) if k != 1 else ic
        j.ops = [o for o in j.ops if o['t'] != 'spark']
        for o in j.ops:
            if o.get('mat') == 'smoke': o['mat'] = 'white'
        sc = out // 16; B = 4; idx, tone, sp = eng.build(j, sc)   # сетка 64*sc, блоки 4x4 -> out
        # ровнее свет: меньше «подушки», больше общего градиента
        rgb, a = eng.colorize(j, idx, tone)
        N_ = out; cov = a.reshape(N_, B, N_, B).mean((1, 3)); Aa = cov > .5
        col = (rgb * a[..., None]).reshape(N_, B, N_, B, 3).sum((1, 3)) / np.maximum(a.reshape(N_, B, N_, B).sum((1, 3)), 1)[..., None]
        blk = idx.reshape(N_, B, N_, B).transpose(0, 2, 1, 3).reshape(N_, N_, -1)
        own = np.array([[np.bincount(b[b >= 0]).argmax() if (b >= 0).any() else -1 for b in row] for row in blk])
        out = col.copy()
        for y, x in zip(*np.nonzero(Aa)):   # каждый пиксель - ближайший тон рампы своего материала (детали - своей)
            o = own[y, x]; m = j.ops[o]['mat'] if o >= 0 else None
            for op in j.ops:
                if op['t'] in ('det', 'dot') and op['_m'][y * B:(y + 1) * B, x * B:(x + 1) * B].mean() > .45: m = op['mat']
            if m is None: continue
            P = np.array(eng.M[m], float); out[y, x] = P[((P - col[y, x]) ** 2).sum(1).argmin()]
        # граница между фигурами: нижний/правый на тон темнее
        for dy, dx in ((1, 0), (0, 1)):
            nb = np.roll(np.roll(own, dy, 0), dx, 1); e = Aa & (nb >= 0) & (nb != own) & np.roll(np.roll(Aa, dy, 0), dx, 1)
            for y, x in zip(*np.nonzero(e)):
                op = j.ops[own[y, x]]
                if op.get('noedge') or j.ops[nb[y, x]].get('noedge'): continue
                P = [tuple(c) for c in eng.M[op['mat']]]; c = tuple(int(v) for v in out[y, x]); kk = P.index(c) if c in P else 2
                out[y, x] = P[max(0, kk - 1)]
        rgba = np.zeros((N_, N_, 4)); rgba[..., :3] = out; rgba[..., 3] = Aa * 255
        ring = ndimage.binary_dilation(Aa) & ~Aa
        for y, x in zip(*np.nonzero(ring)):   # контур цветом самого тёмного тона соседа
            ys, xs = slice(max(0, y - 1), y + 2), slice(max(0, x - 1), x + 2); o = own[ys, xs][Aa[ys, xs]]; o = o[o >= 0]
            if len(o) == 0: continue
            m = j.ops[np.bincount(o).argmax()]['mat']; c = np.array(eng.M[m][0], float) * .55
            rgba[y, x, :3] = c; rgba[y, x, 3] = 255
        return Image.fromarray(rgba.astype(np.uint8), 'RGBA')
    finally: eng.M = old
