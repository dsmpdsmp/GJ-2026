# -*- coding: utf-8 -*-
"""Макет стартового меню (640x360 -> x3) поверх сцены поляны."""
import os,numpy as np
from PIL import Image,ImageDraw,ImageFont
H=os.path.dirname(os.path.abspath(__file__));R=os.path.join(H,'..')
import inspect,scenes
src=inspect.getsource(scenes.forest)   # та же поляна, но без фигур под кнопками
for x,y in((";h(goblin,190,118,'SE')",""),("h(cleric,255,268,'NE')","h(cleric,320,258,'NE')"),("W(255,268)","W(320,258)"),(";x,y=W(190,118);s.light((x+8,y+8,24),(255,190,90),75,1.1,False,.12)",""),
 (";s.add(grave(0),W(132,178)+(0,),.9);s.add(grave(0),W(95,200)+(0,),.5)",""),("(215,180),",""),("(150,200),","")):
    assert x in src,x
    src=src.replace(x,y)
exec(src,scenes.__dict__);s_,k_,_=scenes.forest();fr=s_.render(0,**k_);bg=scenes.quant(fr,128)[0].convert('RGB')
a=np.asarray(bg).astype(float);Y,X=np.mgrid[0:360,0:640]
B=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16;by=np.tile(B,(90,160))
k=np.clip(1.12-X/330,0,1)*.86;k=np.maximum(k,np.clip(1-Y/70,0,1)*.45);k=np.floor(k*10+by)/10
a=a*(1-k[...,None])+np.array([9,9,17])*k[...,None];im=Image.fromarray(a.astype(np.uint8));d=ImageDraw.Draw(im);d.fontmode='1'
F=lambda s:ImageFont.truetype(os.path.join(H,'pixel.ttf'),s)
def mask(t,s):
    f=F(s);l,t0,r,b=f.getbbox(t);m=Image.new('1',(r-l,b-t0));q=ImageDraw.Draw(m);q.fontmode='1';q.text((-l,-t0),t,1,font=f);return np.asarray(m)
def grow(m,n):
    m=np.pad(m,n)
    for _ in range(n):
        o=m.copy()
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):o|=np.roll(m,(dy,dx),(0,1))
        m=o
    return m
def put(m,x,y,c):
    A=np.array(im);h,w=m.shape;s=A[y:y+h,x:x+w]
    c=np.asarray(c);c=np.broadcast_to(c,(h,w,3));s[m]=c[m];im.paste(Image.fromarray(A))
# --- название
m=mask('TEST UNITY',48);h,w=m.shape;x0,y0=36,44
ramp=np.array([[255,244,190],[255,226,116],[239,198,89],[201,138,51],[141,79,34]]);rows=np.clip((np.arange(h)/h*5+.0),0,4.99);c=np.zeros((h,w,3),int)
for y in range(h):
    for x in range(w):c[y,x]=ramp[min(4,int(rows[y]+B[y%4,x%4]*.9))]
up=m&~np.roll(m,1,0);c[up]=(255,252,228);dn=m&~np.roll(m,-1,0);c[dn]=(84,40,29)
put(grow(m,4),x0-4,y0+1,(8,6,12));put(grow(m,2),x0-2,y0,(60,24,28));put(grow(m,1),x0-1,y0,(13,9,18));put(m,x0,y0,c)
# --- разделитель-меч
d=ImageDraw.Draw(im);y=y0+h+17;d.rectangle((x0,y-1,x0+w,y+1),fill=(13,9,18))
d.line((x0+26,y-1,x0+w-8,y-1),fill=(211,222,224));d.line((x0+26,y,x0+w-4,y),fill=(154,166,180));d.line((x0+26,y+1,x0+w-8,y+1),fill=(76,80,102))
d.rectangle((x0+3,y-1,x0+22,y+1),fill=(110,60,40));[d.line((x0+k,y-1,x0+k,y+1),fill=(60,30,28)) for k in range(6,22,4)]
d.rectangle((x0+22,y-7,x0+26,y+7),fill=(201,138,51));d.line((x0+22,y-7,x0+22,y+7),fill=(255,226,116));d.rectangle((x0-2,y-3,x0+3,y+3),fill=(201,138,51));d.rectangle((x0-1,y-2,x0+1,y),fill=(238,44,36))
# --- кнопки
def button(x,y,w,h,t,sel):
    d=ImageDraw.Draw(im);rs=np.random.RandomState(len(t)+y)
    d.rectangle((x-2,y-2,x+w+2,y+h+3),fill=(8,6,12));base=(92,58,38) if sel else (48,32,28);hi=(176,112,62) if sel else (84,58,44);lo=(54,32,26) if sel else (28,19,20)
    d.rectangle((x,y,x+w,y+h),fill=base)
    for j in range(3,h-2,7):
        d.line((x+2,y+j+3,x+w-2,y+j+3),fill=lo)
    for _ in range(26):
        q=rs.randint(x+6,x+w-16);z=rs.randint(y+3,y+h-2);d.line((q,z,q+rs.randint(3,11),z),fill=hi if rs.rand()<.35 else lo)
    d.line((x,y,x+w,y),fill=hi);d.line((x,y+h,x+w,y+h),fill=lo);fr=(239,198,89) if sel else (112,119,138)
    fd=(141,79,34) if sel else (50,51,71)
    for X0 in(x,x+w-9):
        d.rectangle((X0,y,X0+9,y+h),fill=fd);d.rectangle((X0,y,X0+9,y+h),outline=fr);d.point((X0+4,y+5),fill=fr);d.rectangle((X0+4,y+5,X0+5,y+6),fill=fr);d.rectangle((X0+4,y+h-6,X0+5,y+h-5),fill=fr)
    if sel:d.rectangle((x-1,y-1,x+w+1,y+h+1),outline=(255,226,116))
    mm=mask(t,16);tx=x+(w-mm.shape[1])//2;ty=y+(h-12)//2+1-(1 if t[0] in'ЙЁ' else 0)
    put(grow(mm,1),tx-1,ty-1,(13,9,18));put(mm,tx,ty,(255,240,180) if sel else (201,188,160))
    if sel:
        d=ImageDraw.Draw(im);cy=y+h//2
        for j in range(6):d.line((x-15+j,cy-5+j,x-15+j,cy+5-j),fill=(255,226,116));d.point((x-15+j,cy-5+j),fill=(141,79,34));d.point((x-15+j,cy+5-j),fill=(141,79,34))
for i,t in enumerate(('НАЧАТЬ ИГРУ','ПРОДОЛЖИТЬ ИГРУ','НАСТРОЙКИ','ВЫХОД')):button(44,138+i*46,216,32,t,i==0)
im.resize((1920,1080),0).save(os.path.join(R,'меню_старта.png'),optimize=True)
