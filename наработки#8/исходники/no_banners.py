# УСТАРЕЛ: знамёна убраны прямо в town.py, площадь перерисована без них (вместе с тенями). Скрипт не запускать.
# Убирает три красных знамени у оцепления кратера с фона площади (все 6 кадров): пиксели знамени
# заменяются соседним участком мостовой и ограды, сдвинутым вдоль ограды.
# Запуск: python no_banners.py <square.png> <куда сохранить>
import sys, numpy as np
from PIL import Image
from scipy import ndimage
im = np.array(Image.open(sys.argv[1]).convert('RGB')); H = 1124
B = [((826, 610, 849, 660), (-22, 11)), ((938, 790, 957, 838), (24, 3)), ((1117, 777, 1136, 824), (-24, 6))]   # рамка знамени, откуда брать замену
f0 = im[:H].astype(int); r, g, b = f0[..., 0], f0[..., 1], f0[..., 2]
ban = ((r > 100) & (g < 80) & (r > 2 * g)) | ((r > 150) & (g > 100) & (b < 90) & (r > b * 2)) | (r + g + b < 150)
for (x0, y0, x1, y1), (dx, dy) in B:
    m = np.zeros((H, im.shape[1]), bool); m[y0:y1, x0:x1] = ban[y0:y1, x0:x1]
    m = ndimage.binary_closing(m, iterations=2); m = ndimage.binary_dilation(m, iterations=1); m[:y0 - 2] = False; m[y1 + 2:] = False
    ys, xs = np.nonzero(m)
    for f in range(im.shape[0] // H):
        o = f * H; im[o + ys, xs] = im[o + ys + dy, xs + dx]
Image.fromarray(im).save(sys.argv[2]); print('ok')
