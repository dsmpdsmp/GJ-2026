# -*- coding: utf-8 -*-
"""Обитатели и мелочи огромного леса (глава 2):
  shroom.png  - живой мухомор, лист персонажа 15 x 4 кадров по 72 (0-3 стоит, 4-9 идёт, 10-14 бьёт)
  mimic.png   - сундук-мимик в изометрии (рисует mimic_iso.py): 0-3 закрыт, 4-9 скачет с открытой пастью, 10-14 кусает
  leshy.png   - леший: 0-3 покачивается, 10-14 оседает в кучу мха и трухлявых веток (14 - одна куча)
  fdecor.png  - лесные мелочи 16 штук по 40 x 40, якорь - середина низа (20, 36): ветки, палки, мох, грибы, шишки, камни, валуны
  forest_map.png - схематическая карта леса (вид как в игре, масштаб MAP_K)
  chomp.wav, squeak.wav, rustle.wav - звуки
python forest_extra.py [папка assets]"""
import sys, os, math, json, wave
import numpy as np
from PIL import Image, ImageDraw
import pix2d as P
HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'игра', 'assets')
P.PAL.update(
    cap=[(104, 14, 20), (166, 28, 30), (214, 54, 42), (248, 108, 86)],
    stem=[(150, 132, 110), (204, 190, 166), (232, 222, 200), (250, 246, 232)],
    spot=[(214, 206, 190), (236, 230, 216), (250, 248, 240), (255, 255, 255)],
    bark=[(42, 30, 22), (70, 50, 34), (100, 74, 50), (134, 104, 72)],
    moss=[(34, 60, 30), (56, 92, 40), (86, 126, 52), (126, 164, 74)],
    bone=[(120, 112, 96), (176, 168, 148), (216, 210, 192), (244, 240, 228)],
    fur=[(16, 16, 18), (30, 30, 34), (46, 46, 52), (66, 66, 72)],
    eye=[(120, 20, 20), (200, 40, 30), (255, 90, 60), (255, 180, 140)],
    geye=[(40, 120, 40), (90, 200, 70), (170, 255, 120), (230, 255, 200)],
    tooth=[(170, 160, 140), (214, 206, 186), (240, 236, 222), (255, 255, 248)],
    tongue=[(90, 16, 30), (150, 30, 50), (200, 60, 80), (236, 110, 120)],
    mouth=[(20, 6, 8), (36, 10, 14), (52, 16, 20), (70, 24, 28)],
    stone=[(54, 56, 62), (84, 86, 92), (118, 120, 124), (156, 158, 160)],
    cone=[(60, 34, 18), (98, 60, 30), (138, 92, 48), (176, 128, 74)],
    brownc=[(70, 40, 22), (112, 70, 36), (156, 104, 58), (196, 146, 96)],
    leaf=[(90, 60, 20), (140, 96, 30), (186, 136, 48), (222, 180, 84)],
)
CELL = 72; FX, FY = 36, 60          # ноги персонажа в клетке листа


def sheet(draw, rows_back=(False, False, True, True), mirror=(False, True, True, False)):
    """лист 15 x 4: строки ЮВ ЮЗ СЗ СВ; draw(fr, back) -> Image 72x72 (смотрит вправо)"""
    sh = Image.new('RGBA', (CELL * 15, CELL * 4), (0, 0, 0, 0))
    for r in range(4):
        for f in range(15):
            im = draw(f, rows_back[r])
            if mirror[r]: im = im.transpose(Image.FLIP_LEFT_RIGHT)
            sh.paste(im, (f * CELL, r * CELL), im)
    return sh


def phase(f):   # (режим, доля 0..1)
    if f < 4: return 'idle', f / 4
    if f < 10: return 'walk', (f - 4) / 6
    return 'atk', (f - 10) / 4


# ---------------- живой мухомор: шляпка с белыми точками, ножка с сердитой рожицей, ножки-корешки
def shroom(f, back):
    m, t = phase(f); c = P.Cv(CELL, CELL)
    bob = 0.0; lean = 0.0; sq = 1.0
    if m == 'idle': bob = math.sin(t * math.tau) * 0.6
    if m == 'walk': bob = -abs(math.sin(t * math.tau)) * 2.0; lean = 1.0
    if m == 'atk': sq = [1.0, 0.8, 1.1, 1.05, 1.0][f - 10]; lean = [0, -1.5, 4.0, 2.5, 0.5][f - 10]
    y0 = FY + bob
    # ножки-корешки
    for k, s in ((0, 1), (1, -1)):
        sw = math.sin(t * math.tau + k * math.pi) * 2.2 if m == 'walk' else 0
        c.seg((FX - 3 + k * 6, y0 - 4), (FX - 3 + k * 6 + sw, FY - 0.5), 1.4, 'bark', 1)
    # ножка гриба
    h = 13 * sq
    c.ell(FX + lean * 0.3, y0 - 4 - h / 2, 5.4, h / 2 + 1.5, 'stem', 2)
    c.ell(FX + lean * 0.4, y0 - 4 - h * 0.55, 6.6, 1.6, 'stem', 3, bias=-.2)    # юбочка
    if not back:   # рожица на ножке
        ex = FX + 1.5 + lean * 0.35; ey = y0 - 4 - h * 0.35
        c.rect(ex - 3, ey, ex - 1, ey + 2, 'mouth', 6, 0); c.rect(ex + 1.5, ey, ex + 3.5, ey + 2, 'mouth', 6, 0)
        c.rect(ex - 3.5, ey - 1.5, ex - 0.5, ey - 0.5, 'mouth', 6, 1); c.rect(ex + 1, ey - 1.5, ex + 4, ey - 0.5, 'mouth', 6, 1)  # брови
        c.rect(ex - 1.5, ey + 3.5, ex + 2.5, ey + 4.5, 'mouth', 6, 0)
    # шляпка
    cy = y0 - 4 - h - 2.5; cx = FX + lean
    cap = c.ell(cx, cy, 11 * (2 - sq) ** 0.5, 6.8 * sq, 'cap', 4, clip=c.yy < cy + 2.6)
    c.ell(cx, cy + 2.4, 10, 1.7, 'stem', 3, 1)
    for dx, dy, r in ((-6, -1.5, 1.6), (-1, -4.2, 1.4), (4.5, -2.2, 1.8), (8, 0.5, 1.1), (-8.5, 1, 1.0), (1.5, 0.5, 1.0)):
        if back: dx = -dx
        m_ = ((c.xx - (cx + dx)) ** 2 + (c.yy - (cy + dy)) ** 2 < r * r) & cap
        c.put(m_, 'spot', 5, 2)
    if m == 'atk' and f in (12, 13):   # облачко спор
        for k in range(5):
            a = k * 1.3; c.ell(cx + 12 + math.cos(a) * 3, cy + 3 + math.sin(a) * 2.5, 1.3, 1.3, 'spot', 9, 1)
    return c.img()


# ---------------- сундук-мимик
# ---------------- леший: ствол-тело, моховая борода, ветвистые рога, руки-сучья
def leshy_full(c, sway, sink=0.0, back=False):
    s = 1.0 - sink
    if s <= 0.05: return
    base = FY; top = base - 44 * s
    def Y(v): return base - (base - v) * s
    c.seg((FX - 2, base - 2), (FX - 1 + sway * 0.3, Y(base - 30)), 6.0 * (0.7 + 0.3 * s), 'bark', 2)
    for k in (-1, 1):   # ноги-корни
        c.seg((FX + k * 2, base - 6), (FX + k * 7, base - 0.5), 2.0, 'bark', 1)
    c.ell(FX + sway * 0.5, Y(base - 34), 6.5, 6.0 * s, 'bark', 3)   # голова
    if not back:
        c.ell(FX + 2 + sway * 0.5, Y(base - 26), 6.5, 9 * s, 'moss', 4, clip=c.yy > Y(base - 30))   # борода
        for dx in (-1.5, 3.5): c.ell(FX + dx + sway * 0.5, Y(base - 35), 1.2, 1.0, 'geye', 6, 3)
    else:
        c.ell(FX + sway * 0.5, Y(base - 30), 7, 8 * s, 'moss', 4)
    for k in (-1, 1):   # руки-сучья
        c.seg((FX + k * 4, Y(base - 26)), (FX + k * 11 + sway, Y(base - 12)), 1.5, 'bark', 5)
        c.seg((FX + k * 11 + sway, Y(base - 12)), (FX + k * 13 + sway, Y(base - 7)), 1.0, 'bark', 5)
    for k in (-1, 1):   # рога-ветки
        hx = FX + sway * 0.6 + k * 3; hy = Y(base - 39)
        c.seg((hx, hy), (hx + k * 6, Y(base - 50)), 1.2, 'bark', 6)
        c.seg((hx + k * 4, Y(base - 46)), (hx + k * 10, Y(base - 47)), 0.9, 'bark', 6)
        c.seg((hx + k * 6, Y(base - 50)), (hx + k * 5, Y(base - 55)), 0.9, 'bark', 6)
    for dx, dy in ((-5, 18), (4, 22), (-2, 10)):   # мох клочьями на теле
        c.ell(FX + dx, Y(base - dy), 2.2, 1.6, 'moss', 7)


def heap(c, amt):
    if amt <= 0: return
    c.ell(FX, FY - 3 * amt, 14 * amt, 5 * amt, 'moss', 2, bias=.1)
    for (a, b, r) in (((-12, -3), (9, -6), 1.3), ((-6, -8), (12, -2), 1.1), ((-14, -1), (-2, -9), 1.2), ((3, -9), (14, -5), 1.0), ((-9, -5), (6, -10), 0.9)):
        c.seg((FX + a[0] * amt, FY + a[1] * amt), (FX + b[0] * amt, FY + b[1] * amt), r, 'bark', 4)
    for dx, dy in ((-7, -6), (5, -8), (9, -3)): c.ell(FX + dx * amt, FY + dy * amt, 2.5 * amt, 1.8 * amt, 'moss', 5)
    c.ell(FX - 2 * amt, FY - 8 * amt, 1.6 * amt, 1.2 * amt, 'brownc', 6)   # гриб-трутовик


def leshy(f, back):
    m, t = phase(f); c = P.Cv(CELL, CELL)
    if m == 'atk':
        k = (f - 10) / 4; leshy_full(c, 0, sink=min(1, k * 1.15), back=back); heap(c, min(1, k * 1.3))
    else:
        leshy_full(c, math.sin(t * math.tau) * 1.5, back=back)
    return c.img()


# ---------------- дух вендиго: сгорбленное тёмное тело в клочьях шерсти, торчащие рёбра, олений череп, огромные рога
# ---------------- лесные мелочи
DW, DH, DA = 40, 40, (20, 36)
def decor_items():
    out = []
    def cv(): return P.Cv(DW, DH)
    # 0-1 мох
    for k in range(2):
        c = cv(); rnd = np.random.default_rng(10 + k)
        for i in range(6 + k * 3):
            x = 20 + rnd.uniform(-11, 11); y = 34 + rnd.uniform(-3.5, 2.5)
            c.ell(x, y, rnd.uniform(2.5, 5), rnd.uniform(1.4, 2.4), 'moss', 1 + i * 0.01, bias=.1)
        out.append(('flat', c.img(outline=False)))
    # 2 шишки
    c = cv()
    for (x, y, a) in ((15, 34, 0.4), (21, 35.5, -0.3), (25, 33, 0.9)):
        c.ell(x, y, 2.6, 1.8, 'cone', 2); [c.rect(x - 2 + i * 1.5, y - 1, x - 1.4 + i * 1.5, y + 1, 'cone', 3, 0) for i in range(3)]
    out.append(('flat', c.img()))
    # 3-4 палки и сучья
    for k in range(2):
        c = cv()
        c.seg((6 + k * 3, 35), (33, 30 + k * 4), 1.1, 'bark', 2); c.seg((14, 31 + k), (30 - k * 4, 36), 0.9, 'bark', 3)
        c.seg((22, 32), (25, 28), 0.7, 'bark', 4)
        out.append(('flat', c.img()))
    # 5 упавшая ветка с листьями
    c = cv(); c.seg((3, 36), (36, 28), 1.6, 'bark', 2); c.seg((20, 32), (28, 24), 1.0, 'bark', 3); c.seg((12, 34), (8, 28), 0.8, 'bark', 3)
    for (x, y) in ((28, 23), (8, 27), (34, 27), (25, 26)): c.ell(x, y, 2.4, 1.6, 'leaf', 4)
    out.append(('flat', c.img()))
    # 6 бурые грибы
    c = cv()
    for (x, h, r) in ((16, 6, 3.4), (22, 4, 2.6), (26, 7, 3.6)):
        c.ell(x, 35 - h / 2, 1.2, h / 2, 'stem', 2); c.ell(x, 35 - h, r, 2.0, 'brownc', 3, clip=c.yy < 35 - h + 0.8)
    out.append(('up', c.img()))
    # 7 маленькие мухоморы (просто грибы, не живые)
    c = cv()
    for (x, h, r) in ((17, 7, 3.6), (24, 5, 2.8)):
        c.ell(x, 35 - h / 2, 1.3, h / 2, 'stem', 2); cap = c.ell(x, 35 - h, r, 2.4, 'cap', 3, clip=c.yy < 35 - h + 1)
        c.put(cap & ((c.xx - x + 1) ** 2 + (c.yy - (35 - h - 1)) ** 2 < 1), 'spot', 4, 3)
    out.append(('up', c.img()))
    # 8 камешки
    c = cv()
    for (x, y, rx, ry) in ((14, 35, 3.2, 2.2), (21, 34, 2.4, 1.8), (26, 35.5, 3.6, 2.4)): c.ell(x, y, rx, ry, 'stone', 2)
    out.append(('flat', c.img()))
    # 9-10 валуны
    for k in range(2):
        c = cv(); c.ell(20, 27 + k, 15 - k * 2, 10 - k, 'stone', 2); c.ell(15, 22 + k, 7, 4, 'moss', 3, clip=c.yy < 22 + k)
        c.ell(27, 31, 5, 4, 'stone', 3)
        out.append(('up', c.img()))
    # 11 камень средний с мхом
    c = cv(); c.ell(20, 31, 9, 6, 'stone', 2); c.ell(18, 28, 5, 2.4, 'moss', 3, clip=c.yy < 29)
    out.append(('up', c.img()))
    # 12 пень во мху
    c = cv(); c.seg((20, 35), (20, 26), 6.0, 'bark', 2); c.ell(20, 25.5, 6, 2.4, 'brownc', 3); c.ell(20, 25.5, 3.5, 1.3, 'cone', 4)
    c.ell(14, 34, 4, 2, 'moss', 5); c.ell(25, 33, 3, 1.6, 'moss', 5)
    out.append(('up', c.img()))
    # 13 куча хвороста
    c = cv()
    for (a, b) in (((8, 35), (31, 27)), ((10, 28), (33, 35)), ((14, 33), (26, 24)), ((6, 31), (22, 34)), ((19, 24), (30, 31))): c.seg(a, b, 1.0, 'bark', 2 + a[0] * 0.01)
    out.append(('up', c.img()))
    # 14 папоротник/кустик травы
    c = cv()
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.42; c.seg((20, 35), (20 + math.cos(a) * 12, 35 + math.sin(a) * 9), 1.0, 'moss', 2 + k * 0.01)
    out.append(('up', c.img()))
    # 15 опавшие листья
    c = cv(); rnd = np.random.default_rng(7)
    for i in range(9): c.ell(20 + rnd.uniform(-12, 12), 34 + rnd.uniform(-3, 2), 1.8, 1.1, 'leaf', 1 + i * 0.01)
    out.append(('flat', c.img(outline=False)))
    return out


# ---------------- схематическая карта
T = 45.254833995939045
MAP_K = 0.058
def forest_map():
    J = json.load(open(os.path.join(A, 'rooms.json'), encoding='utf-8'))['forest']
    walk = np.array(Image.open(os.path.join(A, 'forest_walk.png')).convert('L')) > 127
    surf = np.array(Image.open(os.path.join(A, 'forest_surf.png')).convert('L'))
    from scipy import ndimage
    dens = ndimage.uniform_filter((~walk).astype(float), 36)   # густота деревьев вокруг
    walk = dens < 0.075   # поляны и тропы - светлые, чаща - лес
    W, H = int(J['w'] * MAP_K), int(J['h'] * MAP_K)
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    # несколько выборок на пиксель карты
    acc_w = np.zeros((H, W)); acc_v = np.zeros((H, W)); acc_in = np.zeros((H, W)); n = 0
    for oy in (-0.3, 0.3):
        for ox in (-0.3, 0.3):
            sx = (xx + ox) / MAP_K; sy = (yy + oy) / MAP_K
            a = (sx - J['ox']) / 0.70711; b = (sy - J['oy']) / 0.35355
            wx = (a + b) / 2; wy = (b - a) / 2
            gx = (wx / 3).astype(int); gy = (wy / 3).astype(int)
            inside = (gx >= 0) & (gy >= 0) & (gx < walk.shape[1]) & (gy < walk.shape[0])
            gxc = np.clip(gx, 0, walk.shape[1] - 1); gyc = np.clip(gy, 0, walk.shape[0] - 1)
            acc_in += inside; acc_w += inside & walk[gyc, gxc]; acc_v += inside & (surf[gyc, gxc] == 3); n += 1
    inside = acc_in / n > 0.5; wk = acc_w / n; wt = acc_v / n
    img = np.zeros((H, W, 4), np.uint8)
    rnd = np.random.default_rng(3)
    paper = np.array([226, 208, 164]) + rnd.integers(-8, 8, (H, W, 1))
    wood = np.array([118, 124, 82]) + rnd.integers(-10, 10, (H, W, 1))
    col = np.where((wk > 0.5)[..., None], paper, wood)
    col = np.where((wt > 0.35)[..., None], np.array([116, 152, 166]) + rnd.integers(-6, 6, (H, W, 1)), col)
    img[..., :3] = np.clip(col, 0, 255); img[..., 3] = np.where(inside, 255, 0)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    # значки деревьев по лесу
    for y in range(3, H, 6):
        for x in range(3 + (y // 6) % 2 * 3, W, 6):
            if inside[y, x] and wk[y, x] < 0.3 and wt[y, x] < 0.2:
                d.polygon([(x, y - 3), (x - 2, y + 1), (x + 2, y + 1)], fill=(74, 88, 52)); d.point((x, y + 2), fill=(70, 50, 36))
    def S(p):
        cx, cy = p; return ((J['ox'] + (cx - cy) * T * 0.70711) * MAP_K, (J['oy'] + (cx + cy) * T * 0.35355) * MAP_K)
    sk = json.load(open(os.path.join(HERE, 'тропы_эскиз.json'), encoding='utf-8'))
    for ln in sk['lines']:   # тропы пунктиром
        pts = [S(p) for p in ln]
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]; L = math.hypot(x1 - x0, y1 - y0); k = 0.0
            while k < L:
                a = k / L; b = min(1, (k + 2) / L)
                d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=(140, 72, 46), width=2); k += 5
    # рамка: обгоревший край
    a = np.array(im); al = a[..., 3] > 0
    from scipy import ndimage
    dist = ndimage.distance_transform_edt(al)
    edge = (dist > 0) & (dist < 3)
    a[edge, :3] = (a[edge, :3] * 0.55).astype(np.uint8)
    Image.fromarray(a).save(os.path.join(A, 'forest_map.png'))
    print('map', W, H)


# ---------------- звуки
SR = 22050
def wav(name, x):
    x = np.clip(x / (np.abs(x).max() + 1e-9) * 0.9, -1, 1); d = (x * 32767).astype(np.int16)
    with wave.open(os.path.join(A, name), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
def env(n, a, r):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / r); return e
def sounds():
    rnd = np.random.default_rng(1)
    # чавк мимика
    n = int(SR * 0.45); t = np.arange(n) / SR
    x = rnd.normal(0, 1, n) * env(n, 0.005, 0.05) + np.sin(t * math.tau * 90) * env(n, 0.01, 0.12) * 1.5
    k = int(0.16 * SR); x[k:] += (rnd.normal(0, 1, n - k) * env(n - k, 0.004, 0.04) + np.sin(t[:n - k] * math.tau * 70) * env(n - k, 0.01, 0.1)) * 0.9
    wav('chomp.wav', x)
    # писк мухомора
    n = int(SR * 0.25); t = np.arange(n) / SR; f = 900 + 700 * np.sin(t * 30)
    wav('squeak.wav', np.sin(np.cumsum(f) / SR * math.tau) * env(n, 0.01, 0.08) + 0.15 * rnd.normal(0, 1, n) * env(n, 0.01, 0.05))
    # шорох лешего: сухой треск веток и шелест
    n = int(SR * 1.4); t = np.arange(n) / SR
    x = np.convolve(rnd.normal(0, 1, n), [1, -0.95], 'same') * env(n, 0.1, 0.6) * 0.5
    for k in range(14):
        p = int(rnd.uniform(0, 1.1) * SR); m = int(0.03 * SR); x[p:p + m] += rnd.normal(0, 1, m) * np.exp(-np.arange(m) / (0.006 * SR)) * 2.2
    wav('rustle.wav', x)


if __name__ == '__main__':
    sheet(shroom).save(os.path.join(A, 'shroom.png'))
    import mimic_iso; sh = Image.new('RGBA', (CELL * 15, CELL * 4), (0, 0, 0, 0))
    for r, (bk, mir) in enumerate(((False, False), (False, True), (True, True), (True, False))):
        for f in range(15):
            im = mimic_iso.mimic_frame(f, bk); im = im.transpose(Image.FLIP_LEFT_RIGHT) if mir else im; sh.paste(im, (f * CELL, r * CELL), im)
    sh.save(os.path.join(A, 'mimic.png'))
    sheet(leshy).save(os.path.join(A, 'leshy.png'))
    items = decor_items(); at = Image.new('RGBA', (DW * len(items), DH), (0, 0, 0, 0))
    for i, (k, im) in enumerate(items): at.paste(im, (i * DW, 0), im)
    at.save(os.path.join(A, 'fdecor.png')); print('decor', len(items), [k for k, _ in items])
    forest_map(); sounds(); print('ok')
