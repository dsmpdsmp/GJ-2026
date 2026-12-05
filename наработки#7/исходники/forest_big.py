# -*- coding: utf-8 -*-
"""НАРАБОТКИ#7: ОГРОМНЫЙ лес культистов (124 x 104 клеток), отдельно от сожжённой деревни.
У опушки, куда приезжает отряд, ельник, дальше он переходит в лиственный лес культистов. Деревья гуще,
чем в lore4.py. Края карты закрыты непроходимой чащей, горы только на части северных краёв, объёмные:
за стенами хребты, и сверху карта становится шестиугольной. В северном углу водопад с озерцом
(анимация в кадрах), к озеру можно подойти с юго-востока, западный берег закрыт чащей. Печать на скале новая.
Кроме кадров карты пишет forest_floor.png: та же карта без объектов (земля и стены),
по ней игра делает объекты прозрачными, когда за ними проходят персонажи.
запуск: python forest_big.py"""
import inspect,textwrap,types
from lore4 import *
import lore4 as L4
import slav_new as SV
import world
from scipy import ndimage
SV.NF=4
mat('swampw','0a1410 10221a 183526 26503a 3f7454 8cb890',0,tex=world.watt)   # болотная вода: мутная, зеленоватая
mat('lakew','081a24 0e2a38 15404f 22606c 3f8a8e a8dcd0',0,tex=world.watt)       # озеро под водопадом
mat('wfall','2a5a6a 4a8494 74b0b8 a6d6d6 d4f0ea f6fffc',0)                       # струи водопада
mat('foam','5c8c94 86b4b8 b0d8d6 d6f0ec eefcf8 ffffff',0)                        # пена
# ---------------- свет храним разреженно: у огромной карты на каждый источник иначе уходит по 350 МБ
def _patch(fn,a,b):
    src=textwrap.dedent(inspect.getsource(fn));assert a in src,a;src=src.replace(a,b);g={};exec(src,world.__dict__,g);return list(g.values())[0]
import lore;lore._bk=_patch(lore._bk,'s.lc.append((c2[:,None]*col,f))','s.lc.append((w,c2[w,None]*col,f))')
world.Scene.render=_patch(world.Scene.render,'for i,(c,f) in enumerate(s.lc):L+=c*(','for i,(w_,c,f) in enumerate(s.lc):L[w_]+=c*(')
# ---------------- горизонтальная плоскость только в своей рамке (s.clip, мир), а не по всей огромной картинке
_plane0=world.Scene.plane
def _plane(s,ax,val,cond,m,flip=False):
    n='xyz'.index(ax);cl=getattr(s,'clip',None);b3=getattr(s,'box3',None)
    if ax=='z' and cl is not None:x0,y0,x1,y1=cl;q=[s.px(V(a,b,val)) for a in(x0,x1) for b in(y0,y1)]
    elif ax!='z' and b3 is not None:
        lo,hi=list(b3[:3]),list(b3[3:]);lo[n]=hi[n]=val;k=1-n   # длинную стену режем на куски: рамка каждого куска узкая
        if hi[k]-lo[k]>400:
            e=np.linspace(lo[k],hi[k],int((hi[k]-lo[k])/300)+2)
            for a,b in zip(e,e[1:]):
                q_=list(b3);q_[k],q_[k+3]=a,b;s.box3=tuple(q_);_plane(s,ax,val,cond,m,flip)
            s.box3=b3;return s
        q=[s.px(V(a,b,c)) for a in(lo[0],hi[0]) for b in(lo[1],hi[1]) for c in(lo[2],hi[2])]
    else:return _plane0(s,ax,val,cond,m,flip)
    X0=max(min(p[0] for p in q)-4,0);X1=min(max(p[0] for p in q)+5,s.w);Y0=max(min(p[1] for p in q)-4,0);Y1=min(max(p[1] for p in q)+5,s.h)
    if X1<=X0 or Y1<=Y0:return s
    sl=(slice(Y0,Y1),slice(X0,X1));A,B=s.A[sl],s.B[sl]
    t=(val-A*R[n]-B*U[n])/F[n];P=A[...,None]*R+B[...,None]*U+t[...,None]*F
    g=cond(P[...,0],P[...,1],P[...,2])&(t>s.D[sl]);N=np.zeros(3,F32);N[n]=1
    G=dict(mask=g,mat=np.full(g.shape,MI[m]),P=P.astype(F32),N=np.broadcast_to(N,P.shape).copy(),D=t);texture(G)
    for k in('D','mat','N','P','m'):getattr(s,k)[sl][g]=G[k][g]
    s.sil[sl][g]=False;return s
world.Scene.plane=_plane
def clip(s,x,y,r=2.):   # рамка вокруг клетки x,y радиусом r клеток
    s.clip=((x-r)*T,(y-r)*T,(x+r)*T,(y+r)*T)
# ---------------- раскладка
NF_,MF_=124,104
START=(96.4,92.2)                              # опушка: сюда приезжают из города, начало главы 2
TOWN=(112.0,93.4)                              # повозка на дороге: обратно в город
OP=(104.,93.)                                  # середина опушки: вокруг неё ельник
NE,WE=76,34                                    # горы: северный край до x=76, западный до y=34
LAKE=(10.5,3.4);LR=(3.6,2.7);WFX=10.4          # озерцо и водопад в северном углу
# тропы по эскизу (trails.py, тропы_эскиз.webp): слегка петляют, есть глухие тупики; расстояние до них считается по сетке
import trails
L4.PATHS=trails.PATHS;L4.pathd=trails.pathd
CHURCH=trails.CHURCH                           # заброшенная церквушка (church.py) в правом белом круге эскиза: вход в торце, с юго-запада
WEST=trails.WEST                               # левый белый круг: поляна расправы (west_site.py), записка 3
CLEAR=[(c if c[0]!=L4.OWLT else (c[0],5.2)) for c in L4.CLEAR if c[0] not in(L4.START,L4.TOWN)]+[(START,3.0),(TOWN,2.4),(LAKE,4.4),(CHURCH,4.2),(WEST,4.0)]
def band(x,y):   # непроходимая чаща по краям (клетки)
    return (x>NF_-3.6)|(y>MF_-3.6)|((y<3.4)&(x>NE-1))|((x<3.4)&(y>WE-1))|((x<6.6)&(y<13))
def lake_d(x,y): return np.hypot((x-LAKE[0]*T)/LR[0],(y-LAKE[1]*T)/LR[1])/T   # <1 внутри озера
# ---------------- старая печать культа на скале: шипастое кольцо, тёмный диск, светящаяся руна (больше не рисуется, см. SEAL_BAKED)
SEAL_BAKED=False
from world import grasst
from lore3 import asht
mat('sgrass','100c09 221810 3a2a19 553d22 74552d 917039',tex=grasst)   # выжженная трава у печати: бурая, местами рыжая
mat('ash2','17141a 26222a 38333a 4d474c 666065 857e7e',tex=asht)       # пепел посветлее обычного: в тени скалы иначе не виден
def seal_masks(cx,cz,k):
    def uv(x,z): return (x-cx)/k,(z-cz)/k
    def disk(x,y,z):u,v=uv(x,z);return np.hypot(u,v)<86
    def rings(x,y,z):
        u,v=uv(x,z);r=np.hypot(u,v);a=np.arctan2(v,u)
        band=(np.abs(r-91)<4.5)&~((np.abs(r-91)<1.6)&(np.cos(a*40)>.55))          # плетёная лента
        th=(r>95)&(r<95+9*np.abs(np.sin(a*18)))&(np.abs(np.sin(a*18))>.55)           # мелкие шипы наружу
        tin=(r<87)&(r>84-5*np.abs(np.sin(a*18+.8)))&(np.abs(np.sin(a*18+.8))>.7)     # и внутрь
        big=np.zeros_like(r,bool)
        for q in range(8):
            c=q*math.pi/4;d=np.abs(np.angle(np.exp(1j*(a-c))));L=134 if q%2==0 else 112;big|=(r>94)&(r<L)&(d<.16*(1-(r-94)/(L-94)))
        return band|th|tin|big|(np.abs(r-80)<2.2)
    pts=[[(0,40),(0,-40)],[(0,40),(22,58),(31,45)],[(0,-40),(-30,-40),(-35,-28)]]
    def stroke(x,z,w):
        u,v=uv(x,z);d=np.full(np.shape(u),1e9,F32)
        for P in pts:
            for (ax,ay),(bx,by) in zip(P,P[1:]):
                dx,dy=bx-ax,by-ay;t=np.clip(((u-ax)*dx+(v-ay)*dy)/(dx*dx+dy*dy),0,1);d=np.minimum(d,np.hypot(u-ax-t*dx,v-ay-t*dy))
        return d<w
    return disk,rings,(lambda x,y,z:stroke(x,z,9.5)),(lambda x,y,z:stroke(x,z,5))
# ---------------- чародейка Вадимесса: скелет сидит, спиной на валуне; длинные волосы, остроконечная шляпа набок,
# рваная мантия, амулет, посох прислонён к камню, книга заклинаний у ног. Смотрит вдоль +x
def witch_skel():
    p=pose();b=p['bob'];o=list(skel(p,False,False)[8:])
    H=V(1.5,0,45.5+b)
    for i,y in enumerate(np.linspace(-5.4,5.4,8)):   # волосы прядями по спине и плечам
        L=13+3*((i*7)%3);o.append(cap(H+V(-3.5,y*.9,2.5),H+V(-6.5-(i%2),y*1.25,-L),1.3,.7,'hairk'))
    for s in(1,-1):o.append(cap(H+V(1,s*5.6,1),H+V(2,s*6.4,-10),1.2,.6,'hairk'))
    hat=[cone((0,0,0),(0,0,1.3),13.5,12.5,'purple',.8,5),cone((-.3,0,1),(-2.4,0,10),7.6,5,'purple'),cone((-2.4,0,9.5),(-6.5,1.5,17),5,2.4,'purple'),
         cap((-6.5,1.5,16.6),(-12,3.5,15),2.4,.7,'purple'),tor((-.5,0,1.9),7.4,1.1,'gold',(-.2,0,1)),ell((-12.4,3.6,14.8),1.2,'gold')]
    o+=xf(hat,rx(.24)@ry(-.08),H+V(-2.2,0,5.6))   # набок и чуть на лоб
    o+=[cape('robezig',37,16,8.5,-5.5,3),tor((0,0,37+b),5.4,.55,'gold',(.25,0,1)),cap((5.4,0,36.5+b),(6.4,0,32.5+b),.4,.4,'gold'),ell((6.6,0,31.4+b),(1.1,1.4,1.7),'e_pur')]
    o+=[ell((0,0,19+b),(5.4,7.2,4.4),'robezig'),cap((0,-7.6,33+b),(1,-8.4,26+b),2.6,1.6,'purple'),cap((0,7.6,33+b),(1,8.4,26+b),2.6,1.6,'purple')]   # пояс мантии, рваные рукава
    o=xf(o,ry(-.5),(0,0,-10))
    for s in(1,-1):o+=[cap((4,s*4,5),(15,s*6,10 if s>0 else 3),1.5,1.2,'bone'),ell((15,s*6,10 if s>0 else 3),2,'bone'),cap((15,s*6,10 if s>0 else 3),(26,s*7,2),1.2,1,'bone'),cap((26,s*7,2),(29,s*8,3.5),1.5,1.2,'bone')]
    o+=[ell((5,0,6.5),(8,9,3),'robezig')]   # подол на бёдрах, края рваные
    for k in range(7):
        y=-9+k*3;L=3+2.4*((k*5)%3);o.append(cap((12+((k*3)%4),y,6.5),(14+((k*3)%4)+L*.5,y*1.08,1),1.5,.5,'robezig'))
    o+=[ell((-35,0,16),(11,17,20),'stone'),ell((-29,14,7),(9,9,8),'stone'),ell((-31,-15,5),(8,7,6),'stone')]   # валун за спиной
    o+=[cap((4,-17,0),(-26,-12,50),1.1,1.3,'wood'),cap((-26,-12,50),(-27,-9,55),1.2,.6,'wood'),cap((-26,-12,50),(-29,-14,55),1.2,.6,'wood'),ell((-27.4,-11.6,54),(1.6,1.6,2.4),'e_pur')]   # посох
    o+=[box((19,15,1.6),(4.4,5.6,1.6),'dleather',.4,rz(.5)),box((19,15,3.3),(3.8,5,.3),'linen',.2,rz(.5))]   # книга заклинаний
    return o
# ---------------- хижина-маяк: дом побольше, у двери крытая веранда; всё старое: доски настила выпали и просели,
# одна опора покосилась, перила сломаны, в навесе дыра, окно на боку заколочено крест-накрест
def shack(w=34,L=46,h=50,rise=34):
    o=house(w,L,h,rise,'roofB',1);D=24;X=w+D/2;E=w+D-2   # D - глубина веранды, E - линия опор
    for k,y in enumerate(np.arange(-L-2,L+3,6.2)):
        if k in(3,10):continue                                    # дыры в настиле
        o.append(box((X,y,4.4-(1.4 if k==7 else 0)),(D/2,2.7,1.0),'plank',.2,rx(.1) if k==7 else None))
    o+=[box((X,s*(L+1),1.8),(D/2,1.4,1.8),'wood',.2) for s in(1,-1)]
    for y in(-L-1,-L*.3,L*.3,L+1):
        lean=4 if y==L+1 else 0                                   # крайняя опора покосилась
        o.append(cap((E,y,0),(E+lean,y-lean*.5,40),1.8,1.6,'wood'))
    o+=[cap((E,-L-1,18),(E,-L*.3,18),1.2,1.2,'wood'),cap((E,-L-1,10),(E,-L*.3,10),1.,1.,'wood'),
        cap((E,L*.3,18),(E,L*.62,17),1.2,1.2,'wood'),cap((E,L*.62,17),(E+3,L*.8,5),1.2,1.2,'wood')]   # перила: справа обломаны и висят
    o.append(box((E+5,0,1.4),(3.4,11,1.4),'plank',.2))           # ступенька
    for y0,y1 in((-L-5,-L*.2),(-L*.2+7,L*.35),(L*.35+5,L+5)):     # навес из трёх щитов, между ними щели
        o.append(box((X+3,(y0+y1)/2,41),(D/2+5,(y1-y0)/2,1.2),'plank',.2,ry(-.26)))
    o+=[box((-4,-L-.8,32),(11,1.,1.5),'wood',.2,ry(s*.5)) for s in(1,-1)]   # заколоченное окно сбоку
    return o
# ---------------- вся карта
def bigforest(ground=False):
    n,m=NF_,MF_;s=outdoor(n,m,'grass',hi=230,top=600)
    if ground:   # только земля, стены и свет: объекты не ставим
        s.add=types.MethodType(lambda self,*a,**k:self,s);s.stampleaf=types.MethodType(lambda self,*a,**k:self,s)
    s.plane('z',.3,lambda x,y,z:(y<-2.4*T)|(x<-2.4*T),'void');s.plane('z',.06,lambda x,y,z:(fbm(x*.008+5,y*.008,41)>.6),'dirt')
    s.plane('z',.08,lambda x,y,z:(fbm(x*.006+2,y*.006,43)>.62),'moss')
    import time;t0=time.time();tg,sm,sp,gf=[],[],[],[]
    pathd=L4.pathd;HUT,CAMP,RUINS,SWAMP,RAV,OWLT,GRAVES,SEALX=L4.HUT,L4.CAMP,L4.RUINS,L4.SWAMP,L4.RAV,L4.OWLT,L4.GRAVES,L4.SEALX
    s.plane('z',.1,lambda x,y,z:(pathd(x,y)<22+12*fbm(x*.04,y*.04,7))&(lake_d(x,y)>1.25),'dirt')
    s.plane('z',.1,lambda x,y,z:np.hypot(x-WEST[0]*T,(y-WEST[1]*T)*1.1)<150+40*fbm(x*.03,y*.03,23),'dirt')   # пустая поляна на западе
    s.plane('z',.1,lambda x,y,z:(np.hypot(x-HUT[0]*T,y-(HUT[1]+2.6)*T)<80)|(np.hypot(x-CAMP[0]*T,y-CAMP[1]*T)<70)|(np.hypot(x-RUINS[0]*T,y-RUINS[1]*T)<120+30*fbm(x*.03,y*.03,9)),'dirt')
    # горы: только часть северных краёв, к концу хребта ниже
    tap=lambda v,e:np.clip((e-v/T)/8,0,1)
    Hy=lambda x:(150+40*fbm(x*.01,0*x,61)+30*np.sin(x*.004))*(.35+.65*tap(x,NE));Hx=lambda y:(140+40*fbm(y*.01,0*y,63))*(.35+.65*tap(y,WE))
    s.box3=(-60,-60,-20,(NE+2)*T,(WE+2)*T,250)
    s.plane('y',0,lambda x,y,z:(x>-30)&(x<NE*T)&(z>=-14)&(z<Hy(x)),'mstone');s.plane('x',0,lambda x,y,z:(y>-30)&(y<WE*T)&(z>=-14)&(z<Hx(y)),'mstone')
    s.plane('y',-.3,lambda x,y,z:(x>-30)&(x<NE*T)&(np.abs(z-Hy(x)+6)<6)&(fbm(x*.08,z*.08,3)>.42),'moss');s.plane('x',-.3,lambda x,y,z:(y>-30)&(y<WE*T)&(np.abs(z-Hx(y)+6)<6)&(fbm(y*.08,z*.08,4)>.42),'moss')
    for k in range(9):
        s.plane('y',.2,lambda x,y,z,k=k:(x>-30)&(x<NE*T)&(z<Hy(x)-4)&(np.abs(z-20-k*17-5*np.sin(x*.03+k))<1.2)&(fbm(x*.05,z*.1,k+20)>.5)&(np.abs(x-WFX*T)>24),'stone')
        s.plane('x',.2,lambda x,y,z,k=k:(y>-30)&(y<WE*T)&(z<Hx(y)-4)&(np.abs(z-24-k*16-5*np.sin(y*.03+k))<1.2)&(fbm(y*.05,z*.1,k+40)>.5),'stone')
    s.box3=None
    s.occ.append(([box((NE*T/2,-10,80),(NE*T/2+30,10,80),'stone')],V(0,0,0)));s.occ.append(([box((-10,WE*T/2,80),(10,WE*T/2+30,80),'stone')],V(0,0,0)))
    # объёмные хребты за стенами: сверху карта становится шестиугольной
    def massif(h,r,sd):   # скальная гора из скруглённых гранёных пластов: широкое основание, уступы, острая вершина
        q=np.random.RandomState(sd);o=[];L=7
        for i in range(L):
            t=i/(L-1);z=h*(.06+.8*t);w=r*(1-.82*t)
            for k in range(3 if i<L-2 else 1):
                a=q.uniform(0,6.3);d=q.uniform(0,.45)*w*(1-t);hz=h*.16*q.uniform(.8,1.3);bx,by=w*q.uniform(.55,.8),w*q.uniform(.45,.7)
                o.append(box((d*math.cos(a),d*math.sin(a),z),(bx,by,hz),'mstone',.3*min(bx,by,hz),rz(q.uniform(0,3.2))@rx(q.uniform(-.35,.35))@ry(q.uniform(-.35,.35))))
        o.append(box((0,0,h*.9),(r*.14,r*.11,h*.12),'mstone',1.5,rz(q.uniform(0,3))@rx(.5)@ry(.4)))
        for k in range(4):   # мох на уступах
            a=q.uniform(0,6.3);t=q.uniform(.1,.6);w=r*(1-.82*t);o.append(ell((w*.55*math.cos(a),w*.55*math.sin(a),h*(.14+.8*t)),(w*.3,w*.25,h*.03),'moss'))
        return o
    rs=np.random.RandomState(5);sd=900
    for v in np.arange(-3,NE+4,2.4):
        for k in range(3):
            sd+=1;h=(170+k*110+rs.uniform(-30,40))*(.4+.6*float(tap(v*T,NE+4)));r=(95+k*35)*rs.uniform(.85,1.15)
            s.add(massif(h,r,sd),(v*T,-(2.4+k*3.4+rs.uniform(-.6,.6))*T,0),rs.uniform(0,6),sc=1.,shadow=k==0,ss=1)
    for v in np.arange(-.6,WE+4,2.4):
        for k in range(3):
            sd+=1;h=(160+k*105+rs.uniform(-30,40))*(.4+.6*float(tap(v*T,WE+4)));r=(95+k*35)*rs.uniform(.85,1.15)
            s.add(massif(h,r,sd),(-(2.4+k*3.4+rs.uniform(-.6,.6))*T,v*T,0),rs.uniform(0,6),sc=1.,shadow=k==0,ss=1)
    s.add(massif(470,190,77),(-7*T,-7*T,0),.4,sc=1.,shadow=False,ss=1)   # самая высокая вершина в углу
    # валуны у подножия: стены неровные
    for v in np.arange(.5,NE-1,1.3):
        if 48.5<v<59.5 or 6<v<14.5:continue
        r=rs.uniform(12,30);s.add([ell((0,0,r*.5),(r,r*.8,r*.75),'mstone'),ell((r*.2,0,r*.95),(r*.6,r*.5,r*.3),'moss')],(v*T,rs.uniform(.3,.9)*T,0),rs.uniform(0,6),sc=1.)
    for v in np.arange(13,WE-1,1.3):
        r=rs.uniform(12,30);s.add([ell((0,0,r*.5),(r,r*.8,r*.75),'mstone'),ell((r*.2,0,r*.95),(r*.6,r*.5,r*.3),'moss')],(rs.uniform(.3,.9)*T,v*T,0),rs.uniform(0,6),sc=1.)
    # водопад и озерцо в северном углу
    WX=WFX*T;ww=lambda z:16+5*np.sin(z*.05)+np.clip(30-z,0,30)*.35
    s.box3=((WFX-2)*T,-1,-5,(WFX+2)*T,1,240)
    s.plane('y',.9,lambda x,y,z:(np.abs(x-WX)<ww(z))&(z<Hy(x)-3)&(z>-3),'wfall')
    s.plane('y',1.1,lambda x,y,z:(np.abs(x-WX)<ww(z)+5)&(np.abs(x-WX)>ww(z)-1)&(z<Hy(x)-3)&(fbm(x*.2,z*.2,8)>.45),'stone')
    s.plane('y',1.2,lambda x,y,z:(np.abs(x-WX)<ww(z)+9)&(np.abs(z-Hy(x)+5)<5),'mstone');s.box3=None
    clip(s,LAKE[0],LAKE[1],6)
    s.plane('z',.12,lambda x,y,z:lake_d(x,y)<1.22+.12*(fbm(x*.05,y*.05,31)-.5),'mstone')
    s.plane('z',.2,lambda x,y,z:lake_d(x,y)<1.0+.05*(fbm(x*.08,y*.08,32)-.5),'lakew')
    s.plane('z',.25,lambda x,y,z:np.hypot(x-WX,(y-.7*T)*1.6)<34+10*fbm(x*.1,y*.1,33),'foam');s.clip=None
    for i,a in enumerate(np.linspace(1.9,4.4,9)):   # камни на западном и северном берегу
        r=rs.uniform(10,22);s.add([ell((0,0,r*.45),(r,r*.8,r*.6),'mstone'),ell((r*.2,0,r*.8),(r*.5,r*.4,r*.25),'moss')],((LAKE[0]+LR[0]*1.12*math.cos(a))*T,(LAKE[1]+LR[1]*1.12*math.sin(a))*T,0),rs.uniform(0,6),sc=1.)
    for k in range(4):L4.reeds(s,LAKE[0]+LR[0]*math.cos(.3+k*.32),LAKE[1]+LR[1]*math.sin(.3+k*.32),5,k+60)
    s.light((WX,40,40),(130,200,255),170,.7,False,.08)
    # печать на скале за хижиной: в фон больше НЕ запекается. Теперь это спрайт игры (assets/seal.png, исходники/seal_sprite.py):
    # поначалу скрыта, проявляется по проверке реальности (main.gd, seal_*). Здесь только голая скала и камни у подножия
    if SEAL_BAKED:
        dk,rg,ro,rc=seal_masks(SEALX*T,84,.55);s.box3=((SEALX-3)*T,-1,0,(SEALX+3)*T,1,170)
        s.plane('y',.5,dk,'dred');s.plane('y',.7,rg,'e_red');s.plane('y',.8,ro,'e_red');s.plane('y',.9,rc,'lava');s.box3=None
        s.light((SEALX*T,30,84),(255,60,30),220,1.3,False,.12)
    for x in(SEALX-2.6,SEALX+2.6):s.add(rubble(int(x*3),10,'mstone',22),(x*T,.7*T,0),sc=1.)
    # выжженная трава под печатью: пепел у подножия скалы, по краям - клочьями
    sc_d=lambda x,y:np.hypot((x-SEALX*T)*.8,(y-.15*T)*1.7)
    s.plane('z',.065,lambda x,y,z:(y>-8)&(sc_d(x,y)<96+30*fbm(x*.05,y*.05,72))&(fbm(x*.11,y*.11,73)>.42),'sgrass')   # по краям сухая рыжая трава клочьями
    s.plane('z',.07,lambda x,y,z:(y>-8)&(sc_d(x,y)<70+24*fbm(x*.06,y*.06,71)),'sgrass')
    s.plane('z',.075,lambda x,y,z:(y>-8)&(sc_d(x,y)<46+22*fbm(x*.07,y*.07,74))&(fbm(x*.14,y*.14,75)>.38),'ash2')                                 # у самой скалы - пепел
    # хижина-маяк: побольше, с верандой у двери, обветшалая
    s.add(shack(),(HUT[0]*T,HUT[1]*T,0),math.pi/2,sc=1.)
    LX,LY=HUT[0]+1.6,HUT[1]+1.8   # фонарь у ступеней веранды
    s.add(lantern_post(),(LX*T,LY*T,0),.2,sc=.8);s.flame((LX*T+6,LY*T+4,33),.4);s.light((LX*T+8,LY*T+6,36),(255,120,60),190,1.1,False,.1)
    s.add(crate(),((HUT[0]-1.8)*T,(HUT[1]+.8)*T,0),.3,sc=.7);s.add(barrel(),((HUT[0]-1.6)*T,(HUT[1]+1.4)*T,0),sc=.7)
    # болото
    clip(s,SWAMP[0],SWAMP[1],12);s.plane('z',.12,lambda x,y,z:L4.swamp_d(x,y)<300,'moss');s.plane('z',.2,lambda x,y,z:L4.swamp_d(x,y)<250,'swampw')
    for k in range(11):
        a=k*.57+.3;r=6.4 if k%2 else 5.6;L4.reeds(s,SWAMP[0]+r*math.cos(a)*1.2,SWAMP[1]+r*math.sin(a),7,k+3)
    s.clip=None
    for k in range(4):L4.reeds(s,SWAMP[0]+(-4+k*2.6),SWAMP[1]+(1.6 if k%2 else -2.2),5,k+20)
    for i,(x,y) in enumerate(((9.6,52),(26,63.6),(12,65.4),(22.4,50.6),(8.4,60))):L4.ftree(s,x,y,70+i*6,8,i+40,dead=True)
    s.add([ell((0,0,2),(9,6,3),'mstone')],((SWAMP[0]-1)*T,(SWAMP[1]+1.2)*T,0),.3,sc=1.)
    # овраг
    rav_y=L4.rav_y;rv=lambda x,y:np.abs(y-rav_y(x));inx=lambda x,w:np.abs(x-RAV[0]*T)<w*T
    clip(s,RAV[0],RAV[1],10);s.plane('z',.14,lambda x,y,z:(rv(x,y)<38+10*fbm(x*.05,y*.05,5))&inx(x,7.4),'mstone');s.plane('z',.2,lambda x,y,z:(rv(x,y)<22+6*fbm(x*.07,y*.07,6))&inx(x,7.0),'void');s.clip=None
    for k in range(21):
        X=(RAV[0]-7+k*.7)*T;Y=float(rav_y(X));s.occ.append(([box((0,0,10),(20,18,10),'stone')],V(X,Y,0)))
        if k%2:s.add(rubble(k+60,6,'mstone',10),(X,Y+(30 if k%4==1 else -30),0),sc=1.)
    sx,sy=L4.SKX*T,L4.SKY*T;s.add(witch_skel(),(sx,sy,0),-.9,sc=1.);s.add(bones(5,6),(sx+18,sy+10,0),sc=1.);s.add([ell((0,0,2),(2.6,1.6,4),'e_pur')],(sx+10,sy+12,0),sc=1.);s.light((sx+10,sy+12,8),(170,80,255),60,.9,False,.12)
    # самое высокое дерево: огромный раскидистый дуб, сова на нижней ветви
    oak(s,OWLT[0],OWLT[1],ground)
    # поляна для стоянки: костёр герои разводят только в секретной концовке (campfire.py, спрайт в игре)
    # руины сторожевой башни
    X,Y=RUINS[0]*T,RUINS[1]*T
    for i,(dx,dy,a,L) in enumerate(((-90,-60,0,150),(-30,-120,math.pi/2,120),(70,-40,0,90),(10,80,math.pi/2,70))):s.add(wallseg(L,70+i*12,8,'stone',i+3),(X+dx,Y+dy,0),a,sc=1.)
    for i,(dx,dy) in enumerate(((-60,40),(60,60),(80,-100))):s.add(pillar(90,'stone',True),(X+dx,Y+dy,0),i,sc=1.)
    for i in range(5):s.add(rubble(i+90,9,'stone',24),(X+rs.uniform(-110,110),Y+rs.uniform(-110,110),0),sc=1.)
    # записка 4: в углу руин, между стенами, придавлена плоским камнем, из-под него торчит уголок бумаги (main.gd F_NOTE4)
    s.add([ell((0,0,3),(10,7.5,4.2),'stone',rz(.5)),ell((3,-2,6.4),(5,4,1.6),'stone',rz(.2)),box((-8,6,.7),(3.2,2.4,.35),'white',.1,rz(.9)),box((-8.6,6.4,1.1),(1.6,.25,.12),'dred',0,rz(.9))],(X-76,Y-106,0),sc=1.)
    # брошенные повозки (вместо забытых могил): сгоревшая, разбитая с сеном и почти целая с запиской (wagons_site.py)
    from wagons_site import wagons_site
    clip(s,GRAVES[0],GRAVES[1],5);wagons_site(s,GRAVES[0]*T,GRAVES[1]*T);s.clip=None
    # заброшенная церквушка: деревянная, без единого гвоздя; вокруг обломки досок
    from church import church_ext
    X,Y=CHURCH[0]*T,CHURCH[1]*T
    s.plane('z',.1,lambda x,y,z:np.hypot(x-X,(y-Y-20)*.9)<130+30*fbm(x*.03,y*.03,19),'dirt')
    s.add(church_ext(),(X,Y,0),0.,sc=1.25)
    # старое высохшее дерево у левой стены НЕ здесь: оно отдельной картинкой поверх леса (tree_overlay.py)
    for i,(dx,dy) in enumerate(((60,-40),(-70,30),(50,95),(-55,-80))):s.add([box((0,0,1.4),(14,3.4,1.4),'charw',.3)],(X+dx,Y+dy,0),i*1.1,sc=1.)
    s.add(rubble(77,7,'mstone',14),(X-60,Y+70,0),sc=1.)
    # поляна расправы на западе: тела культистов, копья, пень с запиской 3 (west_site.py)
    from west_site import west_site
    clip(s,WEST[0],WEST[1],5);west_site(s,WEST[0]*T,WEST[1]*T);s.clip=None
    # лес: ГУСТОЙ; у опушки ельник, дальше переходит в лиственный лес культистов
    rs=np.random.RandomState(11);trees=[];st=1.8*(4 if os.environ.get("FAST") else 1)
    def ok(x,y): return lake_d(x*T,y*T)>1.3 and pathd(np.float32(x*T),np.float32(y*T))>=1.8*T and not any(math.hypot(x-c[0],y-c[1])<r for c,r in CLEAR)
    def share(x,y): return float(np.clip(1-(math.hypot(x-OP[0],(y-OP[1])*1.2)-10)/24,0,1))   # доля хвойных
    for gx in np.arange(2.0,n-.4,st):
        for gy in np.arange(2.0,m-.4,st):
            x,y=gx+rs.uniform(-.7,.7),gy+rs.uniform(-.7,.7);sd=rs.randint(1000);u=rs.rand();b=rs.rand()
            if x>n-.8 or y>m-.8 or band(x,y) or not ok(x,y):continue
            pc=share(x,y);trees.append((x,y,sd,pc,u,b))
            if pc>.55 and rs.rand()<pc*.8:   # у опушки ельник ещё гуще
                x2,y2=x+st*.5+rs.uniform(-.25,.25),y+st*.5+rs.uniform(-.25,.25)
                if x2<n-.8 and y2<m-.8 and not band(x2,y2) and ok(x2,y2):trees.append((x2,y2,sd+500,pc,u*.5,rs.rand()))
    sb=.95*(3 if os.environ.get("FAST") else 1)   # чаща по краям: плотная стена деревьев, в том числе за краем карты
    for gx in np.arange(-1.8,n+1.8,sb):
        for gy in np.arange(-1.8,m+1.8,sb):
            x,y=gx+rs.uniform(-.3,.3),gy+rs.uniform(-.3,.3);sd=rs.randint(1000)
            if (y<.4 and x<NE+.5) or (x<.4 and y<WE+.5) or lake_d(x*T,y*T)<1.3:continue   # под горами и в озере не ставим
            if not(band(x,y) or x<0 or y<0 or x>n or y>m):continue
            if pathd(np.float32(x*T),np.float32(y*T))<1.0*T:continue
            trees.append((x,y,sd,max(share(x,y),.35),rs.rand(),rs.rand()))
    print('trees',len(trees),int(time.time()-t0),flush=True)
    for x,y,sd,pc,u,b in trees:
        if u<pc:
            s.add(SV.pine(rs.uniform(95,140),rs.uniform(17,24),sd,b<.06),(x*T,y*T,0),rs.uniform(0,6),sc=1.)
            continue
        k=sd%7
        if k<2:s.add(L4.pine(int(70+sd%50),8+sd%4,sd),(x*T,y*T,0),sd*.7,sc=.9)
        elif k==6 and sd%3==0:L4.ftree(s,x,y,60+sd%30,7,sd,dead=True)
        else:L4.ftree(s,x,y,70+sd%60,8+sd%4,sd,('leaf','leafA','leafG')[sd%3])
    s.add(SV.wagon(),((TOWN[0]+1.6)*T,(TOWN[1]+.3)*T,0),math.pi-.1,sc=.8)   # повозка в город
    # кусты, грибы, камни, поваленные стволы
    for i in range(560):
        x,y=rs.uniform(3,n-1),rs.uniform(3,m-1)
        if band(x,y) or lake_d(x*T,y*T)<1.3 or pathd(np.float32(x*T),np.float32(y*T))<1.4*T or any(math.hypot(x-c[0],y-c[1])<r*.8 for c,r in CLEAR):continue
        q=i%6
        if q<3:s.stampleaf((x*T,y*T,8),(14,14,10),220,'leafG' if i%2 else 'leaf',300+i)
        elif q==3:s.add(mush(i),(x*T,y*T,0),sc=1.)
        elif q==4:s.add(rubble(i,6,'mstone',14),(x*T,y*T,0),sc=1.)
        else:s.add(L4.log_(60+i%40,5+i%3),(x*T,y*T,0),rs.uniform(0,6),sc=1.)
    s.tufts(60000,lambda x,y:True,'grass',7,5)
    s.outdoor=(.14,.16,.2);return s,tg,sm,sp
def oak(s,x,y,ground=False):
    """огромный раскидистый дуб: толстый короткий ствол, корни, широкие почти горизонтальные сучья, крона шатром выше леса.
    Нижний сук тянется к зрителю, на нём сидит сова; спереди крона не опускается, чтобы сову было видно"""
    rs=np.random.RandomState(7);C=V(x*T,y*T,0);o=[];fr=math.pi/4   # fr - в сторону камеры
    o+=[cap((0,0,-4),(0,0,60),27,23,'bark'),cap((0,0,60),(3,-2,112),23,19,'bark'),ell((0,0,10),(36,36,20),'bark')]
    for k in range(8):   # корни
        a=k*math.tau/8+rs.uniform(-.25,.25);d=V(math.cos(a),math.sin(a),0);L=rs.uniform(62,90)
        o+=[cap(V(0,0,22)+d*10,d*L*.5+V(0,0,6),15,9,'bark'),cap(d*L*.5+V(0,0,6),d*L+V(0,0,-2),9,3,'bark')]
    leaves=[];low=None
    for k,(a,z0,L,up) in enumerate(((fr-math.pi/2,80,205,-4),(fr+math.pi/2,90,150,10),(fr+math.pi,86,130,6))):   # нижние сучья, почти горизонтальные: вправо (на нём сова), влево, назад
        d=V(math.cos(a),math.sin(a),0);m=V(0,0,z0)+d*L*.55+V(0,0,up*.6);e=V(0,0,z0)+d*L+V(0,0,up)
        o+=[cap(V(0,0,z0-8),m,13,9,'bark'),cap(m,e,9,4.5,'bark'),cap(m,m+V(-d[1],d[0],0)*40+V(0,0,22),5,2.5,'bark')];leaves+=[(e+V(0,0,4),(22,22,14),.7)]
        if k==0:low=(V(0,0,z0)+d*L*.74+V(0,0,up*.74),a)
    for k in range(8):   # главные сучья: от развилки во все стороны и вверх
        a=fr+.2+k*math.tau/8+rs.uniform(-.15,.15);d=V(math.cos(a),math.sin(a),0)
        b=V(0,0,rs.uniform(100,125));m=b+d*rs.uniform(70,95)+V(0,0,rs.uniform(28,45));e=m+d*rs.uniform(60,85)+V(0,0,rs.uniform(45,75))
        o+=[cap(b,m,16,11,'bark'),cap(m,e,11,5,'bark')]
        for j in range(3):
            q=V(math.cos(a+(j-1)*.7),math.sin(a+(j-1)*.7),0);t=e+q*rs.uniform(30,50)+V(0,0,rs.uniform(10,35));o.append(cap(e,t,5,2,'bark'));leaves.append((t,(48,48,32),1.))
        if math.cos(a-fr)<.2:leaves.append((m+V(0,0,40),(55,55,34),1.))   # спереди сук без листвы внизу: не закрывает сову
    top=V(-10,-10,0)
    for k in range(3):   # вершина: выше всего леса
        a=fr+math.pi+(k-1)*.9;t=V(math.cos(a)*35,math.sin(a)*35,rs.uniform(285,320))+top;o.append(cap(V(0,0,120),t,13,4,'bark'));leaves.append((t+V(0,0,10),(70,70,46),1.3))
    for k in range(7):   # шатёр кроны из неровных шапок, а не один купол
        a=k*math.tau/7+.4;r_=rs.uniform(55,80);leaves.append((V(math.cos(a)*r_-15,math.sin(a)*r_-15,rs.uniform(205,255)),(rs.uniform(58,72),rs.uniform(58,72),rs.uniform(36,46)),1.1))
    leaves.append((V(-20,-20,275),(80,80,50),1.3))
    s.add(o,tuple(C),0.,sc=1.)
    if ground:return
    for i,(c,r,k) in enumerate(leaves):s.stampleaf(C+c,r,int(r[0]*r[1]*.55*k),('leafA' if i%5==2 else ('leaf','leafG')[i%2]),7700+i)
    P,a=low;P=C+P+V(0,0,7)   # сова на нижнем суку, смотрит на отряд
    s.add(L4.owl(pose()),tuple(P),fr-.35,sc=2.1);s.light(tuple(P+V(18,18,26)),(255,220,120),60,.9,False,.1)
def anim(s,img,fr):   # водопад течёт вниз, от него по озеру расходятся круги (4 кадра, петля)
    img=img.astype(F32);ph=fr*math.pi/2;WX=WFX*T
    g=s.mat==MI['wfall']
    if g.any():
        ys,xs=np.where(g);P=s.P[ys,xs];v=np.sin(P[:,2]*.3+np.sin(P[:,0]*.7)*1.5+ph)+.6*np.sin(P[:,2]*.71-P[:,0]*.3+2*ph)
        img[ys,xs]*=np.clip(1+.18*v,.7,1.4)[:,None]
    g=np.isin(s.mat,[MI['lakew'],MI['foam']])
    if g.any():
        ys,xs=np.where(g);P=s.P[ys,xs];d=np.hypot(P[:,0]-WX,(P[:,1]-.7*T)*1.4);v=np.sin(d*.2-ph)
        img[ys,xs]*=np.clip(1+.3*np.exp(-d/110)*(v>.7)+.05*v,.8,1.5)[:,None]
    return np.clip(img,0,255).astype(np.uint8)
def save_big(D,name='forest'):
    import gc,time;t0=time.time();NFR=4
    s,tg,sm,sp=bigforest();print('scene',int(time.time()-t0),s.w,s.h,flush=True)
    s.bake((64,74,104),(.3,-.6,.8),(90,90,120));print('bake',int(time.time()-t0),flush=True)
    w,h=s.w,s.h;f0=s.render(0,bloom=.35,vig=0);q,pal=quant(f0,150)
    quant(f0,0,pal)[0].convert('RGB').save(os.path.join(D,name+'.png'))   # фон - ОДИН кадр (раньше 4 кадра 2x2 = 500 МБ видеопамяти)
    g=np.isin(s.mat,[MI['wfall'],MI['lakew'],MI['foam']]);ys,xs=np.where(g);x0,y0=max(int(xs.min())-2,0),max(int(ys.min())-2,0);x1,y1=min(int(xs.max())+3,w),min(int(ys.max())+3,h)
    pw,ph=x1-x0,y1-y0;st=np.zeros((ph*NFR,pw,4),np.uint8)
    for i in range(NFR):
        fi=np.array(quant(anim(s,f0,i),0,pal)[0].convert('RGB'))[y0:y1,x0:x1];st[i*ph:(i+1)*ph,:,:3]=fi;st[i*ph:(i+1)*ph,:,3]=g[y0:y1,x0:x1]*255
    Image.fromarray(st).save(os.path.join(D,name+'_anim.png'));del f0;gc.collect();print('frame+anim',pw,ph,int(time.time()-t0),flush=True)
    dep=np.where(s.D<-9e4,-400,s.D);DR=float(math.ceil((dep.max()+500)/100)*100);d16=np.clip((dep+400)/DR*65535,0,65535).astype(np.uint16);im=np.zeros((h,w,3),np.uint8);im[...,0]=d16>>8;im[...,1]=d16&255;Image.fromarray(im).save(os.path.join(D,name+'_depth.png'));del dep,d16,im
    WX,WY=s.rn*T,s.rm*T;r=3.;nx,ny=int(WX/r),int(WY/r);occ=s.vg[40:40+nx,40:40+ny,3:9].any(2);occ[:2]=occ[-2:]=True;occ[:,:2]=occ[:,-2:]=True
    gx,gy=np.meshgrid((np.arange(nx)+.5)*r,(np.arange(ny)+.5)*r,indexing='ij')
    occ|=band(gx/T,gy/T)|(lake_d(gx,gy)<1.02)
    o2=occ.copy()
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):o2|=np.roll(occ,(dx,dy),(0,1))
    wk=(~o2).T;lab,_=ndimage.label(wk);qq=np.argwhere(wk);k=qq[np.abs(qq-[int(START[1]*T/3),int(START[0]*T/3)]).sum(1).argmin()]
    Image.fromarray(((lab==lab[tuple(k)])*255).astype(np.uint8)).save(os.path.join(D,name+'_walk.png'))
    gx,gy=np.meshgrid((np.arange(int(WX/12))+.5)*12,(np.arange(int(WY/12))+.5)*12);P=np.stack([gx.ravel(),gy.ravel(),np.full(gx.size,14)],-1).astype(F32);N=np.zeros_like(P);L=np.zeros((len(P),3),F32)+V(*s.ambc)/255*.85
    for Lp,col,rad,kk,sh,f in s.lights:
        d=Lp-P;rr=ln(d);att=np.clip(1-rr/rad,0,1)**1.5*kk*.85;L+=(att*(s.vis(P,N,Lp,rad,20) if sh else 1))[:,None]*col
    L+=V(*s.outdoor);L=np.clip(.32+1.0*(1-np.exp(-1.5*L)),0,1);Image.fromarray((L.reshape(gx.shape+(3,))*255).astype(np.uint8)).save(os.path.join(D,name+'_light.png'))
    X,Y=np.meshgrid((np.arange(nx)+.5)*3,(np.arange(ny)+.5)*3);Image.fromarray(np.where(L4.swamp_d(X.astype(F32),Y.astype(F32))<244,3,1).astype(np.uint8)).save(os.path.join(D,name+'_surf.png'))
    J=dict(w=w,h=h,ox=s.ox,oy=s.oy,wx=float(WX),wy=float(WY),frames=1,floor=True,drange=DR,anim=[x0,y0,pw,ph,NFR],fires=[[float(c) for c in P_] for P_,_,_ in s.fl])
    vg=(s.vg,s.vlo,s.vr);del s;gc.collect();print('main saved',int(time.time()-t0),flush=True)
    # земля без объектов: для прозрачности
    g,_,_,_=bigforest(True);g.vg,g.vlo,g.vr=vg;g.voxels=types.MethodType(lambda self,*a:None,g)
    g.bake((64,74,104),(.3,-.6,.8),(90,90,120));f=g.render(0,bloom=.3,vig=0)
    quant(f,0,pal)[0].convert('RGB').save(os.path.join(D,name+'_floor.png'));print('floor',int(time.time()-t0),flush=True)
    fn=os.path.join(D,'rooms.json');o=json.load(open(fn));o[name]=J;json.dump(o,open(fn,'w'))
    return J
if __name__=='__main__':
    G=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
    print('ok',save_big(G)['w'])
    import chunk_room;chunk_room.split('forest')   # распил на квадраты 1024 для лёгкого рендера (в игре грузятся только квадраты у камеры)
