# Небольшой песчаный пляж на дальнем от города берегу реки (картинка square.png, все 6 кадров)
import sys, numpy as np
from PIL import Image
from scipy import ndimage
A = sys.argv[1]; OUT = sys.argv[2]
src = Image.open(A + '/square.png').convert('RGB'); im = np.array(src).astype(float); H = 1124
wm = np.array(Image.open(A + '/square_water.png')) > 127
f0 = im[:H]
f = np.stack([ndimage.uniform_filter(f0[..., k], 3) for k in range(3)], -1) / 255
mx = f.max(-1); sat = (mx - f.min(-1)) / np.maximum(mx, 1e-3); r, g, b = f[..., 0], f[..., 1], f[..., 2]
hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
grass = (hue > 60) & (hue < 170) & (sat > .2) & (g >= r)
dist = ndimage.distance_transform_edt(~wm)
yy, xx = np.mgrid[0:H, 0:1792]
d = np.array([580., 340.]); d /= np.hypot(*d)          # направление берега (вдоль реки)
s = (xx - 0) * d[0] + (yy - 600) * d[1]                 # координата вдоль берега
S0, S1 = 360, 720                                         # участок пляжа
rng = np.random.default_rng(5)
nz = ndimage.gaussian_filter(rng.standard_normal((H, 1792)), 6); nz /= np.abs(nz).max()
t = np.clip((s - S0) / (S1 - S0), 0, 1)
depth = np.where((s > S0) & (s < S1), 44 * np.sin(np.pi * t) ** .5 + 10 * nz, -1)
# только дальний берег: трава у воды ниже-левее реки (со стороны города у воды камень)
side = (yy - 600) * d[0] - xx * d[1]                     # >0 - по ту сторону реки от площади
reg = grass & (dist <= depth) & (dist > 0) & (side > -60)
reg = ndimage.binary_opening(reg, iterations=1)
reg = ndimage.binary_closing(reg, iterations=4) & ~wm & (dist <= depth + 4)   # земляные проплешины внутри пляжа тоже засыпаем песком
reg = ndimage.binary_fill_holes(reg) & ~wm
# край: рваный переход в траву (дизеринг по шуму)
edge = reg & ~ndimage.binary_erosion(reg, iterations=2)
reg = reg & ~(edge & (rng.random((H, 1792)) < .45))
SAND = np.array([[200, 170, 112], [218, 190, 130], [232, 208, 150], [244, 226, 176]], float)
WET = np.array([[150, 124, 84], [170, 142, 98]], float)
tex = ndimage.gaussian_filter(rng.standard_normal((H, 1792)), 1.2); tex = (tex - tex.min()) / (tex.max() - tex.min())
ix = np.clip((tex * 3.99).astype(int), 0, 3)
col = SAND[ix]
wet = reg & (dist <= 4 + 2 * nz)                          # мокрая полоска у воды
col[wet] = WET[(tex[wet] > .5).astype(int)]
peb = reg & ~wet & (rng.random((H, 1792)) < .012)         # камешки и ракушки
col[peb] = np.array([150, 132, 104]); spk = reg & (rng.random((H, 1792)) < .006); col[spk] = np.array([255, 246, 214])
# тень кромки травы на песке (свет сверху-слева): чуть темнее под краем травы
sh = reg & ndimage.binary_dilation(~reg & grass, iterations=2) & ~wet
col[sh] *= .9
for k in range(6):
    fr = im[k * H:(k + 1) * H]; fr[reg] = col[reg]
Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(OUT + '/square.png')
print('beach px', reg.sum())
