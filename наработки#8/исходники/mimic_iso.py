# сундук-мимик в изометрии: тело-ящик, полукруглая крышка на петлях, доски, железные полосы, заклёпки, замок, пасть с зубами
import math, numpy as np
from PIL import Image, ImageDraw
CELL = 72; FX, FY = 36, 60
K = 0.86
WOOD = [(46, 26, 16), (74, 44, 24), (104, 66, 36), (136, 92, 52), (168, 122, 72)]
IRON = [(30, 30, 38), (58, 60, 72), (92, 96, 110), (140, 146, 160)]
GOLD = [(110, 70, 20), (190, 140, 40), (240, 200, 80), (255, 240, 170)]
MOUTH = [(18, 4, 8), (44, 10, 18), (78, 18, 30)]
TONGUE = [(120, 24, 44), (176, 46, 70), (222, 96, 116)]
TOOTH = [(150, 140, 120), (226, 220, 200), (255, 252, 238)]
EYE = [(255, 210, 90), (255, 120, 40)]
OUT = (14, 8, 6)
A, B, Hb, Hl = 8.0, 12.0, 11.0, 5.5   # полуглубина, полуширина, высота тела, высота крышки
def P(x, y, z): return (FX + (x - y) * K, FY + (x + y) * K * 0.5 - z * 0.95)
def mimic_iso(op=0.0, hop=0.0, back=False, chomp=0.0):
    im = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    zo = hop
    def pp(x, y, z): return P(x, y, z + zo)
    def quad(pts, c): d.polygon([pp(*q) for q in pts], fill=c)
    def line(a, b, c): d.line([pp(*a), pp(*b)], fill=c)
    def dot(q, c):
        x, y = pp(*q); d.point((round(x - 0.5), round(y - 0.5)), fill=c)
    s = -1 if back else 1   # где петли: спереди-зад (вид спереди) или ближе к зрителю (вид сзади)
    xh = -s * A           # петли крышки
    th = op * math.radians(105)
    def lid(u, y, w):   # u - от петли к краю (0..2A), w - высота над кромкой
        uu = u * math.cos(th) - w * math.sin(th); ww = u * math.sin(th) + w * math.cos(th)
        return (xh + s * uu, y, Hb + ww)
    def lid_prof(k):   # полукруглый профиль крышки: k 0..1 от петли к краю
        a = k * math.pi; return A - A * math.cos(a), Hl * math.sin(a) * 0.9 + 0.6
    N = 8
    def draw_lid():
        # торцы крышки (дуга) и полосы досок сверху
        for side in (B, -B):
            pts = [lid(*((lid_prof(i / N)[0], side, lid_prof(i / N)[1])[i2] for i2 in (0,)), side, lid_prof(i / N)[1]) for i in range(N + 1)]
        # верх крышки: полоски по дуге
        for i in range(N):
            u0, w0 = lid_prof(i / N); u1, w1 = lid_prof((i + 1) / N)
            nz = math.cos((i + 0.5) / N * math.pi)   # к петле/к краю
            tone = 3 if (nz * s * math.cos(th) > -0.2) else 2
            if op > 0.6: tone = 2
            c = WOOD[tone]
            d.polygon([pp(*lid(u0, -B, w0)), pp(*lid(u1, -B, w1)), pp(*lid(u1, B, w1)), pp(*lid(u0, B, w0))], fill=c)
            line(lid(u0, -B, w0), lid(u0, B, w0), WOOD[tone - 1] if i % 2 == 0 else c)
        # торец крышки со стороны зрителя (y=+B)
        pts = [lid(*lid_prof(i / N)[:1], B, lid_prof(i / N)[1]) if False else lid(lid_prof(i / N)[0], B, lid_prof(i / N)[1]) for i in range(N + 1)] + [lid(0, B, 0)]
        d.polygon([pp(*q) for q in [lid(lid_prof(i / N)[0], B, lid_prof(i / N)[1]) for i in range(N + 1)] + [lid(2 * A, B, 0), lid(0, B, 0)]], fill=WOOD[2])
        # железные полосы поперёк крышки
        for yb in (-B + 3.0, B - 3.0):
            for i in range(N):
                u0, w0 = lid_prof(i / N); u1, w1 = lid_prof((i + 1) / N)
                d.polygon([pp(*lid(u0, yb - 1.2, w0 + 0.1)), pp(*lid(u1, yb - 1.2, w1 + 0.1)), pp(*lid(u1, yb + 1.2, w1 + 0.1)), pp(*lid(u0, yb + 1.2, w0 + 0.1))], fill=IRON[2])
            for k in (0.25, 0.5, 0.75): dot(lid(lid_prof(k)[0], yb, lid_prof(k)[1] + 0.2), IRON[3])
        # окантовка торца
        for i in range(N): line(lid(*lid_prof(i / N)[:1], B, lid_prof(i / N)[1]) if False else lid(lid_prof(i / N)[0], B, lid_prof(i / N)[1]), lid(lid_prof((i + 1) / N)[0], B, lid_prof((i + 1) / N)[1]), IRON[1])
    def draw_lid_under():   # изнанка крышки: тёмная пасть, зубы по краю, горящие глаза
        if op < 0.08: return
        d.polygon([pp(*lid(0, -B + 1, 0.3)), pp(*lid(2 * A - 0.5, -B + 1, 0.3)), pp(*lid(2 * A - 0.5, B - 1, 0.3)), pp(*lid(0, B - 1, 0.3))], fill=MOUTH[1])
        n = 7
        for k in range(n):   # верхние зубы на краю крышки
            y0 = -B + 1.5 + k * (2 * B - 3) / n; y1 = y0 + (2 * B - 3) / n; ym = (y0 + y1) / 2
            q = [pp(*lid(2 * A - 0.6, y0, 0)), pp(*lid(2 * A - 0.6, y1, 0)), pp(*lid(2 * A - 0.6 - 3.2, ym, -0.2))]
            d.polygon(q, fill=TOOTH[1]); d.point((round(q[0][0]), round(q[0][1])), fill=TOOTH[2])
        if not back:
            for ye in (-4.0, 4.0):   # глаза
                x, y = pp(*lid(2 * A - 5.5, ye, 0.2)); d.rectangle((round(x) - 1, round(y) - 1, round(x), round(y)), fill=EYE[1]); d.point((round(x) - 1, round(y) - 1), fill=EYE[0])
    def draw_body():
        # нутро (видно, когда крышка открыта)
        if op > 0.05:
            quad([(-A + 0.8, -B + 0.8, Hb), (A - 0.8, -B + 0.8, Hb), (A - 0.8, B - 0.8, Hb), (-A + 0.8, B - 0.8, Hb)], MOUTH[0])
            # язык
            cx, cy = pp(0.5 * s, 1.0, Hb + 0.3); w = 6 + 3 * op; h = 2.5 + op
            d.ellipse((cx - w, cy - h, cx + w, cy + h), fill=TONGUE[1]); d.ellipse((cx - w + 2, cy - h + 0.5, cx + w - 4, cy - 0.3), fill=TONGUE[2])
            d.line([(cx - w + 2, cy + 0.5), (cx + w - 2, cy + 0.5)], fill=TONGUE[0])
            # нижние зубы по кромке ближних сторон
            n = 7; xf = s * A - s * 0.8
            for k in range(n):
                y0 = -B + 1.5 + k * (2 * B - 3) / n; y1 = y0 + (2 * B - 3) / n
                q = [pp(xf, y0, Hb), pp(xf, y1, Hb), pp(xf, (y0 + y1) / 2, Hb + 3.0)]
                d.polygon(q, fill=TOOTH[1]); d.point((round(q[2][0]), round(q[2][1])), fill=TOOTH[2])
            for k in range(3):
                x0 = -A + 2 + k * 4.5; q = [pp(x0, B - 0.8, Hb), pp(x0 + 3, B - 0.8, Hb), pp(x0 + 1.5, B - 0.8, Hb + 2.6)]
                d.polygon(q, fill=TOOTH[0])
        # левая (к зрителю) стенка y=+B
        quad([(-A, B, 0), (A, B, 0), (A, B, Hb), (-A, B, Hb)], WOOD[2])
        for z in (3.7, 7.4): line((-A, B, z), (A, B, z), WOOD[1])
        for i, x in enumerate((-A + 2.5, 0.3, A - 2.2)): line((x, B, 0.5 + i % 2 * 3.7), (x, B, 3.2 + i % 2 * 3.7), WOOD[1])
        # ближняя торцевая стенка x=+A (у вида сзади - x=-A, но так же: ближняя к зрителю справа)
        xf = A
        quad([(xf, -B, 0), (xf, B, 0), (xf, B, Hb), (xf, -B, Hb)], WOOD[1])
        for z in (3.7, 7.4): line((xf, -B, z), (xf, B, z), WOOD[0])
        for k, y in enumerate((-B + 5, 1, B - 6)): line((xf, y, 0.5 + k % 2 * 3.7), (xf, y, 3.2 + k % 2 * 3.7), WOOD[0])
        # блик по верхней кромке тела
        line((-A, B, Hb), (A, B, Hb), WOOD[3]); line((xf, -B, Hb), (xf, B, Hb), WOOD[2])
        # железо: полосы, уголки, заклёпки
        for yb in (-B + 3.0, B - 3.0):
            quad([(xf + 0.05, yb - 1.2, 0), (xf + 0.05, yb + 1.2, 0), (xf + 0.05, yb + 1.2, Hb), (xf + 0.05, yb - 1.2, Hb)], IRON[1])
            for z in (2.0, 5.5, 9.0): dot((xf + 0.1, yb, z), IRON[3])
        for (x0, x1, y0, y1) in ((A - 1.5, A, B, B), (-A, -A + 1.5, B, B)):
            quad([(x0, y0 + 0.05, 0), (x1, y1 + 0.05, 0), (x1, y1 + 0.05, Hb), (x0, y0 + 0.05, Hb)], IRON[2])
        quad([(A, B - 1.5, 0), (A, B, 0), (A, B, Hb), (A, B - 1.5, Hb)], IRON[0])
        line((-A, B, 0), (A, B, 0), WOOD[0]); line((xf, -B, 0), (xf, B, 0), WOOD[0])
        # замок на ближнем торце, только у вида спереди и пока закрыт
        if not back and op < 0.08:
            cx, cy = pp(xf + 0.1, 0, Hb - 2.0)
            d.rectangle((round(cx) - 2, round(cy) - 3, round(cx) + 2, round(cy) + 2), fill=GOLD[1]); d.rectangle((round(cx) - 2, round(cy) - 3, round(cx) + 2, round(cy) - 3), fill=GOLD[3])
            d.point((round(cx), round(cy)), fill=OUT); d.point((round(cx), round(cy) + 1), fill=OUT); d.point((round(cx) + 2, round(cy) + 2), fill=GOLD[0])
    # порядок: у вида спереди крышка дальше (за пастью), у вида сзади - ближе к зрителю
    if not back:
        if op > 0.08: draw_lid(); draw_lid_under()
        draw_body()
        if op <= 0.08: draw_lid()
    else:
        draw_body(); draw_lid()
    # тень на земле
    a = np.array(im)
    sh = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.polygon([P(-A - 1, -B - 1, 0), P(A + 2, -B - 1, 0), P(A + 2, B + 2, 0), P(-A - 1, B + 2, 0)], fill=(0, 0, 0, 70))
    s_ = np.array(sh); m = a[..., 3] > 0
    s_[m] = a[m]
    # контур
    al = s_[..., 3] > 100; sol = a[..., 3] > 0
    from scipy import ndimage
    ring = ndimage.binary_dilation(sol) & ~sol
    s_[ring] = (*OUT, 255)
    return Image.fromarray(s_)
def mimic_frame(f, back):
    if f < 4: return mimic_iso(0.0, 0.0, back)
    if f < 10:
        t = (f - 4) / 6; return mimic_iso(0.3 + 0.25 * abs(math.sin(t * math.tau)), abs(math.sin(t * math.tau)) * 4, back)
    return mimic_iso([0.55, 1.0, 1.0, 0.15, 0.35][f - 10], [0, 2, 3, 0.5, 0][f - 10], back)
if __name__ == '__main__':
    import sys
    sh = Image.new('RGBA', (CELL * 15, CELL * 4), (0, 0, 0, 0))
    for r, (bk, mir) in enumerate(((False, False), (False, True), (True, True), (True, False))):
        for f in range(15):
            im = mimic_frame(f, bk)
            if mir: im = im.transpose(Image.FLIP_LEFT_RIGHT)
            sh.paste(im, (f * CELL, r * CELL), im)
    sh.save(sys.argv[1])
    c = Image.new('RGBA', sh.size, (70, 84, 64, 255)); c.paste(sh, (0, 0), sh); c.crop((0, 0, CELL * 15, CELL * 4)).resize((CELL * 15 * 2, CELL * 8), Image.NEAREST).save(sys.argv[2])
