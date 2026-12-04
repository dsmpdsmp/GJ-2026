# -*- coding: utf-8 -*-
"""Наброски меню выбора героя: таверна со столом и экран героя. Фронтальная камера вместо изометрии.
python tavern.py -> ../наброски_меню (в игру ничего не пишет)"""
import engine as E,chars as C,world as WM,inspect,tempfile,sys,os,math,base64,io,json
from world import *
from multiprocessing import Pool
H_=os.path.dirname(os.path.abspath(__file__));OUT_=os.path.join(H_,'..','наброски_меню')
ORDER=['fighter','paladin','barbarian','rogue','mage','cleric','ranger','necro']
def camera(deg):
    a=math.radians(deg);c,s=math.cos(a),math.sin(a);R[:]=(0,-1,0);F[:]=(c,0,s);U[:]=(-s,0,c)
    k=-.55*R+.62*U+.56*F;KEY[:]=k/np.linalg.norm(k);k=.85*R+.25*U-.46*F;RIM[:]=k/np.linalg.norm(k)
# ---------- материалы таверны
def floort(P,N):
    x,y=P[:,0]+900,P[:,1]+900;W=15.;r=np.floor(x/W);yo=y+h2(r,0,4)*130;c=np.floor(yo/96);q=h2(r,c,5)
    m=.62+.34*q+.25*(vn(x*.7,y*.05,6)-.5);m=np.where((x%W<1.6)|(yo%96<1.4),.28,m);m=np.where((np.abs(yo%96-5)<1.2)&(np.abs(x%W-7)<1.4),.4,m);return m,None
mat('tfloor','130b0d 251613 3d261c 593726 77492f 98683f',tex=floort)
def twall(P,N):
    u=P[:,1]+900;z=P[:,2];m=.62+.26*fbm(u*.03,z*.04,3)+.1*(vn(u*.5,z*.5,4)-.5);o=np.full(len(P),-1)
    pl=z<46;w=13.;k=h2(np.floor(u/w),0,5);m=np.where(pl,.7+.3*k+.22*(vn(u*.7,z*.05,6)-.5),m);m=np.where(pl&(u%w<1.5),.3,m);o=np.where(pl,MI['tpan'],o)
    br=(~pl)&(fbm(u*.02+4,z*.03,17)>.6);r=np.floor(z/7);ub=u+(r%2)*8;o=np.where(br,MI['wbrick0'],o);m=np.where(br,np.where((z%7<1.3)|(ub%16<1.3),.35,.75+.3*h2(np.floor(ub/16),r,2)),m)
    return m,o
def rugt(P,N):
    x,y=P[:,0],P[:,1];d=(np.abs((x+y*.5)%36-18)<1.6)|(np.abs((x-y*.5)%36-18)<1.6);sh=np.where((np.abs(x-150)<34)&(np.abs(y)<132),.45,1.);return (.62+.12*(vn(x*.5,y*.5,3)-.5)-.14*d)*np.where(P[:,0]*0+RUGSH[0]>0,sh,1.2),None
RUGSH=[1]
mat('rug','12060f 270a17 47101d 6b1a24 8d2c2e b04a3f',tex=rugt)
mat('tpan','130b0d 271617 43291f 653e29 8a5b38 b0804f')
mat('wbrick0','0f0a10 221620 41272a 693f31 98613d c48f58')
mat('twall','171018 2c2126 4a3835 6e5546 94775a b99c74',tex=twall)
mat('night','0a1024 13203f 1f3a63 35608c',emit=1)
mat('ttop','1a0f0e 331d16 54321f 7a4b2c a06a3d c79257',tex=lambda P,N:(np.where((P[:,0]+300)%11<1.2,.42,.74+.22*h2(np.floor((P[:,0]+300)/11),0,5)+.25*(vn(P[:,0]*.8,P[:,1]*.06,6)-.5)),None))
mat('glassb','06140f 0d2a1c 18492f 2a7048 58a870 b0e8b8',.6)
mat('bread','2a1410 54301a 8a5526 bd8238 e2b160 f6dc9c')
# ---------- посадка: ноги и рясы сидя, поверх обычных классов
_legs,_cone,_blade,_axe,_shield,_box=C.legs,C.cone,C.blade,C.axe,C.shield,C.box;_skull=C.skull
def slegs(p,m1='dleather',m2='leather',r=3.2,hip=17,sp=4,mf=None,knee=None,claws=None):
    o=[]
    for s in(1,-1):o+=[cap((0,s*sp*.9,16),(12,s*(sp+1.8),15.5),r*1.1,r,m1),cap((12,s*(sp+1.8),15.5),(12.5,s*(sp+2),4),r,r*.85,m2),box((14.2,s*(sp+2.2),1.9),(4.2,2.6,1.9),mf or m2,1.2)]
    return o
def scone(a,b,ra,rb,m='steel',wave=0,n=7,hollow=0):
    if a[2]<=1.5 and b[2]>30:     # ряса
        up=_cone((0,0,11),(0,0,b[2]),9.2,rb,m,wave*.5,n);th=[cap((0,s*3.6,15),(12,s*5,15),4.6,4.4,m) for s in(1,-1)];dr=_cone((12.5,0,.5),(11,0,17),9.2,7.4,m,wave,n)
        fs=[q.f for q in[up]+th]
        def f(p):
            d=np.maximum(dr.f(p),9.-p[:,0]);
            for g in fs:d=np.minimum(d,g(p))
            return d
        return Pr(f,m,(4,0,18),27)
    if a[2]<13 and b[2]>20 and b[2]<40 and abs(a[0])<2 and abs(a[1])<1 and ra>5:
        t=(13-a[2])/(b[2]-a[2]);return _cone((a[0],a[1],13),b,ra+(rb-ra)*t,rb,m,wave,n,hollow)
    return _cone(a,b,ra,rb,m,wave,n,hollow)
def ntrim(P,N): return .9+.16*(vn(P[:,1]*.5,P[:,2]*.12,4)-.5),np.where((P[:,2]<3.4)&(P[:,2]>2.),MI['e_g3'],-1)
mat('e_g3','0e2a1c 15502e 1f7a42 34a85c')
mat('nrobe','09070f 14101d 221b30 342a47 4b3e62 6d5c84',tex=ntrim)
mat('ncloth','09070f 14101d 221b30 342a47 4b3e62 6d5c84')
mat('antler','1c120f 3d281c 664630 93704c bd9a70 e2c79c')
def necro2(p):
    b=p['bob'];rh,_,lh,_=hands(p,(8,-13,24),(0,0,1),(12,10,25));rh,lh=V(*rh),V(*lh)
    o=[C.cone((0,0,.5),(0,0,34+b),10.2,5.4,'nrobe',1.2,8),torso(b,'ncloth',(5.6,7.2,9),28),tor((0,0,22+b),7.2,1.4,'dleather'),box((7.6,0,22+b),(1.1,2.2,2),'rust',.4),ell((8.6,0,22+b),1.1,'e_grn')]
    # грудина и рёбра
    o+=[cap((6.6,0,33+b),(7,0,25.6+b),.8,.6,'bone')]
    for i in range(3):
        for s in(1,-1):o+=[cap((6.6,s*.6,32-i*2.7+b),(5.6,s*4,31.6-i*2.7+b),.85,.8,'bone'),cap((5.6,s*4,31.6-i*2.7+b),(3.4,s*6,30.2-i*2.7+b),.8,.5,'bone')]
    o+=[ell((-1,0,36.6+b),(7.4,10.4,3.6),'ncloth'),tor((0,0,37.4+b),6.6,1.,'rust')]
    for s in(1,-1):   # наплечники-черепа
        c=V(1.5,s*10.6,37+b);o+=[ell(c,(4,3.6,3.5),'bone'),box(c+V(2.6,0,-3),(1.4,1.9,1.3),'bone',.5)]+[ell(c+V(3.3,k,-.4),(1,.95,1.1),'dark') for k in(-1.4,1.4)]+[cap(c+V(-1,s*1.5,2.4),c+V(-2,s*3.2,7.5),1.3,.3,'bone')]
    for s,h in((1,lh),(-1,rh)):o+=[cap((0,s*8,34+b),h-V(1.6,0,-1),3,4.2,'ncloth'),tor(h-V(1.2,0,-.8),3.4,.7,'e_g3',tuple(h-V(0,s*8,34))),ell(h,(2,2,1.9),'bone')]+[cap(h+V(.6,k,-.2),h+V(2.4,k*1.1,.9),.65,.45,'bone') for k in(-1.2,0,1.2)]
    # капюшон и череп
    z=46+b;o+=[sub(ell((-.8,0,z),(9.8,9.4,10.8),'ncloth'),ell((8,0,z-1.2),(8,6.9,8.6),'ncloth')),cap((-3,0,z+8.6),(-8,0,z+10),3.4,.8,'ncloth'),ell((-.4,0,z-1),(6.8,6.6,7.6),'void')]
    o+=[ell((2.6,0,z+1.6),(5.4,5.5,5.2),'bone'),box((4.6,0,z-2.4),(2.6,3.7,2.2),'bone',1.2)]+[ell((5.2,s*3.4,z-2.2),(1.9,1.5,1.2),'bone') for s in(1,-1)]+[box((4.6,0,z-6),(2.2,2.8,1.5),'bone',.9)]
    o+=[box((6.6,0,z-4.35),(1,2.6,.45),'dark')]+[box((7.1,k,z-4.1),(.4,.2,1.2),'dark') for k in(-1.8,-.6,.6,1.8)]+[cap((7.4,0,z-1.2),(7.3,0,z-2.2),.45,.75,'dark')]
    o+=eyepair((2.6,0,z+.6),2.55,4.8,0,'lich','e_g2')
    # коса
    t=rh+V(0,0,30);o+=[cap(rh-V(0,0,21),t,1.3,1.3,'wood'),ell(t,2.1,'rust'),tor(rh+V(0,0,8),1.6,.6,'bone'),tor(rh+V(0,0,-8),1.6,.6,'bone')]
    pt=[t+V(0,-1,0),t+V(0,-4,3),t+V(0,-8,2.8),t+V(0,-11.5,-.8),t+V(0,-13,-6.5)];ra=[2.2,2.1,1.7,1.1,.3]
    for i in range(4):o.append(cap(pt[i],pt[i+1],ra[i],ra[i+1],'steel'))
    o+=[ell(t+V(1.6,0,0),1.3,'e_grn')]
    c=lh+V(1.6,0,5.4);o+=[ell(c,(2.6,2.6,2.9),'e_grn'),cap(c+V(0,.6,1.6),c+V(0,-.6,6.6),1.6,.3,'e_grn'),cap(c+V(0,1.8,.6),c+V(0,2.8,4.4),1,.2,'e_grn')]
    return o
def druid2(p):
    b=p['bob'];rh,_,lh,_=hands(p,(10,-8,21),(0,0,1),(12,13,25));rh,lh=V(*rh),V(*lh);z=45+b
    o=C.legs(p,'dleather','leather',3.1)+[torso(b,'dgreen',(5.8,7.2,9.2),27),C.cone((0,0,13),(0,0,24+b),8.2,6.2,'green',.8,6),tor((0,0,21.5+b),6.8,1.4,'leather'),ell((6.9,0,21.5+b),(1.2,1.9,1.9),'antler'),cap((5.6,-6,34+b),(6.2,5,23+b),1.2,1.2,'leather'),cape('dgreen',36+b,6,10,sway=math.sin(p['t'])*.6)]
    o+=arm((0,-8,33+b),rh,'green','leather',2.7,'leather',-1)+arm((0,8,33+b),lh,'green','leather',2.7,'leather')
    for s,h in((1,lh),(-1,rh)):o+=[tor(h-V(1.6,0,-1.6),2.5,.7,'antler',tuple(h-V(0,s*8,33)))]
    for q,(zz,rx,ry_,n,m) in enumerate(((35.4,7.2,11.4,15,'dgreen'),(37,6.4,9.8,13,'green'),(38.6,5.4,8,11,'leaf'))):   # накидка из листьев
        for k in range(n):
            a=(k+.5*(q%2))*2*math.pi/n;c,s=math.cos(a),math.sin(a);o.append(cap((rx*.7*c,ry_*.7*s,zz+b),(rx*1.05*c,ry_*1.05*s,zz-4.4+b),2.1,.5,m))
    o+=[sub(ell((-.8,0,z+.6),(9.2,9,9.8),'dgreen'),ell((8,0,z-1),(8,6.7,7.8),'dgreen')),cap((-4,0,z+6),(-9,0,z+5),4,.8,'dgreen'),ell((-.4,0,z-1),(6.6,6.4,7),'void')]
    # маска: череп оленя
    o+=[ell((3.4,0,z+2.2),(5,5.2,4.4),'bone'),cap((6.2,0,z+1),(9.2,0,z-8),3.7,2.2,'bone'),ell((9.4,0,z-8.2),(2,2.5,1.9),'bone')]+[ell((4.6,s*3.9,z-1.6),(2,1.4,1.8),'bone') for s in(1,-1)]+[ell((11,s*1.05,z-8.2),(.8,.75,1),'dark') for s in(1,-1)]+[cap((9.2,0,z+2.4),(11.2,0,z-5.6),.3,.3,'antler')]
    o+=[cap((6,k,z-8),(7.4,k*1.2,z-14+abs(k)),1.5,.4,'leaf' if k%2 else 'green') for k in(-3,-1.5,0,1.5,3)]
    o+=eyepair((3.4,0,z+.8),3.5,4.6,0,'lich','e_g2')
    for s in(1,-1):
        A=[(1,s*4,z+6.5),(0,s*8,z+11),(0,s*11.5,z+17),(1,s*11,z+24)];ra=(1.8,1.5,1.15,.35)
        for i in range(3):o.append(cap(A[i],A[i+1],ra[i],ra[i+1],'antler'))
        o+=[cap(A[1],(2,s*6.2,z+17),1.1,.3,'antler'),cap(A[2],(0,s*16,z+20.5),1.,.3,'antler'),cap((0,s*9.6,z+13.6),(0,s*14.5,z+14.5),.95,.3,'antler'),ell(A[0],(2.3,2.3,1.6),'leaf')]
    o+=[cap((-9,-5,24+b),(-8,-11,43+b),3.2,3.5,'leather'),tor((-8,-11,42.4+b),3.5,.8,'antler',(.1,-.3,1))]
    for k in(-1.8,0,1.8):o+=[cap((-8+k*.4,-11+k,42+b),(-8+k*.4,-12.4+k,50+b),.6,.6,'wood'),cap((-8+k*.4,-12+k,47+b),(-8+k*.4,-12.6+k,51+b),1.5,.9,'red')]
    c=lh+V(1,0,0);pt=[c+V(0,(1-u*u)*5.5-4.5*0-(1-0)*0+(-5.5*(0)),u*19)+V(0,0 if abs(u)<.9 else 1.2,0) for u in np.linspace(-1,1,11)]
    for i in range(10):o.append(cap(pt[i],pt[i+1],.8+.7*(1-abs(i-4.5)/4.5),.8+.7*(1-abs(i-3.5)/5.5),'wood'))
    return o+[cap(pt[0],pt[-1],.35,.35,'white'),cap(c+V(0,4.6,-2.6),c+V(0,4.6,2.6),1.7,1.7,'leather')]
NEW={}   # necro2/druid2 - прежние модели меню; сейчас меню берёт модели прямо из игры (chars.py)
# штампы глаз под крупный пиксель
E.EYES.update({n:(v[1],v[1]) for n,v in E.EYES.items()})
E.EYES['lich']=(['.dddd.','dddddd','ddoodd','ddoodd','ddoddd','.dddd.'],)*2
E.EYES['norse']=(['hhhhh..','.hhhhhh','.dddddd','.wwoodw','..wood.'],)*2
E.EYES['deer']=(['.dd.','dddd','.dd.'],)*2   # глаза маски следопыта поменьше
STRIP={'cleric':('red',2.6)}
MODE={'m':'chair'}
def mug(h): h=V(*h)+V(3,0,1);return [_cone(h-V(0,0,4),h+V(0,0,4),3,3.3,'plank'),tor(h-V(0,0,2.4),3.1,.7,'dsteel'),tor(h+V(0,0,2.6),3.2,.7,'dsteel'),ell(h+V(0,0,4),(3.1,3.1,1.6),'white')]
def seated(k,mode,q):
    f=NEW.get(k) or getattr(C,k);tb=mode=='table';b=pose(**q)['bob']
    C.legs=slegs;C.cone=scone
    C.blade=(lambda h,*a,**q:mug(h) if h[1]<0 else []) if tb and k=='fighter' else _blade
    C.axe=(lambda h,*a,**q:mug(h)) if tb and k=='barbarian' else _axe
    C.shield=(lambda *a,**q:[]) if tb else _shield
    C.skull=lambda c,k=1.,m='bone':[ell(V(*c),(2.3*k,2.3*k,2.4*k),m),box(V(*c)+V(1.3,0,-2)*k,(1*k,1.3*k,.8*k),m,.3*k),ell(V(*c)+V(2.05*k,.95*k,.15*k),.45*k,'dark'),ell(V(*c)+V(2.05*k,-.95*k,.15*k),.45*k,'dark'),ell(V(*c)+V(2.25*k,0,-1*k),.3*k,'dark')]   # глазницы черепков поменьше
    PT=dict(fighter=dict(rh=(13,-8,27),rw=(0,0,1),lh=(14,7,23)),paladin=dict(rh=(7,-14,20),rw=(0,0,1),lh=(14,7,23)),barbarian=dict(rh=(14,-8,29),lh=(14,7,24)),rogue=dict(rh=(13,-7,27),rw=(0,.15,1),lh=(13,6,24),lw=(.2,-1,0)),mage=dict(rh=(8,-13,23),lh=(14,6,24)),cleric=dict(rh=(8,-13,23),rw=(0,0,1),lh=(13,7,32)),ranger=dict(rh=(13,-6,25),lh=(8,13,26)),necro=dict(rh=(6,-14,24),lh=(14,7,27)))
    PC={k:dict() for k in ORDER};PC['ranger']=dict(lh=(12,14.5,20),lw=(.05,.2,1));PC['paladin']=dict(lh=(12,6.5,20),rh=(7,-11,22));PC['rogue']=dict(rh=(11,-9,21),rw=(.15,-.2,1),lh=(11,9,21),lw=(.15,.2,1));PC['barbarian']=dict(rh=(9,-8.5,20))   # руки и оружие ровно как в игровом спрайте
    try:o=f(pose(**q,**(PT if tb else PC)[k]))
    finally:C.legs,C.cone,C.blade,C.axe,C.shield,C.skull=_legs,_cone,_blade,_axe,_shield,_skull
    for q in o:
        if MATS[q.m]['name']=='bsteel':q.m=MI['steel']      # без крови
    LAP=dict(fighter='red',paladin='white',ranger='rangd',rogue='tunic',barbarian='leather')   # подол туники, как у стоящего спрайта
    if k in LAP:
        m=LAP[k];o+=[cap((0,s*4,16.6),(8,s*5,16.4),4.6,4.1,m) for s in(1,-1)]+[ell((6,0,16.5),(6,4,3),m)]
        if k=='paladin':o+=[box((11,0,17.4),(1.4,3,1.6),m,.5),box((13,0,12),(.9,3,5.4),m,.4),box((13.8,0,12.4),(.6,1,4.6),'gold',.2)]
    if k in STRIP:
        m,w=STRIP[k];o=[q for q in o if not(MATS[q.m]['name']==m and q.r>12)]+[box((7.4,0,25),(1.4,w,7),m,.5,basis((-.25,0,1))),box((11,0,19.6),(6.5,w,.9),m,.4),box((20,0,9.5),(1.6,w,8.4),m,.5)]
    if k=='mage':
        o=[q for q in o if not(MATS[q.m]['name']=='gold' and 17<q.c[2]<20)]
        hat=lambda r:MATS[r.m]['name'] in('purple','gold','e_blu','e_yel') and r.c[2]>44.5+b
        o=[r for r in o if not hat(r)]+xf([r for r in o if hat(r)],None,(0,0,-1.6))   # шляпа садится на голову
        o+=[ell((-.2,s*4.9,43.6+b),(2.8,1.7,2.4),'white') for s in(1,-1)]+[ell((-2.4,0,43.4+b),(3,4.8,2.6),'white')]   # седые волосы из-под полей
    if k=='ranger' and not tb:   # лук сбоку, дугой наружу — видно форму, тетива прямая
        o=o[:-10];c=V(*PC['ranger']['lh']);d=V(*PC['ranger']['lw']);d/=np.linalg.norm(d);fw=V(0,1,0)-d*d[1];fw/=np.linalg.norm(fw)
        pts=[c+d*(u*15)+fw*(4.2*(1-u*u)-1.4) for u in np.linspace(-1,1,11)]
        for i in range(10):o.append(cap(pts[i],pts[i+1],1.5-.5*abs(i-4.5)/4.5,1.5-.5*abs(i-4.5)/4.5,'wood'))
        o+=[cap(pts[0],pts[-1],.35,.35,'white'),cap(c-d*2.5,c+d*2.5,1.5,1.5,'leather')]+[ell(pts[j],.9,'dleather') for j in(0,-1)]
    return o
def chair(back=1):
    o=[box((1,0,11),(9,10.5,1.4),'wood',.4)]+[cap((x,s*9,0),(x,s*9,11),1.6,1.6,'wood') for x in(-6,8) for s in(1,-1)]
    if back:o+=[cap((-11,s*11,0),(-13,s*11,46),1.8,1.6,'wood') for s in(1,-1)]+[box((-12.6,0,z),(1.2,11,2.6),'wood',.4) for z in(24,34,44)]+[ell((-13,s*11,48),2.4,'rust') for s in(1,-1)]
    return o
def armchair():
    o=[box((1,0,10),(11,14,3),'leather',1.5),box((-12,0,30),(2.6,15,26),'dleather',1.6),box((-9.6,0,31),(1.2,11.5,20),'dred',1),cap((-12,-15,2),(-13,-15,58),2.2,2,'wood'),cap((-12,15,2),(-13,15,58),2.2,2,'wood'),box((-12.5,0,57),(2,13,2.6),'wood',.8),ell((-12.5,0,60),(2,9,4),'wood'),ell((-10.6,0,60),(1.2,2.4,2.4),'gold')]+[ell((-13,s*15,60),3,'gold') for s in(1,-1)]
    for s in(1,-1):o+=[cap((-11,s*15.5,23),(9,s*15.5,22),2,2.2,'wood'),cap((9,s*15.5,22),(9,s*15.5,0),1.8,1.8,'wood'),cap((-10,s*14,0),(-10,s*14,9),1.8,1.8,'wood'),ell((10,s*15.5,22.4),2.8,'rust')]
    return o+[ell((-8,y,z),.9,'gold') for y in(-11,11) for z in(16,26,36,46)]
def bottle(m='glassb',h=9): return [_cone((0,0,0),(0,0,h),2.4,2.3,m),_cone((0,0,h),(0,0,h+3),2.2,.9,m),cap((0,0,h+3),(0,0,h+6),.9,.9,m)]
def hearth(W=44,h=74):
    return [box((6,s*(W-7),h/2-6),(10,8,h/2-6),'brickw',.8) for s in(1,-1)]+[box((7,0,h-7),(13,W+5,4),'wood',.6),box((4,0,h+22),(7,W-13,26),'brickw',.6)]+[box((6,0,h-17),(9,W,8),'brickw',.8),box((8,0,1.5),(14,W+3,1.5),'stone',.5)]
def logs():
    """тлеющие поленья: обугленная кора, рдеющие трещины и торцы, под ними ложе углей"""
    L=[((7,-17,4),(8,15,5),3.4,3),((13,16,4.5),(15,-13,5.5),3.1,2.8),((16,-4,9.5),(10,19,10.5),2.6,2.2),((15,-19,3),(19,-6,2.6),2.4,2.2)]
    o=[ell((11,0,1.6),(9,21,2.2),'lava'),ell((11,0,3.6),(6.5,18,1.6),'ember')]
    rs=np.random.RandomState(4)
    for a,b,ra,rb in L:
        a,b=V(*a),V(*b);o+=[cap(a,b,ra,rb,'charlog'),ell(a,(ra*.55,ra*.55,ra*.55),'lava'),ell(b,(rb*.5,rb*.5,rb*.5),'ember')]
        for t in rs.uniform(.08,.92,8):
            c=a*(1-t)+b*t;r=ra*(1-t)+rb*t;g=rs.uniform(0,2*np.pi);o.append(ell(c+V(np.cos(g)*.3,0,np.sin(g)*.3)*r*2.6,(r*.5,r*.7,r*.36),'ember' if rs.rand()<.6 else 'lava'))
    return o+[ell((8+rs.uniform(0,10),y,2.6),rs.uniform(.8,1.6),'charlog') for y in np.linspace(-19,19,9)]
mat('charlog','050304 0d0809 181012 261719 382220 52302a')
mat('ember','4a0c0e 8c1a14 c8361a ef6a22 ffa438 ffd870',emit=1)
mat('brickw','0d0a10 1f1a22 383036 544849 766660 a08f7e',tex=brickt)
_rs=inspect.getsource(Scene.render).replace('100+fr','100+int(fr)').replace('((3,.55),(9,.5),(22,.42))','((3*s.K,.55),(9*s.K,.5),(22*s.K,.42))')
import re as _re
_a=_rs.index('        for k,(P,sz,cols) in enumerate(s.fl):');_b=_rs.index('        for k,(P,c) in enumerate(s.pts):');_rs=_rs[:_a]+'        _fire(s,img,em,fr)'+chr(10)+_rs[_b:]
from fire import fire as _fire
_ns=WM.__dict__;_ns['_fire']=_fire;exec('class _RR:\n'+_rs,_ns)
class Sc(Scene):
    """сцена с множителем чёткости K: координаты прежние, пикселей в K раз больше"""
    def __init__(s,w,h,ox,oy,K=2):Scene.__init__(s,w*K,h*K,ox*K,oy*K);s.K=K;s.heroes=[]
    def voxels(s):K=s.K;Scene.voxels(s,(-30*K,-262*K,-4*K),(330*K,262*K,200*K),4.)
    def add(s,pr,pos=(0,0,0),yaw=0.,tilt=0.,ol=True,shadow=True,ss=2,sc=1.):return Scene.add(s,pr,V(*pos)*s.K,yaw,tilt,ol,shadow,ss,sc*s.K)
    def light(s,pos,col,rad,k=1.,shadow=True,fl=0.):return Scene.light(s,V(*pos)*s.K,col,rad*s.K,k,shadow,fl)
    def flame(s,P,size=1.,cols=None):return Scene.flame(s,V(*P)*s.K,size*s.K,cols)
    def spark(s,P,c):return Scene.spark(s,V(*P)*s.K,c)
    def plane(s,ax,val,cond,m,flip=False):
        K=s.K;n='xyz'.index(ax);t=(val*K-s.A*R[n]-s.B*U[n])/F[n];P=(s.A[...,None]*R+s.B[...,None]*U+t[...,None]*F).astype(F32);Q=P/K
        g=cond(Q[...,0],Q[...,1],Q[...,2])&(t>s.D);N=np.zeros(3,F32);N[n]=1;N=np.broadcast_to(N,P.shape).copy()
        G=dict(mask=g,mat=np.full(g.shape,MI[m]),P=Q,N=N,D=t);texture(G);G['P']=P
        for k in('D','mat','N','P','m'):getattr(s,k)[g]=G[k][g]
        s.sil[g]=False;return s
Sc.render=_ns['_RR'].render
def win(s,y,z0,z1,w):
    s.plane('x',.3,lambda x,yy,z:(np.abs(yy-y)<w+4)&(z>z0-4)&(z<z1+4),'wood');s.plane('x',.5,lambda x,yy,z:(np.abs(yy-y)<w)&(z>z0)&(z<z1),'night');s.plane('x',.8,lambda x,yy,z:(np.abs(yy-y)<w)&(z>z0)&(z<z1)&((np.abs(yy-y)<1)|(np.abs(z-(z0+z1)/2)<1)),'wood');s.add([box((4,y,z0-5),(5,w+7,1.6),'wood',.4)]);s.light((20,y,(z0+z1)/2),(80,130,220),95,.5,False)
def wallshelf(s,y,z,w,seed):
    rs=np.random.RandomState(seed);s.add([box((6,0,0),(6,w,1.4),'wood',.3)]+[cap((2,q*(w-5),-8),(9,q*(w-5),-1),1.1,1.1,'wood') for q in(1,-1)],(0,y,z))
    for yy in np.arange(-w+5,w-3,8.):
        q=rs.randint(4)
        if q<3:s.add(xf(bottle(('glassb','red','leather')[q],rs.uniform(6,11)),None,(6,yy,1.4)),(0,y,z))
        else:s.add([_cone((6,yy,1.4),(6,yy,9),2.8,3,'plank'),tor((6,yy,4),3,.6,'dsteel')],(0,y,z))
def beams(s,top,ys):
    for y in ys:s.add([box((3,y,top/2),(3.4,5,top/2),'wood',.5)]+[cap((6,y+q*3,top-22),(6,y+q*20,top-4),2.6,2.6,'wood') for q in(1,-1)])
    s.add([box((4,0,top-3),(4.4,262,4.4),'wood',.5)])
def candle_t(s,x,y,z,n=3,seed=1,k=1.):
    s.add(xf(candles(n,seed),None,(0,0,0),.9),(x,y,z));s.light((x+4,y,z+22),(255,180,90),120,k,True,.07)
# Герои рисуются тем же sprite-рендером, что и спрайты в игре: вид в лоб, чистые рампы без дизеринга, та же обводка и покой
GY={'SE':YAW['SE']-np.pi/4,'SW':YAW['SW']-np.pi/4}
NH,NB=20,20   # кадров вдоха (туда-обратно 38) и кадров огня, показ 20 в секунду
IDLE=[dict(bob=.45*(.5-.5*math.cos(math.pi*i/(NH-1))),t=math.asin(-.35*math.cos(math.pi*i/(NH-1)))) for i in range(NH)]
def put(s,k,mode,pos,yaw,sc,tilt=-.1):
    """герой не входит в сцену, только отбрасывает тень; сам рисуется поверх с проверкой глубины.
    Считается в половинном разрешении и увеличивается вдвое: крупный пиксель, как у игровых спрайтов"""
    pos=V(*pos)*s.K;sh=s.K/2;M=rz(yaw)@ry(tilt);fr=[];X,Y=s.px(pos);X-=X%2;Y-=Y%2
    up=lambda a:a.repeat(2,0).repeat(2,1)
    for q in IDLE:
        pr=xf(seated(k,mode,q),M,(0,0,0),sc*sh);x0,y0,w,h=-int(62*sc*sh),-int(84*sc*sh),int(124*sc*sh),int(100*sc*sh)
        G=trace(pr,x0,y0,w,h,3);W,WN=G['P'],G['N'];G['P']=(W@M)/(sc*sh);G['N']=WN@M;texture(G);G['P'],G['N']=W,WN;im=shade(G)
        D=np.where(G['mask'],G['D']*2+pos@F,-1e6);O=D.copy()
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):O=np.maximum(O,np.roll(D,(dy,dx),(0,1)))
        fr.append((X+2*x0,Y+2*y0,up(im),up(np.where(G['mask'],D,O-1.))))
        if not len(fr)>1:s.occ.append((xf(seated(k,mode,q),M,(0,0,0),sc*s.K),pos))
    s.heroes.append((k,fr))
def layer(s,f,tint):
    """слой героев кадра f с учётом того, что их заслоняет"""
    Z=s.D.copy();ids=np.zeros(Z.shape,np.uint8);img=np.zeros(Z.shape+(4,),np.uint8)
    for k,fr in s.heroes:
        X,Y,im,D=fr[f];h,w=D.shape;y0,x0=max(0,-Y),max(0,-X);y1,x1=min(h,s.h-Y),min(w,s.w-X);sl=(slice(Y+y0,Y+y1),slice(X+x0,X+x1));im=im[y0:y1,x0:x1];D=D[y0:y1,x0:x1]
        g=(im[...,3]>0)&(D>Z[sl]);Z[sl][g]=D[g];ids[sl][g]=ORDER.index(k)+1;c=np.clip(im[g][:,:3]*np.array(tint),0,255).astype(np.uint8);img[sl][g]=np.concatenate([c,np.full((len(c),1),255,np.uint8)],1)
    return img,ids
mat('catfur','060507 0d0b10 17141b 241f29 35303c 4a4452')
mat('catw','24242c 4a4a56 7c7c88 a8a8b0 cccad0 eceaee')
mat('catgrn','10140e 2a3424 4a5a3c 6e8258 98a87c c8d2a8')
mat('catpink','3a1a20 74343c b05a60 d88a88 f0b6b0 fbdcd6')
def maxwell():
    """кот Максвелл как на референсе: чёрная буханка без лап и хвоста, крупная голова на краю, белая маска от носа к груди, длинные усы"""
    o=[ell((0,2.6,5.8),(7,9.6,6.1),'catfur'),ell((-1.6,6,7.6),(5.4,5.8,5),'catfur'),ell((2.4,-2,4),(5.6,5,4),'catfur')]
    H=V(4.2,-5.2,9.8);o+=[ell(H,(5.4,6.2,5.4),'catfur')]+[ell(H+V(1.8,s*2.6,-2.2),(3.4,2.8,2.8),'catfur') for s in(1,-1)]
    o+=[ell(H+V(4.6,0,-1.9),(1.5,2.6,1.6),'catw'),ell(H+V(4.8,0,-3.4),(1.3,1.5,1.6),'catw'),ell(H+V(3.9,0,-5.6),(1.9,2.4,2.6),'catw'),ell(H+V(3,0,-7.6),(1.6,1.9,1.6),'catw'),
        ell(H+V(5.5,0,-.9),(.55,.7,.45),'catpink'),ell(H+V(5.6,0,-2.6),(.4,.9,.25),'dark')]
    for s in(1,-1):
        o+=[C.cone(tuple(H+V(-.4,s*3.1,3.4)),tuple(H+V(-.2,s*5.2,8.4)),2.6,.3,'catfur'),C.cone(tuple(H+V(.3,s*3.2,3.6)),tuple(H+V(.2,s*4.8,7.4)),1.3,.2,'catpink'),
            ell(H+V(4.3,s*2.5,1),(.8,1.45,1.45),'catgrn'),ell(H+V(4.9,s*2.5,.9),(.4,.6,.95),'dark'),ell(H+V(5.05,s*2.85,1.5),.28,'white')]
        for dz in(.6,-.2,-1):o.append(cap(tuple(H+V(5.2,s*1.6,-1.9+dz*.3)),tuple(H+V(4.6,s*8.2,-1.4+dz*1.8)),.3,.2,'catw'))
    return o
def boar():
    """старый череп кабана с рогами над камином: на деревянном щите, морда вниз, как на стене охотника"""
    o=[box((1.6,0,4),(1.4,9,13),'wood',2.5),ell((2.4,0,4),(1,6,9),'plank')]
    o+=[ell((7,0,10),(4.6,6.4,4.6),'oldbone'),ell((9,0,7.4),(3.6,5.4,4.2),'oldbone'),_cone((9.4,0,6),(11.4,0,-8.5),4.6,1.9,'oldbone'),ell((11.4,0,-9.4),(1.6,2.2,1.2),'oldbone'),
        cap((11.2,0,13),(12.4,0,-1),.55,.55,'oldbone2'),cap((12.2,0,3),(12.6,0,-8),1.1,.7,'dark'),cap((12.4,0,1),(12.8,0,-6),.4,.3,'bone')]
    for s in(1,-1):
        o+=[ell((7.6,s*6.4,8.6),(2.4,1.4,2),'dark'),cap((7,s*5.6,11),(7.8,s*7.2,6.2),.9,.9,'oldbone'),cap((10.8,s*2.3,9),(12.4,s*1.4,-6),.7,.5,'oldbone2'),
            ell((11.8,s*3.2,-2),(.8,.6,1.4),'dark'),ell((9.6,s*3.6,12.4),.7,'oldbone2')]
        A=[V(6.4,s*5,12.6),V(6.8,s*9.4,14.6),V(7.6,s*13,17.6),V(8.6,s*14.6,22.4),V(9.6,s*13.8,27),V(10.4,s*11.6,29.6)]
        for i in range(5):o.append(cap(A[i],A[i+1],1.9-.32*i,1.6-.3*i,'horn'))
    return o
mat('oldbone','150d08 3a2614 6a4a26 9a7440 c4a066 e6cf9a')
mat('oldbone2','0e0806 2a1a0e 4e3418 7a5628 a07c44 c4a466')
mat('horn','0c0806 2a2018 4e4232 7a6c56 a89a80 d4c8ae')
def tavern():
    camera(30);s=Sc(480,270,240,112);fr=lambda x,y,z:(x>=0)
    s.plane('z',0,fr,'tfloor');s.plane('x',0,lambda x,y,z:z>=0,'twall');s.occ.append(([box((-8,0,70),(8,262,70),'stone')],V(0,0,0)))
    rug=lambda x,y,z:(np.abs(x-150)<78)&(np.abs(y)<158)
    s.plane('z',.2,rug,'rug');s.plane('z',.25,lambda x,y,z:rug(x,y,z)&((np.abs(np.abs(x-150)-72)<1.6)|(np.abs(np.abs(y)-152)<2)),'gold')
    beams(s,128,(-226,-118,-58,58,118,226));win(s,172,66,108,22);win(s,-172,66,108,22)
    s.plane('x',.4,lambda x,y,z:(np.abs(y)<40)&(z<60),'void');s.add(hearth(),(0,0,0))
    s.add(maxwell(),(12.5,39,71),.18,sc=1.25);s.light((26,36,86),(255,170,90),46,.5,False,.1)
    s.flame((9,0,5),1.75,('wide',21.));s.add(logs(),(0,0,0))
    s.light((46,0,26),(255,130,50),260,1.25,False,.14)
    for q in(1,-1):
        wallshelf(s,q*88,60,22,3+q);wallshelf(s,q*88,86,22,9+q);s.add(torch_w(),(3,q*142,56));s.flame((10,q*142,70),1.05);s.light((24,q*142,74),(255,140,60),170,.85,True,.12)
    for y,x in((214,24),(192,20),(206,46),(-214,24),(-206,48)):s.add(barrel(),(x,y,0),sc=1.2)
    s.add(crate(),(26,-186,0),.2,sc=1.1);s.add(barrel(),(24,212,27),sc=1.1);s.add(crate(),(190,212,0),.3);s.add(barrel(),(216,-214,0),sc=1.1);s.add(barrel(),(196,-222,0),sc=1.1)
    s.add(boar(),(9.5,0,98),sc=1.35)
    SC=1.42
    def sit(k,x,y,yaw,b=1,z=0):s.add(chair(b),(x,y,z),yaw,sc=SC);put(s,k,'table',(x,y,z),yaw,SC)
    for k,y,a in(('rogue',98,0),('paladin',33,0),('cleric',-33,0),('necro',-98,0)):sit(k,90,y,0,1,0)
    sit('mage',130,166,-.45);sit('ranger',130,-166,.45)
    s.add([box((0,0,32),(31,122,2.6),'ttop',.6),box((28,0,27.4),(1.6,114,2.8),'wood',.3)]+[box((a*22,c,15),(4.2,4.2,15),'wood',.8) for a in(1,-1) for c in(-118,0,118)],(150,0,0))
    Z=34.6;P=lambda pr,x,y,sc=1.:s.add(pr,(150+x,y,Z),sc=sc)
    plate=[_cone((0,0,0),(0,0,1.2),6.4,7.4,'steel'),ell((0,0,1.6),(5,5,.8),'dsteel')]
    for x,y in((0,64),(4,-60),(6,32),(10,-26)):P(plate,x,y)
    P([ell((0,0,4),(4,6,3.4),'bread'),cap((4,3,6),(8,7,8),1.2,1.2,'bone'),ell((8,7.6,8.6),1.8,'bone')],6,32);P([ell((0,0,4),(5,9,4),'bread')]+[cap((-3,k,7.4),(3,k,7.4),.6,.6,'leather') for k in(-4,0,4)],2,4)
    for x,y in((16,52),(-8,16),(18,-44),(-4,-80),(10,88)):P([_cone((0,0,0),(0,0,9),3,3.3,'plank'),tor((0,0,2),3.1,.7,'dsteel'),tor((0,0,7),3.2,.7,'dsteel'),ell((0,0,9.4),(3,3,1.4),'white')],x,y)
    P(bottle(),0,-46);P(bottle('red',8),14,-12);P([box((0,0,.4),(9,14,.4),'bone',.1,rz(.12)),cap((-4,-8,1),(3,7,1),.6,.6,'dred')],14,-84);P([ell((a,b,.6),(1.5,1.5,.6),'gold') for a,b in((0,0),(3,2),(-2,4),(4,-3),(1,6))],18,20);P([box((0,0,1.8),(1.8,1.8,1.8),'white',.4,rz(.4)),box((2,7,1.8),(1.8,1.8,1.8),'dred',.4,rz(.9))],20,-2)
    for x,y,n,q in((146,-14,3,2),(146,78,3,4),(146,-100,2,5)):candle_t(s,x,y,Z,n,q,.8)
    sit('fighter',212,124,-.5,0);sit('barbarian',212,-124,.5,0)
    s.light((205,0,95),(255,190,120),300,.8,False,.03);s.light((300,150,95),(255,200,150),170,.9,False);s.light((300,-150,95),(255,200,150),170,.9,False)
    rs=np.random.RandomState(4)
    for _ in range(26):s.spark((rs.uniform(10,230),rs.uniform(-220,220),rs.uniform(30,110)),(255,170,80))
    s.bake((74,58,86));return s,dict(bloom=.45,vig=.45),(1.,.96,.92)
def seat():
    return [box((0,0,11),(10,11.5,1.6),'wood',.4),box((0,0,13),(9,10.5,1),'dred',.6)]+[cap((x,q*10,0),(x,q*10,11),1.7,1.6,'wood') for x in(-8,8) for q in(1,-1)]+[cap((-12,q*12.5,0),(-14,q*12.5,31),2,1.7,'wood') for q in(1,-1)]+[box((-13.5,0,20),(1,11.5,6),'dleather',.6,ry(-.05)),box((-14,0,29),(1.3,12,2),'wood',.5)]+[ell((-14,q*12.5,32.5),2.2,'gold') for q in(1,-1)]
def heroscene(k):
    RUGSH[0]=0;camera(14);s=Sc(240,135,120,90);X=104;Y0=0
    s.plane('z',0,lambda x,y,z:x>=0,'tfloor');s.plane('x',0,lambda x,y,z:z>=0,'twall');s.occ.append(([box((-8,0,60),(8,262,60),'stone')],V(0,0,0)))
    el=lambda x,y:np.hypot(x-X,y*.95);s.plane('z',.2,lambda x,y,z:el(x,y)<50,'rug');s.plane('z',.25,lambda x,y,z:np.abs(el(x,y)-46)<1.6,'gold')
    beams(s,88,(-100,-50,50,100));win(s,76,44,70,13);win(s,-76,44,70,13);s.add(banner(),(4,0,18),sc=1.05)
    for q in(1,-1):
        s.add(torch_w(),(3,q*36,48));P=(10,q*36,62);s.flame(P,1.);s.light((20,q*36,64),(255,140,60),140,.95,True,.12)
        s.add(barrel(),(20,q*92,0));s.add(barrel(),(26,q*112,0));wallshelf(s,q*76,66,14,5+q) if 0 else None
    s.add(crate(),(24,62,0),.3);s.add(candles(4,3),(24,62,20));s.light((34,62,36),(255,180,90),70,.7,False,.08)
    s.add(xf(barrel(),None,(0,0,0)),(24,-62,0));s.add(candles(3,6),(24,-62,22));s.light((34,-62,38),(255,180,90),70,.7,False,.08)
    d=0;s.add(seat(),(X,Y0,0),d,sc=1.5);put(s,k,'chair',(X,Y0,0),d,1.5,-.06)
    s.light((X+70,30,90),(255,212,165),190,1.1,False,.02);s.light((X+10,0,60),(255,200,150),90,.3,False,.03)
    rs=np.random.RandomState(5)
    for _ in range(12):s.spark((rs.uniform(10,120),rs.uniform(-110,110),rs.uniform(20,90)),(255,170,80))
    s.bake((66,54,84));return s,dict(bloom=.35,vig=.55),(1.,1.,1.)
COL={'fighter':(255,120,90),'paladin':(110,160,255),'barbarian':(255,160,80),'rogue':(255,80,70),'mage':(170,110,255),'cleric':(255,220,120),'ranger':(130,220,110),'necro':(80,255,130)}
def png(im,**k):
    b=io.BytesIO();im.save(b,'PNG',optimize=True,**k);return b.getvalue()
def strip(L):
    """кадры героя: обрезка по общей рамке, столбиком, палитра с прозрачностью"""
    A=np.stack(L);m=(A[...,3]>0).any(0);ys,xs=np.where(m);x0,x1,y0,y1=int(xs.min()),int(xs.max())+1,int(ys.min()),int(ys.max())+1
    A=A[:,y0:y1,x0:x1];S=A.reshape(-1,x1-x0,4);c=S[S[...,3]>0][:,:3];u=np.unique(c,axis=0);q=Image.fromarray(S[...,:3]).quantize(255,Image.Quantize.MEDIANCUT,dither=0);a=np.asarray(q).copy()
    a[S[...,3]==0]=255;o=Image.fromarray(a,'P');o.putpalette((q.getpalette()+[0]*768)[:768]);return png(o,transparency=255),[x0,y0,x1-x0,y1-y0]
def job(k):
    tv=k=='tavern';s,kw,tint=tavern() if tv else heroscene(k);out={}
    lay=[layer(s,i,tint) for i in range(NH)];b,box_=strip([l[0] for l in lay]);out[k+'_h']=b;meta={k:box_}
    if tv:out['ids']=png(Image.fromarray(lay[0][1]*25))
    if tv or k=='cleric':   # фон экрана героя общий
        B=[s.render(i*6./NB,**kw) for i in range(NB)];q,pal=quant(np.concatenate(B[::4]),230);st=quant(np.concatenate(B),0,pal)[0];out['tavern' if tv else 'room']=png(st)
    return k,out,meta
def atlas8():
    from PIL import ImageFont,ImageDraw
    f=ImageFont.truetype(os.path.join(H_,'pixel.ttf'),8);ch=''.join(chr(c) for c in range(32,127))+''.join(chr(c) for c in range(0x410,0x450))+'Ёё·«»';im=Image.new('1',(len(ch)*12,14));d=ImageDraw.Draw(im);d.fontmode='1';w=[]
    for i,c in enumerate(ch):d.text((i*12+1,1),c,1,font=f);w.append(int(round(d.textlength(c,font=f))))
    a=np.zeros((14,len(ch)*12,4),np.uint8);a[np.asarray(im)]=255;b=io.BytesIO();Image.fromarray(a).save(b,'PNG');return ch,w,b.getvalue()
def to_game(cache):
    """ассеты для игры: фон таверны и комнаты (кадры столбиком), слои героев, контуры для подсветки, карта попаданий, tv.json"""
    import shutil
    G=os.path.join(H_,'..','игра','assets');J=dict(nh=NH,nb=NB,box={},hbox={},ol={})
    shutil.copy(os.path.join(cache,'tavern.png'),os.path.join(G,'tv_bg.png'));shutil.copy(os.path.join(cache,'room.png'),os.path.join(G,'tv_room.png'))
    for k in ['tavern']+ORDER:
        shutil.copy(os.path.join(cache,k+'_h.png'),os.path.join(G,'tv_h_'+k+'.png'));J['box'].update(json.load(open(os.path.join(cache,k+'.json'))))
    I=np.asarray(Image.open(os.path.join(cache,'ids.png')).convert('L')).astype(int)//25;h,w=I.shape;P=np.pad(I,1)
    for i,k in enumerate(ORDER):
        v=i+1;ys,xs=np.where(I==v);J['hbox'][k]=[int(xs.min())//2,int(ys.min())//2,int(xs.max())//2,int(ys.max())//2]
        nb=np.zeros_like(I,bool)
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):nb|=P[1+dy:1+dy+h,1+dx:1+dx+w]==v
        m=nb&(I!=v);ys,xs=np.where(m);x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1
        a=np.zeros((y1-y0,x1-x0,4),np.uint8);a[m[y0:y1,x0:x1]]=255;Image.fromarray(a).save(os.path.join(G,'tv_ol_'+k+'.png'));J['ol'][k]=[int(x0),int(y0)]
    shutil.copy(os.path.join(cache,'ids.png'),os.path.join(G,'tv_ids.png'))
    json.dump(J,open(os.path.join(G,'tv.json'),'w'));print('игра: ассеты таверны обновлены')
if __name__=='__main__':
    os.makedirs(OUT_,exist_ok=True);L=sys.argv[1:] or ['tavern']+ORDER
    cache=os.path.join(os.environ.get('TMPC') or tempfile.gettempdir(),'r');os.makedirs(cache,exist_ok=True)
    with Pool(min(9,os.cpu_count())) as p:
        for k,o,m in p.imap_unordered(job,L):
            for n,b in o.items():open(os.path.join(cache,n+'.png'),'wb').write(b)
            json.dump(m,open(os.path.join(cache,k+'.json'),'w'));print(k,{n:len(b) for n,b in o.items()},flush=True)
    rd=lambda n:open(os.path.join(cache,n),'rb').read();b6=lambda b:base64.b64encode(b).decode();ch,w,fb=atlas8();ks=['tavern']+ORDER
    if all(os.path.exists(os.path.join(cache,k+'_h.png')) for k in ks):
        bx={};[bx.update(json.load(open(os.path.join(cache,k+'.json')))) for k in ks]
        dat=dict(order=ORDER,nh=NH,nb=NB,ch=ch,w=w,font=b6(fb),ids=b6(rd('ids.png')),box=bx,img={n:b6(rd(n+'.png')) for n in ['tavern','room']+[k+'_h' for k in ks]})
        h=open(os.path.join(H_,'tavern_page.html'),encoding='utf-8').read().replace('/*DATA*/',json.dumps(dat,ensure_ascii=False))
        open(os.path.join(OUT_,'выбор_героев.html'),'w',encoding='utf-8').write(h)
        if os.environ.get('TO_GAME'):to_game(cache)
