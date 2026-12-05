# Находит окна домов на картинке площади (для света в окнах ночью): python windows.py <папка assets> <куда json>
# находит окна домов на картинке площади: стёкла (тёмно-синие) и уже горящие (жёлтые)
import sys, json, numpy as np
from PIL import Image, ImageDraw
from collections import deque
A = sys.argv[1]; out = sys.argv[2]
im = Image.open(A + "/square.png").convert("RGB"); W = im.width; H = im.height // 6
a = np.array(im)[:H].astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
glass = (b - r > 30) & (r < 90) & (g < 130) & (b < 170) & (b > 40)
lit = (r > 225) & (g > 160) & (g < 205) & (b < 80)
m = glass | lit
# склеиваем стёкла одного окна через рамку в 1-2 пикселя
mm = m.copy()
for dy in (-2, -1, 0, 1, 2):
    for dx in (-2, -1, 0, 1, 2):
        mm |= np.roll(np.roll(m, dy, 0), dx, 1)
seen = np.zeros_like(mm); wins = []
for y0 in range(H):
    xs = np.nonzero(mm[y0] & ~seen[y0])[0]
    for x0 in xs:
        if seen[y0, x0]: continue
        q = deque([(y0, x0)]); seen[y0, x0] = True; pts = []
        while q:
            y, x = q.popleft(); pts.append((y, x))
            for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                if 0 <= ny < H and 0 <= nx < W and mm[ny, nx] and not seen[ny, nx]: seen[ny, nx] = True; q.append((ny, nx))
        ys = [p[0] for p in pts]; xs2 = [p[1] for p in pts]
        x1, x2, y1, y2 = min(xs2) + 2, max(xs2) - 2, min(ys) + 2, max(ys) - 2
        w, h = x2 - x1 + 1, y2 - y1 + 1
        core = m[y1:y2+1, x1:x2+1].sum()
        if 2 <= w <= 12 and 3 <= h <= 16 and core >= 5 and core >= 0.35 * w * h:
            wins.append([int(x1), int(y1), int(w), int(h), int(lit[y1:y2+1, x1:x2+1].sum() > core * 0.5)])
# флажки гирлянд и прочее над мостовой - не окна: середина окна не должна приходиться на проходимую клетку
R = json.load(open(A + "/rooms.json", encoding="utf-8"))["square"]
wk = np.array(Image.open(A + "/square_walk.png").convert("L"))
def walkable(x, y):
    a_ = (x - R["ox"]) / 0.70711; c_ = (y - R["oy"]) / 0.35355
    wx, wy = int((a_ + c_) / 2 / 3), int((c_ - a_) / 2 / 3)
    return 0 <= wx < wk.shape[1] and 0 <= wy < wk.shape[0] and wk[wy, wx] > 127
wins = [w for w in wins if not walkable(w[0] + w[2] / 2, w[1] + w[3] / 2 + 6)]
print(len(wins), "windows, lit by day:", sum(w[4] for w in wins))
json.dump([w[:4] for w in wins], open(out, "w"))
v = Image.fromarray((np.array(im)[:H] * 0.3).astype(np.uint8)); d = ImageDraw.Draw(v)
for x, y, w, h, l in wins: d.rectangle((x, y, x + w - 1, y + h - 1), fill=(255, 190, 80) if l else (255, 230, 120))
v.save(out.replace(".json", "_check.png"))
