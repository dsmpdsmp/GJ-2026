# Повозка для экрана дороги: крытый фургон с возницей и лошадь, 8 кадров шага (колёса крутятся, ноги шагают).
# Пиксель-арт рисуется кодом, без чужих картинок. Запуск: python road_cart.py <папка assets игры>
import sys, math
import numpy as np
from PIL import Image, ImageDraw

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
W, H, N = 136, 60, 8
GROUND = 56

C = {
    "ink": (34, 22, 24), "wood": (122, 78, 46), "wood_l": (156, 104, 60), "wood_d": (84, 52, 34), "iron": (70, 66, 72),
    "can": (226, 212, 176), "can_l": (242, 232, 204), "can_d": (184, 164, 128), "can_rib": (160, 138, 104), "hole": (52, 36, 34),
    "horse": (132, 84, 52), "horse_l": (164, 110, 70), "horse_d": (96, 58, 38), "mane": (50, 32, 28), "hoof": (40, 30, 30),
    "strap": (70, 40, 30), "brass": (214, 170, 80), "cloak": (68, 84, 70), "cloak_d": (46, 58, 50), "face": (226, 180, 140),
    "hat": (88, 62, 44),
}


def wheel(d, cx, cy, r, ang):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C["wood_d"])
    d.ellipse([cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2], fill=None, outline=None)
    for k in range(6):   # спицы: шесть, поворот кратен 60 градусам на цикл - петля без скачка
        a = ang + k * math.pi / 3
        d.line([cx, cy, cx + math.cos(a) * (r - 1.5), cy + math.sin(a) * (r - 1.5)], fill=C["wood_l"], width=1)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=C["iron"], width=2)   # железный обод
    d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=C["iron"])


def frame(i):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    ph = i / N * 2 * math.pi
    bob = round(math.sin(ph * 2) * 0.6)   # повозку слегка потряхивает
    # --- фургон
    by = 34 + bob
    # тент: дуги и полотно
    d.rounded_rectangle([12, by - 22, 70, by + 2], radius=9, fill=C["can"])
    d.rectangle([12, by - 6, 70, by + 2], fill=C["can"])
    d.rounded_rectangle([14, by - 21, 68, by - 15], radius=5, fill=C["can_l"])   # блик сверху
    d.rectangle([12, by - 4, 70, by], fill=C["can_d"])                           # тень у низа
    for x in (24, 36, 48, 60):   # рёбра каркаса под полотном
        d.line([x, by - 20, x, by], fill=C["can_rib"])
    d.ellipse([64, by - 17, 72, by - 1], fill=C["hole"])   # проём спереди
    # кузов из досок
    d.rectangle([8, by, 74, by + 10], fill=C["wood"])
    d.line([8, by + 3, 74, by + 3], fill=C["wood_d"]); d.line([8, by + 7, 74, by + 7], fill=C["wood_d"])
    d.line([8, by, 74, by], fill=C["wood_l"])
    for x in (8, 40, 74): d.line([x, by, x, by + 10], fill=C["iron"])
    for x in (20, 30, 52, 62): d.point((x, by + 5), fill=C["wood_d"])
    # возница на облучке: плащ, шляпа, вожжи
    d.rectangle([70, by - 2, 80, by + 1], fill=C["wood_d"])
    d.polygon([(71, by - 1), (79, by - 1), (78, by - 12), (72, by - 12)], fill=C["cloak"])
    d.line([72, by - 11, 72, by - 1], fill=C["cloak_d"])
    d.rectangle([73, by - 16, 77, by - 12], fill=C["face"])
    d.rectangle([71, by - 18, 79, by - 16], fill=C["hat"]); d.rectangle([73, by - 20, 77, by - 18], fill=C["hat"])
    d.line([79, by - 8, 82, by - 7], fill=C["cloak"])   # руки с вожжами
    # фонарь на крюке над облучком: ночью он светится (свет добавляет игра)
    d.line([68, by - 22, 68, by - 19], fill=C["iron"])
    d.rectangle([66, by - 19, 70, by - 14], fill=C["iron"]); d.rectangle([67, by - 18, 69, by - 15], fill=C["brass"])
    # оглобли
    d.line([74, by + 4, 96, 34 + bob], fill=C["wood_d"], width=1)
    # колёса: заднее больше
    wheel(d, 22, GROUND - 9, 9, ph / 6)
    wheel(d, 60, GROUND - 8, 8, ph / 6 * 9 / 8)
    # --- лошадь
    hb = round(math.sin(ph * 2 + 1.0) * 0.8)   # лошадь качается в такт шагу
    hx, hy = 90, 30 + hb
    # ноги: дальняя пара темнее, шаг рысью - диагонали вместе
    legs = [(hx + 4, 0.0, True), (hx + 22, math.pi, True), (hx + 7, math.pi, False), (hx + 25, 0.0, False)]
    for lx, off, far in legs:
        s = math.sin(ph + off); lift = max(0.0, math.cos(ph + off)) * 2.5
        fx = lx + s * 3.0; fy = GROUND - 1 - lift
        col = C["horse_d"] if far else C["horse"]
        d.line([lx, hy + 8, (lx + fx) / 2 + 0.5, (hy + 8 + fy) / 2], fill=col, width=2)
        d.line([(lx + fx) / 2 + 0.5, (hy + 8 + fy) / 2, fx, fy - 1], fill=col, width=2)
        d.rectangle([fx - 1, fy - 1, fx + 1, fy], fill=C["hoof"])
    # туловище
    d.ellipse([hx - 1, hy - 3, hx + 31, hy + 12], fill=C["horse"])
    d.ellipse([hx + 3, hy - 1, hx + 26, hy + 3], fill=C["horse_l"])
    d.line([hx + 4, hy + 10, hx + 26, hy + 10], fill=C["horse_d"])
    # шея и голова
    d.polygon([(hx + 22, hy + 3), (hx + 29, hy - 12), (hx + 34, hy - 10), (hx + 31, hy + 4)], fill=C["horse"])
    d.polygon([(hx + 28, hy - 13), (hx + 36, hy - 14), (hx + 40, hy - 6), (hx + 37, hy - 4), (hx + 31, hy - 7)], fill=C["horse"])
    d.line([hx + 31, hy - 12, hx + 38, hy - 8], fill=C["horse_l"])
    d.point((hx + 34, hy - 11), fill=C["ink"])                                 # глаз
    d.polygon([(hx + 29, hy - 13), (hx + 30, hy - 17), (hx + 32, hy - 13)], fill=C["horse_d"])   # ухо
    # грива и хвост
    d.line([hx + 28, hy - 13, hx + 22, hy + 1], fill=C["mane"], width=2)
    sw = math.sin(ph * 2) * 1.5
    d.line([hx + 1, hy + 1, hx - 3, hy + 6 + sw], fill=C["mane"], width=2); d.line([hx - 3, hy + 6 + sw, hx - 3, hy + 12 + sw], fill=C["mane"], width=1)
    # упряжь: хомут с латунью, ремень
    d.line([hx + 24, hy - 2, hx + 27, hy + 5], fill=C["strap"], width=2)
    d.point((hx + 25, hy), fill=C["brass"])
    d.line([hx + 6, hy + 1, hx + 6, hy + 9], fill=C["strap"])
    d.line([hx + 36, hy - 9, hx + 39, hy - 7], fill=C["strap"])   # уздечка
    d.line([82, by - 7, hx + 36, hy - 8], fill=C["strap"])          # вожжи
    return img


def outline(img):   # тёмный контур в 1 пиксель вокруг всего, как у спрайтов героев
    a = np.array(img); al = a[:, :, 3] > 0
    m = np.zeros_like(al)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        m |= np.roll(np.roll(al, dy, 0), dx, 1)
    edge = m & ~al
    a[edge] = (*C["ink"], 255)
    return Image.fromarray(a)


sheet = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
for i in range(N): sheet.paste(outline(frame(i)), (i * W, 0))
sheet.save(f"{OUT}/road_cart.png")
print("ok")
