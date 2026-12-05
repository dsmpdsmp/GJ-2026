# Минималистичные варианты повозки для экрана дороги (тот же формат, что road_cart.py: 8 кадров 136x60, фонарь в той же точке).
#   road_cart_a.png - плоский: чистые цвета без контура и теней
#   road_cart_b.png - двухцветный силуэт: тёмный силуэт, светлый только тент, латунный фонарь
#   road_cart_c.png - крупный пиксель: рисуется вдвое мельче и увеличивается, минимум деталей
# Запуск: python road_cart_min.py <папка assets игры>
import sys, math
from PIL import Image, ImageDraw

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
W, H, N = 136, 60, 8


def draw(d, s, ph, col, scale=1.0):
    """Общая геометрия; s - множитель координат (0.5 для крупного пикселя)."""
    def P(x, y): return (x * s, y * s)
    def R(x0, y0, x1, y1): return [x0 * s, y0 * s, x1 * s - (1 if s < 1 else 0), y1 * s - (1 if s < 1 else 0)]
    G = 56
    bob = round(math.sin(ph * 2) * 0.6) if s == 1 else 0
    by = 34 + bob
    # тент
    d.rounded_rectangle(R(12, by - 22, 71, by + 1), radius=int(10 * s), fill=col["can"])
    if col.get("rib"):
        for x in (30, 50): d.line([*P(x, by - 21), *P(x, by)], fill=col["rib"])
    # кузов
    d.rectangle(R(8, by, 75, by + 10), fill=col["body"])
    # возница
    d.rectangle(R(71, by - 12, 79, by), fill=col["man"])
    d.rectangle(R(72, by - 18, 78, by - 12), fill=col.get("head", col["man"]))
    # фонарь
    d.rectangle(R(66, by - 19, 71, by - 13), fill=col["lamp"])
    # оглобля и вожжи
    d.line([*P(75, by + 4), *P(96, 34)], fill=col["body"], width=max(1, int(2 * s)))
    # колёса
    for cx, r in ((22, 9), (60, 8)):
        cy = G - r
        d.ellipse(R(cx - r, cy - r, cx + r + 1, cy + r + 1), fill=col["wheel"])
        d.ellipse(R(cx - r + 3, cy - r + 3, cx + r - 2, cy + r - 2), fill=col.get("hub_bg", col["wheel"]))
        if col.get("spoke"):
            a = ph / 6 * (9 / r) * 4
            for k in range(2):
                b = a + k * math.pi / 2
                d.line([*P(cx + math.cos(b) * (r - 3), cy + math.sin(b) * (r - 3)), *P(cx - math.cos(b) * (r - 3), cy - math.sin(b) * (r - 3))], fill=col["spoke"], width=1)
    # лошадь
    hb = round(math.sin(ph * 2 + 1.0) * 0.8) if s == 1 else 0
    hx, hy = 90, 30 + hb
    for lx, off in ((hx + 4, 0.0), (hx + 22, math.pi), (hx + 8, math.pi), (hx + 26, 0.0)):
        sw = math.sin(ph + off) * 3.0; lift = max(0.0, math.cos(ph + off)) * 2.0
        d.line([*P(lx, hy + 8), *P(lx + sw, G - 1 - lift)], fill=col["horse"], width=max(1, int(3 * s)))
    d.rounded_rectangle(R(hx, hy - 2, hx + 31, hy + 11), radius=int(6 * s), fill=col["horse"])
    d.polygon([P(hx + 22, hy + 2), P(hx + 29, hy - 13), P(hx + 35, hy - 11), P(hx + 31, hy + 3)], fill=col["horse"])
    d.polygon([P(hx + 28, hy - 14), P(hx + 37, hy - 14), P(hx + 41, hy - 6), P(hx + 36, hy - 4), P(hx + 30, hy - 7)], fill=col["horse"])
    d.polygon([P(hx + 29, hy - 13), P(hx + 30, hy - 17), P(hx + 32, hy - 13)], fill=col["horse"])
    sw = math.sin(ph * 2) * 1.5 if s == 1 else 0
    d.line([*P(hx + 1, hy + 1), *P(hx - 3, hy + 9 + sw)], fill=col.get("mane", col["horse"]), width=max(1, int(2 * s)))
    if col.get("mane"): d.line([*P(hx + 28, hy - 13), *P(hx + 23, hy)], fill=col["mane"], width=max(1, int(2 * s)))


STYLES = {
    "a": {"can": (232, 220, 190), "rib": (206, 190, 156), "body": (128, 86, 54), "man": (78, 96, 80), "head": (226, 186, 146), "lamp": (220, 176, 86),
          "wheel": (92, 60, 40), "hub_bg": (0, 0, 0, 0), "spoke": (92, 60, 40), "horse": (146, 96, 60), "mane": (70, 44, 34)},
    "b": {"can": (214, 198, 162), "body": (40, 28, 30), "man": (40, 28, 30), "lamp": (226, 180, 80), "wheel": (40, 28, 30), "hub_bg": (0, 0, 0, 0),
          "spoke": (40, 28, 30), "horse": (40, 28, 30)},
    "c": {"can": (230, 216, 182), "body": (120, 80, 50), "man": (70, 88, 74), "head": (220, 180, 140), "lamp": (222, 178, 84),
          "wheel": (84, 56, 38), "horse": (140, 92, 58), "mane": (70, 44, 34)},
}

for key, col in STYLES.items():
    sheet = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
    for i in range(N):
        ph = i / N * 2 * math.pi
        if key == "c":   # крупный пиксель: рисуем в половинном размере и увеличиваем вдвое
            small = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0))
            draw(ImageDraw.Draw(small), 0.5, ph, col)
            img = small.resize((W, H), Image.NEAREST)
            if i % 2: img = img.transform(img.size, Image.AFFINE, (1, 0, 0, 0, 1, 1))   # повозку потряхивает на 1 пиксель
        else:
            img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw(ImageDraw.Draw(img), 1.0, ph, col)
        sheet.paste(img, (i * W, 0))
    sheet.save(f"{OUT}/road_cart_{key}.png")
print("ok")
