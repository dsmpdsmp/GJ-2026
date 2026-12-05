# Функции синтеза шагов (save, bp, lp, fit, stone, wood). Итоговые step_concrete и step_parquet в игре - этот синтез, смешанный со старыми записями.
import sys, wave, numpy as np
from scipy import signal
SR = 22050
def save(p, y):
    w = wave.open(p, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def bp(x, lo, hi, o=2): b, a = signal.butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band'); return signal.lfilter(b, a, x)
def lp(x, f, o=2): b, a = signal.butter(o, f / (SR / 2)); return signal.lfilter(b, a, x)
def fit(y, rms, peak=.9):
    y = y / np.sqrt((y ** 2).mean()) * rms
    if np.abs(y).max() > peak: y *= peak / np.abs(y).max()
    y[:20] *= np.linspace(0, 1, 20); y[-150:] *= np.linspace(1, 0, 150); return y
def stone(seed):   # брусчатка: сухой щелчок каблука о камень, скребок, короткий глухой удар, без звона
    r = np.random.default_rng(seed); t = np.arange(int(SR * .16)) / SR
    click = bp(r.standard_normal(len(t)), 2200, 6500) * np.exp(-t * 260)
    scuff = bp(r.standard_normal(len(t)), 900, 3200) * np.exp(-t * 55) * (0.6 + 0.4 * np.sin(2 * np.pi * r.uniform(30, 60) * t))
    thump = np.sin(2 * np.pi * r.uniform(110, 140) * t) * np.exp(-t * 60)
    grit = np.zeros(len(t))
    for k in range(10): p = int(r.uniform(.003, .05) * SR); grit[p] += r.uniform(-1, 1)
    grit = bp(grit, 3000, 8000)
    d = int(r.uniform(.006, .012) * SR); y = click * .9 + thump * .45; y[d:] += scuff[:-d] * .55; y += grit * .5
    return fit(y, .085)
def wood():   # паркет: деревянный «ток» - затухающие резонансы доски, лёгкий щелчок и гулкое дно
    r = np.random.default_rng(11); t = np.arange(int(SR * .22)) / SR; y = np.zeros(len(t))
    for f, a, d in ((185, .8, 30), (310, .6, 38), (520, .45, 55), (880, .25, 80), (1350, .12, 120)):
        y += a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t * d)
    y += bp(r.standard_normal(len(t)), 1200, 3500) * np.exp(-t * 300) * .5       # касание каблука
    y += lp(r.standard_normal(len(t)), 250) * np.exp(-t * 25) * 1.4               # гул пустоты под полом
    return fit(y, .09)
if __name__ == '__main__':
    G = sys.argv[1]
    for k in range(4): save('%s/step_concrete%d.wav' % (G, k + 1), stone(100 + k))
    save('%s/step_parquet.wav' % G, wood())
