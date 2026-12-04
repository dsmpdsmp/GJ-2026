# Шаг по луже крови: синтез с нуля (без записей). python gen_blood.py <папка assets>
# Без пузырей и «бульканья»: глухой влажный шлепок подошвы, короткое вязкое чавканье и мокрый отрыв - всё шумом с широкими фильтрами, без звенящих резонансов.
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_steps import SR, save, bp, lp, fit
def smooth_env(r, N, rate, depth):   # плотная мелкая «влажная» неровность громкости (не отдельные пузырьки)
    e = lp(r.standard_normal(N), rate); e = e / (np.abs(e).max() + 1e-9); return 1 + depth * e
def blood(seed):
    r = np.random.default_rng(seed); t = np.arange(int(SR * .26)) / SR; N = len(t)
    slap = bp(r.standard_normal(N), 350, 2600) * np.minimum(1, t / .002) * np.exp(-t * 90)          # мокрый шлепок
    thud = lp(r.standard_normal(N), 180, 3) * np.minimum(1, t / .004) * np.exp(-t * 40) * 3.0        # глухой удар
    d = int(r.uniform(.03, .045) * SR); tt = np.arange(N - d) / SR                                    # вязкое чавканье чуть позже
    squish = np.zeros(N); squish[d:] = bp(r.standard_normal(N - d), 250, 1100) * np.minimum(1, tt / .015) * np.exp(-tt * 28) * smooth_env(r, N - d, 90, .5)
    d2 = int(r.uniform(.11, .14) * SR); t2 = np.arange(N - d2) / SR                                   # отрыв подошвы: мягкий, тише
    peel = np.zeros(N); peel[d2:] = bp(r.standard_normal(N - d2), 700, 2200) * np.minimum(1, t2 / .01) * np.exp(-t2 * 45) * .35
    y = lp(slap * .8 + thud + squish * 1.1 + peel, 3200)                                             # срезать верх: густо, не шипит
    return fit(y, .088)
if __name__ == '__main__':
    for k in range(3): save('%s/step_blood%d.wav' % (sys.argv[1], k + 1), blood(400 + k))
