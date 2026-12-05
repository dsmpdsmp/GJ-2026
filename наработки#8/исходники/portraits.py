# -*- coding: utf-8 -*-
"""Портреты для диалогов: пиксельный спрайт персонажа, обрезанный по пояс, 52x52 (рендер в масштабе листа спрайтов 26x26 и увеличение x2 без сглаживания).
запуск: python portraits.py [ключи...]"""
import sys,os
from lore3 import *
import lore,lore3
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
F=dict(lore.HEADS);F.update(lore3.HEADS3)
N=26;BG=(24,19,34,255)
# высота пояса и масштаб (по умолчанию взрослый человек)
WAIST=dict(dwarf=(13,1.15),boy=(14,1.15))
DIR=dict(paladin='SW',ranger='SW')
def portrait(k):
    f=F[k];wz,sc=WAIST.get(k,(21,.9));yaw=YAW[DIR.get(k,'SE')];tilt=-.16
    W=H_=160;ox,oy=80,130;o=sprite(f(pose()),W,H_,ox,oy,sc,3,yaw,tilt=tilt)
    M=rz(yaw)@ry(tilt);P=M@V(0,0,wz);yb=int(round(-(P@U)*sc+oy));C=M@V(1,0,wz+12);xc=int(round((C@R)*sc+ox))
    ys=np.where(o[:yb,xc-N//2:xc+N//2,3].any(1))[0];yb-=int(np.clip(yb-N+3-ys.min(),0,8)) if len(ys) else 0   # высокий шлем/рога: поднять кадр
    c=Image.fromarray(o).crop((xc-N//2,yb-N+3,xc+N//2,yb+3));b=Image.new('RGBA',c.size,BG);b.paste(c,(0,0),c);b.resize((N*2,N*2),0).save(os.path.join(G,'p_'+k+'.png'));return k
if __name__=='__main__':
    from multiprocessing import Pool
    ks=sys.argv[1:] or [k for k in F if os.path.exists(os.path.join(G,'p_'+k+'.png'))]
    with Pool(12) as p:print(p.map(portrait,ks))
