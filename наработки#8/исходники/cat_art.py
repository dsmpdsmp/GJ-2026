# Картина с котом в аукционе: маленькая на стене под шлемом (рисуется прямо в auction.png, все 6 кадров, со скосом стены)
# и крупная cat_big.png (56x56, пиксельная) для просмотра вблизи.
# Запуск: python cat_art.py <cat_src.png> <auction.png исходный> <папка assets>
import sys, numpy as np
from PIL import Image
SRC, AUC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
src = Image.open(SRC).convert('RGB')
w, h = src.size
face = src.crop((22, 6, w - 20, h - 18))   # без тёмной рамки скриншота
def pix(img, size, colors):
    s = img.resize(size, Image.LANCZOS)
    return s.quantize(colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
big = pix(face, (56, 56), 18)
big.save(OUT + '/cat_big.png')
# на стене: 20x18 с рамкой
from PIL import ImageEnhance
tight = src.crop((60, 70, w - 50, h - 40))   # плотнее к морде, чтобы глаза и нос читались
tight = ImageEnhance.Contrast(ImageEnhance.Color(tight).enhance(1.3)).enhance(1.35)
small = np.array(pix(tight, (18, 16), 9))
# фото в 18x16 превращается в рыжее пятно: на стене рисуем кота вручную, крупными чистыми пикселями (левая половина, правая - зеркально)
HALF = ["BOOBBBBBB", "BONOBBBBB", "BONOOOOoO", "BOOOOOOoO", "OOOOOOOOO", "OOKKKOOOO", "OKEEKOOOO", "OKEHKOOOO",
        "OOKKOOOOO", "oOOOOOOWN", "oOOOOWWWW", "OOOOWWWWK", "OOOOWWWKW", "BOOOOWWWW", "BBOOOOOOO", "BBBOOOOOO"]
PAL = {"B": (58, 92, 86), "O": (232, 142, 58), "o": (170, 86, 34), "N": (236, 140, 140), "K": (22, 14, 12),
       "E": (214, 206, 86), "H": (255, 255, 240), "W": (246, 234, 210)}
small = np.array([[PAL[c] for c in r + r[::-1]] for r in HALF], np.uint8)
GOLD, DARK, INK = (196, 146, 64), (120, 78, 36), (24, 14, 12)
Wd, Hd = 20, 18
pic = np.zeros((Hd, Wd, 3), np.uint8)
pic[:, :] = GOLD; pic[-1, :] = DARK; pic[:, -1] = DARK
pic[1:-1, 1:-1] = small
auc = np.array(Image.open(AUC).convert('RGBA'))
# шлем на подставке-щите поднимаем на UP пикселей, чтобы картина под ним не налезала на него
HX0, HY0, HX1, HY1, UP = 139, 93, 161, 118, 5
for f in range(auc.shape[0] // 394):
    o = f * 394
    box = auc[o + HY0:o + HY1, HX0:HX1].copy()
    auc[o + HY0 - UP:o + HY1 - UP, HX0:HX1] = box
    auc[o + HY1 - UP:o + HY1, HX0:HX1] = box[:UP]   # освободившиеся строки - стеной из верха того же куска
X0, Y0 = 141, 119      # левый верхний угол (вплотную справа от шкафа, целиком видна); стена уходит вверх вправо: столбец x поднят на x/2
# картина висит за шкафом слева: левый край заходит за шкаф (его правая стенка - x 139, верх ~y 112), шкаф остаётся поверх
SHELF_X, SHELF_Y = 139, 112
for f in range(auc.shape[0] // 394):
    for x in range(-1, Wd + 1):
        dy = -((x + 1) // 2)
        for y in range(-1, Hd + 1):
            py, px = f * 394 + Y0 + y + dy, X0 + x
            if px <= SHELF_X and py - f * 394 >= SHELF_Y: continue
            if px >= 157 and not int(auc[py, px, 1]) > int(auc[py, px, 0]): continue   # справа стойка с мечами стоит перед картиной
            if 0 <= x < Wd and 0 <= y < Hd: auc[py, px, :3] = pic[y, x]
            elif y == Hd: auc[py, px, :3] = (auc[py, px, :3] * 0.6).astype(np.uint8)   # тень под рамой
            else: auc[py, px, :3] = INK
# лишняя серая вертикальная линия в пустоте слева под комнатой (x 77): закрашиваем фоном там, где соседи - фон
BG = auc[393, 543, :3].copy()
for f in range(auc.shape[0] // 394):
    for y in range(394):
        py = f * 394 + y
        if (auc[py, 76, :3] == BG).all() and (auc[py, 78, :3] == BG).all(): auc[py, 77, :3] = BG
Image.fromarray(auc).save(OUT + '/auction.png')
print('ok')
