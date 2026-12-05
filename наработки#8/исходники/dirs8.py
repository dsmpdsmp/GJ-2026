# -*- coding: utf-8 -*-
"""8 направлений движения: к листам 15x4 (SE SW NW NE) дописываются строки 4..7 = S W N E (экранные: вниз, влево, вверх, вправо).
Старые строки не трогаются. Листы ползания crawl_<герой> (6x4) тоже.
запуск: python dirs8.py check            - сверить модели с листами в игре (первый кадр SE)
        python dirs8.py [ключи...]        - дописать строки (без ключей - все подходящие)"""
import sys,os,math
import numpy as np
from lore4 import *
import lore2,lore4
from PIL import Image
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
YAW8=dict(SE=YAW['SE'],SW=YAW['SW'],NW=YAW['NW'],NE=YAW['NE'],S=math.pi/4,W=3*math.pi/4,N=-3*math.pi/4,E=-math.pi/4)
NEWD=('S','W','N','E')
SKIP={'cultist','cultpriest'}   # листы нарисованы вручную (import_sheets.py), моделей под них нет
def rows(k,dirs):
    if k.startswith('crawl_'):
        h=k[6:];n,cell=6,72;im=Image.new('RGBA',(cell*n,cell*len(dirs)))
        for j,d in enumerate(dirs):
            for i in range(n):im.paste(Image.fromarray(sprite(lore4.crawler(h,i,n),cell,cell,36,58,CS,3,YAW8[d],tilt=.1 if d[0]=='N' else -.16)),(i*cell,j*cell))
        return im
    f,kind=lore2.SM[k];sc=lore2.BIG.get(k,CS);n=112 if k in lore2.BIG else 72;ox,oy=(56,88) if k in lore2.BIG else (36,58);fr=frames(kind)
    im=Image.new('RGBA',(n*len(fr),n*len(dirs)))
    for j,d in enumerate(dirs):
        for i,(nm,p) in enumerate(fr):im.paste(Image.fromarray(sprite(f(p),n,n,ox,oy,sc,3,YAW8[d],tilt=.1 if d[0]=='N' else -.16)),(i*n,j*n))
    return im
def keys():
    o=[]
    for k in sorted(set(lore2.SM)|{'crawl_'+h for h in lore4.CRAWLERS}):
        fn=os.path.join(G,k+'.png')
        if k in SKIP or not os.path.exists(fn):continue
        w,h=Image.open(fn).size;o.append(k)
    return o
def check(k):
    a=np.array(Image.open(os.path.join(G,k+'.png')).convert('RGBA')).astype(int);n=a.shape[0]//4 if a.shape[0]%4==0 else None
    if a.shape[0] not in(4*72,4*112):return k,'rows=%d'%(a.shape[0]),0
    f,kind=(None,None) if k.startswith('crawl_') else lore2.SM[k]
    cell=a.shape[0]//4
    if k.startswith('crawl_'):b=np.array(Image.fromarray(sprite(lore4.crawler(k[6:],0,6),72,72,36,58,CS,3,YAW8['SE'],tilt=-.16))).astype(int)
    else:
        sc=lore2.BIG.get(k,CS);n=112 if k in lore2.BIG else 72;ox,oy=(56,88) if k in lore2.BIG else (36,58);p=frames(kind)[0][1]
        b=np.array(Image.fromarray(sprite(f(p),n,n,ox,oy,sc,3,YAW8['SE'],tilt=-.16))).astype(int)
    c=a[:cell,:cell];m=(c[...,3]>0)|(b[...,3]>0);d=(np.abs(c-b).sum(-1)>12)&m
    return k,'ok',round(1-d.sum()/max(m.sum(),1),3)
def add(k):
    fn=os.path.join(G,k+'.png');a=Image.open(fn).convert('RGBA');w,h=a.size
    if h not in(4*72,4*112):return k,'skip %d'%h
    r=rows(k,NEWD);o=Image.new('RGBA',(w,h*2));o.paste(a,(0,0));o.paste(r,(0,h));o.save(fn);return k,o.size
if __name__=='__main__':
    from multiprocessing import Pool
    ks=keys()
    with Pool(12) as p:
        if sys.argv[1:2]==['check']:
            for r in p.map(check,[k for k in ks if not sys.argv[2:] or k in sys.argv[2:]],1):print(*r)
        else:
            for r in p.map(add,[k for k in ks if not sys.argv[1:] or k in sys.argv[1:]],1):print(*r)
