# Новое меню: логотип "Cult of the Black Horn" (перерисован с картинки пользователя в пиксели игры, по слоям для анимации),
# кнопки-свитки с краями-рулонами, красные восковые печати с рисунками, свитки слотов сохранения, плашка предупреждения.
# Запуск: python menu_ui.py <logo.png> <папка assets игры>
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else "."
rng = np.random.default_rng(11)
INK = (24, 14, 16, 255)


def outline(a, col=INK, n=1, diag=False):   # контур вокруг непрозрачного
    al = a[:, :, 3] > 0; m = np.zeros_like(al)
    d = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (1, -1), (-1, 1), (-1, -1)] if diag else [])
    for dy, dx in d: m |= np.roll(np.roll(al, dy, 0), dx, 1)
    a[m & ~al] = col
    return a


# ---------------------------------------------------------------- логотип
LOGO_W = 160
src = Image.open(SRC).convert("RGB"); A = np.asarray(src).astype(float)
mx = A.max(2); fg = mx > 55
r, g, b = A[..., 0], A[..., 1], A[..., 2]
orange = fg & (r > g * 1.35) & (r > 120)
X0, Y0, X1, Y1 = 272, 118, 1020, 606
yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]]
# эмблема (круг с шипами и крестом) - связная оранжевая область, растущая от верхнего шипа
mimg = Image.fromarray((orange * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
for seed in ((640, 135), (550, 186), (729, 186), (640, 240)):
    if mimg.getpixel(seed) == 255: ImageDraw.floodfill(mimg, seed, 128)
emb = (np.asarray(mimg) == 128) & orange & (yy < 300)
lines_top = orange & (yy > 300) & (yy < 345) & ((xx < 455) | (xx > 830))
cult = orange & ~emb & (yy >= 285) & (yy < 372) & (xx >= 455) & (xx <= 830)
orn = orange & (yy >= 498) & (xx > 605) & (xx < 675)
lines_bot = orange & (yy >= 512) & (yy < 535) & ~orn
black = fg & (yy >= 345) & (yy < 515) & ~cult & ~orn & ~lines_bot & ~lines_top
LAY = {"emblem": emb, "cult": cult, "black": black, "lines": lines_top | lines_bot, "orn": orn}

s = LOGO_W / (X1 - X0); LW = LOGO_W; LH = round((Y1 - Y0) * s)
PAL_OR = np.array([(118, 38, 22), (176, 70, 34), (218, 104, 52), (240, 140, 80)])
PAL_BONE = np.array([(84, 74, 68), (134, 124, 112), (182, 172, 156), (218, 210, 194), (238, 232, 220)])


def layer(mask, pal):
    crop = (X0, Y0, X1, Y1)
    m = Image.fromarray((mask * 255).astype(np.uint8)).crop(crop)
    col = Image.fromarray((A * mask[..., None]).clip(0, 255).astype(np.uint8)).crop(crop)
    cov = np.asarray(m.resize((LW, LH), Image.BOX)).astype(float) / 255
    sumc = np.asarray(col.resize((LW, LH), Image.BOX)).astype(float)
    c = sumc / np.maximum(cov[..., None], 1e-3)   # средний цвет только по самой букве, без чёрной каймы
    on = cov > 0.42
    lum = c.mean(2)
    out = np.zeros((LH, LW, 4), np.uint8)
    for y in range(LH):
        for x in range(LW):
            if not on[y, x]: continue
            if pal is PAL_OR: k = np.abs(pal.mean(1) - lum[y, x] * 1.05).argmin()
            else: k = np.abs(pal.mean(1) - lum[y, x]).argmin()
            out[y, x, :3] = pal[k]; out[y, x, 3] = 255
    return out


full = np.zeros((LH, LW, 4), np.uint8)
for name, mask in LAY.items():
    a = layer(mask, PAL_BONE if name == "black" else PAL_OR)
    if name == "black":   # объём букв: свет сверху, тень снизу
        al = a[:, :, 3] > 0
        top = al & ~np.roll(al, 1, 0); bot = al & ~np.roll(al, -1, 0)
        a[top, :3] = PAL_BONE[4]; a[bot & ~top, :3] = PAL_BONE[0]
    a2 = outline(a.copy(), INK, diag=True)
    Image.fromarray(a2).save(f"{OUT}/logo_{name}.png")
    sel = a2[:, :, 3] > 0; full[sel] = a2[sel]
Image.fromarray(full).save(f"{OUT}/logo_full.png")
print("logo", LW, LH)

# ---------------------------------------------------------------- пергамент и свитки
PARCH = [(120, 86, 56), (152, 112, 74), (178, 136, 92), (198, 158, 110), (214, 178, 128)]
ROLL = [(70, 46, 32), (112, 78, 50), (150, 110, 72), (186, 144, 98), (210, 172, 120)]


def parchment(w, h, seed):   # спокойный пергамент: крупные мягкие пятна, светлее к середине, темнее к краям
    r_ = np.random.default_rng(seed)
    n = r_.random((h // 6 + 3, w // 6 + 3))
    big = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w // 6 * 6 + 18, h // 6 * 6 + 18), Image.BICUBIC)).astype(float)[:h, :w] / 255
    fine = r_.random((h, w))
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.minimum(np.minimum(yy, h - 1 - yy) / max(1, h * 0.25), 1.0)
    v = 0.55 + 0.35 * (big - 0.5) + 0.25 * edge + 0.08 * (fine - 0.5)
    k = np.full((h, w), 3)
    k[v < 0.62] = 2; k[v < 0.42] = 1; k[v > 0.93] = 4
    return k


def scroll_h(W, H, hi=False, seed=1):
    """Горизонтальный свиток: полоса пергамента между двумя рулонами. Картинка с полем 2 px под свечение."""
    img = np.zeros((H + 4, W + 4, 4), np.uint8); o = 2
    R = 9   # ширина рулона
    band_t, band_b = 2, H - 2   # полоса уже рулонов на 2 px сверху и снизу
    idx = parchment(W, H, seed); r_ = np.random.default_rng(seed + 5)
    et = r_.integers(0, 2, W) ; eb = r_.integers(0, 2, W)   # рваные края
    for x in range(R - 2, W - R + 2):
        y0 = band_t + et[x]; y1 = band_b - eb[x]
        for y in range(y0, y1):
            k = idx[y, x]
            if y == y0: k = 4
            elif y >= y1 - 2: k = max(0, k - 2)
            img[y + o, x + o, :3] = PARCH[k]; img[y + o, x + o, 3] = 255
    for x in range(R + 4, W - R - 4, 5):   # пятна и потёртости
        if r_.random() < 0.35:
            y = r_.integers(band_t + 2, band_b - 3); img[y + o, x + o:x + o + r_.integers(2, 5), :3] = PARCH[1]
    for xs in (0, W - R):   # рулоны: цилиндр, светлый посередине, спираль на торце сверху и снизу
        for x in range(R):
            t = abs((x + 0.5) / R - 0.45) * 2
            k = 4 if t < 0.25 else (3 if t < 0.5 else (2 if t < 0.75 else 1))
            for y in range(0, H):
                kk = k
                if y < 2 or y >= H - 2: kk = max(0, k - 1)
                img[y + o, xs + x + o, :3] = ROLL[kk]; img[y + o, xs + x + o, 3] = 255
        for y in (1, H - 2):   # завиток на торце
            img[y + o, xs + o + 2:xs + o + R - 2, :3] = ROLL[0]
        img[o + H // 2, xs + o + 1:xs + o + R - 1, :3] = ROLL[2]
    a = outline(img, INK)
    if hi:   # оранжевый контур выделения
        al = a[:, :, 3] > 0; m = np.zeros_like(al)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): m |= np.roll(np.roll(al, dy, 0), dx, 1)
        a[m & ~al] = (255, 138, 40, 255)
        al = a[:, :, 3] > 0; m = np.zeros_like(al)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)): m |= np.roll(np.roll(al, dy, 0), dx, 1)
        a[m & ~al] = (200, 70, 20, 140)
    return a


def scroll_v(W, H, hi=False, seed=3):   # вертикальный свиток для слота: рулоны сверху и снизу
    t = scroll_h(H, W, hi, seed)
    return np.ascontiguousarray(np.transpose(t, (1, 0, 2))[:, ::-1])


BW, BH = 156, 22
Image.fromarray(scroll_h(BW, BH, False, 1)).save(f"{OUT}/mb_btn.png")
Image.fromarray(scroll_h(BW, BH, True, 1)).save(f"{OUT}/mb_btn_hi.png")
Image.fromarray(scroll_v(88, 164, False, 3)).save(f"{OUT}/mb_slot.png")
Image.fromarray(scroll_v(88, 164, True, 3)).save(f"{OUT}/mb_slot_hi.png")
Image.fromarray(scroll_h(330, 120, False, 7)).save(f"{OUT}/mb_plaque.png")

# ---------------------------------------------------------------- восковые печати
G = {   # рисунки 9x9 на печати
    "new": ["....#....", "....#....", "....#....", "....#....", "....#....", "..#####..", "....#....", "....#....", "...###..."],          # меч
    "load": [".........", "##.....##", "####.####", "####.####", "####.####", "####.####", "####.####", ".###.###.", "....#...."],        # книга
    "save": ["........#", ".......##", "......##.", ".....##..", "....##...", "...##....", "..##.....", ".#.......", "#........"],        # перо
    "set": ["...#.#...", ".#######.", "..##.##..", "###...###", "##.....##", "###...###", "..##.##..", ".#######.", "...#.#..."],         # шестерня
    "ach": [".........", "#..#.#..#", "##.###.##", "#########", "#########", ".#######.", ".#######.", ".........", "........."],         # корона
    "how": ["..####...", ".##..##..", ".....##..", "....##...", "...##....", "...##....", ".........", "...##....", "...##...."],         # вопрос
    "exit": ["..#####..", "..#...#..", "..#...#..", "..#...#..", "..#..##..", "..#...#..", "..#...#..", "..#...#..", "#########"],       # дверь
    "back": [".........", "...#.....", "..##.....", ".########", "#########", ".########", "..##.....", "...#.....", "........."],       # стрела
    "resume": ["..#......", "..##.....", "..###....", "..####...", "..#####..", "..####...", "..###....", "..##.....", "..#......"],     # вперёд
    "menu": ["#.......#", "##.....##", ".##...##.", "..##.##..", "...###...", "...###...", "..#####..", "...###...", "....#...."],       # рог-эмблема
    "warn": ["....#....", "...###...", "...###...", "...###...", "...###...", "....#....", ".........", "...###...", "....#...."],       # !
}
NAMES = list(G.keys())
SW = 20
sheet = np.zeros((SW, SW * len(NAMES), 4), np.uint8)
WAX = [(92, 14, 20), (132, 22, 26), (168, 34, 34), (196, 58, 50), (226, 110, 96)]
for i, n in enumerate(NAMES):
    im = np.zeros((SW, SW, 4), np.uint8); r_ = np.random.default_rng(40 + i)
    c = 9.5
    for y in range(SW):
        for x in range(SW):
            a = math.atan2(y - c, x - c); rr = 7.6 + 0.9 * math.sin(a * 5 + i) + 0.5 * math.sin(a * 3 - i)   # неровный край воска
            d = math.hypot(x - c, y - c)
            if d > rr: continue
            k = 2
            if d > rr - 1.2: k = 1
            elif d < 5.6 and d > 4.6: k = 1   # вдавленное кольцо от печатки
            light = -(x - c) * 0.6 - (y - c) * 0.8   # свет слева сверху
            if light > 4 and d > 5.6: k += 1
            im[y, x] = (*WAX[min(4, k)], 255)
    gl = G[n]
    for gy in range(9):
        for gx in range(9):
            if gl[gy][gx] == "#":
                im[gy + 5, gx + 5, :3] = WAX[0]
                if gy > 0 and gl[gy - 1][gx] != "#": im[gy + 4, gx + 5, :3] = WAX[3]   # блик по верху рельефа
    # капля воска снизу
    im[SW - 2, 6:8, :3] = WAX[1]; im[SW - 2, 6:8, 3] = 255
    im = outline(im, (40, 6, 10, 255))
    sheet[:, i * SW:(i + 1) * SW] = im
Image.fromarray(sheet).save(f"{OUT}/mb_seals.png")
print("seals", NAMES)
print("ok")
