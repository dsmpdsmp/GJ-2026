# -*- coding: utf-8 -*-
"""Реквизит логова Чёрного Рога (глава 2): постеры с Бафометом, столовая культистов, каменная статуя, кафедра, черепа.
Используется в lore4.py: lair_gate (караульная-столовая с запертой дверью казармы), lair_hall, lair_lab."""
import math,os
import numpy as np
from town_parts import *
if 'e_or' not in MI:mat('e_or','c8501a f07a28 ffb054 ffe6b0',emit=1,pri=1)
for _n,_r in(('soot','07060a 0f0c11 19141a 251e23 342a2d 463a38'),('clay','2a1208 4c2410 74381c 9a5230 bc7448 d89a6e'),('sack','1a1410 352a1f 54442f 766040 98804f b8a06a'),('bloodD','0a0507 160a0c 22100f 301712 3e1e15 4c2618')):
    if _n not in MI:mat(_n,_r)
for _n,_r in(('wax','4a3a2a 7a6448 a89070 cdb894 e6d6b4 f6ecd4'),('crobe','1a0406 3a080c 5c1014 801a1a a42a24 c44434'),('horn','14100c 2a2018 463a2a 66563e 86744f a8966a'),
             ('grain','2a1e0a 4a3814 6e5420 927028 b48e3a d4b058'),('web','3a3a44 5a5a66 7c7c88 9e9eaa bcbcc6 dcdce4')):
    if _n not in MI:mat(_n,_r)
mat('e_seal','2a0204 5a0606 8c0c08 bc1a0c e02a12 f8401c',emit=1,pri=1)   # кольцо печати: красное, как на скале (без ухода в белый)
mat('e_seal2','6a1008 a82410 d8401a f4602a ff8a4a ffb486',emit=1,pri=1)   # сердцевина руны: раскалённая
mat('pposter','1c140f 3a2c1f 5e4a33 86704e a8946a c8b88a')   # старая бумага постера
# ---------------- ЗНАК КУЛЬТА: только печать со скалы (печать_исходник.webp): кольцо в шипах, тонкий круг, руна-крюк. Другие знаки не рисовать
_SG=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sigil256.npz'))
SIG_RING,SIG_CORE=_SG['ring'],_SG['core']   # 256x256: весь знак (контуры) и светящаяся сердцевина руны
def sig_at(u,v):
    """u вправо, v вверх, в долях половины знака (-1..1) -> (знак, сердцевина руны)"""
    ix=np.clip(((u+1)*128).astype(np.int64),0,255);iy=np.clip(((1-v)*128).astype(np.int64),0,255);inn=(np.abs(u)<1)&(np.abs(v)<1)
    return SIG_RING[iy,ix]&inn,SIG_CORE[iy,ix]&inn
def sigil_floor(s,cx,cy,R,glow=True,soot=True):
    """знак на полу, центр (cx,cy) в единицах мира, R - половина знака; повёрнут так, что руна читается с камеры"""
    def uv(x,y):dx,dy=x-cx,y-cy;return (dx-dy)*.70711/R,(-dx-dy)*.70711/R
    if soot:s.plane('z',.12,lambda x,y,z:np.hypot(x-cx,y-cy)<R*.62+4*(fbm(x*.1,y*.1,3)-.5),'soot')
    s.plane('z',.2,lambda x,y,z:sig_at(*uv(x,y))[0],'e_seal' if glow else 'dred')
    s.plane('z',.25,lambda x,y,z:sig_at(*uv(x,y))[1],'e_seal2' if glow else 'dred')
def sigil_wall(ax,c,z0,R):
    """маска знака на стене: ax='x' (стена x=0, c - координата y), 'y' (стена y=0, c - координата x)"""
    if ax=='x':return lambda x,y,z:sig_at(-(y-c)/R,(z-z0)/R)[0]
    return lambda x,y,z:sig_at((x-c)/R,(z-z0)/R)[0]
# ---------------- постеры и плакаты на стенах
def poster(s,ax,c,z0,sd=0,kind='baph',w=None,h=None):
    """kind='baph' - постер: голова Бафомета, под ней знак культа, строка письмен;
    kind='seal' - плакат: широкий лист, слева знак культа, справа столбец письмен (указ, правила).
    ax='x' - на стене x=0 (c - координата y), ax='y' - на стене y=0 (c - координата x); z0 - середина по высоте"""
    w=w or (20 if kind=='baph' else 30);h=h or (27 if kind=='baph' else 19)
    U=(lambda x,y:-y) if ax=='x' else (lambda x,y:x);C=-c if ax=='x' else c   # вправо по экрану
    def paper(x,y,z):
        u=U(x,y)-C;v=z-z0;e=3*(fbm(u*.3+sd,v*.3,40+sd)-.5)
        return (np.abs(u)<w+e)&(np.abs(v)<h+e*.8)&~((u>w-6)&(v<-h+6)&(u-v>w+h-7))   # уголок оторван
    s.plane(ax,.9,paper,'pposter')
    def frame(x,y,z):
        u=np.abs(U(x,y)-C);v=np.abs(z-z0);return paper(x,y,z)&((np.abs(u-(w-2.5))<.8)&(v<h-2.5)|(np.abs(v-(h-2.5))<.8)&(u<w-2.5))
    s.plane(ax,1.0,frame,'dred')
    if kind=='baph':
        zs=z0+5
        def head(x,y,z):   # козлиная морда: широкий лоб, узкая длинная морда вниз, уши в стороны
            u=U(x,y)-C;v=z-zs;k=np.clip((v+13)/16,.3,1)
            f=(np.abs(u)<5.6*k+.6)&(v<4)&(v>-13)
            f|=((u/6.2)**2+((v-2)/4)**2<1)
            for sg in(1,-1):f|=((u-sg*8)/3.6)**2+((v-1+.25*sg*(u-sg*8))/1.6)**2<1
            f|=(np.abs(u)<1.4)&(v<=-13)&(v>-17)
            return f&paper(x,y,z)
        def horns(x,y,z):
            u=U(x,y)-C;v=z-zs;o=np.zeros_like(u,bool)
            for sg in(1,-1):
                r=np.hypot(u-sg*1.5,v-2);a=np.arctan2(v-2,sg*(u-sg*1.5))
                o|=(r>5.5)&(r<13)&(a>.25)&(a<1.25)&(np.abs(r-(6+(a-.25)*6.5))<2.2-(a-.25)*1.2)
            return o&paper(x,y,z)
        def eyes(x,y,z):u=U(x,y)-C;v=z-zs;return (np.hypot(np.abs(u)-2.6,v+.5)<1.25)&paper(x,y,z)
        def glow(x,y,z):u=U(x,y)-C;v=z-zs;return (np.hypot(u,v-4)<14)&paper(x,y,z)&(fbm(u*.2,v*.2,sd+9)>.45)   # красное зарево за головой
        cs=(c,z0-h+9) ;cm=sigil_wall(ax,c,z0-h+9.5,7.5)
        def text(x,y,z):u=U(x,y)-C;v=z-z0;return (v>-h+2.5)&(v<-h+4.5)&(np.abs(u)<w-5)&(np.abs(u)>9)&(fbm(u*.5,sd,7)>.4)
        s.plane(ax,1.02,glow,'dred');s.plane(ax,1.1,horns,'bone');s.plane(ax,1.15,head,'black');s.plane(ax,1.2,eyes,'e_red')
        s.plane(ax,1.1,lambda x,y,z:cm(x,y,z)&paper(x,y,z),'dred');s.plane(ax,1.05,text,'dred')
    else:
        sx=C-w+h;cm=sigil_wall(ax,(-sx if ax=='x' else sx),z0,h-3)
        def text(x,y,z):   # столбец строк справа от знака
            u=U(x,y)-C;v=z-z0;row=np.floor((v+h)/3.4)
            return (u>-w+2*h-1)&(u<w-4)&(np.abs(v)<h-5)&((v+h)%3.4<1.3)&(fbm(u*.45,row*3+sd,7)>.38)
        def title(x,y,z):u=U(x,y)-C;v=z-z0;return (u>-w+2*h-1)&(u<w-4)&(np.abs(v-(h-6.5))<1.6)&(fbm(u*.8,sd,3)>.3)
        s.plane(ax,1.1,lambda x,y,z:cm(x,y,z)&paper(x,y,z),'dred');s.plane(ax,1.05,text,'black');s.plane(ax,1.05,title,'dred')
    s.add([box((0,0,0),(1.2,1.2,1.2),'dsteel')],(1.6,c,z0+h-3) if ax=='x' else (c,1.6,z0+h-3),sc=1.)   # гвоздь
# ---------------- столовая
def long_table(L=110):
    o=[box((0,0,17),(L,13,1.6),'plank',.4),box((0,0,14),(L-6,10,1.4),'wood',.2)]
    for x in(-L+6,0,L-6):o+=[box((x,s*9,8),(1.8,1.8,8),'wood',.3) for s in(1,-1)]
    return o
def long_bench(L=104,fall=False):
    o=[box((0,0,9),(L,5,1.3),'plank',.3)]+[box((x,0,4.4),(1.6,4,4.4),'wood',.3) for x in(-L+6,0,L-6)]
    return xf(o,rx(1.45),(0,0,4.6)) if fall else o
def meal(sd=0,L=110):
    """еда на столе: миски с похлёбкой, тарелки с костями, кружки, хлеб, огарки; одна кружка опрокинута"""
    rs=np.random.RandomState(sd);o=[];z=18.6
    for x in np.arange(-L+14,L-8,22):
        for sg in(1,-1):
            if rs.rand()<.15:continue
            X=x+rs.uniform(-4,4);Y=sg*rs.uniform(5,8);q=rs.randint(4)
            if q==0:o+=[cone((X,Y,z),(X,Y,z+3.6),3.6,4.6,'plank'),ell((X,Y,z+3.2),(3.9,3.9,.6),'wbrick')]   # миска похлёбки
            elif q==1:o+=[ell((X,Y,z+.4),(4.6,4.6,.6),'clay')]+[cap((X-2,Y+rs.uniform(-1,1),z+1),(X+2,Y+rs.uniform(-1,1),z+1.4),.6,.6,'bone')]   # тарелка с костями
            elif q==2:o+=[ell((X,Y,z+.4),(4.6,4.6,.6),'clay'),ell((X+.5,Y,z+1.6),(3,2,1.4),'dred')]   # мясо
            else:o+=[ell((X,Y,z+.4),(4.6,4.6,.6),'clay')]
            if rs.rand()<.55:mx,my=X+rs.uniform(3,6),Y-sg*rs.uniform(1,3);o+=[cap((mx,my,z),(mx,my,z+6),2.3,2.4,'plank'),tor((mx,my,z+1.5),2.3,.5,'dsteel'),ell((mx,my,z+6),(2.2,2.2,.9),'white')]   # кружка
    for x in(-L*.5,L*.25):o+=[ell((x,rs.uniform(-2,2),z+2.2),(6,3.6,2.6),'wbrick'),ell((x+7,0,z+1.6),(2.6,2.4,1.8),'wbrick')]   # хлеб
    o+=[cap((L*.6,3,z+2.2),(L*.6+7,6,z+2.2),2.2,2.4,'plank'),ell((L*.6+11,8,z+.2),(6,3,.3),'bloodD')]   # опрокинутая кружка, лужа пива
    for k,x in enumerate((-L*.75,0,L*.7)):o+=xf(candles(2,k+30),None,(x,-1,z))
    return o
def stew_pot():
    return [sub(ell((0,0,13),(13,13,11),'dsteel'),box((0,0,24),(16,16,5),'dsteel')),tor((0,0,19),11.2,1.6,'dsteel'),ell((0,0,17.5),(10.5,10.5,2),'wbrick'),cap((-4,-3,18),(10,-12,34),.9,.9,'wood')]+[cap((9*math.cos(a),9*math.sin(a),4),(11*math.cos(a),11*math.sin(a),0),1.4,1.2,'dsteel') for a in(0,2.1,4.2)]
def hearth(): return [box((0,0,4),(18,18,4),'stone',.6)]+[ell((10*math.cos(a),10*math.sin(a),9),(4,3.4,3),'stone') for a in np.arange(8)*math.pi/4]+[cap((-6,-6,9),(6,6,9),2,2,'charw'),cap((-6,6,9),(6,-6,9),2,2,'charw')]+xf(stew_pot(),None,(0,0,8))
def sacks(): return [ell((0,0,8),(8,7,9),'sack'),ell((10,4,7),(7,7,8),'sack'),ell((4,-9,6),(7,6,7),'sack',rz(.4))]
def ham(): return [ell((0,0,4),(9,6,5),'dred'),ell((0,0,4.5),(7,4.6,4.2),'skin'),cap((8,0,4),(14,0,5),1.2,1.2,'bone')]
# ---------------- каменная статуя Бафомета и прочая атрибутика
def statue():
    from chars import pose
    import lore4
    o=lore4.baphomet(pose())
    for q in o:q.m=MI['stone']
    ped=[box((0,0,7),(20,20,7),'stone',.8),box((0,0,15),(16,16,1.6),'mstone',.5)]
    return ped+xf(o,None,(0,0,16.5),1.5)
def skull(): return [ell((0,0,4),(4,3.6,4),'bone'),ell((2.6,0,2.4),(2,2.6,1.8),'bone')]+[ell((3.4,k,4.4),1,'dark') for k in(-1.4,1.4)]
def lectern(): return [cone((0,0,0),(0,0,3),8,7,'wood'),cap((0,0,3),(0,0,26),2.2,2,'wood'),box((0,0,28),(8,10,1.6),'wood',.3,ry(-.4)),box((1,0,30.5),(6,8,1),'black',.2,ry(-.4)),box((1.4,0,31.6),(5,7,.4),'pposter',.1,ry(-.4))]
def weapon_rack(): return [box((0,0,2),(5,22,2),'wood',.3),box((0,0,40),(3,22,1.4),'wood',.3)]+[cap((0,y,3),(0,y+2,48),1,1,'wood') for y in(-15,-5,5,15)]+[box((0,y+2,49),(1,4,5),'dsteel',.2) for y in(-15,5)]+[cone((0,y+2,48),(0,y+2,56),2.4,.3,'dsteel') for y in(-5,15)]
# ---------------- караульная
def stool(): return [cap((0,0,0),(0,0,10),4.6,4.2,'wood'),cone((0,0,10),(0,0,11.4),5.4,5.4,'plank')]
def gong():
    """тревожный гонг: рама из брусьев, бронзовый диск, колотушка (в него бьют стражники при тревоге)"""
    return [box((0,s*20,24),(2,2,24),'wood',.3) for s in(1,-1)]+[box((0,0,49),(2.6,24,2.4),'wood',.3),box((0,0,1.5),(7,24,1.5),'wood',.3),
        cone((-.8,0,28),(.8,0,28),15,15,'gold',0,24),cone((1,0,28),(1.6,0,28),5,5,'rust',0,16),cap((0,s*15,46),(0,s*8,40),.5,.5,'dsteel') if False else cap((0,15,46),(0,8,42),.4,.4,'dsteel'),
        cap((3,-17,4),(5,-10,22),1,1,'wood'),ell((5,-10,23),(2.6,2.6,2.6),'dleather')]
def cot(): return [box((0,0,6),(12,26,1.6),'wood',.3),box((0,0,8.4),(10.5,24,1.4),'cloG' if 'cloG' in MI else 'leather',.6),box((0,-20,10),(9,5,2),'linen' if 'linen' in MI else 'white',.8),box((1,6,9.4),(10,14,1),'dleather',.6,rz(.1))]+[box((s*10,t*24,3),(1.4,1.4,3),'wood',.2) for s in(1,-1) for t in(1,-1)]
def chest(open_=False):
    o=[box((0,0,8),(14,9,8),'plank',.5),box((0,0,8),(14.6,9.6,1),'rust',.2),box((0,0,1),(14.6,9.6,1),'rust',.2),box((9.4,0,9),(1,2.4,3),'gold',.2)]
    if open_:o+=[box((-9,0,22),(14,9,1.6),'plank',.4,ry(-1.2))]+[ell((x,y,16.5),(2.2,2.2,.8),'gold') for x,y in((-6,-3),(-2,2),(3,-4),(6,3),(0,0),(-4,5),(5,-1))]
    else:o+=[sub(ell((0,0,16),(14.4,9.4,5),'plank'),box((0,0,13),(16,11,3),'plank'))]
    return o
def keyboard_w(): return [box((0,0,0),(1.2,14,9),'plank',.3)]+[cap((1.4,y,4),(3,y,0),.4,.4,'dsteel') for y in(-9,-3,3,9)]+[box((2.6,y,-3),(.5,1.2,3),'gold',.2) for y in(-9,3,9)]
# ---------------- столовая
def pantry():
    """полка-кладовая у стены: горшки, кувшины, бутыли, головка сыра"""
    o=[box((0,0,24),(5,22,1.2),'wood',.3),box((0,0,44),(5,22,1.2),'wood',.3),box((0,0,4),(5,22,1.2),'wood',.3)]+[box((0,s*21,25),(5,1.2,25),'wood',.3) for s in(1,-1)]
    rs=np.random.RandomState(3)
    for z in(5.2,25.2,45.2):
        for y in np.arange(-17,18,7.5):
            q=rs.randint(4)
            if q==0:o+=[cone((0,y,z),(0,y,z+8),3.2,2.2,'clay'),cap((0,y,z+8),(0,y,z+10),1.4,1.4,'clay')]
            elif q==1:o+=[cap((0,y,z),(0,y,z+7),2.2,2.2,'glassG'),cap((0,y,z+7),(0,y,z+11),.9,.8,'glassG')]
            elif q==2:o+=[cone((0,y,z),(0,y,z+4),4,4,'gb_cream' if 'gb_cream' in MI else 'tan')]
            else:o+=[ell((0,y,z+4),(3.4,3.4,4),'clay')]
    return o
def ham_rack():
    """перекладина на стене с подвешенными окороками и связками лука"""
    o=[cap((2,-22,58),(2,22,58),1.2,1.2,'wood')]+[cap((5,s*22,58),(0,s*22,58),.8,.8,'dsteel') for s in(1,-1)]
    for k,y in enumerate((-15,-5,5,15)):
        o+=[cap((4,y,57),(4,y,50),.3,.3,'wood')]
        if k%2==0:o+=[ell((4,y,42),(5,4.4,8),'dred'),ell((4,y,42),(4,3.4,7),'skin'),cap((4,y,50),(4,y,52),1,1,'bone')]
        else:o+=[ell((4,y+dz*.3,46-dz*2),(2.2,2.2,2.2),'gb_cream' if 'gb_cream' in MI else 'tan') for dz in range(4)]
    return o
def counter(L=50): return [box((0,0,16),(10,L,16),'plank',.4),box((0,0,32.6),(11.5,L+2,1.6),'wood',.3)]
# ---------------- оружейная и артефакты
def shield_w(sd=0):
    """круглый щит на стене x=0 (ось x - наружу из стены)"""
    return [cone((0,0,0),(3,0,0),13,12,'plank' if sd%2 else 'dsteel',0,20),tor((3,0,0),12.5,1.2,'rust',(1,0,0)),ell((3.6,0,0),(1.6,3.4,3.4),'dsteel')]
def armor_stand(horned=False):
    o=[cone((0,0,0),(0,0,2),9,9,'wood'),cap((0,0,2),(0,0,40),1.6,1.6,'wood'),cap((0,-12,40),(0,12,40),1.4,1.4,'wood'),
       ell((0,0,36),(8,11,12),'dsteel'),ell((0,0,30),(8.5,11.5,6),'rust'),ell((0,s*12,42),(5,6,4),'dsteel') if False else ell((0,11,42),(5,6,4),'dsteel'),ell((0,-11,42),(5,6,4),'dsteel'),
       cone((0,0,22),(0,0,28),11,9,'cloB' if 'cloB' in MI else 'dleather'),ell((0,0,52),(6,6,7),'dsteel'),box((5.2,0,52),(1,4,1),'void',.1)]
    if horned:o+=[cap((0,s*5,56),(-3,s*12,64),1.8,.5,'bone') for s in(1,-1)]
    return o
def pedestal(): return [box((0,0,2),(12,12,2),'stone',.6),cap((0,0,4),(0,0,26),7,6,'stone'),box((0,0,27),(10,10,1.6),'mstone',.5)]
def art_skull(): return [ell((0,0,5),(5,4.6,5),'glassP'),ell((3.2,0,2.6),(2.6,3.4,2.2),'glassP')]+[ell((4.4,k,5.4),1.3,'e_pur') for k in(-1.8,1.8)]
def art_helm(): return [ell((0,0,6),(7,7,7),'dsteel'),box((0,0,1.2),(7.4,7.4,1.2),'gold',.3),box((6.4,0,6),(1,5,1.2),'void',.1)]+[cap((0,s*6,8),(-4,s*14,18),2.2,.4,'bone') for s in(1,-1)]
def art_dagger(): return [box((0,0,1.6),(9,9,1.6),'dred',.8),box((0,0,3.6),(1.2,7,.5),'black',.2),box((0,0,3.8),(.4,6.5,.4),'e_red',.1),box((0,8.4,3.6),(3.6,1,.8),'gold',.2),cap((0,9,3.6),(0,14,3.6),1,1,'dleather')]
def art_orb(): return [cone((0,0,0),(0,0,3),4,3,'gold'),ell((0,0,8),(5.4,5.4,5.4),'e_blu')]+[cap((5*math.cos(a),5*math.sin(a),2),(3*math.cos(a),3*math.sin(a),9),.6,.6,'gold') for a in(0,2.1,4.2)]
def art_tome(): return [box((0,0,2.4),(7,9,2.4),'black',.4),box((0,0,2.4),(6.4,8.4,2.6),'pposter',.2),box((0,0,4.9),(5,6.5,.3),'e_red',.1)]+[cap((s*7.5,-10,2.4),(s*7.5,10,2.4),.7,.7,'dsteel') for s in(1,-1)]
# ================= ещё декор логова (второй проход): ставится во все комнаты lore4.py
def _m(n,fb): return n if n in MI else fb
def sigil_paint(s,ax,c,z0,R,m='red',d=.7):
    m=_m(m,'dred')
    """печать, намалёванная краской прямо на стене (та же печать со скалы)"""
    s.plane(ax,d,sigil_wall(ax,c,z0,R),m)
def sigil_rug(s,cx,cy,R,m='gold'):
    """ковёр с вышитой печатью: тёмно-красное полотно, печать нитью"""
    s.plane('z',1.0,lambda x,y,z:(np.abs(x-cx)<R*1.15)&(np.abs(y-cy)<R*1.15),'dred')
    s.plane('z',1.05,lambda x,y,z:((np.abs(np.abs(x-cx)-R*1.05)<1.6)&(np.abs(y-cy)<R*1.05))|((np.abs(np.abs(y-cy)-R*1.05)<1.6)&(np.abs(x-cx)<R*1.05)),m)
    def uv(x,y):dx,dy=x-cx,y-cy;return (dx-dy)*.70711/R,(-dx-dy)*.70711/R
    s.plane('z',1.1,lambda x,y,z:sig_at(*uv(x,y))[0],m)
def cobweb(s,corner,z0,R=26):
    """паутина в углу под потолком: corner=(cx,cy) угол комнаты в единицах (стена x=cx и стена y=cy)"""
    cx,cy=corner
    def w(a,b):
        r=np.hypot(a,b)+1e-3;th=np.arctan2(b,a);rad=(np.abs((th*7/np.pi)%1-.5)>.43);ring=np.abs((r+2*np.sin(th*9))%7-3.5)<.5
        return (r<R)&(rad|ring)&(a>0)&(b>0)
    s.plane('x',.5,lambda x,y,z:(np.abs(x-cx)<1)&w(np.abs(y-cy),z0-z) if True else 0,_m('web','white'))
    s.plane('y',.5,lambda x,y,z:w(np.abs(x-cx),z0-z),_m('web','white'))
def candelabra(h=44):
    o=[cone((0,0,0),(0,0,3),7,6,'dsteel'),cap((0,0,3),(0,0,h),1.1,1,'dsteel'),cap((0,-9,h-6),(0,9,h-6),.9,.9,'dsteel')]
    for y,z in((-9,h-6),(0,h),(9,h-6)):o+=[cone((0,y,z),(0,y,z+1.2),2.4,2.4,'dsteel'),cap((0,y,z+1),(0,y,z+6),1.1,1.1,_m('wax','white')),ell((0,y,z+7.4),(.8,.8,1.6),'e_yel')]
    return o
def robe_pegs():
    """планка с крючками на стене x=0 и три красные робы культистов"""
    o=[box((1,0,62),(1,24,1.6),'wood',.3)]
    for k,y in enumerate((-16,0,16)):
        o+=[cap((1,y,62),(4,y,64),.5,.5,'dsteel'),cone((3,y,58),(3,y,30+k*2),3,7.5,_m('crobe','dred')),ell((3,y,59),(3,4,3),_m('crobe','dred'))]
    return o
def goat_trophy():
    """козий череп с рогами на деревянном щите (на стене x=0)"""
    return [box((.8,0,0),(.8,9,11),'wood',.4),ell((4,0,1),(3.6,4.2,5.4),'bone'),ell((6,0,-4),(2.4,2.6,3.2),'bone')]+[ell((6.6,k,2),.9,'dark') for k in(-1.8,1.8)]+\
        [cap((3,s*3,4),(4,s*10,10),1.8,.9,_m('horn','bone')) for s in(1,-1)]+[cap((4,s*10,10),(6,s*12,4),.9,.3,_m('horn','bone')) for s in(1,-1)]
def chains_w(n=3):
    """цепи с кандалами на стене x=0"""
    o=[]
    for k in range(n):
        y=(k-(n-1)/2)*12;o+=[cap((1,y,70),(3,y,70),1,1,'dsteel')]
        for i in range(9):o+=[tor((3,y,68-i*3.2),1.4,.45,'dsteel',(1,0,0) if i%2 else (0,1,0))]
        o+=[tor((3,y,38),3,.9,'rust',(0,1,0))]
    return o
def firewood(): return [cap((-12,y,3+z*5.2),(12,y,3+z*5.2),2.8,2.6,'bark' if (y+z)%2 else 'wood') for z in range(3) for y in np.arange(-10+z*2.5,11-z*2.5,5.4)]
def bucket(): return [cone((0,0,0),(0,0,9),4.4,5.4,'plank'),tor((0,0,2),4.6,.5,'rust'),tor((0,0,8),5.4,.5,'rust'),ell((0,0,8.4),(4.8,4.8,.4),'water'),cap((-5,0,9),(5,0,13),.3,.3,'dsteel')]
def plate_pile():
    o=[cone((0,0,k*1.1),(0,0,k*1.1+1),5,5.6,_m('clay','plank')) for k in range(6)]
    return o+[cap((9,2,0),(9,2,7),2.4,2.4,'wood'),cap((11.6,2,5),(11.6,2,2),.6,.6,'wood'),cap((7,-7,2.4),(13,-7,2.4),2.4,2.4,'wood',)]
def rat(): return [ell((0,0,2),(4,2,2),'dark'),ell((4,0,2.4),(2,1.5,1.5),'dark'),ell((5.6,0,2.4),.5,'e_red' if False else 'black'),cap((-4,0,1.4),(-11,3,.6),.6,.2,'skin')]
def hay(): return [ell((0,0,3),(16,12,4),_m('grain','sack')),ell((6,-4,5),(9,7,4),_m('grain','sack'))]
def dummy():
    """учебное чучело: шест, мешок-туловище, перекладина-руки, голова-мешок с намалёванным глазом"""
    return [cone((0,0,0),(0,0,3),8,7,'wood'),cap((0,0,3),(0,0,52),1.4,1.4,'wood'),ell((0,0,34),(6,8,12),'sack'),cap((0,-14,40),(0,14,40),1.2,1.2,'wood'),
            ell((0,0,51),(5,5,6),'sack'),ell((4.4,1.6,52),1.2,'dred'),cap((5,-5,30),(-3,4,38),.6,.6,'dleather'),box((5.6,0,34),(.4,3,5),'dred',.1)]
def anvil(): return [box((0,0,7),(7,6,7),'wood',.5),box((0,0,16),(4,3.4,2),'iron' if 'iron' in MI else 'dsteel',.4),box((0,0,19.6),(11,4.4,1.8),'iron' if 'iron' in MI else 'dsteel',.3),cone((11,0,19.6),(19,0,20),3.6,.6,'iron' if 'iron' in MI else 'dsteel'),cap((-4,8,22),(6,12,22),.8,.8,'wood'),box((6,12.5,22),(2.4,1.4,1.4),'dsteel',.2)]
def grindstone(): return [box((0,s*7,7),(2,1.4,7),'wood',.3) for s in(1,-1)]+[box((0,0,1),(9,9,1),'wood',.3),cone((0,-3,16),(0,3,16),9,9,'stone',0,24),cap((0,-9,16),(0,9,16),.8,.8,'dsteel'),cap((0,9,16),(5,11,12),.6,.6,'dsteel')]
def spear_barrel(): return barrel_()+[cap((x,y,10),(x*1.6,y*1.6,64),.7,.7,'wood') for x,y in((-3,-2),(2,-3),(3,2),(-2,3),(0,0))]+[cone((x*1.6,y*1.6,62),(x*1.7,y*1.7,72),2,.2,'dsteel') for x,y in((-3,-2),(2,-3),(3,2),(-2,3),(0,0))]
def barrel_():
    import world;return world.barrel()
def bookstack(n=4,sd=0):
    rs=np.random.RandomState(sd);z=0;o=[]
    for k in range(n):
        h=rs.uniform(1.4,2.4);o+=[box((rs.uniform(-1,1),rs.uniform(-1,1),z+h),(rs.uniform(4.5,6),rs.uniform(6,8),h),rs.choice(['dred','black','dleather','dgreen' if 'dgreen' in MI else 'dleather']),.3,rz(rs.uniform(-.5,.5)))];z+=2*h
    return o
def shrine():
    """малый алтарь у стены: каменная тумба, плита с печатью, черепа, свечи, чаша с кровью"""
    o=[box((0,0,10),(8,20,10),'stone',.6),box((0,0,20.8),(9.5,21.5,1),'mstone',.4),box((-7,0,30),(1.4,14,10),'stone',.4),
       ell((3,-12,23.6),(3,2.8,3),'bone'),ell((3,12,23.6),(3,2.8,3),'bone'),cone((3,0,21.8),(3,0,25),5,3,'dsteel'),ell((3,0,25.2),(4.6,4.6,.6),'dred')]
    for y in(-16,-6,6,16):o+=[cap((5,y,21.8),(5,y,26+abs(y)/4),1,1,_m('wax','white')),ell((5,y,27.6+abs(y)/4),(.7,.7,1.4),'e_yel')]
    return o
def skull_pile(n=7,sd=0):
    rs=np.random.RandomState(sd);o=[]
    for k in range(n):
        x,y=rs.uniform(-7,7),rs.uniform(-7,7);z=0 if k<5 else 6;a=rs.uniform(0,6.3)
        o+=xf([ell((0,0,4),(4,3.6,4),'bone'),ell((2.6,0,2.4),(2,2.6,1.8),'bone'),ell((3.4,-1.4,4.4),1,'dark'),ell((3.4,1.4,4.4),1,'dark')],rz(a),(x,y,z))
    return o
def table_clutter(): return [box((0,0,17),(16,11,1.6),'plank',.4)]+[cap((a*13,c*8,0),(a*13,c*8,16),1.6,1.6,'wood') for a in(1,-1) for c in(1,-1)]+bookstack(3,5)[:0]+\
    xf(bookstack(3,7),None,(-7,-3,18.6))+[cap((6,4,18.6),(6,4,23),1,1,_m('wax','white')),ell((6,4,24.4),(.7,.7,1.4),'e_yel'),box((3,-5,18.9),(5,4,.3),'pposter',.1,rz(.4)),ell((10,-4,20),(2.6,2.6,2.2),'bone')]

def big_rug(s,cx,cy,hx,hy,R,m='gold'):
    """огромный ковёр культа: тёмно-красное полотно hx x hy (половины, в единицах), двойная кайма с зубцами, бахрома по краям,
    уголки-ромбы и в середине вышитая печать со скалы радиусом R"""
    ax=lambda x:np.abs(x-cx);ay=lambda y:np.abs(y-cy)
    s.plane('z',1.0,lambda x,y,z:(ax(x)<hx)&(ay(y)<hy),'dred')
    def frame(x,y,d,w):
        a,b=ax(x),ay(y);return ((np.abs(a-(hx-d))<w)&(b<hy-d+w))|((np.abs(b-(hy-d))<w)&(a<hx-d+w))
    def teeth(x,y):   # зубчатая полоса между каймами
        a,b=ax(x),ay(y);d=hx-9;e=hy-9
        tx_=(np.abs(b-e)<2.6)&(a<d)&(((x-cx)%8<4)^((b-e)>0));ty_=(np.abs(a-d)<2.6)&(b<e)&(((y-cy)%8<4)^((a-d)>0))
        return tx_|ty_
    s.plane('z',1.05,lambda x,y,z:frame(x,y,4,1.4)|frame(x,y,14,1.1)|teeth(x,y),m)
    s.plane('z',1.05,lambda x,y,z:((ax(x)>hx-.1)&(ax(x)<hx+3.2)&(ay(y)<hy)&((y%3)<1.4)),'linen' if 'linen' in MI else 'white')   # бахрома на коротких краях
    for sx in(1,-1):
        for sy in(1,-1):
            qx,qy=cx+sx*(hx-26),cy+sy*(hy-26)
            s.plane('z',1.1,lambda x,y,z,qx=qx,qy=qy:(np.abs(x-qx)+np.abs(y-qy)<9)&(np.abs(x-qx)+np.abs(y-qy)>5),m)
    s.plane('z',1.08,lambda x,y,z:np.hypot(x-cx,y-cy)<R*.98,'bloodD')   # тёмный круг под печатью
    def uv(x,y):dx,dy=x-cx,y-cy;return (dx-dy)*.70711/R,(-dx-dy)*.70711/R
    s.plane('z',1.12,lambda x,y,z:sig_at(*uv(x,y))[0],m)
