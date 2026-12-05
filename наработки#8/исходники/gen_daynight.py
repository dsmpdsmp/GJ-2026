# Звуки смены дня и ночи: вой волков, сверчки, сова, птицы днём, колокол утром и вечером.
# Синтез на numpy, без чужих записей. Запуск: python gen_daynight.py <папка assets игры>
import sys, wave
import numpy as np

SR = 22050
rng = np.random.default_rng(7)
OUT = sys.argv[1] if len(sys.argv) > 1 else "."


def save(name, x, peak=0.8):
    x = x / (np.abs(x).max() + 1e-9) * peak
    with wave.open(f"{OUT}/{name}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def t_(sec): return np.arange(int(sec * SR)) / SR


def lowpass(x, cut):
    a = np.exp(-2 * np.pi * cut / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y


def reverb(x, sec, wet):   # хвост из затухающего шума: звук "издалека", над лесом
    n = int(sec * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5))
    ir = lowpass(ir, 2500); ir /= np.abs(ir).sum() / 6
    y = np.convolve(np.concatenate([x, np.zeros(n)]), ir)[: len(x) + n]
    return np.concatenate([x, np.zeros(n)]) * (1 - wet) + y * wet


def interp(keys, n):   # кривая по ключам [(доля, значение)]
    k = np.array(keys); return np.interp(np.linspace(0, 1, n), k[:, 0], k[:, 1])


def howl(f_keys, dur, seed):
    r = np.random.default_rng(seed); t = t_(dur); n = len(t)
    f = interp(f_keys, n) * (1 + 0.012 * np.sin(2 * np.pi * 5.2 * t) * interp([(0, 0), (0.3, 1), (1, 1.4)], n))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph) + 0.05 * np.sin(4 * ph)
    breath = lowpass(r.standard_normal(n), 900) * 0.25
    env = interp([(0, 0), (0.08, 0.7), (0.25, 1), (0.8, 0.85), (1, 0)], n)
    return lowpass((x + breath) * env, 1600)


def wolves():
    a = howl([(0, 300), (0.15, 430), (0.35, 520), (0.7, 500), (0.9, 420), (1, 330)], 3.2, 1)
    b = howl([(0, 340), (0.2, 480), (0.5, 560), (0.85, 520), (1, 400)], 2.8, 2)
    c = howl([(0, 280), (0.3, 400), (0.6, 470), (1, 300)], 3.6, 3)
    one = reverb(a, 2.5, 0.55)
    pack = np.zeros(int(7 * SR))
    for x, at, g in ((a, 0.0, 1.0), (b, 1.6, 0.7), (c, 2.4, 0.55)):
        i = int(at * SR); pack[i:i + len(x)] += x * g
    save("dn_wolf1", one, 0.7)
    save("dn_wolf2", reverb(pack, 2.5, 0.55), 0.7)


def crickets():   # петля 6 с: несколько сверчков со своим ритмом
    t = t_(6.0); x = np.zeros_like(t)
    for f, rate, ph, g in ((4300, 2.1, 0.0, 1.0), (4700, 1.7, 0.4, 0.7), (3900, 2.6, 0.2, 0.5), (5100, 1.3, 0.7, 0.4)):
        rate = round(rate * 6) / 6   # чтобы петля сходилась
        gate = ((t * rate + ph) % 1.0) < 0.22
        trill = (np.sin(2 * np.pi * 28 * t) > 0)
        x += np.sin(2 * np.pi * f * t) * gate * trill * g
    save("dn_crickets", lowpass(x, 6000), 0.5)


def owl():
    out = []
    for dur, f, gap in ((0.32, 390, 0.18), (0.55, 370, 0.0)):
        t = t_(dur); env = np.sin(np.pi * t / dur) ** 1.5
        x = np.sin(2 * np.pi * (f - 25 * t / dur) * t) + 0.15 * np.sin(4 * np.pi * f * t)
        out += [x * env, np.zeros(int(gap * SR))]
    save("dn_owl", reverb(np.concatenate(out), 1.5, 0.4), 0.5)


def birds():   # петля 8 с: короткие трели и посвисты
    n = int(8 * SR); x = np.zeros(n)
    for _ in range(26):
        at = rng.uniform(0, 7.6); kind = rng.integers(3)
        dur = rng.uniform(0.05, 0.14) if kind else rng.uniform(0.2, 0.35)
        t = t_(dur); f0 = rng.uniform(2600, 4800)
        if kind == 0: f = f0 + 900 * np.sin(2 * np.pi * 18 * t)          # трель
        elif kind == 1: f = f0 + 1500 * (t / dur)                         # посвист вверх
        else: f = f0 + 1200 - 1600 * (t / dur)                            # вниз
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur) ** 2
        i = int(at * SR); x[i:i + len(s)] += s[: n - i] * rng.uniform(0.3, 1.0)
    save("dn_birds", x, 0.45)


def bell():   # колокол: негармоничные обертоны с долгим затуханием, три удара
    t = t_(4.0); one = np.zeros_like(t)
    for m, g, d in ((0.5, 0.5, 3.5), (1.0, 1.0, 2.5), (1.19, 0.6, 2.0), (1.5, 0.45, 1.6), (2.0, 0.35, 1.2), (2.74, 0.2, 0.8), (3.76, 0.12, 0.5)):
        one += np.sin(2 * np.pi * 196 * m * t) * g * np.exp(-t / d)
    one *= np.minimum(1, t / 0.004)
    x = np.zeros(int(7.0 * SR))
    for k in range(3): i = int(k * 1.6 * SR); x[i:i + len(one)] += one[: len(x) - i]
    save("dn_bell", reverb(x, 1.5, 0.3), 0.6)


def cart():   # петля 4 с: цокот копыт (шаг лошади, 4 удара) и скрип колёс по дороге
    n = int(4 * SR); x = np.zeros(n); t = t_(4.0)
    for k in range(16):   # 4 шага в секунду, у каждого копыта своя сила
        at = k * 0.25 + (0.03 if k % 2 else 0.0); d = t_(0.07)
        hit = rng.standard_normal(len(d)) * np.exp(-d / 0.012) + np.sin(2 * np.pi * (900 - 2500 * d) * d) * np.exp(-d / 0.02)
        i = int(at * SR); x[i:i + len(hit)] += lowpass(hit, 2200)[: n - i] * (1.0 if k % 4 in (0, 2) else 0.7)
    rumble = lowpass(rng.standard_normal(n), 180) * 6.0 * (1 + 0.3 * np.sin(2 * np.pi * 1.0 * t))
    creak = np.sin(2 * np.pi * (520 + 40 * np.sin(2 * np.pi * 0.5 * t)) * t) * np.clip(np.sin(2 * np.pi * 0.5 * t), 0, 1) ** 8 * 0.18
    save("dn_cart", x + rumble + creak, 0.5)


wolves(); crickets(); owl(); birds(); bell(); cart()
print("ok")
