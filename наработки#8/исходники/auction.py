# -*- coding: utf-8 -*-
"""Аукцион: интерьер лавки в угловом доме с вывеской (комната auction) и значки товаров для окна торговли.
Запуск: python auction.py [папка вывода]  (по умолчанию ../игра/assets)"""
from lobby import *
import json,shutil,functools as ft
# ================= материалы
def parqt(P,N):
    """паркет «ёлочкой»-квадратами: блоки по 4 планки, направление чередуется шахматкой"""
    x=P[:,0]+4000;y=P[:,1]+4000;B=20.;bx=np.floor(x/B);by=np.floor(y/B);alt=(bx+by)%2>0
    u=np.where(alt,x,y);v=np.where(alt,y,x);pl=np.floor((u%B)/5.);seam=((u%5.)<.7)|((v%B)<.7)
    q=h2(bx*4+pl,by,21);m=.74+.26*q+.12*(vn(v*.15,u*.9,22)-.5);m=np.where(seam,.42,m);return m,None
mat('parq','140b0c 2c1714 4b2a1e 6e4128 935c34 b8804a',tex=parqt)
def wpapt(P,N):
    """обои с дамасским узором над резными деревянными панелями, сверху карниз"""
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0])+600;z=P[:,2]
    st=(u%14)<7;d=np.abs(((u+7)%14)-7)+np.abs(((z+4)%14)-7);dam=(d<3.2)&((d>1.6)|(d<.6))
    m=np.where(st,.80,.70)+.05*fbm(u*.05,z*.05,30);m=np.where(dam,.95,m)
    pan=z<30;fr=pan&(((u%26)<2.2)|((u%26)>23.8)|(z<5)|(np.abs(z-27)<2.2));rail=np.abs(z-31.5)<1.6;crown=z>WH-5
    o=np.where(pan|rail|crown,MI['wood'],-1);m=np.where(pan,.62+.12*vn(u*.4,z*.1,31),m);m=np.where(fr|rail|crown,.86,m);m=np.where(z<2.4,.35,m)
    o=np.where((np.abs(z-31.5)<.6)|(np.abs(z-(WH-5))<.7),MI['gold'],o);return m,o
WH=100
mat('wpap','0a1513 112420 1a3530 26493f 356050 4c7a62',tex=wpapt)
def rugt(P,N):
    """ковёр: бордовое поле, золотая кайма, синие медальоны"""
    x=P[:,0]-RC[0];y=P[:,1]-RC[1];ax=np.abs(x)/RW[0];ay=np.abs(y)/RW[1];e=np.maximum(ax,ay)
    m=.72+.1*fbm(x*.1,y*.1,40);o=np.full(len(x),-1)
    bord=(e>.86)&(e<.95);o=np.where(bord,MI['gold'],o);o=np.where(e>=.95,MI['blue'],o)
    rx_,ry_=x/RW[0]*6,y/RW[1]*6;md=np.abs(np.abs(rx_)-np.abs(ry_)) ;med=(np.hypot(x/RW[0],y/RW[1])<.42)&(np.abs(np.hypot(x/RW[0],y/RW[1])*10%2-1)<.35)
    o=np.where(med&(e<.8),MI['gold'],o);dots=(e<.8)&(((np.floor(rx_*2)+np.floor(ry_*2))%2)<1)&(np.hypot(x/RW[0],y/RW[1])>.5)&((np.abs(x)%9<1.4)&(np.abs(y)%9<1.4))
    o=np.where(dots,MI['blue'],o);m=np.where(bord,.78,m);return m,o
RC=(4.0*T,4.45*T);RW=(2.05*T,1.85*T)
mat('rug','12060f 2a0a17 4a0f1d 701a24 952c2e b84a3f',tex=rugt)
mat('velvet','12040c 26081a 410c22 63142c 862236 a83a44')
mat('marble','1b1a24 3a3a46 656470 9a979c c9c4c2 eeeae2')
mat('brass','2a160c 5a3417 8f5a22 c98a33 efc659 fff2b4',.5)
mat('glass','1c2c44 2e4a6a 4c7898 7eaec4 b4dce6 e6fafc',.6)
mat('chip','2a160c 5a3417 8f5a22 c98a33 ebc067 f8e2a0')
mat('shell','0b130d 15261a 213e25 335c32 4c7d3e 74a252')
mat('turt','101a0e 223417 3a5222 577530 7d9a42 a8c060')
mat('pinkfur','2a1420 52283c 84445c b0687a d494a0 f2c4c8')
mat('e_elx','b0201c f04a24 ff9a3a ffe090',emit=1,pri=1)
# ================= мебель лавки
def counter(L=80):
    """прилавок: тёмное дерево с филёнками, полированная столешница с латунной кромкой, витрина под стеклом"""
    o=[box((0,0,10),(10,L,10),'wood',.6),box((0,0,21),(12,L+2,1.4),'plank',.4),box((-12.3,0,21),(.5,L+2,1.2),'brass',.2),box((-10.4,0,2),(.6,L,2),'dleather')]
    for y in np.arange(-L+12,L-6,20.):o+=[box((-10.2,y,10),(.4,8,6.5),'plank',.6),box((-10.5,y,10),(.2,9,7.2),'brass',.2)]
    return o
def counter_wares():
    """на прилавке: весы, сундучок с монетами, гроссбух, колокольчик, свеча"""
    o=[cone((0,-22,22.4),(0,-22,25),3,1.6,'brass'),cap((0,-22,25),(0,-22,40),.6,.6,'brass'),cap((0,-31,39),(0,-13,39),.5,.5,'brass')]
    for y in(-31,-13):o+=[cap((0,y,39),(0,y,33),.2,.2,'brass'),cone((0,y,32),(0,y,33),4,4,'brass')]
    o+=[ell((0,-31,33.6),(2.4,2.4,1),'gold'),box((-1,8,26),(6,8,4),'wood',.6),box((-1,8,30.6),(6.4,8.4,.8),'brass',.2),box((-1,8,31),(5,7,.6),'gold')]
    o+=[ell((-1+a,8+b,31.6),1.3,'gold') for a,b in((-2,-3),(1,-1),(-1,2),(2,3),(0,0))]
    return o
def jar(x,y,z,m,k=0):
    r=[(cone((x,y,z),(x,y,z+7),2.6,2.4,m),cap((x,y,z+7),(x,y,z+8.5),1.4,1.4,'cork')),(cap((x,y,z),(x,y,z+5),2.4,2.4,m),cone((x,y,z+5),(x,y,z+9),2.4,.8,m)),
       (ell((x,y,z+3),(2.6,2.6,3),m),cap((x,y,z+5),(x,y,z+8),.8,.8,m)),(box((x,y,z+3),(2.2,2.2,3),m,.4),box((x,y,z+6.4),(2.4,2.4,.5),'brass'))][k%4]
    return list(r)
mat('cork','2a160c 4a2a16 6a4224 8a5c34 aa7a48 c89a64')
POT=['e_red','e_grn','e_blu','e_pur','e_yel','glass','gold','e_red']
def shop_shelf(w=22,seed=1,books=False):
    """высокий стеллаж с товаром: банки, зелья, свёртки и книги по полкам"""
    rs=np.random.RandomState(seed);o=[box((-.5,0,33),(6,w,.8),'wood',.2)]
    o+=[box((0,s*w,34),(6,1.5,34),'wood',.3) for s in(1,-1)]+[box((0,0,68),(7,w+2,1.6),'wood',.3),box((1,0,70.5),(6,w+1,1),'gold',.2)]
    for z in(2,17,33,50):
        o.append(box((0,0,z),(6,w,1),'plank',.2))
        y=-w+3.5
        while y<w-3:
            k=rs.randint(0,6)
            if k<4:o+=jar(1,y,z+1,POT[rs.randint(0,len(POT))],k);y+=rs.uniform(5.6,7)
            elif k==4 and z>2:
                n=rs.randint(3,6)
                for i in range(n):o.append(box((1,y+i*2.1,z+1+5),(4,1,5+rs.uniform(-1,1)),('red','blue','dgreen','dleather','purple')[rs.randint(0,5)],.2))
                y+=n*2.1+1.5
            else:o+=[cap((1,y,z+3),(1,y+5,z+3),2.4,2.4,'tan'),tor((1,y+2.5,z+3),2.5,.4,'leather',(0,1,0))];y+=7
    return o
def vitrine():
    """шкаф-кабинет у входа: тёмное дерево с резным верхом, бордовая бархатная задняя стенка, открытые полки с диковинами,
    стекло обозначено только тонкими бликами по фасаду, чтобы вещи внутри были видны"""
    w=10;o=[box((0,0,3),(7.4,w+1.4,3),'wood',.5),box((-.4,0,6.4),(7,w+1,.5),'gold',.2)]
    o+=[box((5.4,0,36),(.9,w,30),'velvet',.2)]+[box((a*5.4,b*(w+.2),36),(1.1,1.1,30),'wood',.2) for a in(1,-1) for b in(1,-1)]
    o+=[box((0,0,67),(7.6,w+1.6,1.6),'wood',.3),box((-.2,0,69.2),(7,w+1,.7),'gold',.2),ell((0,0,70),(4,w-1,4.5),'wood'),ell((-.5,0,71.5),(2,2,2),'gold')]
    o+=[box((0,0,z),(6,w,.6),'plank',.2) for z in(22,40,56)]+[box((-6.1,0,z+.8),(.3,w,.3),'gold',.1) for z in(22,40,56)]
    # полка 1 (низ): кубок и сундучок
    o+=[cone((-1,-4,7),(-1,-4,8.4),2.4,1,'gold'),cap((-1,-4,8.4),(-1,-4,11),.6,.6,'gold'),cone((-1,-4,11),(-1,-4,15),1.4,3.2,'gold'),
        box((-.5,4,9.6),(3.2,3.6,2.6),'dleather',.4),box((-.5,4,12.4),(3.4,3.8,.5),'gold',.1)]
    # полка 2: светящийся хрустальный шар на подставке и маленькая корона
    o+=[cone((-1,-3.5,22.6),(-1,-3.5,24.4),2.4,1.6,'gold'),ell((-1,-3.5,27),(2.6,2.6,2.6),'e_blu'),
        cone((-1,4.2,22.6),(-1,4.2,25.4),3,3.2,'gold')]+[cone((-1,4.2+3*math.cos(t),25.4),(-1,4.2+3*math.cos(t),27.6),.8,.1,'gold') for t in(0,1.6,3.1,4.7)]+[ell((-3.6,4.2,24.2),.6,'e_red')]
    # полка 3: раскрытая книга и пара зелий
    o+=[box((-1,-3.6,41.2),(2.6,3.6,.6),'dleather',.2),box((-1.2,-5,42),(2.4,1.6,.4),'white',.1,),box((-1.2,-2.2,42),(2.4,1.6,.4),'white',.1)]
    o+=jar(-1,3,40.6,'e_grn',2)+jar(-1,6.4,40.6,'e_pur',0)
    # верхняя полка: друза кристаллов
    o+=[cone((-1,y,56.6),(-1+dx,y+dy,56.6+h),1.3,.1,'e_blu') for y,dx,dy,h in((-2,0,0,7),(-3,-.6,-1.4,5),(-1,.4,1.2,5.5),(2.6,0,0,4.5),(4,.4,1,3.4))]
    # стекло: тонкие блики по фасаду
    o+=[cap((-6.3,-w+2,12),(-6.3,-w+6,20),.18,.18,'white'),cap((-6.3,-w+3,30),(-6.3,-w+8,38),.18,.18,'white'),cap((-6.3,w-6,44),(-6.3,w-2,52),.18,.18,'white')]
    return o
def weapon_wall():
    """на стене: щит с гербом и скрещённые мечи, ниже стойка с алебардами"""
    o=[ell((0,0,58),(1.4,11,13),'blue'),tor((.6,0,58),10.6,1,'gold',(1,0,0)),cap((1.4,0,50),(1.4,0,66),.9,.9,'gold'),cap((1.4,-6,58),(1.4,6,58),.9,.9,'gold')]
    for s in(1,-1):o+=[cap((2,s*16,40),(2,-s*12,76),.8,.6,'steel'),cap((2,s*13,44),(2,s*19,46),.9,.9,'gold'),cap((2,s*17,40),(2,s*18.6,37),1.,1.,'leather')]
    o+=[box((5,0,2),(4,16,2),'wood',.4),box((5,0,26),(4,16,1),'wood',.3)]+[cap((5,y,2),(5,y,58),.6,.6,'wood') for y in(-11,0,11)]
    o+=[Pr(lambda p,y=y:np.maximum(np.maximum(np.abs(p[:,0]-5)-.5,np.abs(p[:,1]-y-2.2)-2.6+0*p[:,2]),np.abs(p[:,2]-60)-4.5+np.abs(p[:,1]-y-2.2)*.6)*.7,'steel',(5,y,60),7) for y in(-11,0,11)]
    return o
def sconce(): return [box((0,0,0),(.8,2.4,4),'brass',.3),cap((0,0,-1),(5,0,1),.5,.5,'brass')]+lantern((6,0,1),.7)
def chandelier(r=16):
    o=[cap((0,0,WH+4),(0,0,82),.4,.4,'dsteel'),tor((0,0,72),r,1,'brass'),tor((0,0,72),r*.55,.8,'brass'),ell((0,0,76),(3,3,5),'brass')]
    for k in range(8):
        a=k*math.pi/4;c=V(r*math.cos(a),r*math.sin(a),72);o+=[cap((0,0,80),tuple(c),.4,.4,'brass'),cone(tuple(c),tuple(c+V(0,0,1.4)),1.8,1.8,'brass'),cap(tuple(c+V(0,0,1.4)),tuple(c+V(0,0,4.4)),.7,.7,'white')]
    return o
def candelabra():
    o=[cone((0,0,0),(0,0,3),5,4,'brass'),cap((0,0,2),(0,0,38),.9,.7,'brass'),ell((0,0,20),(1.6,1.6,2.4),'brass'),ell((0,0,38),(1.8,1.8,1.6),'brass')]
    for a in(0,2.1,4.2):
        c=V(7*math.cos(a+.4),7*math.sin(a+.4),38);o+=[cap((0,0,36),tuple(c),.5,.5,'brass'),cone(tuple(c),tuple(c+V(0,0,1.2)),1.6,1.6,'brass'),cap(tuple(c+V(0,0,1.2)),tuple(c+V(0,0,5)),.7,.7,'white')]
    return o
def armor_stand():
    o=[box((0,0,1.5),(8,8,1.5),'wood',.4),cap((0,0,2),(0,0,38),1,1,'wood'),cap((0,-9,30),(0,9,30),.8,.8,'wood')]
    o+=[sub(ell((0,0,30),(6,8,11),'steel'),box((0,0,16),(10,10,6),'steel')),tor((0,0,22),6.4,.6,'gold'),ell((0,-8.4,32),(3.4,3.6,3),'steel'),ell((0,8.4,32),(3.4,3.6,3),'steel')]
    o+=[sub(ell((0,0,43),(4.4,4.4,5.4),'steel'),box((-4,0,43),(1.2,3,.6),'steel')),cone((0,0,47),(0,0,52),1,.2,'gold'),box((-4.2,0,43),(.4,2.6,.5),'void')]
    o+=[cone((0,0,8),(0,0,19),9,6.2,'bannerR'),tor((0,0,19),6,.6,'gold')]
    return o
def round_table():
    o=[cap((0,0,0),(0,0,16),1.4,1.4,'wood'),cone((0,0,0),(0,0,2),6,4,'wood'),cone((0,0,8),(0,0,17),13,13.6,'velvet'),cone((0,0,17),(0,0,17.6),13.6,13.6,'velvet'),tor((0,0,9),13.2,.5,'gold')]
    for k,(a,r,m) in enumerate(((0,6,'e_grn'),(1.6,7,'e_pur'),(3.1,5,'e_blu'),(4.5,7,'e_red'))):o+=jar(r*math.cos(a),r*math.sin(a),17.6,m,k)
    return o
def pedestal():
    """постамент: мраморная тумба, латунный пояс, бархатная подушка"""
    return [box((0,0,1.5),(10,10,1.5),'marble',.4),box((0,0,9),(7.5,7.5,6.5),'marble',.6),box((0,0,15.8),(9,9,1),'brass',.3),box((0,0,17.6),(8.4,8.4,1),'marble',.3),
            ell((0,0,19.6),(7,7,1.8),'velvet'),box((7.8,0,5),(.4,4,1.8),'white'),box((8.1,0,5),(.2,3.4,1.2),'brass')]
def stanchion(): return [cone((0,0,0),(0,0,1.6),3,2.6,'brass'),cap((0,0,1),(0,0,15),.6,.6,'brass'),ell((0,0,16),(1.4,1.4,1.4),'brass')]
def rope(a,b,sag=3.5,n=10):
    a=V(*a);b=V(*b);pts=[a+(b-a)*t-V(0,0,sag*math.sin(math.pi*t)) for t in np.linspace(0,1,n+1)]
    return [cap(tuple(pts[i]),tuple(pts[i+1]),.7,.7,'velvet') for i in range(n)]
def plant_pot(): return [cone((0,0,0),(0,0,11),5,7,'wbrick'),tor((0,0,11),7,.9,'brass')]
def door_in(y,w=15,H=34):
    """дверь лавки на стене x=0: арка в каменной обводке, дубовые створки, коврик у порога"""
    return dict(y=y,w=w,H=H)
# ================= товары (локальные координаты: подушка постамента на z=0)
def it_chips():
    """«Чухарики со вкусом густой анархии»: пакет чипсов, чёрная полоса и знак анархии"""
    o=[ell((0,0,8),(2.6,6.4,8),'red'),box((0,0,15.6),(2.2,6.6,.8),'steel',.2),box((0,0,.6),(2.2,6.6,.8),'steel',.2),box((0,0,8),(2.5,6.5,2.4),'black',.4)]
    o+=[tor((2.4,0,11),2.4,.45,'e_yel',(1,0,0)),cap((2.6,-2,9),(2.6,0,13.4),.45,.45,'e_yel'),cap((2.6,2,9),(2.6,0,13.4),.45,.45,'e_yel'),cap((2.6,-1.6,10.6),(2.6,1.6,10.6),.4,.4,'e_yel')]
    o+=[ell((3+a,b,c),(1.6,1.4,.4),'chip',rz(a)) for a,b,c in((2,4,.5),(3,-3,.4),(1.5,-6,.6))]
    return o
def it_turtle():
    """черепэшке «Къш»: маленькая гордая черепашка в красной бандане"""
    o=[ell((0,0,3.4),(6,4.8,3.6),'shell'),tor((0,0,1.6),5.6,.7,'turt'),ell((0,0,5.8),(2.4,2.4,1.4),'turt')]
    o+=[ell((3.4*math.cos(a),3*math.sin(a),4.6),(1.6,1.6,1),'turt') for a in np.arange(0,6.2,1.05)]
    o+=[ell((7.2,0,3.2),(2.4,2,2.2),'turt'),ell((8.6,-1,4),(.6,.6,.6),'white'),ell((8.6,1,4),(.6,.6,.6),'white'),ell((9,-1,4),(.3,.3,.3),'black'),ell((9,1,4),(.3,.3,.3),'black'),
        tor((6.2,0,3.4),2.1,.6,'red',(1,0,0)),cap((5.6,1.6,4),(4,3,5.6),.5,.2,'red')]
    o+=[ell((a*4,b*3.8,.8),(1.4,1.2,.9),'turt') for a in(1,-1) for b in(1,-1)]+[cap((-5.6,0,2),(-7.6,0,1.4),.6,.2,'turt')]
    return o
def it_brd():
    """«брдыщ и шлепшлеп»: шипастая дубина и пара пушистых тапок"""
    o=[cap((-7,-6,1.6),(4,8,3.4),1,2.6,'wood'),tor((-5.4,-4,1.9),1.2,.4,'leather',(1,1.3,0))]
    o+=[cone(tuple(V(-1,2,2.6)+V(*d)*1.8),tuple(V(-1,2,2.6)+V(*d)*3.6),.7,.1,'steel') for d in((1,-.7,0),(-1,.7,0),(0,0,1),(.7,1,.5),(-.7,-1,.5))]
    o+=[cone(tuple(V(2.6,6,3.2)+V(*d)*2.4),tuple(V(2.6,6,3.2)+V(*d)*4.2),.7,.1,'steel') for d in((1,-.7,0),(-1,.7,0),(0,0,1),(.6,.4,.8))]
    for s in(1,-1):o+=[ell((5+s*.6,-s*4.4-1,1.2),(4.4,2.2,1.2),'pinkfur',rz(.3)),ell((7+s*.6,-s*4.4-1,2.4),(2,2.4,1.4),'pinkfur'),ell((8.4+s*.6,-s*4.4-1,3.2),(.6,.6,.6),'white')]
    return o
def it_elixir():
    """«Элексир возрождения»: пузатая колба с огненной жидкостью, золотые крылья и пробка"""
    o=[ell((0,0,6),(5,5,5.6),'e_elx'),ell((-2.2,1.6,8.4),(1,1,1.4),'white'),cap((0,0,10),(0,0,15),1.6,1.4,'glass'),cap((0,0,14.6),(0,0,17),1.7,1.7,'cork'),ell((0,0,17.6),(1.4,1.4,1),'gold'),tor((0,0,12.6),1.9,.45,'gold')]
    for s in(1,-1):o+=[ell((0,s*(5.4+k*1.3),6.6+k*1.6),(.6,2.4-k*.4,1.2),'gold',rx(s*(.5+k*.25))) for k in range(3)]
    return o
def it_bless():
    """«Благословение светлоликого»: золотой солнечный диск с лучами и ликом на подставке, светится"""
    o=[cone((0,0,0),(0,0,2),4,3.4,'brass'),cap((0,0,2),(0,0,7),.8,.8,'brass'),ell((0,0,13),(1,6,6),'e_yel'),tor((0,0,13),6,.7,'gold',(1,0,0))]
    for k in range(12):
        a=k*math.pi/6;r0,r1=(6.6,10.6) if k%2==0 else (6.6,8.8);o.append(cone((0,r0*math.cos(a),13+r0*math.sin(a)),(0,r1*math.cos(a),13+r1*math.sin(a)),1.1,.1,'gold'))
    o+=[ell((1,-1.8,14.4),(.4,.7,.5),'dleather'),ell((1,1.8,14.4),(.4,.7,.5),'dleather'),cap((1,-1.4,11),(1,1.4,11),.35,.35,'dleather')]
    return o
def it_staff():
    """«Посох папы Румынского»: высокий посох с тройным серебряным крестом в серебряной подставке"""
    o=[cone((0,0,0),(0,0,3),4,3.4,'silver'),cap((0,0,0),(0,0,44),.9,.8,'silver')]+[tor((0,0,z),1.05,.35,'silver') for z in(10,22,34)]
    o+=[cap((0,0,42),(0,0,56),.7,.7,'silver'),cap((0,-4.4,53),(0,4.4,53),.6,.6,'silver'),cap((0,-3.4,49.6),(0,3.4,49.6),.6,.6,'silver'),cap((0,-2.4,46.4),(0,2.4,46.4),.6,.6,'silver'),
        ell((0,0,56.6),(1,1,1),'silver'),ell((.7,0,53),(.6,.8,.8),'e_red')]
    return o
mat('silver','1c2026 3c444e 6c7a88 a4b2be d4dee6 f6fbff',.7)
mat('herring','10161e 22303e 3a5064 5a7a90 8eaabc c6dae4',.5)
def it_herring():
    """«Селедка правосудия»: серебристая сельдь в красной повязке Фемиды на дощечке, рядом судейский молоток"""
    o=[box((0,0,.8),(7,13,.8),'plank',.4),ell((0,0,3.6),(2,9,2.4),'herring'),ell((0,0,2.6),(1.6,8,1.4),'white'),
       cone((0,-8.6,3.6),(0,-12,5.6),1,.2,'herring'),cone((0,-8.6,3.6),(0,-12,1.8),1,.2,'herring'),cone((0,0,5.4),(0,-2,6.6),1.2,.1,'herring'),
       tor((0,6,3.8),2,.55,'red',(0,1,0)),cap((1.6,6.6,4.8),(3,8,6.6),.4,.2,'red'),ell((1.4,8.2,3.8),(.5,.5,.5),'black')]
    o+=[cap((5,-4,2),(5,4,2),1.4,1.4,'wood'),tor((5,-2.6,2),1.45,.3,'gold',(0,1,0)),tor((5,2.6,2),1.45,.3,'gold',(0,1,0)),cap((5,0,2),(10,3,2),.45,.45,'wood')]
    return o
def it_bracket():
    """«Гибкий кронштейн»: стальной уголок с косынкой и пружиной"""
    o=[box((0,0,.8),(5,8,.8),'steel',.2),box((0,-7.4,7),(5,.8,7),'steel',.2),Pr(lambda p:np.maximum(np.maximum(np.abs(p[:,0])-.5,(p[:,1]+7)-(13.6-(p[:,2]))*.9),np.maximum(-(p[:,1]+6.6),-(p[:,2]-1.6))),'dsteel',(0,-3,6),9)]
    o+=[ell((5,y,1.6),(.3,1,1),'black') for y in(-4,3)]+[ell((5,-8.2,z),(1,.3,1),'black') for z in(6,11)]
    o+=[tor((0,4,2.6+k*1.5),2.2,.42,'gold') for k in range(6)]+[ell((0,4,11.8),(2.4,2.4,.6),'steel')]
    return o
mat('cheese','3a2208 7a4c10 b88420 e6b93c f6dc6a fff4b0')
def it_cheese():
    """«Сирни кубэг»: ровный сырный куб с дырками, на дощечке"""
    cube=box((0,0,6.4),(5,5,5),'cheese',.6)
    for x,y,z,r in((5,-1.6,8,1.4),(5,2.4,4.2,1.1),(-1.4,5,8.6,1.2),(2.2,5,3.8,1.0),(1.6,-2,11.4,1.3),(-2.4,1.8,11.4,1.0),(5,1,10.6,.8),(-2.6,5,4.6,.8)):cube=sub(cube,ell((x,y,z),r,'cheese'))
    return [box((0,0,.6),(7,7,.6),'plank',.4),cube]
def horned_helm():
    """декор на стену: северный рогатый шлем на дубовом щитке (в духе нордских шлемов, не копия)"""
    o=[box((0,0,0),(1,9,10),'wood',.6),box((.6,0,0),(.4,8,9),'dleather',.3),tor((1,0,0),8.6,.6,'gold',(1,0,0))]
    o+=[sub(ell((5,0,1),(5,6.2,6.4),'dsteel'),box((5,0,-6),(8,8,4.4),'dsteel')),tor((5,0,-1.4),6.1,.9,'steel'),cap((10,0,-2),(10,0,5.4),.9,.6,'steel')]
    o+=[ell((5+4.6*math.cos(a),6*math.sin(a),2.6),.6,'steel') for a in np.arange(-1.2,1.3,.6)]
    for sd in(1,-1):
        pts=[V(5,sd*5.6,2.6),V(5.5,sd*9.2,4.6),V(6,sd*11,8.6),V(6.4,sd*10.6,12.4)]
        o+=[cap(tuple(pts[k]),tuple(pts[k+1]),1.6-k*.45,1.15-k*.4 if k<2 else .15,'bone') for k in range(3)]
    o+=[cap((9.4,-2.6,-4.6),(9.4,2.6,-4.6),.5,.5,'dsteel'),box((9.8,0,-3),(.6,.8,2.2),'dsteel')]
    return o
mat('apple','2a0808 5a1010 8e1c18 c03424 e0603a f49a6a')
mat('applef','4a3a18 8a7030 c4a85a e6d08a f6e8b4 fffae0')
def it_kukich():
    """«Кукич»: огрызок яблока — красные шапочки сверху и снизу, светлая обгрызенная серединка с талией и косточками, хвостик"""
    o=[ell((0,0,1.5),(3.3,3.3,1.5),'apple'),ell((0,0,2.5),(2.8,2.8,.8),'applef'),
       ell((0,0,9.0),(3.7,3.7,1.8),'apple'),ell((0,0,8.0),(3.2,3.2,.9),'applef'),
       cone((0,0,2.6),(0,0,5.4),2.3,1.3,'applef'),cone((0,0,5.2),(0,0,8.0),1.3,2.6,'applef')]
    o+=[ell((1.2*math.cos(a),1.2*math.sin(a),z),(.5,.32,.32),'dleather') for a,z in((.4,4.6),(2.5,5.6),(4.4,4.9))]
    o+=[ell((2.6*math.cos(a),2.6*math.sin(a),8.1),.45,'applef') for a in np.arange(0,6.2,.9)]+[ell((2.2*math.cos(a),2.2*math.sin(a),2.6),.4,'applef') for a in np.arange(.4,6.6,.9)]
    o+=[cap((0,0,10.4),(.6,.4,13),.35,.25,'wood'),ell((1.7,1.1,12.3),(1.9,.8,.3),'leafB',rz(.4)),ell((0,0,0.3),(.8,.8,.4),'dleather')]
    return o
ITEMS=[('chips',it_chips),('turtle',it_turtle),('brd',it_brd),('elixir',it_elixir),('bless',it_bless),('staff',it_staff),('herring',it_herring),('bracket',it_bracket),('cheese',it_cheese),('kukich',it_kukich)]
CX=4.0   # середина прилавка и вывески
AN,AM=8,7          # размер зала в клетках (как в rooms.json: 8T x 7T)
START=(1.3,5.6)    # вход: дверь на левой стене, отсюда же заливка проходимости
def auction():
    s=mk(AN,AM,WH,'parq','wpap');L,K=AN*T,AM*T
    s.plane('z',.3,lambda x,y,z:(np.abs(x-RC[0])<RW[0])&(np.abs(y-RC[1])<RW[1]),'rug')
    # дверь на левой стене (x=0): обводка, створки, коврик
    yd=START[1]*T;archx(s,yd,15,34,'plank')
    s.plane('x',1.0,lambda x,y,z:(np.abs(y-yd)<1)&(z<34),'dsteel');s.plane('x',1.0,lambda x,y,z:(np.abs(y-yd+5)<1.2)&(np.abs(z-17)<1.2),'brass');s.plane('x',1.0,lambda x,y,z:(np.abs(y-yd-5)<1.2)&(np.abs(z-17)<1.2),'brass')
    s.plane('z',.4,lambda x,y,z:(x<26)&(x>2)&(np.abs(y-yd)<17),'dred');s.plane('z',.5,lambda x,y,z:(x<23)&(x>5)&(np.abs(y-yd)<14),'tan')
    # стена прилавка (y=0): два стеллажа за прилавком (между боковыми стенками), по одному снаружи, вывеска над торговцем
    for x,sd in((1.05,3),(3.0,5),(5.0,7),(6.95,9)):s.add(shop_shelf(20,sd),(x*T,7,0),np.pi/2,sc=1.)
    sx=CX*T;s.add([box((0,0,80),(1,38,8),'gold',.3),box((1.,0,80),(.5,36,6.6),'dleather',.2),
        cap((.3,-30,87),(.3,-30,99),.35,.35,'dsteel'),cap((.3,30,87),(.3,30,99),.35,.35,'dsteel')],(sx,2,0),np.pi/2,sc=1.)
    s.texts=[(V(sx,3.6,80),'АУКЦИОН','x')];s.light((sx,26,76),(255,196,120),90,.8,False)
    for x in(1.95,6.05):winy(s,x*T,7,58,90,'glassG');s.light((x*T,20,72),(130,190,200),70,.45,False)   # пара окон над бра
    for x in(1.95,6.05):s.add(sconce(),(x*T,2,48),np.pi/2,sc=1.);s.light((x*T,12,49),(255,180,96),120,.85,False,.08);s.flame((x*T,8.3,49.6),.45)
    # прилавок с весами и сундучком; боковые стенки от краёв прилавка до стены, стеллажи между ними не задевают
    cy=1.95*T;HL=1.6*T;s.add(counter(HL),(CX*T,cy,0),-np.pi/2,sc=1.);s.add(counter_wares(),(CX*T,cy-2,0),-np.pi/2,sc=1.)
    for x0 in(CX*T-HL-6,CX*T+HL+6):s.add([box((0,0,10),(5,(cy-24)/2,10),'wood',.6),box((0,0,21),(6,(cy-22)/2,1.4),'plank',.4)],(x0,(cy+4)/2,0),0,sc=1.)
    s.light((CX*T,cy,36),(255,190,110),120,.8,False,.1)
    s.block=[(lambda gx,gy:np.maximum(np.abs(gx-CX*T)-HL-12,gy-cy-12),1)]
    # левая стена (x=0): угловой стеллаж, оружейная стена, рогатый шлем (декор), узкая витрина, растения у двери
    s.add(shop_shelf(20,11),(7,1.15*T,0),0,sc=1.);s.add(weapon_wall(),(1,2.55*T,0),0,sc=1.)
    s.add(horned_helm(),(1,3.45*T,64),0,sc=1.);s.light((14,3.45*T,66),(255,190,120),50,.7,False)
    s.add(vitrine(),(9,4.3*T,0),np.pi,sc=1.);s.light((16,4.3*T,40),(150,190,255),55,.8,False,.05)
    put(s,plant_pot,.45,6.55);s.stampleaf(V(.45*T,6.55*T,24),(11,11,14),160,'leafB',4)
    put(s,plant_pot,.45,4.95);s.stampleaf(V(.45*T,4.95*T,22),(9,9,12),120,'leafB',5)
    # правый край: склад, сундук, манекен с доспехом, столик с зельями, кадка
    put(s,m_goods,7.4,1.05,2.4);s.add(chest(),(7.45*T,2.45*T,0),np.pi,sc=.8)
    s.add(armor_stand(),(7.35*T,3.75*T,0),2.4,sc=1.);s.add(round_table(),(7.0*T,5.65*T,0),.3,sc=1.);s.light((7.0*T,5.65*T,30),(160,255,140),60,.6,False,.1)
    put(s,m_tub,7.45,6.55);s.stampleaf(V(7.45*T,6.55*T,30),(10,10,10),120,'leafB',7)
    winy(s,7.7*T,6,44,70,'glassG');s.light((7.7*T,30,56),(130,200,170),110,.6,False)
    # постаменты с товаром на ковре
    for (x,y),(k,f) in zip(PD,ITEMS[:4]):
        s.add(pedestal(),(x*T,y*T,0),.0,sc=1.)
        if not NOPED:s.add(f(),(x*T,y*T,21.4),-.6,sc=1.);s.light((x*T,y*T,46),(255,226,170),70,.9,False,.0)
    s.light((PD[3][0]*T,PD[3][1]*T,26),(255,120,60),50,.8,False,.12)
    # канат с латунными столбиками вдоль ближнего края ковра, посередине проход
    yr=6.35
    for xa,xb in((2.0,3.4),(4.6,6.0)):
        s.add(stanchion(),(xa*T,yr*T,0),sc=1.);s.add(stanchion(),(xb*T,yr*T,0),sc=1.);s.add(rope((xa*T,yr*T,14),(xb*T,yr*T,14)),(0,0,0),sc=1.)
        s.block.append((lambda gx,gy,xa=xa,xb=xb:np.maximum(np.abs(gy-yr*T),np.maximum(xa*T-gx,gx-xb*T)),1.5))
    s.light((RC[0],RC[1],90),(255,200,130),220,1.0,True,.0)
    for x,y in((1.4,4.4),(6.45,4.4)):
        s.add(candelabra(),(x*T,y*T,0),.4,sc=1.);s.light((x*T,y*T,44),(255,186,100),130,.9,False,.1)
        for a in(0,2.1,4.2):s.flame((x*T+7*math.cos(a+.4),y*T+7*math.sin(a+.4),45),.4)
    s.outdoor=(.06,.05,.04);s.bake((92,80,92));return s,dict(bloom=.45,vig=0)
NOPED=False   # True - рендер без товаров на постаментах (для заплаток «продано»)
PD=[(3.1,3.55),(4.9,3.55),(3.1,5.3),(4.9,5.3)]   # постаменты
def texts_iso(s,img):
    """надпись вдоль стены: текст рисуется ровно, затем сдвигается по столбцам (наклон изометрии 1:2) — ровная наклонная строка"""
    from PIL import ImageDraw,ImageFont
    f=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pixel.ttf'),8);im=Image.fromarray(img)
    for P,t,ax in getattr(s,'texts',[]):
        k=.5 if ax=='x' else -.5;tw=int(ImageDraw.Draw(Image.new('L',(1,1))).textlength(t,font=f))+4;th=14
        m=Image.new('L',(tw,th));d=ImageDraw.Draw(m);d.fontmode='1';d.text((2,2),t,fill=255,font=f)
        a=np.array(m)>0;H=th+int(abs(k)*tw)+2;A=np.zeros((H,tw),bool)
        for x in range(tw):o=int(round((k*x) if k>0 else (abs(k)*(tw-x))));A[o:o+th,x]=a[:,x]
        O=np.zeros_like(A)
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1)):O|=np.roll(np.roll(A,dy,0),dx,1)
        x,y=s.px(P);x0=int(round(x-tw/2));y0=int(round(y-H/2))
        arr=np.array(im);hh,ww=arr.shape[:2]
        for M,c in((O&~A,(30,16,10)),(A,(255,222,130))):
            ys,xs=np.nonzero(M);ys=ys+y0;xs=xs+x0;ok=(ys>=0)&(xs>=0)&(ys<hh)&(xs<ww);arr[ys[ok],xs[ok],:3]=c
        im=Image.fromarray(arr)
    return np.array(im)
def save_room(a):
    """как save_lobby, но проходимость — по полной высоте предметов (2..41) с запасом ~6 единиц, без узких щелей и отрезанных карманов"""
    name,fn,arg,D=a;s,k=fn(*arg);fr=[texts_iso(s,s.render(i,**k)) for i in range(6)];q,pal=quant(fr[0],150);w,h=s.w,s.h;strip=Image.new('RGB',(w,h*6))
    for i,f in enumerate(fr):strip.paste(quant(f,0,pal)[0].convert('RGB'),(0,i*h))
    strip.quantize(256,kmeans=0,dither=0).convert('RGB').save(os.path.join(D,name+'.png'),optimize=True)
    dep=np.where(s.D<-9e4,-400,s.D);d16=np.clip((dep+400)/2400*65535,0,65535).astype(np.uint16);im=np.zeros((h,w,3),np.uint8);im[...,0]=d16>>8;im[...,1]=d16&255;Image.fromarray(im).save(os.path.join(D,name+'_depth.png'))
    WX,WY=s.rn*T,s.rm*T;r=3.;nx,ny=int(WX/r),int(WY/r);occ=s.vg[40:40+nx,40:40+ny,2:14].any(2);occ[:1]=occ[-1:]=True;occ[:,:1]=occ[:,-1:]=True
    gx_,gy_=np.meshgrid((np.arange(nx)+.5)*r,(np.arange(ny)+.5)*r,indexing='ij')
    for d_,rr in getattr(s,'block',[]):occ|=d_(gx_,gy_)<rr
    def grow(m,n):
        for _ in range(n):
            m2=m.copy();m2[1:]|=m[:-1];m2[:-1]|=m[1:];m2[:,1:]|=m[:,:-1];m2[:,:-1]|=m[:,1:];m=m2
        return m
    wk=~grow(occ,2);core=~grow(~wk,1);wk=wk&grow(core,1)   # запас под ноги героя и закрытие щелей уже ~2 клеток
    r_=np.zeros_like(wk);r_[int(START[0]*T/3),int(START[1]*T/3)]=True
    while 1:
        g=grow(r_,1)&wk
        if (g==r_).all():break
        r_=g
    Image.fromarray((r_*255).astype(np.uint8).T).save(os.path.join(D,name+'_walk.png'))
    gx,gy=np.meshgrid((np.arange(int(WX/12))+.5)*12,(np.arange(int(WY/12))+.5)*12);P=np.stack([gx.ravel(),gy.ravel(),np.full(gx.size,14)],-1).astype(F32);N=np.zeros_like(P);L=np.zeros((len(P),3),F32)+V(*s.ambc)/255*.85
    for Lp,col,rad,kk,sh,f in s.lights:
        d=Lp-P;rr=ln(d);att=np.clip(1-rr/rad,0,1)**1.5*kk*.85;L+=(att*(s.vis(P,N,Lp,rad,20) if sh else 1))[:,None]*col
    if getattr(s,'outdoor',None) is not None:L+=V(*s.outdoor)
    L=np.clip(.32+1.0*(1-np.exp(-1.5*L)),0,1);Image.fromarray((L.reshape(gx.shape+(3,))*255).astype(np.uint8)).save(os.path.join(D,name+'_light.png'))
    return name,dict(w=w,h=h,ox=s.ox,oy=s.oy,wx=float(WX),wy=float(WY),fires=[[float(c) for c in P_] for P_,_,_ in s.fl])
def icons(D):
    """значки товаров 48x48 для окна торговли (высокий посох — мельче)"""
    for k,f in ITEMS:
        sc,oy=(2.2,90) if k=='staff' else (3.6,70)
        o=sprite(f(),96,96,48,oy,sc,3,YAW['SE']+.9,tilt=-.16);im=Image.fromarray(o).resize((48,48),Image.NEAREST);im.save(os.path.join(D,'it_'+k+'.png'));print('it_'+k,flush=True)
def ped_patches(G,J):
    """заплатки «пустой постамент»: рендер без товаров, разница с полным фоном вокруг каждого постамента -> auction_ped{i}.png (6 кадров) и смещения в rooms.json"""
    global NOPED
    import tempfile;tmp=tempfile.mkdtemp();NOPED=True
    try:save_room(('auction',auction,(),tmp))
    finally:NOPED=False
    A=np.array(Image.open(os.path.join(G,'auction.png')).convert('RGB')).astype(int);B=np.array(Image.open(os.path.join(tmp,'auction.png')).convert('RGB'))
    h=J['h'];w=J['w'];A=A.reshape(6,h,w,3);B=B.reshape(6,h,w,3);D=(np.abs(A-B).sum(3)>0).any(0);out=[]
    for i,(x,y) in enumerate(PD):
        px=J['ox']+(x-y)*T*.70711;py=J['oy']+(x+y)*T*.35355;m=np.zeros_like(D);x0,x1,y0,y1=int(px-26),int(px+26),int(py-70),int(py+6);m[y0:y1,x0:x1]=D[y0:y1,x0:x1]
        m2=m.copy();m2[1:]|=m[:-1];m2[:-1]|=m[1:];m2[:,1:]|=m[:,:-1];m2[:,:-1]|=m[:,1:]
        ys,xs=np.nonzero(m2);a0,a1,b0,b1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;mm=m2[b0:b1,a0:a1]
        st=np.zeros((6*(b1-b0),a1-a0,4),np.uint8)
        for f in range(6):st[f*(b1-b0):(f+1)*(b1-b0),:,:3]=B[f,b0:b1,a0:a1];st[f*(b1-b0):(f+1)*(b1-b0),:,3]=mm*255
        Image.fromarray(st).save(os.path.join(G,'auction_ped%d.png'%i));out.append([int(a0),int(b0)])
    J['patches']=out;return J
if __name__=='__main__':
    G=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
    icons(G);n,J=save_room(('auction',auction,(),G));J=ped_patches(G,J)
    fn=os.path.join(G,'rooms.json');o=json.load(open(fn)) if os.path.exists(fn) else {};o[n]=J;json.dump(o,open(fn,'w'));print('ok',n,J)
