# Перерисовать все иконки: python3 render.py <папка_вывода>
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arts2
from eng2 import r_game
out = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(out, exist_ok=True)
for f in arts2.A: r_game(f()).save(os.path.join(out, f.__name__ + '.png'))
