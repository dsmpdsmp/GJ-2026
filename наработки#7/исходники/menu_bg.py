# -*- coding: utf-8 -*-
"""Анимированные задники главного меню: три сцены от первого лица в мире игры, рисованный пиксель-арт.
Каждая сцена - слои с прозрачностью (небо, дальний план, средний, ближний), в игре они смещаются с разной скоростью
(дрейф камеры), а поверх идут частицы: искры, листья, туман, облака. Слои 520x290 (экран 480x270 + запас на дрейф).
  village - горящая деревня на закате, вид с опушки соснового бора
  city    - город за рекой под полной луной, вид из-под разрушенной арки
  forest  - осенний лес в тумане, на тропе стоит культист в чёрном балахоне
python menu_bg.py [папка assets]  ->  mb_<сцена>_<слой>.png, mb_fog.png, mb_cloud.png, mb_title.png"""
import sys,os,math,numpy as np
from PIL import Image,ImageDraw
W,H=520,290
rng=np.random.default_rng(7)
YY,XX=np.mgrid[0:H,0:W].astype(float)

# ---------------- шум
def _hash(ix,iy,s):
    h=(ix*374761393+iy*668265263+s*1442695040)&0xffffffff;h=(h^(h>>13))*1274126177&0xffffffff;return ((h^(h>>16))&0xffff)/65535.
def vnoise(x,y,s=0):
    ix=np.floor(x).astype(np.int64);iy=np.floor(y).astype(np.int64);fx=x-ix;fy=y-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy)
    a=_hash(ix,iy,s);b=_hash(ix+1,iy,s);c=_hash(ix,iy+1,s);d=_hash(ix+1,iy+1,s)
    return a+(b-a)*fx+(c-a)*fy+(a-b-c+d)*fx*fy
def fbm(x,y,s=0,o=4):
    t=0.;a=.5;f=1.
    for i in range(o):t=t+a*vnoise(x*f,y*f,s+i*17);f*=2.;a*=.5
    return t/(1-.5**o)
def C(h):h=h.lstrip('#');return np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
def mix(a,b,t):t=np.asarray(t,float)[...,None] if np.ndim(t) else t;return a+(b-a)*t
def ramp(cols,t):
    """градиент по списку цветов, t 0..1 (массив) -> rgb"""
    cols=[C(c) if isinstance(c,str) else c for c in cols];t=np.clip(t,0,1)*(len(cols)-1);i=np.clip(np.floor(t).astype(int),0,len(cols)-2);f=(t-i)[...,None]
    A=np.stack(cols);return A[i]*(1-f)+A[i+1]*f

# ---------------- слой
class L:
    def __init__(s):s.rgb=np.zeros((H,W,3));s.a=np.zeros((H,W))
    def put(s,m,col,al=1.):
        m=np.asarray(m);col=np.asarray(col,float)
        if m.dtype==bool:w=m.astype(float)*al
        else:w=np.clip(m,0,1)*al
        s.rgb=s.rgb*(1-w[...,None])+(col if col.ndim==3 else col[None,None])*w[...,None];s.a=np.maximum(s.a,w) if True else s.a
    def img(s,pal=None):
        o=np.zeros((H,W,4),np.uint8);o[...,:3]=np.clip(s.rgb,0,255);o[...,3]=np.where(s.a>.5,255,0);return o
def poly(pts):
    im=Image.new('L',(W,H),0);ImageDraw.Draw(im).polygon([tuple(map(float,p)) for p in pts],fill=255);return np.array(im)>0
def ell(cx,cy,rx,ry):return ((XX-cx)/rx)**2+((YY-cy)/ry)**2<=1
def blob(cx,cy,r,s,k=.45):
    """комок листвы/облака: круг с рваным краем"""
    d=np.hypot(XX-cx,(YY-cy)*1.1)/r;return d<1-k*(fbm(XX*.11,YY*.11,s,3)-.5)*2
def B4(x,y):
    B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.;return B[y.astype(int)%4,x.astype(int)%4]
def dither(v,lv):
    """упорядоченный дизер 4x4 при квантовании тона v (0..1) на lv ступеней"""
    B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.-.47;b=B[YY.astype(int)%4,XX.astype(int)%4]
    return np.clip(np.floor(v*(lv-1)+.5+b*.9),0,lv-1)/(lv-1)

# ---------------- деревья
def pine(Lr,x,base,h,w,cols,s,rim=None,rimside=1):
    """ель: ствол и ярусы рваных лап; cols - тёмный, средний, светлый; rim - цвет контрового света с одной стороны"""
    tr=(np.abs(XX-x)<max(1,w*.06))&(YY<base)&(YY>base-h*.9);Lr.put(tr,C(cols[0])*.8)
    n=int(h/9)+3
    for i in range(n):
        t=i/(n-1);y0=base-h*.18-t*h*.8;hw=w*(1-t*.85)*.5+1;yt=y0-h*.16
        m=poly([(x-hw,y0),(x,yt),(x+hw,y0)])&((YY-y0)<fbm(XX*.3,YY*.3,s+i,2)*3+1)
        jag=fbm(XX*.5,YY*.9,s+i*3,2);m&=~((YY>y0-3)&(jag>.62))
        sh=np.clip((XX-x)/(hw+1)*rimside*.5+.5+(jag-.5)*.6,0,1);Lr.put(m,ramp(cols,sh*.8))
        if rim is not None:Lr.put(m&((XX-x)*rimside>hw*.45)&(jag>.4),C(rim),.85)
def trunk(Lr,x0,x1,w0,w1,y0,y1,col,s,rim=None,side=1,bark=True):
    t=np.clip((YY-y0)/(y1-y0),0,1);cx=x0+(x1-x0)*(1-t)+np.sin(YY*.03+s)*2;hw=w1+(w0-w1)*t
    m=(np.abs(XX-cx)<hw)&(YY>=y1)&(YY<=y0)
    u=(XX-cx)/np.maximum(hw,1);sh=np.clip(.45+u*.35*side+(fbm(XX*.25,YY*.04,s,3)-.5)*.5,0,1)
    if bark:sh=sh-.18*((fbm(XX*.6,YY*.05,s+5,2)>.62))
    Lr.put(m,ramp([C(col)*.45,C(col)*.75,C(col),C(col)*1.25],sh))
    if rim is not None:Lr.put(m&(u*side>.55),C(rim),.9)
    return m
def branch(Lr,pts,r0,r1,col,s):
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        n=int(np.hypot(b[0]-a[0],b[1]-a[1]))+1
        for k in range(n+1):
            t=k/n;x=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t;r=r0+(r1-r0)*(i+t)/(len(pts)-1)
            m=(np.abs(XX-x)<=r)&(np.abs(YY-y)<=r)&(np.hypot(XX-x,YY-y)<=r+.5);Lr.put(m,C(col))
def foliage(Lr,cx,cy,r,cols,s,n=14,light=(-1,-1),spread=1.):
    """крона из комков; тон от направления света и шума, тёмный низ"""
    rr=np.random.default_rng(s)
    for i in range(n):
        a=rr.uniform(0,2*math.pi);d=rr.uniform(0,1)**.6*r*spread;x=cx+math.cos(a)*d*1.2;y=cy+math.sin(a)*d*.75;rad=rr.uniform(.35,.6)*r
        m=blob(x,y,rad,s*31+i,.5)
        u=((XX-x)*light[0]+(YY-y)*light[1])/rad;sh=np.clip(.55+u*.35+(fbm(XX*.35,YY*.35,s+i,2)-.5)*.7-(y-cy)/r*.25,0,1)
        Lr.put(m,ramp(cols,dither(sh,len(cols)+1)))
def leaves_spray(Lr,cx,cy,r,cols,s,n=400):
    rr=np.random.default_rng(s)
    for i in range(n):
        a=rr.uniform(0,2*math.pi);d=rr.uniform(0,1)**.5*r;x=int(cx+math.cos(a)*d*1.3);y=int(cy+math.sin(a)*d*.8)
        if 0<=x<W-1 and 0<=y<H-1:
            c=C(cols[rr.integers(len(cols))]);Lr.rgb[y,x]=c;Lr.a[y,x]=1
            if rr.random()<.5:Lr.rgb[y,x+1]=c;Lr.a[y,x+1]=1

# ================= сцена 1: горящая деревня на закате
def village():
    sky,far,mid,near,fire=L(),L(),L(),L(),L()
    hz=176
    t=YY/hz;sky.put(np.ones((H,W),bool),ramp(['1c0d1e','3a1428','7a2430','c4462c','f08a3a','ffc76a'],dither(np.clip(t,0,1)**1.3,24)))
    # дымные облака: тёмные полосы, подсвеченные снизу заревом
    for k,(y,a,s) in enumerate(((40,.9,3),(75,.8,4),(110,.7,5),(140,.5,6))):
        n=fbm(XX*.012+k,YY*.05,s,5);m=n>.56-.0006*np.abs(YY-y)*0+(np.abs(YY-y)/40)
        lit=np.clip((YY-y+16)/26,0,1);sky.put(m,ramp(['1a0a16','3c1626','7a2c2a','c05a30'],dither(lit*.9*(k+1)/4+.05,10)),a)
    sky.put(np.hypot(XX-330,(YY-182)*2.2)<34,ramp(['ffc76a','fff0b4'],np.clip(1-np.hypot(XX-330,(YY-182)*2.2)/34,0,1)),.55)
    sky.a[:]=1
    # дальние холмы с лесом
    hill=YY>hz-6-14*fbm(XX*.01,0*XX,2,3)-6*np.sin(XX*.013)
    far.put(hill,ramp(['3a1830','4c1e34'],dither(np.clip((YY-hz+20)/40,0,1),4)))
    for x in range(0,W,5):
        yb=hz-6-14*fbm(np.array([x*.01]),np.array([0.]),2,3)[0]-6*math.sin(x*.013);hh=6+rng.integers(0,9)
        far.put(poly([(x-3,yb+1),(x,yb-hh),(x+3,yb+1)]),C('2e1228'))
    # дым от пожаров - столбы, клонятся вправо
    smoke=L()
    for i,(x,top) in enumerate(((150,20),(232,0),(318,30),(392,46))):
        for k in range(60):
            t=k/59;y=190-t*(190-top);cx=x+t*t*90+math.sin(t*9+i)*6;r=6+t*26
            m=blob(cx,y,r,i*100+k,.55);smoke.put(m,ramp(['2a1622','4a2a32','7a4a46'],dither(np.clip(.7-t*.6+(YY>cy if False else 0)*0,0,1),6)),.5*(1-t*.5))
    far.rgb=far.rgb;far.put(smoke.a>0,smoke.rgb,.0)
    # деревня: частокол и избы
    ground=YY>200+6*np.sin(XX*.02)
    mid.put(ground,ramp(['2a1218','3e1a1c','5a2a20'],dither(np.clip((YY-200)/90,0,1),6)))
    pal=[(60,196),(95,194),(150,198),(210,195),(278,199),(350,196),(420,198),(470,197)]
    for i,(x,y) in enumerate(pal):
        w=26+(i*7)%14;hh=16+(i*5)%8;rf=14+(i*3)%6
        body=poly([(x-w/2,y),(x-w/2,y-hh),(x+w/2,y-hh),(x+w/2,y)]);roof=poly([(x-w/2-4,y-hh+1),(x+2*((i%2)*2-1),y-hh-rf),(x+w/2+4,y-hh+1)])
        logs=(YY.astype(int)%3==0);mid.put(body,np.where(logs[...,None],C('170a10'),C('241016')))
        mid.put(roof,C('1c0c12'))
        if i%2==0:mid.put((np.abs(XX-x)<3)&(YY<y-2)&(YY>y-10),C('ff9a3a'))   # окно-зарево
        if i in(1,2,4,5,6):   # пожар на крыше: языки пламени
            for k in range(9):
                fx=x-w/2+3+k*(w/8);fh=10+10*abs(math.sin(k*1.7+i))+(8 if k in(3,4,5) else 0);fy=y-hh-rf*(1-abs(fx-x)/(w/2+4))+3
                fire.put(poly([(fx-4,fy+3),(fx+math.sin(k)*2,fy-fh),(fx+4,fy+3)]),C('f06a2a'))
                fire.put(poly([(fx-2,fy+3),(fx+math.sin(k)*1.5,fy-fh*.6),(fx+2,fy+3)]),C('ffd36a'))
    # частокол
    for x in range(0,W,4):
        yb=212+5*math.sin(x*.02);hh=12+(x*7)%5
        mid.put(poly([(x,yb),(x,yb-hh),(x+1.5,yb-hh-3),(x+3,yb-hh),(x+3,yb)]),C('140810'))
        mid.put((XX>=x)&(XX<x+1)&(YY>yb-hh)&(YY<yb),C('5a2418'))
    # ближний план: склон опушки, трава с отсветом, сосны по краям
    slope=YY>228+18*np.sin(XX*.01+1)-12*fbm(XX*.02,0*XX,9,3)
    g=fbm(XX*.08,YY*.2,11,3);near.put(slope,ramp(['0e0610','1e0c14','3a1618','6a2a1c','a2482a'],dither(np.clip((g-.3)*1.2-(YY-240)/120+.35,0,1),8)))
    for i in range(240):   # травинки с огненным контуром
        x=rng.uniform(0,W);yb=H-rng.uniform(0,40);hh=rng.uniform(6,20);b=rng.uniform(-4,4)
        near.put(poly([(x-1,yb),(x+b,yb-hh),(x+1,yb)]),C(['140812','2a1016','8a3a22','d06a2e'][rng.integers(4) if rng.random()<.3 else rng.integers(2)]))
    for x,s,side in((26,1,1),(78,2,1),(470,3,-1),(505,4,-1)):
        trunk(near,x,x+rng.uniform(-6,6),9 if x in(26,505) else 6,5,H,-10,'2a1418',s,'e07a36',side)
    for x,y,s in((10,10,1),(60,-4,2),(500,6,3),(452,-8,4)):
        for k in range(7):
            yy=y+k*13;br=poly([(x-40,yy+8),(x,yy),(x+40,yy+8),(x+28,yy+12),(x-28,yy+12)])&(fbm(XX*.25,YY*.25,s*9+k,2)>.35)
            near.put(br,ramp(['0c0610','1e0c16','5a2418'],np.clip((XX-x)/80+.4,0,1)*(.6)))
    return dict(sky=sky,far=far,mid=mid,near=near,fire=fire),'village'

# ================= сцена 2: город под луной
def city():
    sky,far,mid,near,win=L(),L(),L(),L(),L()
    t=YY/200;sky.put(np.ones((H,W),bool),ramp(['070a1a','0e1530','1c2a4c','2e4466','4a6282'],dither(np.clip(t,0,1),20)));sky.a[:]=1
    for i in range(140):
        x,y=rng.integers(0,W),rng.integers(0,150);sky.rgb[y,x]=C(['8aa0c0','c8d6ea','ffffff'][rng.integers(3)])
    mx,my=360,62;d=np.hypot(XX-mx,YY-my)
    sky.put(d<60,C('9ab4d4'),np.clip(1-d/60,0,1)**2*.5)
    moon=d<22;mt=fbm(XX*.18,YY*.18,4,3);sky.put(moon,ramp(['b8c4d0','dfe6ee','f8fbff'],dither(np.clip(.8-(XX-mx+YY-my)/50+(mt-.5)*.6,0,1),5)))
    # город на холме за рекой: стена, башни с шатрами, ратуша с часами
    hill=YY>150+10*np.sin(XX*.012+2)-8*fbm(XX*.01,0*XX,3,3);far.put(hill,C('0f1426'))
    xs=list(range(60,500,15));rr=np.random.default_rng(3)
    for x in xs:
        hh=rr.integers(14,34);w=rr.integers(10,16);yb=158+8*math.sin(x*.012+2)
        far.put(poly([(x-w/2,yb),(x-w/2,yb-hh),(x+w/2,yb-hh),(x+w/2,yb)]),C('141c34'))
        far.put(poly([(x-w/2-2,yb-hh),(x,yb-hh-rr.integers(8,14)),(x+w/2+2,yb-hh)]),C('19223e'))
        for k in range(rr.integers(0,4)):
            wx=int(x-w/2+2+rr.integers(0,max(1,w-4)));wy=int(yb-hh+4+rr.integers(0,max(1,hh-6)))
            win.put((XX>=wx)&(XX<wx+2)&(YY>=wy)&(YY<wy+2),C(['ffd36a','ffb24a'][k%2]))
    for x,hh in((180,64),(300,52),(420,58)):   # башни
        yb=160;far.put((np.abs(XX-x)<7)&(YY>yb-hh)&(YY<yb),C('16203a'));far.put(poly([(x-10,yb-hh),(x,yb-hh-22),(x+10,yb-hh)]),C('1c2848'))
        far.put((np.abs(XX-x-6)<1)&(YY>yb-hh)&(YY<yb),C('3a4c72'))   # лунный контур
    far.put(np.hypot(XX-300,YY-(160-40))<5,C('e8d08a'))   # часы ратуши
    # река с лунной дорожкой
    river=(YY>164)&(YY<240);rv=fbm(XX*.03,YY*.6,6,3)
    mid.put(river,ramp(['0a1024','15203c','26385a'],dither(np.clip((YY-176)/40,0,1)*.6+(rv-.5)*.4,6)))
    path=river&(np.abs(XX-mx-(YY-176)*.2)<10+(YY-164)*.6)&(fbm(XX*.08,YY*.9,7,2)>.55);mid.put(path,C('c8d6ea'),.8)
    # мост с арками
    bank=YY>234+5*np.sin(XX*.03)-6*fbm(XX*.03,0*XX,8,2);mid.put(bank,ramp(['0a0e1a','141c2e','24304a'],dither(np.clip((fbm(XX*.08,YY*.1,9,3)-.2),0,1),5)))
    # ближний план: развалины арки, мох, щебень, мёртвое дерево
    for side,x0 in((1,0),(-1,W)):
        w=78
        col=(XX*side>=x0*side-1)&(np.abs(XX-x0)<w)
        stone=col&(YY>-5);bx=np.floor((XX+((YY//9)%2)*7)/14);by=np.floor(YY/9)
        sh=np.clip(.5+(fbm(bx*.7,by*.7,13+side,2)-.5)*.7-(np.abs(XX-x0)/w)*side*0+(((XX-x0)*-side)/w)*.6,0,1)
        joint=((YY.astype(int)%9)==0)|(((XX+((YY//9)%2)*7).astype(int)%14)==0)
        top=YY>40+40*np.abs(np.sin((XX-x0)*.05))+(fbm(XX*.05,0*XX,side+4,3)*30)
        m=stone&top;near.put(m,ramp(['0c0e18','1a1e2e','2e3448','4a5470','7a88a6'],dither(sh*.85,6)))
        near.put(m&joint,C('080a12'))
        moss=m&(fbm(XX*.2,YY*.2,21+side,3)>.6);near.put(moss,ramp(['14261c','24402a','3e5e36'],dither(np.clip(sh,0,1),3)))
    e=np.hypot((XX-W/2)/235,(YY-100)/96);arch=(e>.86)&(e<1.06)&(YY<100)
    archm=arch&~((XX>300)&(XX<380)&(YY<30-fbm(XX*.1,0*XX,30,2)*20));near.put(archm,ramp(['0c0e18','1a1e2e','2e3448','4a5470'],dither(np.clip(.3+(e-.86)*2+(fbm(XX*.2,YY*.2,31,2)-.5)*.5,0,1),5)));near.put(archm&((YY.astype(int)%9)==0),C('080a12'))
    rub=YY>H-26-14*fbm(XX*.04,0*XX,33,3)-10*np.exp(-((XX-W/2)/120)**2)*-1;near.put(rub,ramp(['06080e','121624','222a40','3a4866'],dither(fbm(XX*.15,YY*.15,34,3),5)))
    branch(near,[(0,30),(40,22),(80,30),(110,20),(140,26)],3,1,'0a0c12',2);branch(near,[(80,30),(96,48),(104,58)],1.5,.5,'0a0c12',3);branch(near,[(40,22),(52,6),(60,-4)],2,1,'0a0c12',4)
    return dict(sky=sky,far=far,mid=mid,near=near,win=win),'city'

# ================= сцена 3: осенний лес и культист
def forest():
    sky,far,mid,near,rays=L(),L(),L(),L(),L()
    cx,cy=262,110;d=np.hypot((XX-cx)*.8,YY-cy)
    sky.put(np.ones((H,W),bool),ramp(['fff4dc','e8dcc4','b8b4a6','7e8480','4e5a5a'],dither(np.clip(d/260,0,1),20)));sky.a[:]=1
    # дальние стволы в тумане, три слоя
    for k,(n,al,col) in enumerate(((16,.35,'a8a89c'),(12,.55,'8a8c82'),(9,.8,'6a6e66'))):
        rr=np.random.default_rng(40+k)
        for i in range(n):
            x=rr.uniform(0,W)
            if abs(x-cx)<30+k*15:continue
            w=2+k*1.5+rr.uniform(0,2);far.put((np.abs(XX-x-np.sin(YY*.02+i)*2)<w)&(YY<200-k*4),C(col),al)
            foliage(far,x,rr.uniform(10,70),26+k*8,[C(col)*.95,C(col)*1.05,mix(C(col),C('d8a070'),.3)],int(rr.integers(1,999)),6)
    far.a=np.minimum(far.a,1)
    # тропа, покрытая листьями
    ground=YY>178;gv=fbm(XX*.05,YY*.12,50,4)
    mid.put(ground,ramp(['3a1c14','5a2a18','8a3a1c','b85a24','d88a3a'],dither(np.clip(gv*.9-(YY-178)/300+.15,0,1),7)))
    tw=np.abs(XX-cx-(YY-178)*.15*np.sin(YY*.03))<(3+(YY-178)*.55)
    mid.put(ground&tw&(fbm(XX*.3,YY*.3,52,2)>.3),ramp(['4a2e1e','6a4630','8a6242','a87e58'],dither(np.clip(fbm(XX*.2,YY*.2,51,3)*.8+(YY-178)/400,0,1),5)))
    # средние деревья с багряной кроной
    for x,s,w in((150,3,6),(372,5,7),(110,8,5),(420,9,5)):
        trunk(mid,x,x+4,w,w*.7,184,-20,'3a2a26',s,'c8b48a',1 if x<cx else -1)
        foliage(mid,x,30+s*3,46,[C('5a1418'),C('8a1e1e'),C('c03a26'),C('e8743a')],s*7,16)
    leaves_spray(mid,cx,40,240,['a82a20','d04a2a','e8843a','f0b04a'],77,900)
    # культист на тропе: чёрный балахон с капюшоном
    fx,fy=cx+4,176
    body=poly([(fx-15,fy),(fx-11,fy-30),(fx-8,fy-44),(fx-6,fy-52),(fx,fy-58),(fx+6,fy-52),(fx+8,fy-44),(fx+11,fy-30),(fx+17,fy),(fx+4,fy+2)])
    mid.put(body,ramp(['08070a','0e0c10','17141a'],dither(np.clip(.5+(XX-fx)/40-(YY-fy)/200,0,1),3)))
    mid.put(poly([(fx-5,fy-50),(fx,fy-56),(fx+5,fy-50),(fx+4,fy-44),(fx-4,fy-44)]),C('030204'))   # тень лица
    mid.put(body&((XX-fx)>9)&(fbm(XX*.4,YY*.2,61,2)>.45),C('2a2630'),.8)   # контур от света
    mid.put(ell(fx+1,fy+1,16,3)&~body,C('2a120c'),.7)
    # лучи света из просвета
    for k,(a,w) in enumerate(((-.5,8),(-.25,12),(.05,7),(.3,10),(.55,6))):
        u=(XX-cx)*math.cos(a)-(YY-20)*math.sin(a);m=(np.abs(u)<w)&(YY>20)&(YY<200)
        rays.put(m&(np.clip(1-(YY-20)/180,0,1)>B4(XX,YY)),C('fff0c8'))
    # ближний план: толстые стволы и кусты с листвой
    for x,x1,w,s,side in((18,30,22,11,1),(498,486,24,12,-1)):
        trunk(near,x,x1,w,w*.8,H,-10,'2a1a16',s,'a88a64',side)
    branch(near,[(30,40),(70,30),(110,36),(140,26)],5,2,'1e1210',3);branch(near,[(486,50),(450,42),(410,48)],5,2,'1e1210',4)
    foliage(near,60,10,60,[C('3a0c10'),C('6a1418'),C('a82a20'),C('e05a2a')],91,18)
    foliage(near,470,0,60,[C('3a0c10'),C('6a1418'),C('a82a20'),C('e05a2a')],92,18)
    for x,s in((40,1),(120,2),(420,3),(490,4),(250,5)):
        foliage(near,x,H-8,30 if x!=250 else 18,[C('1a1010'),C('3a1414'),C('7a2418'),C('c04a24')],100+s,10)
    return dict(sky=sky,far=far,mid=mid,near=near,rays=rays),'forest'

# ---------------- туман и облака (общие, тянутся по горизонтали без шва)
def fog_tex():
    w,h=1040,140;y,x=np.mgrid[0:h,0:w].astype(float)
    n=(fbm(x*.012,y*.04,70,5)+fbm((x-w)*.012,y*.04,70,5))*.5;n=np.where(x<w/2,fbm(x*.012,y*.04,70,5)*(1-x/w*0)+0,n)
    a=x/w;n=fbm(x*.012,y*.04,70,5)*(1-a)+fbm((x-w)*.012,y*.04,70,5)*a   # бесшовный переход
    al=np.clip((n-.42)*2.2,0,1)*np.clip(1-np.abs(y-h/2)/(h/2),0,1)**.8
    B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.;al=np.floor(al*5+B[y.astype(int)%4,x.astype(int)%4])/5
    o=np.zeros((h,w,4),np.uint8);o[...,:3]=255;o[...,3]=np.clip(al*170,0,255);return Image.fromarray(o)
def cloud_tex():
    w,h=1040,120;y,x=np.mgrid[0:h,0:w].astype(float);a=x/w
    n=fbm(x*.008,y*.03,80,5)*(1-a)+fbm((x-w)*.008,y*.03,80,5)*a;m=n>.5+np.abs(y-h/2)/h*.6
    lit=np.clip((y-h*.35)/(h*.5)+(n-.5),0,1);B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.;lv=np.floor(lit*4+B[y.astype(int)%4,x.astype(int)%4]*.9)/4
    cols=ramp(['1a2440','2a3a5c','42587e','7088aa','a8bcd6'],lv);o=np.zeros((h,w,4),np.uint8);o[...,:3]=cols;o[...,3]=m*255;return Image.fromarray(o)
def title(D):
    """название игры со старого задника меню: буквы и меч без фона"""
    src=os.path.join(D,'menu_bg.png')
    im=np.array(Image.open(src).convert('RGB')).astype(int);c=im[15:90,15:315];r,g,b=c[...,0],c[...,1],c[...,2]
    def dil(m,n):
        for _ in range(n):m2=m.copy();m2[1:]|=m[:-1];m2[:-1]|=m[1:];m2[:,1:]|=m[:,:-1];m2[:,:-1]|=m[:,1:];m=m2
        return m
    core=r>g+15;lum=(r+g+b)/3;steel=(lum>150)&(np.abs(r-g)<30)&(np.abs(g-b)<30)
    m=(core|(dil(core,2)&(lum<40))|steel)&dil(core|steel,3)
    k=sum(np.roll(np.roll(m,dy,0),dx,1) for dy in(-1,0,1) for dx in(-1,0,1));m&=k>=4   # без одиночных искр
    o=np.zeros(c.shape[:2]+(4,),np.uint8);o[...,:3]=c;o[...,3]=m*255;Image.fromarray(o).save(os.path.join(D,'mb_title.png'))
if __name__=='__main__':
    D=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
    if not os.path.exists(os.path.join(D,'mb_title.png')):title(D)
    for f in [globals()[a] for a in (sys.argv[2].split(",") if len(sys.argv)>2 else ["village","city","forest"])]:
        ls,n=f()
        for k,l in ls.items():Image.fromarray(l.img()).save(os.path.join(D,'mb_%s_%s.png'%(n,k)))
        print(n,flush=True)
    fog_tex().save(os.path.join(D,'mb_fog.png'));cloud_tex().save(os.path.join(D,'mb_cloud.png'));print('ok')
