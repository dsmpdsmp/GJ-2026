# Пена под водопадом в forest_anim.png: вместо плоского голубого диска с кольцами - рваная пена, гуще у струи, по краям растворяется в воде.
# Запуск: python foam_fix.py <forest_anim.png исходный> <выход>
import sys, numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1]).convert('RGBA')); H = a.shape[0] // 4
FOAM = [(166, 228, 255), (143, 220, 255), (240, 253, 255)]
f0 = a[:H]
m = np.zeros(f0.shape[:2], bool)
for c in FOAM: m |= (f0[..., :3] == c).all(2)
m[:150] = False
from scipy import ndimage   # только сам диск пены у струи: самый большой связный кусок (блики на озере не трогаем)
m = ndimage.binary_closing(m, iterations=2) & (f0[..., 3] > 0)
lab, n = ndimage.label(m); m = lab == (np.bincount(lab.ravel())[1:].argmax() + 1); m = ndimage.binary_fill_holes(m) & (f0[..., 3] > 0)
ys, xs = np.where(m); cx, cy = xs.mean(), ys.mean(); rx, ry = (xs.max() - xs.min()) / 2, (ys.max() - ys.min()) / 2
ring = ndimage.binary_dilation(m, iterations=6) & ~m & (f0[..., 3] > 0) & (f0[..., :3].sum(2) < 400)   # вода вокруг диска
rc = f0[ring][:, :3].astype(float); rc = rc[np.argsort(rc.sum(1))]
WATER = np.array([rc[int(len(rc) * q)] for q in (0.2, 0.45, 0.7, 0.92)], float)   # палитра озера рядом
FO = np.array([[96, 156, 186], [150, 204, 224], [206, 238, 246], [246, 252, 255]], float)
rng = np.random.default_rng(7)
def noise(sh, s, seed):
    r = np.random.default_rng(seed).random((sh[0] // s + 2, sh[1] // s + 2))
    yy, xx = np.mgrid[0:sh[0], 0:sh[1]] / s
    y0, x0 = yy.astype(int), xx.astype(int); fy, fx = yy - y0, xx - x0
    return (r[y0, x0] * (1 - fx) * (1 - fy) + r[y0, x0 + 1] * fx * (1 - fy) + r[y0 + 1, x0] * (1 - fx) * fy + r[y0 + 1, x0 + 1] * fx * fy)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
for fr in range(4):
    f = a[fr * H:(fr + 1) * H]
    yy, xx = np.mgrid[0:H, 0:a.shape[1]]
    d = np.hypot((xx - cx) / rx, (yy - cy) / ry)   # 0 в центре, 1 на краю диска
    n = 0.55 * noise((H, a.shape[1]), 5, 10 + fr) + 0.45 * noise((H, a.shape[1]), 2, 20 + fr)
    dens = np.clip(1.15 - d * 1.05, 0, 1) * 0.75 + n * 0.55 - 0.25   # гуще к струе, рвано
    th = BAYER[yy % 4, xx % 4]
    foam = (dens > th * 0.9 + 0.15) & m
    lvl = np.clip((dens * 3.2).astype(int), 0, 3)
    wl = np.clip((n * 3.5).astype(int), 0, 3)
    out = WATER[wl].copy(); out[foam] = FO[lvl[foam]]
    f[m, :3] = out[m].astype(np.uint8)
Image.fromarray(a).save(sys.argv[2]); print('ok', cx, cy, rx, ry)
