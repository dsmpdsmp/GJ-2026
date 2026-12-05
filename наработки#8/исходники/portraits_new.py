# -*- coding: utf-8 -*-
"""Портреты v2: те же 3D-модели персонажей, что в игре, но отрисованные крупнее (192x192 вместо 74/76).
Кадрирование то же, что у старых p_*.png (голова и плечи), просто в 2.5 раза больше пикселей.
Игру не трогает:  python portraits_new.py [папка] [имена...]"""
from lore3 import *
import lore, lore3
import engine as E_
# глаза в движке — пиксельные штампы фиксированного размера; для крупного портрета увеличиваем их в 2 раза
E_.EYES={k:(v[0],[''.join(c*2 for c in r) for r in v[1] for _ in (0,1)]) for k,v in E_.EYES.items()}
K=5.6/2.2   # во сколько раз крупнее старых портретов
N=192
def render(k):
    if k in lore3.HEADS3:f=lore3.HEADS3[k];yaw='SE'
    else:f=lore.HEADS[k];yaw='SW' if k in('ranger','paladin') else 'SE'
    W=int(240*K);oy=int(200*K);o=sprite(f(pose()),W,W,W//2,oy,5.6,3,YAW[yaw]);return o,W
def portrait(a):
    k,D=a;o,W=render(k)
    if k in lore3.HEADS3:   # как portrait3: по макушке
        ys,xs=np.where(o[...,3]>0);x=int(np.median(xs[ys<ys.min()+int(30*K)]))+int(4*K);y0=max(ys.min()-int(4*K),0)
        y0-=int((N-74*K)/2)
    else:                   # как lore.portrait: фиксированная рамка
        x=W//2;y0=int((72 if k in('mage','augur','king','boss','ranger','cleric') else 84)*K)-int((N-76*K)/2)
    c=Image.fromarray(o).crop((x-N//2,y0,x+N//2,y0+N));b=Image.new('RGBA',c.size,(24,19,34,255));b.paste(c,(0,0),c)
    b.save(os.path.join(D,'p_'+k+'_hd.png'));return k
ALL=['arion','barbarian','boy','cleric','clerk','dwarf','fighter','gravano','guard','mage','necro','paladin','ranger','rogue']
if __name__=='__main__':
    from multiprocessing import Pool
    D=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','портреты_v2');os.makedirs(D,exist_ok=True)
    only=sys.argv[2:] or ALL
    with Pool(min(8,os.cpu_count())) as p:print(p.map(portrait,[(k,D) for k in only],1))
