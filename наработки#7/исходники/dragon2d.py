# -*- coding: utf-8 -*-
"""2D пиксельный дракончик для объявления «ТРЕБУЕТСЯ ГЕРОЙ»: пухлый, зелёный, с маленькими крыльями.
Рисуется по фигурам на сетке 60x52, тени по сферическим нормалям, тёмная обводка. python dragon2d.py <out.png>"""
import sys,numpy as np
from PIL import Image
W,H=66,58;OX,OY=4,5
yy,xx=np.mgrid[0:H,0:W]+.5;yy=yy-OY;xx=xx-OX
PAL=dict(
 g=[(28,70,40),(46,112,52),(78,156,64),(132,200,88)],      # зелёная шкура
 b=[(150,132,70),(204,186,104),(236,222,148),(250,244,196)],# брюшко
 w=[(120,48,30),(178,82,40),(222,126,58),(246,176,96)],     # перепонки крыльев
 h=[(150,128,98),(206,186,146),(236,224,190),(252,248,226)],# рожки, коготки
 k=[(96,46,40),(150,70,60)],
)
OUT=(22,26,20)
lab=np.zeros((H,W),object);lab[:]=None;tone=np.zeros((H,W),int);z=np.full((H,W),-1)
def put(mask,name,zi,t):
    m=mask&(zi>=z);lab[m]=name;tone[m]=t[m] if isinstance(t,np.ndarray) else t;z[m]=zi
def ell(cx,cy,rx,ry,name,zi,light=True,clip=None):
    nx=(xx-cx)/rx;ny=(yy-cy)/ry;d=nx*nx+ny*ny;m=d<=1
    if clip is not None:m&=clip
    nz=np.sqrt(np.clip(1-d,0,1));l=-.55*nx-.65*ny+.55*nz
    t=np.digitize(l,[-.15,.35,.78]) if light else np.full((H,W),1)
    put(m,name,zi,t);return m
def poly(pts,name,zi,t=1):
    from matplotlib.path import Path
P=None
def polym(pts):
    im=Image.new('L',(W,H),0)
    from PIL import ImageDraw
    ImageDraw.Draw(im).polygon([(x+OX,y+OY) for x,y in pts],fill=255);return np.array(im)>0
def draw():
    # хвост: цепочка уменьшающихся кругов вниз-влево, на конце листик-лопатка
    for i,(cx,cy,r) in enumerate(((17,39,6),(12,42,4.6),(8,43.6,3.6),(5,43.2,2.8))):ell(cx,cy,r,r*.9,'g',2)
    put(polym([(4,40),(-1,38),(1,44),(4,46)]),'w',3,2)
    # дальнее крыло (за телом)
    put(polym([(27,20),(30,6),(34,9),(37,7),(37,16),(33,22)]),'w',1,1)
    # дальняя лапка
    ell(34,44.5,4,3,'g',3,True)
    # тело
    body=ell(27,32,14,12.5,'g',4)
    ell(30,36,8.5,8,'b',5,True,body)
    for y in(31,35,39):put(body&(np.abs(yy-y-.5*np.abs(xx-30)*0)<.6)&(((xx-30)/8.5)**2+((yy-36)/8)**2<.9),'b',6,0)
    # ближняя лапка
    ell(22,45,4.6,3.4,'g',7);put(((xx-19.5)**2+(yy-47.6)**2<1.6)|((xx-22.5)**2+(yy-48.2)**2<1.6),'h',8,2)
    # ручка
    ell(37.5,33.5,3.4,2.6,'g',7);put((xx-40.2)**2+(yy-34.4)**2<1.4,'h',8,2)
    # голова и мордочка
    head=ell(41,19,10.5,10,'g',9);snout=ell(49.5,23.5,7.4,5.6,'g',10)
    ell(50.5,27.6,4.6,1.6,'b',11,True,snout)
    # шипики по спине и затылку
    for x,y,s in((32,12,2.6),(26,19.5,2.4),(20,22.5,2.2),(14,27,2)):put(polym([(x-s,y+s*1.2),(x,y-s*1.1),(x+s,y+s*1.2)]),'w',8,2)
    # рожки
    put(polym([(35,13),(31,3),(40,11)]),'h',12,1);put(polym([(42,11),(41,1),(47,10)]),'h',12,1);put(polym([(43,10),(41.6,3),(44,9)]),'h',12,2)
    # ближнее крыло: маленькое, с тремя «пальцами» перепонки
    wing=polym([(22,24),(12,4),(14,11),(7,9),(10,16),(3,16),(9,22),(15,26)])
    put(wing,'w',13,2);put(wing&(yy>17),'w',13,1)
    for a,b in(((22,24),(12,4)),((22,24),(7,9)),((22,24),(3,16))):
        n=40
        for t in np.linspace(0,1,n):
            x=int(a[0]+(b[0]-a[0])*t)+OX;y=int(a[1]+(b[1]-a[1])*t)+OY;lab[y,x]='k';tone[y,x]=0;z[y,x]=14
draw()
img=np.zeros((H,W,4),np.uint8)
for n,ramp in PAL.items():
    m=lab==n
    for t,c in enumerate(ramp):
        q=m&(tone==t);img[q,:3]=c;img[q,3]=255
# внутренние контуры: пиксель на границе с частью, что лежит позади, темнеет до 0-го тона своей палитры
filled=img[...,3]>0
for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):
    zz=np.roll(np.roll(z,dy,0),dx,1);ll=np.roll(np.roll(lab,dy,0),dx,1)
    e=filled&(zz>=0)&(zz<z-1)&(ll!=lab)&(np.isin(lab,['g','h']))
    for n,ramp in PAL.items():
        q=e&(lab==n);img[q,:3]=ramp[0]
# внешняя обводка
o=np.zeros_like(filled)
for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):o|=np.roll(np.roll(filled,dy,0),dx,1)
o&=~filled;img[o,:3]=OUT;img[o,3]=255
def px(x,y,c):img[y+OY,x+OX,:3]=c;img[y+OY,x+OX,3]=255
# глаз: большой, добрый, с бликом
for y in range(14,21):
    for x in range(42,47):
        if ((x-44.5)/2.6)**2+((y-17.5)/3.6)**2<=1:px(x,y,(250,250,240))
for x,y in((44,16),(45,16),(44,17),(45,17),(44,18),(45,18),(45,19),(44,19)):px(x,y,(30,26,40))
px(44,16,(255,255,255));px(45,19,(70,60,96))
for x in range(42,47):px(x,13,OUT) if ((x-44.5)/2.6)**2<.8 else None
# ноздря, улыбка, клычок, румянец, дымок
px(54,21,OUT);px(55,21,OUT)
for x,y in((46,24),(47,25),(48,26),(49,26),(50,26),(51,26),(52,26),(53,25),(54,25)):px(x,y,OUT)
px(48,27,(250,248,232));px(48,28,(226,220,200))
for x,y in((40,22),(41,22),(41,23)):px(x,y,(214,110,96))
for x,y,c in((57,18,(200,200,206)),(58,16,(170,170,180)),(57,15,(214,214,220)),(59,14,(150,150,164))):px(x,y,c)
img=img[:, :]
out=sys.argv[1] if len(sys.argv)>1 else 'dragon2d.png'
Image.fromarray(img).save(out);print('ok',out)
