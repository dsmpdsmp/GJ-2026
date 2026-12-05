# -*- coding: utf-8 -*-
"""Печать культа на скале за хижиной: спрайт из рисунка (печать_исходник.webp, кольцо в шипах и руна-крюк).
У рисунка "прозрачность" нарисована шахматкой (серые клетки 161/222, 20x20 на картинку): по известному цвету клетки
снимаем её честно - альфа и цвет восстанавливаются из смеси "печать поверх клетки".
Потом печать кладётся на отвесную скалу в изометрии игры (плоскость y=0: ось x -> экран (0.707, 0.354), высота z -> (0, -0.866))
и уменьшается до пикселей игры. Кольцо в шипах ~52 единицы мира, как у прежней запечённой печати.
Выход: игра/assets/seal.png (на скале, центр спрайта = центр печати на высоте 84) и seal_flat.png (плоская, для просмотра)
запуск: python seal_sprite.py"""
import os
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));D=os.path.join(HERE,'..','игра','assets')
SRC=os.path.join(HERE,'печать_исходник.webp')
WORLD=120.0            # вся картинка рисунка = 120 единиц мира (кольцо ~52, кончики шипов ~58)
SS=4                   # сглаживание: считаем вчетверо крупнее, потом усредняем
def unmix(c):
    """c: HxWx3 0..255 -> (rgb 0..1, альфа 0..1) при известной клетке шахматки под каждым пикселем"""
    h,w,_=c.shape;yy,xx=np.mgrid[0:h,0:w];cell=1024/40
    def alpha(bg):
        up=(c-bg)/np.maximum(255-bg,1);dn=(bg-c)/np.maximum(bg,1);return np.clip(np.maximum(up,dn).max(-1),0,1)
    bg=np.where(((xx//cell+yy//cell)%2)==0,161.,222.)[...,None];a=alpha(bg)
    edge=(np.abs(xx/cell-np.round(xx/cell))*cell<1.6)|(np.abs(yy/cell-np.round(yy/cell))*cell<1.6)   # на стыке клеток цвет смешан: берём ту клетку, что даёт меньшую альфу
    bg2=383.-bg;a2=alpha(bg2);sw=edge&(a2<a);bg=np.where(sw[...,None],bg2,bg);a=np.where(sw,a2,a)
    a=np.where(a<.10,0,a)                                   # шум сжатия на клетках
    f=np.clip(bg+(c-bg)/np.maximum(a,1e-3)[...,None],0,255)/255
    return f,a
def main():
    c=np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32);f,a=unmix(c)
    flat=Image.fromarray((np.dstack([f,a])*255).astype(np.uint8),'RGBA')
    flat.resize((128,128),Image.LANCZOS).save(os.path.join(HERE,'seal_flat.png'))
    # premultiplied, чтобы края не темнели при сжатии
    pm=np.dstack([f*a[...,None],a]);H=c.shape[0];k=H/WORLD   # пикселей рисунка на единицу мира
    W_=int(np.ceil(WORLD*.70711))+2;H_=int(np.ceil(WORLD*(.35355+.86603)))+2;cx,cy=W_/2,H_/2
    ow,oh=W_*SS,H_*SS
    Y,X=np.mgrid[0:oh,0:ow].astype(np.float32);X=(X+.5)/SS-cx;Y=(Y+.5)/SS-cy
    u=X/.70711;v=(.35355*u-Y)/.86603
    si=u*k+H/2;sj=-v*k+H/2;ok=(si>=0)&(si<H-1)&(sj>=0)&(sj<H-1)
    i0=np.clip(si.astype(int),0,H-2);j0=np.clip(sj.astype(int),0,H-2);fx=(si-i0)[...,None];fy=(sj-j0)[...,None]
    out=(pm[j0,i0]*(1-fx)*(1-fy)+pm[j0,i0+1]*fx*(1-fy)+pm[j0+1,i0]*(1-fx)*fy+pm[j0+1,i0+1]*fx*fy)*ok[...,None]
    out=out.reshape(H_,SS,W_,SS,4).mean((1,3))
    al=out[...,3];rgb=out[...,:3]/np.maximum(al,1e-4)[...,None]
    al=np.round(al*6)/6                                      # пиксель-арт: несколько ступеней прозрачности, без мыла
    img=np.dstack([np.clip(rgb,0,1),al]);img[al<=0]=0
    Image.fromarray((img*255).astype(np.uint8),'RGBA').save(os.path.join(D,'seal.png'))
    print('seal.png',W_,H_,'центр',cx,cy)
if __name__=='__main__':main()
