# -*- coding: utf-8 -*-
"""Портреты 64x64: те же модели, рендер сразу в 64 px (плоская пиксельная заливка, контур).
Игру не трогает:  python portraits64.py [папка]"""
from lore3 import *
import lore, lore3, cult_new
N=64;K=N/74;SC=2.2*K
def portrait(a):
    k,D=a
    if k in('cultist','cultmage'):
        o=None;cult_new.portrait((k,D,N,SC));os.replace(os.path.join(D,'p_'+k+'.png'),os.path.join(D,'p_'+k+'_64.png'));return k
    if k in lore3.HEADS3:f=lore3.HEADS3[k];yaw='SE'
    else:f=lore.HEADS[k];yaw='SW' if k in('ranger','paladin') else 'SE'
    W=int(240*K)+2;oy=int(200*K);o=sprite(f(pose()),W,W,W//2,oy,SC,3,YAW[yaw])
    if k in lore3.HEADS3:
        ys,xs=np.where(o[...,3]>0);x=int(np.median(xs[ys<ys.min()+int(30*K)]))+int(round(4*K));y0=max(ys.min()-int(round(4*K)),0)
    else:
        x=W//2;y0=int(round((72 if k in('mage','augur','king','boss','ranger','cleric') else 84)*K))+int(round(K))
    c=Image.fromarray(o).crop((x-N//2,y0,x+N//2,y0+N));b=Image.new('RGBA',c.size,(24,19,34,255));b.paste(c,(0,0),c)
    b.save(os.path.join(D,'p_'+k+'_64.png'));return k
ALL=['arion','barbarian','boy','cleric','clerk','cultist','cultmage','dwarf','fighter','gravano','guard','mage','necro','paladin','ranger','rogue']
if __name__=='__main__':
    from multiprocessing import Pool
    D=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','портреты_64');os.makedirs(D,exist_ok=True)
    with Pool(4) as p:print(p.map(portrait,[(k,D) for k in (sys.argv[2:] or ALL)],1))
