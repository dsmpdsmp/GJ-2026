# Дальний от города берег реки на площади: плавные природные изгибы вместо прямой линии,
# тёмная кромка травы, земляной откос у воды, тень на воде у берега, редкие камни.
# Меняет square.png (все 6 кадров) и маску воды square_water.png.
# Запуск: python river_bank.py <папка assets исходная> <папка assets куда писать>
import sys, numpy as np
from PIL import Image
from scipy import ndimage
A, OUT = sys.argv[1], sys.argv[2]
H, W = 1124, 1792
im = np.array(Image.open(A + '/square.png').convert('RGB')).astype(float)
wm = np.array(Image.open(A + '/square_water.png')) > 127
f0 = im[:H] / 255
mx = f0.max(-1); sat = (mx - f0.min(-1)) / np.maximum(mx, 1e-3); r, g, b = f0[..., 0], f0[..., 1], f0[..., 2]
hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
soft = ((hue > 30) & (hue < 170) & (sat > .18)) | ((hue > 25) & (hue < 60) & (mx > .6))
yy, xx = np.mgrid[0:H, 0:W]
bridge = (xx > 1130) & (xx < 1360) & (yy > 880) & (yy < 1080)
dw, iw = ndimage.distance_transform_edt(~wm, return_indices=True)
dl, il = ndimage.distance_transform_edt(wm, return_indices=True)
lab, nl = ndimage.label(~wm); sizes = ndimage.sum(np.ones_like(lab), lab, range(1, nl + 1))
big = np.isin(lab, [i + 1 for i, c in enumerate(sizes) if c > 5000])   # без кувшинок и лодок
fr_soft = ndimage.uniform_filter((soft & ~wm).astype(float), 7) / np.maximum(ndimage.uniform_filter((~wm).astype(float), 7), 1e-3)
cl = np.where(xx < 1180, 590 + xx * 0.586, 830 + (xx - 1600) * (-290 / 612))   # осевая линия реки (две протоки)
far = big & (dw <= 2) & (fr_soft > .5) & ~bridge & (yy > cl)
zone = (ndimage.distance_transform_edt(~far) <= 16) & (yy > cl - 4) & ~bridge & ~(~wm & ~big)   # кувшинки и лодки не трогаем
# координата вдоль берега и плавный 1D-шум по ней: крупные изгибы + мелкие
s = np.where(xx < 1180, xx * 0.863 + yy * 0.506, xx * 0.904 - yy * 0.428)
rng = np.random.default_rng(23)
def noise1d(n, sigma):
    v = ndimage.gaussian_filter1d(rng.standard_normal(n), sigma, mode='wrap'); return v / v.std()
N = 4000; big_n = noise1d(N, 55); small_n = noise1d(N, 14)
si = np.clip(s.astype(int) + 1000, 0, N - 1)
off = 5.5 * big_n[si] + 1.8 * small_n[si]          # сдвиг кромки, пиксели
sd = np.where(wm, -dl, dw)                         # >0 суша, <0 вода
nwm = np.where(zone, sd < off, wm)
nwm = ndimage.binary_opening(nwm, iterations=1) | (wm & ~zone)   # без одиночных пикселей
nwm = ndimage.binary_closing(nwm, iterations=1) | (wm & ~zone)
to_w = nwm & ~wm; to_l = ~nwm & wm
print('far', far.sum(), 'to water', to_w.sum(), 'to land', to_l.sum())
def deeper(ii, k):
    iy, ix = ii[0], ii[1]
    vy, vx = iy - yy, ix - xx; n = np.maximum(np.hypot(vy, vx), 1e-3)
    return (np.clip(np.round(iy + vy / n * k).astype(int), 0, H - 1), np.clip(np.round(ix + vx / n * k).astype(int), 0, W - 1))
wy, wx = deeper(iw, 9); ly, lx = deeper(il, 9)
ndw = ndimage.distance_transform_edt(~nwm)     # суша: до воды
lab2, n2 = ndimage.label(~nwm); sz2 = ndimage.sum(np.ones_like(lab2), lab2, range(1, n2 + 1))
shore = np.isin(lab2, [i + 1 for i, c in enumerate(sz2) if c > 5000])   # берег без кувшинок и лодок
ndl = ndimage.distance_transform_edt(~shore)   # вода: до берега
rim = shore & zone & (ndw <= 1)                 # тёмная кромка травы
lip = ~shore & zone & (ndl <= 2) & (ndimage.distance_transform_edt(nwm) <= 3)                  # земляной откос у воды
lip_hi = lip & (ndl <= 1)
shade = nwm & ~shore & zone & (ndl > 2) & (ndl <= 6)    # тень берега на воде
EARTH = np.array([[92, 66, 42], [110, 80, 50], [74, 52, 34]], float)
ex = (ndimage.gaussian_filter(rng.standard_normal((H, W)), 1.0) > 0).astype(int)
# камни у воды: редкие кучки по 2-3
ly_, lx_ = np.nonzero(lip_hi); stones = []
for k in rng.choice(ly_.size, size=ly_.size // 90, replace=False): stones.append((ly_[k], lx_[k]))
for f in range(6):
    fr = im[f * H:(f + 1) * H]; src = fr.copy()
    fr[to_w] = src[wy[to_w], wx[to_w]]
    fr[to_l] = src[ly[to_l], lx[to_l]]
    sh = np.clip(1.0 - (ndl - 2) / 5.0, 0, 1)[..., None] * .22
    fr[shade] = fr[shade] * (1 - sh[shade]) + np.array([20, 40, 50]) * sh[shade]
    fr[lip] = EARTH[np.where(lip_hi, ex, 2)][lip]
    fr[rim] = fr[rim] * np.array([.72, .78, .68])
    for (y, x) in stones:
        for dy, dx, c in ((0, 0, (128, 124, 116)), (0, 1, (104, 100, 94)), (-1, 0, (160, 156, 146)), (0, -2, (112, 108, 100)), (-1, -2, (146, 142, 132))):
            if 0 <= y + dy < H and 0 <= x + dx < W: fr[y + dy, x + dx] = c
Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(OUT + '/square.png')
Image.fromarray((nwm * 255).astype(np.uint8)).save(OUT + '/square_water.png')
print('ok')
