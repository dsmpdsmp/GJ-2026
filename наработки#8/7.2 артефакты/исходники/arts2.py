# Артефакты v2: более реалистичные формы и детали. Координаты 0..64.
import math
from eng import Icon
def arc(cx, cy, rx, ry, a0, a1, n=24): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def rot(pts, deg, cx, cy):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]
def bez(P, n=20):   # кубическая/квадратичная кривая Безье
    out = []
    for k in range(n + 1):
        t = k / n; pts = list(P)
        while len(pts) > 1: pts = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(pts, pts[1:])]
        out.append(pts[0])
    return out
def ribbon(c, W):   # полоса переменной ширины вдоль кривой
    up, dn = [], []; n = len(c) - 1
    for k in range(n + 1):
        p0, p1 = c[max(0, k - 1)], c[min(n, k + 1)]; dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        w = W(k / n) if callable(W) else W
        up.append((c[k][0] + nx * w, c[k][1] + ny * w)); dn.append((c[k][0] - nx * w, c[k][1] - ny * w))
    return up, dn
def leaf(x0, y0, x1, y1, w, bend=0, n=12):   # перо/лист: заострённый с обоих концов
    c = bez([(x0, y0), ((x0 + x1) / 2 + bend * (y1 - y0) / 10, (y0 + y1) / 2 - bend * (x1 - x0) / 10), (x1, y1)], n)
    up, dn = ribbon(c, lambda t: w * math.sin(math.pi * min(1, t * 1.15)) ** .8 + .2); return up + dn[::-1]
A = []
def art(f): A.append(f); return f

# ======================= ВОИН
@art
def f_gauntlet():
    i = Icon('f_gauntlet', 'Кулак бастиона', 'Латная перчатка ветерана. Удар в упор отбрасывает врага.', 'fighter')
    i.poly([(18, 62), (48, 62), (44, 46), (22, 46)], 'steel', bev=2.5)                               # раструб
    i.det([(19.5, 56), (46.5, 56)], .8, 'steel', .15); i.det([(20.5, 51), (45.5, 51)], .8, 'steel', .15)
    i.det([(18.5, 61.3), (47.5, 61.3)], 1.2, 'gold', .75)
    for x in (24, 33, 42): i.dot(x, 59, 1, 'gold', .9)
    for k, y in enumerate((44, 40)):                                                                 # пластины запястья
        i.poly(arc(33, y + 4, 13 - k, 5, 180, 360, 12) + [(46 - k, y + 5), (20 + k, y + 5)], 'steel', bev=1.6)
    i.poly([(18, 24), (46, 22), (50, 30), (47, 39), (21, 40), (16, 32)], 'steel', bev=3)               # тыльная пластина
    i.det([(20, 31), (33, 29.5), (47, 30)], .9, 'steel', .92)                                          # ребро
    i.det([(18.5, 24.3), (45.5, 22.3)], 1, 'gold', .7)
    for k, x in enumerate((15.5, 23.5, 31.5, 39.5)):                                                   # пальцы: по 2 сегмента
        i.poly([(x, 17)] + arc(x + 4, 15, 4, 4.5, 180, 360, 10) + [(x + 7.5, 20), (x + .5, 20.5)], 'steel', bev=2)
        i.poly([(x + .5, 20.5), (x + 7.5, 20), (x + 7.6, 26), (x + 1, 26.5)], 'steel', bev=1.5, lift=-.06)
        i.dot(x + 4, 13, .9, 'silver', 1)
    i.poly([(42, 34), (50, 24), (57, 23), (59, 29), (54, 35), (46, 38)], 'steel', bev=2.2)            # большой палец поперёк
    i.det([(48, 25), (52, 35)], .7, 'steel', .15)
    i.spark(18, 12, 2.4)
    return i
@art
def f_banner():
    i = Icon('f_banner', 'Знамя полка', 'Пока знамя поднято, союзники рядом получают +2 к защите.', 'fighter')
    i.line([(32, 6), (32, 63)], 3, 'wood', bev=1.2)
    i.poly([(32, 0), (35.5, 5), (33.2, 8), (33.2, 11), (30.8, 11), (30.8, 8), (28.5, 5)], 'steel', bev=1.2)                                      # наконечник
    i.line([(12, 11), (52, 11)], 2.4, 'gold', bev=1)                                                    # перекладина
    for x in (12, 52): i.ell(x, 11, 2.2, 2.2, 'gold', round=1)
    pts = [(14, 12), (50, 12), (50, 46), (41, 40), (32, 50), (23, 40), (14, 46)]                          # полотнище с «ласточкиным хвостом»
    i.poly(pts, 'red', bev=2.5, grad=.8)
    i.det([(15.5, 13.5), (15.5, 44)], 1, 'gold', .65); i.det([(48.5, 13.5), (48.5, 44)], 1, 'gold', .65)
    i.det([(15, 44.5), (23, 39), (32, 48.5), (41, 39), (49, 44.5)], 1, 'gold', .65)
    for a in (1, -1):                                                                                     # скрещённые мечи
        i.det([(32 - a * 9, 34), (32 + a * 8, 18)], 1.5, 'silver', .85)
        i.det([(32 - a * 9.5, 30.5), (32 - a * 5.5, 33.5)], 1.4, 'gold', .7)
    i.ell(32, 26, 3.4, 3.4, 'gold', round=1); i.dot(32, 26, 1.6, 'ruby', .6)
    for x in (12, 52): i.line([(x, 13), (x, 22)], .9, 'gold'); i.poly([(x - 1.6, 21), (x + 1.6, 21), (x + 1, 27), (x - 1, 27)], 'gold', bev=.6)
    return i

# ======================= ПАЛАДИН
@art
def p_chalice():
    i = Icon('p_chalice', 'Чаша присяги', 'Раз в бой полностью лечит паладина, если тот при смерти.', 'paladin')
    i.poly([(14, 60), (50, 60), (46, 54), (18, 54)], 'gold', bev=1.8)                                  # основание
    i.det([(15, 59), (49, 59)], .8, 'gold', .3)
    i.poly([(22, 55), (42, 55), (35, 46), (29, 46)], 'gold', bev=1.5)
    i.rect(30, 34, 34, 47, 'gold', bev=1.2)
    i.ell(32, 40, 4.6, 2.6, 'gold', round=1); i.dot(32, 40, 1.4, 'sapph', .7)
    i.ell(32, 46, 3.6, 1.6, 'gold', round=1)
    cup = arc(32, 14, 18, 22, 0, 180, 24)
    i.poly(cup, 'gold', bev=3)                                                                            # чаша
    i.det(arc(32, 14, 17.3, 21.3, 18, 162, 20), 1, 'gold', .3)
    i.det([(15, 22), (49, 22)], 1.1, 'gold', .3); i.det([(15.5, 25.5), (48.5, 25.5)], 1.1, 'gold', .3)
    for x, g in ((22, 'ruby'), (32, 'sapph'), (42, 'ruby')): i.ell(x, 23.7, 1.9, 1.5, g, round=1)
    i.ell(32, 14, 18, 4.6, 'gold', bev=1.5, lift=-.2)                                                    # кромка
    i.ell(32, 14.4, 15.6, 3.3, 'blood', round=1)                                                          # вино
    i.ell(27, 13.6, 4, 1, 'white', grad=0, lift=.5, noedge=True)
    i.det(arc(32, 14, 16, 17, 110, 160, 8), 1.3, 'white', .95)
    i.spark(46, 6, 2.6); i.spark(18, 34, 1.8)
    return i
@art
def p_helm():
    i = Icon('p_helm', 'Крылатый шлем', 'Свет паладина бьёт на 30% дальше.', 'paladin')
    for s in (1, -1):                                                                                     # крылья: 3 ряда перьев
        bx = 32 + s * 11
        for k, (ln, ang) in enumerate(((31, -72), (29, -58), (26, -44), (22, -30), (17, -16))):
            a = math.radians(ang); i.poly(leaf(bx, 36 - k, bx + s * ln * math.cos(a), 36 - k + ln * math.sin(a), 3.4, bend=-s * 1.5), 'white', bev=1.6, lift=-.04 * k)
        for k, (ln, ang) in enumerate(((17, -62), (14, -40))):
            a = math.radians(ang); i.poly(leaf(bx, 34, bx + s * ln * math.cos(a), 34 + ln * math.sin(a), 3.6, bend=-s), 'white', bev=1.5, lift=.06)
    i.poly(arc(32, 32, 13.5, 15, 180, 360, 20) + [(45.5, 54), (18.5, 54)], 'steel', bev=3)                   # купол и бока
    i.poly([(30.4, 17.5), (33.6, 17.5), (33.6, 54), (30.4, 54)], 'gold', bev=1)                          # вертикаль креста
    i.poly([(18.5, 35), (45.5, 35), (45.5, 38), (18.5, 38)], 'gold', bev=1)                                  # горизонталь
    for s in (1, -1): i.poly([(32 + s * 3.5, 39.5), (32 + s * 12, 39.5), (32 + s * 12, 42.3), (32 + s * 3.5, 42.3)], 'void', bev=.4, grad=.2)   # смотровая щель
    for x in (22, 25, 28, 36, 39, 42): i.dot(x, 47.5, .75, 'void', .1)                                     # дыхательные отверстия
    for x in (20.5, 43.5): i.dot(x, 36.5, .9, 'silver', 1)
    i.rect(18, 52, 46, 56, 'gold', bev=1.2)
    i.spark(22, 20, 2.4)
    return i

# ======================= ВАРВАР
@art
def b_axe():
    i = Icon('b_axe', 'Секира ярости', 'В ярости каждый третий удар бьёт вдвое сильнее.', 'barbarian')
    R = lambda p: rot(p, 35, 32, 34)
    i.line(R([(0, -20), (0, 31)]), 3.6, 'wood', bev=1.2)
    for y in range(12, 25, 3): i.det(R([(-2.4, y), (2.4, y + 1.6)]), 1.3, 'leather', .5)            # обмотка рукояти
    i.ell(*R([(0, 31.5)])[0], 2.6, 2.6, 'iron', round=1)                                            # навершие
    for s in (1, -1):
        blade = [(s * 3, -23.5), (s * 8, -25)] + [(s * (8 + 11 * math.sin(math.radians(t))), -14.5 - 15 * math.cos(math.radians(t))) for t in range(0, 181, 12)] + [(s * 8, -4), (s * 3, -6.5)]
        i.poly(R(blade), 'steel', bev=2.6)
        i.det(R([(s * (8 + 9.6 * math.sin(math.radians(t))), -14.5 - 13.3 * math.cos(math.radians(t))) for t in range(15, 166, 15)]), .9, 'steel', .98)   # заточка
        i.det(R([(s * 9, -20), (s * 12.5, -14.5), (s * 9, -9)]), .9, 'blood', .55)                 # руна
    i.poly(R([(-3.8, -27), (3.8, -27), (3.8, -5), (-3.8, -5)]), 'iron', bev=1.4)                  # проушина
    for y in (-23, -9): i.dot(*R([(0, y)])[0], .9, 'silver', 1)
    i.poly(R([(-1.6, -33), (1.6, -33), (0, -26)]), 'steel', bev=1)
    i.ell(*R([(0, -16)])[0], 2, 2, 'ruby', round=1)
    i.spark(*R([(-17, -24)])[0], 2.2)
    return i
@art
def b_horn():
    i = Icon('b_horn', 'Рог войны', 'Протрубить: враги рядом теряют 1 ход от страха.', 'barbarian')
    c = bez([(12, 38), (40, 60), (54, 10)], 26); up, dn = ribbon(c, lambda t: 9 - 7.8 * t ** .75)
    i.line(bez([(14, 46), (26, 64), (48, 52), (52, 26)], 16), 2, 'leather', bev=.8)               # ремень снизу
    i.poly(up + dn[::-1], 'bone', bev=3)
    for k in (6, 9, 12, 15): i.det([up[k], dn[k]], .9, 'bone', .25)
    for k in (3, 18):
        i.poly([up[k], up[k + 2], dn[k + 2], dn[k]], 'bronze', bev=1)
        i.det([((up[k][0] + up[k + 2][0]) / 2, (up[k][1] + up[k + 2][1]) / 2), ((dn[k][0] + dn[k + 2][0]) / 2, (dn[k][1] + dn[k + 2][1]) / 2)], .8, 'bronze', .2)
    i.ell(c[0][0] - 1, c[0][1], 4, 9.5, 'bronze', round=1)
    i.ell(c[0][0] - 1.6, c[0][1], 2.1, 6.8, 'void', grad=0, noedge=True)
    i.ell(c[-1][0] + .4, c[-1][1] - .5, 2, 2, 'bronze', round=1)
    i.line([(30, 50), (28, 58)], 1, 'leather'); i.poly(leaf(28, 57, 25, 63, 1.5), 'white', bev=.8)   # подвеска-перо
    i.spark(50, 8, 2)
    return i

# ======================= ПЛУТ
@art
def r_vial():
    i = Icon('r_vial', 'Склянка тихой смерти', 'Смазать клинок: 3 удара подряд отравляют цель.', 'rogue')
    i.ell(32, 43, 15.5, 15.5, 'glass', bev=2)                                                         # колба (индекс 0)
    i.rect(28, 22, 36, 31, 'glass', bev=1.2)                                                         # горлышко
    i.poly([(10, 40)] + arc(32, 43, 16, 16, 0, 180, 24)[::-1][::-1] + [(54, 40)], 'glowG', round=1, clip=0)   # яд снизу
    i.det(arc(32, 40, 15.2, 2, 0, 180, 16), .9, 'glowG', 1)
    i.ell(32, 48, 5.2, 4.6, 'bone', round=1, lift=-.12)                                               # череп в жидкости
    i.dot(30, 48, 1.3, 'void', .05); i.dot(34, 48, 1.3, 'void', .05)
    i.rect(27, 15, 37, 23, 'wood', bev=1.2)                                                          # пробка
    i.ell(32, 15, 6.4, 3, 'blood', bev=1.2, round=1)                                                 # сургуч
    i.det([(26.5, 21.5), (37.5, 21.5)], 1, 'cloth', .55)
    i.line([(37, 21.5), (44, 26), (45, 31)], .9, 'cloth')
    i.poly([(41, 30), (50, 29), (51, 37), (42, 38)], 'paper', bev=1)                                 # бирка с черепком
    i.ell(46, 33, 2.2, 2, 'void', grad=0, noedge=True); i.det([(44.5, 35.8), (47.5, 35.6)], .6, 'void', .1)
    i.det(arc(32, 43, 12.5, 12.5, 195, 250, 10), 1.8, 'white', .97)                                  # блик
    i.dot(42, 52, 1.2, 'white', .9)
    for x, y, r in ((26, 55, .8), (38, 44, 1), (35, 54, .7)): i.dot(x, y, r, 'glowY', 1)
    return i
@art
def r_mask():
    i = Icon('r_mask', 'Кости шулера', 'Раз в бой можно перебросить неудачный бросок кубика.', 'rogue')
    def die(cx, cy, s, ang, pipsT, pipsL, pipsR, mat='bone', pip='void'):
        top = rot([(0, -s), (s * 1.0, -s * .45), (0, s * .1), (-s * 1.0, -s * .45)], ang, cx, cy)
        left = rot([(-s * 1.0, -s * .45), (0, s * .1), (0, s * 1.15), (-s * 1.0, s * .6)], ang, cx, cy)
        right = rot([(0, s * .1), (s * 1.0, -s * .45), (s * 1.0, s * .6), (0, s * 1.15)], ang, cx, cy)
        i.poly(left, mat, bev=1.4, lift=.05); i.poly(right, mat, bev=1.4, lift=-.12); i.poly(top, mat, bev=1.4, lift=.28)
        def face(F, pts):
            a, b, c, d = F
            for u, v in pts:
                x = a[0] + (b[0] - a[0]) * u + (d[0] - a[0]) * v; y = a[1] + (b[1] - a[1]) * u + (d[1] - a[1]) * v
                i.dot(x, y, s * .16, pip, .02)
        face([top[3], top[0], top[1], top[2]], pipsT); face([left[0], left[1], left[2], left[3]], pipsL); face([right[0], right[1], right[2], right[3]], pipsR)
    die(22, 40, 13, -8, [(.5, .5)], [(.28, .28), (.72, .72)], [(.25, .25), (.5, .5), (.75, .75)])
    die(43, 28, 12, 10, [(.27, .27), (.73, .27), (.27, .73), (.73, .73)], [(.5, .5)], [(.25, .25), (.75, .25), (.25, .75), (.75, .75), (.5, .5)], pip='ruby')
    i.spark(52, 14, 2.4)
    return i

# ======================= МАГ
@art
def m_tome():
    i = Icon('m_tome', 'Гримуар бурь', 'Молния мага перескакивает ещё на одного врага.', 'mage')
    i.poly([(16, 55), (50, 51), (53, 55), (19, 60)], 'paper', bev=1)                                # срез страниц
    i.poly([(49, 8), (53, 11), (54, 55), (50, 51)], 'paper', bev=1)
    i.det([(18, 57), (51, 53)], .6, 'paper', .35); i.det([(51.5, 12), (52.3, 52)], .6, 'paper', .35)
    i.poly([(12, 12), (49, 7), (50, 51), (15, 56)], 'blue', bev=2.8)                                 # обложка
    i.poly([(12, 12), (18, 11.2), (20.5, 55.3), (15, 56)], 'leather', bev=1)                         # корешок
    for y in (18, 28, 38, 48): i.det([(13.5, y), (19.5, y - .7)], 1.3, 'gold', .7)
    for (x, y), a in (((14, 13), 0), ((47, 9), 1), ((48, 49), 2), ((17, 53.5), 3)):                   # уголки-оковки
        i.poly([(x - 3, y - 3), (x + 3, y - 3), (x + 3, y + 3), (x - 3, y + 3)], 'silver', bev=1)
    i.ell(34, 30, 10.5, 11, 'silver', bev=1.4, round=1)                                               # медальон
    i.ell(34, 30, 8, 8.4, 'sapph', round=1)
    i.det([(36.5, 23), (31.5, 30.5), (36, 30.5), (31, 38)], 1.6, 'glowB', 1)                          # руна-молния
    i.det(arc(34, 30, 9.3, 9.7, 0, 360, 30), .7, 'void', .2)
    i.poly([(49, 26), (56, 26), (56, 34), (49, 34)], 'leather', bev=1)                                # застёжка
    i.ell(54, 30, 1.8, 1.8, 'silver', round=1)
    i.spark(30, 24, 2)
    return i
@art
def m_orb():
    i = Icon('m_orb', 'Хрустальный шар', 'Видно врагов за стенами в радиусе комнаты.', 'mage')
    i.poly([(16, 60), (48, 60), (45, 53), (19, 53)], 'wood', bev=1.8)
    i.ell(32, 53, 13, 3, 'wood', bev=1, lift=.1)
    for a in (-1, 0, 1):                                                                              # когти держателя
        x = 32 + a * 11
        i.poly([(x - 2.5, 53), (x + 2.5, 53), (x + a * 3 + 1.5, 42), (x + a * 5, 36), (x + a * 3 - 1.5, 41)] if a else [(x - 2.5, 53), (x + 2.5, 53), (x + 1.4, 44), (x - 1.4, 44)], 'bronze', bev=1.2)
    i.ell(32, 28, 19, 19, 'glowP', round=1, bev=3)
    i.ell(34, 31, 11, 10, 'glowB', round=1, noedge=True, lift=.05)                                  # ядро-туман внутри
    i.det(bez([(24, 34), (28, 24), (40, 26), (42, 34)], 14), .8, 'white', .8); i.det(bez([(27, 37), (34, 42), (42, 38)], 10), .7, 'white', .7)
    i.ell(24, 19, 4.2, 2.6, 'white', grad=0, lift=.5, noedge=True)
    i.ell(41, 41, 3, 1.2, 'white', grad=0, lift=.1, noedge=True)
    for a in (-1, 1): x = 32 + a * 11; i.poly([(x + a * 3 + 1.5, 42), (x + a * 5, 36), (x + a * 3 - 1.5, 41)], 'bronze', bev=1)
    i.spark(46, 12, 2.6)
    return i

# ======================= ЖРЕЦ
@art
def c_censer():
    i = Icon('c_censer', 'Кадило очищения', 'Дым лечит союзников рядом по 1 ХП в секунду.', 'cleric')
    i.dot(40, 18, .9, 'flame', 1, onobj=False); i.dot(45, 12, .7, 'flame', 1, onobj=False); i.dot(24, 15, .8, 'flame', 1, onobj=False)
    for x0 in (20, 32, 44):                                                                         # три цепи к кольцу
        i.det([(32, 2), (x0, 28)], 1.3, 'gold', .55, onobj=False)
    i.ell(32, 3, 3, 2.2, 'gold', round=1)
    i.poly(arc(32, 36, 14, 12, 180, 360, 20), 'gold', bev=2.2)                                     # купол-крышка
    i.ell(32, 24.5, 2.6, 2, 'gold', round=1)
    for x in (23, 28, 32, 36, 41): i.poly([(x - 1.2, 30), (x + 1.2, 30), (x + 1, 34), (x - 1, 34)], 'flame', grad=0, lift=.2, noedge=True)   # прорези с жаром
    i.det(arc(32, 36, 12.5, 10.5, 200, 340, 14), .8, 'gold', .3)
    i.rect(17, 35, 47, 38.5, 'bronze', bev=1)
    i.poly(arc(32, 38, 14, 15, 0, 180, 20), 'gold', bev=2.6)                                       # чаша
    i.det(arc(32, 38, 10, 11, 25, 155, 14), .9, 'gold', .3)
    for x in (24, 32, 40): i.dot(x, 44, 1.4, 'ruby', .7)
    i.ell(32, 53.5, 3, 2, 'gold', round=1)
    i.spark(46, 20, 1.8); i.spark(16, 26, 1.6)
    return i
@art
def c_candle():
    i = Icon('c_candle', 'Свеча бдения', 'Пока горит, нежить не подходит ближе 2 клеток.', 'cleric')
    i.poly([(10, 54), (54, 54), (50, 49), (14, 49)], 'gold', bev=2)
    i.ell(32, 55.5, 22, 4, 'gold', bev=1.5)
    i.line([(53, 53), (59, 47), (56, 42)], 2.2, 'gold', bev=1)
    i.ell(32, 49, 9, 2.6, 'gold', bev=1, lift=.1)
    i.rect(25, 22, 39, 49, 'bone', bev=2.2, lift=.12)                                                         # свеча
    i.ell(32, 22, 7, 2, 'bone', lift=.05)
    for x, ln in ((27, 9), (34, 5), (37.5, 12)): i.poly([(x - 1.4, 22), (x + 1.4, 22), (x + 1.2, 22 + ln), (x, 23.5 + ln), (x - 1.2, 22 + ln)], 'bone', lift=.22, bev=.8)   # потёки воска
    i.det([(32, 17), (32, 21)], .8, 'void', .2, onobj=False)
    i.poly(bez([(32, 3), (38, 12), (35, 19)], 10) + bez([(29, 19), (26, 12), (32, 3)], 10), 'flame', round=1)
    i.ell(32, 15, 2, 3.6, 'glowY', round=1, lift=.4, noedge=True)
    return i

# ======================= СЛЕДОПЫТ
@art
def g_compass():
    i = Icon('g_compass', 'Компас следопыта', 'Стрелка указывает на ближайший тайник или сундук.', 'ranger')
    i.ell(32, 7, 4.2, 4.2, 'bronze', round=1); i.ell(32, 7, 2, 2, 'void', grad=0, noedge=True)
    i.rect(29.5, 9, 34.5, 13, 'bronze', bev=1)
    i.ell(32, 35, 24, 24, 'bronze', bev=2.8)
    i.det(arc(32, 35, 22, 22, 0, 360, 40), .8, 'bronze', .25)
    i.ell(32, 35, 19.5, 19.5, 'paper', grad=.5, bev=1, lift=-.04)
    for a in range(0, 360, 15):
        L = 4 if a % 90 == 0 else (2.6 if a % 45 == 0 else 1.4); c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        i.det([(32 + (18.5 - L) * c, 35 + (18.5 - L) * s), (32 + 18.5 * c, 35 + 18.5 * s)], .6, 'paper', .15)
    for a in (45, 135, 225, 315):   # роза ветров
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); i.poly([(32 + 11 * c, 35 + 11 * s), (32 + 2.5 * s, 35 - 2.5 * c), (32, 35), (32 - 2.5 * s, 35 + 2.5 * c)], 'paper', lift=-.25, bev=.5)
    i.poly([(32, 19), (35.4, 35), (28.6, 35)], 'ruby', bev=1)
    i.poly([(28.6, 35), (35.4, 35), (32, 51)], 'silver', bev=1)
    i.ell(32, 35, 2.2, 2.2, 'bronze', round=1)
    i.poly(arc(32, 35, 19.5, 19.5, 200, 250, 8) + arc(32, 35, 16, 16, 250, 200, 8), 'white', grad=0, lift=.45, noedge=True)   # блик на стекле
    return i
@art
def g_feather():
    i = Icon('g_feather', 'Перо сокола', 'Стрелы летят на 25% быстрее и почти не падают.', 'ranger')
    sp = bez([(12, 60), (30, 36), (52, 5)], 24)
    up, dn = ribbon(sp[6:], lambda t: 10 * math.sin(math.pi * min(1, t * 1.02 + .06)) ** .55 + .3)
    vane = [(x + 1, y) for x, y in up] + [(x - 1, y) for x, y in dn[::-1]]
    i.poly(vane, 'fur', bev=2.5, lift=.12)
    for k in range(7, len(sp) - 2, 2):                                                               # бородки
        px, py = sp[k]; u = up[k - 6]; d = dn[k - 6]
        i.det([(px, py), (u[0] - 1.5, u[1] + 1.5)], .55, 'fur', .35); i.det([(px, py), (d[0] - 1.5, d[1] + 1.5)], .55, 'fur', .35)
    for k in (9, 13, 17):                                                                            # тёмные полосы сокола
        u = up[k - 6]; d = dn[k - 6]; px, py = sp[k]
        i.det([(u[0], u[1]), (px, py - 1.2), (d[0], d[1])], 1.8, 'leather', .15)
    i.poly([(dn[5][0], dn[5][1]), (dn[7][0] - 3, dn[7][1] + 1), (dn[8][0], dn[8][1])], 'void', grad=0, lift=-.6, noedge=True)   # надрыв
    i.line(sp, 1.4, 'bone', bev=.4, lift=.15)
    i.line([(43, 25), (52, 33), (56, 31)], 1, 'green'); i.ell(56, 31, 2.2, 2.2, 'emer', round=1)
    return i

# ======================= НЕКРОМАНТ
@art
def n_phyl():
    i = Icon('n_phyl', 'Филактерия', 'Если некромант падает, встаёт с 1/3 ХП. Раз в главу.', 'necro')
    i.poly([(20, 18), (44, 18), (46, 50), (18, 50)], 'glass', bev=2)
    i.ell(32, 34, 9, 12, 'glowG', round=1, lift=.1, noedge=True)
    i.ell(32, 30.5, 5, 4.6, 'bone', round=1, lift=.1)
    i.rect(29.5, 33, 34.5, 37, 'bone', bev=.8)
    i.dot(30, 30.5, 1.2, 'void', .05); i.dot(34, 30.5, 1.2, 'void', .05)
    i.det([(31, 35), (31, 37)], .5, 'void', .1); i.det([(33, 35), (33, 37)], .5, 'void', .1)
    for x in (19, 45): i.line([(x, 17), (x, 51)], 2.6, 'iron', bev=1)
    i.line([(32, 18), (32, 22)], 0, 'iron') if False else None
    for y in (26, 42): i.det([(19, y), (45, y)], 1, 'iron', .45, onobj=False)
    i.poly([(16, 50), (48, 50), (50, 58), (14, 58)], 'iron', bev=1.8)
    i.poly([(18, 12), (46, 12), (44, 18), (20, 18)], 'iron', bev=1.6)
    i.poly([(25, 12)] + arc(32, 12, 7, 6, 180, 360, 10) + [(39, 12)], 'iron', bev=1.4)
    i.ell(32, 5.5, 2.4, 2.4, 'emer', round=1)
    for x in (22, 32, 42): i.dot(x, 54, 1.2, 'bone', .85)
    i.det([(23, 21), (23, 46)], 1.3, 'white', .85)
    for x, y in ((27, 45), (39, 24), (38, 44)): i.dot(x, y, .9, 'glowG', 1)
    return i
@art
def n_sickle():
    i = Icon('n_sickle', 'Серп жатвы', 'Каждый убитый враг даёт некроманту щит на 3 ХП.', 'necro')
    i.line([(17, 61), (30, 37)], 3.6, 'bone', bev=1.2)
    for t in (.2, .42, .64): x, y = 17 + 13 * t, 61 - 24 * t; i.det([(x - 2.5, y - 1.2), (x + 2.5, y + 1.2)], 1.4, 'void', .35)
    out = arc(37, 26, 22, 21, 150, 340, 30); inn = arc(41, 30, 15, 15, 150, 330, 30)
    i.poly([(28, 38)] + out + inn[::-1], 'steel', bev=2.2)
    i.det(arc(37, 26, 20.5, 19.5, 165, 335, 24), .9, 'steel', .98)
    for a in (190, 220, 250, 280):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); i.det([(37 + 17.5 * c, 26 + 17 * s), (37 + 15.7 * c, 26 + 15.3 * s)], 1.2, 'glowG', .8)
    i.ell(30, 37, 4.4, 4.2, 'bone', round=1)
    i.dot(28.6, 36.6, 1, 'void', .05); i.dot(31.6, 36.6, 1, 'void', .05)
    i.ell(16.5, 61.5, 2.6, 2.6, 'iron', round=1)
    i.spark(14, 21, 2.2)
    return i
