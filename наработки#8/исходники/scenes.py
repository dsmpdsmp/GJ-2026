# -*- coding: utf-8 -*-
from world import *
import sys
OUTD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','сцены')
def room(s,n,m,H,fl,wl,holes=()):
    L=n*T;K=m*T
    s.plane('z',0,lambda x,y,z:(x>0)&(y>0)&(x<L)&(y<K),fl)
    s.plane('x',0,lambda x,y,z:(y>0)&(y<K)&(z>=0)&(z<H),wl);s.plane('y',0,lambda x,y,z:(x>0)&(x<L)&(z>=0)&(z<H),wl)
    s.plane('z',H,lambda x,y,z:((x<0)&(x>-16)&(y>-16)&(y<K))|((y<0)&(y>-16)&(x>-16)&(x<L)),'stone')
    s.plane('y',K,lambda x,y,z:(x<0)&(x>-16)&(z<H)&(z>-14),wl);s.plane('x',L,lambda x,y,z:(y<0)&(y>-16)&(z<H)&(z>-14),wl)
    s.plane('x',L,lambda x,y,z:(y>0)&(y<K)&(z<0)&(z>-14),'stone');s.plane('y',K,lambda x,y,z:(x>0)&(x<L)&(z<0)&(z>-14),'stone')
    s.occ.append(([box((-8,K/2,H/2),(8,K/2,H/2),'stone')],V(0,0,0)));s.occ.append(([box((L/2,-8,H/2),(L/2,8,H/2),'stone')],V(0,0,0)))
def winx(s,y,w,z0,z1,m):  # стрельчатое окно на стене x=0
    f=lambda g:(lambda x,yy,z:(z>z0-g)&(np.abs(yy-y)<w+g)&(np.abs(yy-y)<(w+g)*np.sqrt(np.clip((z1+g-z)/24,0,1))))
    s.plane('x',.3,f(4),'mstone');s.plane('x',.6,f(0),m);s.plane('x',.9,lambda x,yy,z:f(0)(x,yy,z)&((np.abs(yy-y)<1.2)|(np.abs(z-(z0+z1)/2)<1)),'void')
def winy(s,c,w,z0,z1,m):
    f=lambda g:(lambda x,y,z:(z>z0-g)&(np.abs(x-c)<w+g)&(np.abs(x-c)<(w+g)*np.sqrt(np.clip((z1+g-z)/24,0,1))))
    s.plane('y',.3,f(4),'mstone');s.plane('y',.6,f(0),m);s.plane('y',.9,lambda x,y,z:f(0)(x,y,z)&((np.abs(x-c)<1.2)|(np.abs(z-(z0+z1)/2)<1)),'void')
def archx(s,y,w,H,m='void'):
    g=lambda k:(lambda x,yy,z:(z>=0)&(np.where(z<H,np.abs(yy-y),np.hypot(yy-y,z-H))<w+k))
    s.plane('x',.3,g(7),'mstone');s.plane('x',.5,g(1),'void');s.plane('x',.7,g(0),m)
def cw(P,y,z):  return (0,y,z)
def crypt():
    s=Scene(512,320,256,104);room(s,6,6,104,'floor','brick')
    archx(s,3.1*T,30,52);winy(s,3*T,17,30,94,'glassG');winx(s,1*T,10,38,86,'glassG');winx(s,5.2*T,10,38,86,'glassG')
    # глаза зверя в арке
    for yy in(-4,15):
        s.plane('x',1.1,lambda x,y,z,yy=yy:(np.abs(z-(55.8 if yy>10 else 48)-(y-3.1*T-yy)*(.817 if yy>10 else 0))<2.2)&(np.abs(y-3.1*T-yy)<6),'e_red')
    for i in range(3):
        a=1.5-.0*i;s.add([box((0,0,3),(40-i*10,56-i*12,3),'stone',.6)],(1.0*T-6,3.1*T,i*6))
    s.add([box((0,0,.4),(T*2.1,15,.5),'dred',.3)],(3.6*T,3.1*T,0),ol=False)
    s.add(boss(pose()),(1.25*T,2.75*T,18),.35,-.12,sc=1.25)
    hero(s,skel,(1.9,1.75),'SE',t=1);hero(s,skel,(1.85,4.45),'SE',t=0)
    for x,y in((.55,.55),(.55,5.5),(5.5,.55),(3,.5)):
        if (x,y)!=(3,.5):s.add(pillar(100),(x*T,y*T,0))
    for x,y in((1.0,1.15),(1.0,5.0),(4.6,.7),(5.3,5.4)):
        s.add(brazier(),(x*T,y*T,0));s.flame((x*T,y*T,27),1.5);s.light((x*T,y*T,40),(255,120,50),190,1.25,True,.12)
    s.add(sarco(),(4.5*T,1.6*T,0),-.2);s.add(bones(2),(2.6*T,4.9*T,0));s.add(bones(5),(3.6*T,1.3*T,0));s.add(rubble(3,9),(.7*T,2.0*T,0) if 0 else (5.4*T,3.2*T,0))
    s.add(pillar(60,broken=True),(3.3*T,5.5*T,0));s.add(candles(6,2),(2.0*T,2.4*T,0));s.add(candles(5,4),(2.0*T,3.9*T,0));s.light((2*T,2.4*T,16),(255,180,90),70,.7,False,.1);s.light((2*T,3.9*T,16),(255,180,90),70,.7,False,.1)
    s.add(banner(),(2,2.1*T-6,34));s.add(banner(),(2,4.25*T-2,34))
    hero(s,paladin,(3.75,3.2),'NW');hero(s,mage,(4.3,2.5),'NW',glow=1.5,lh=(13,8,29));hero(s,rogue,(3.5,4.3),'NW');hero(s,cleric,(4.6,3.7),'NW',glow=1.)
    s.light((3*T,50,70),(90,255,190),260,1.0,False,.02);s.light((4.2*T,2.3*T,36),(80,150,255),90,.9,False,.06);s.light((1.2*T,3.1*T,55),(255,40,40),110,.9,False,.08)
    s.tufts(60,lambda x,y:(x<30)|(y<30)|(x>5.4*T),'moss',3,3)
    rs=np.random.RandomState(4)
    for _ in range(40):s.spark((rs.uniform(20,250),rs.uniform(20,250),rs.uniform(5,90)),(255,150,60) if rs.rand()<.5 else (120,240,180))
    def fog(sc,img,by,fr):
        # столб света из витража
        t=(sc.A-(proj(V(3*T,0,60))[0]))-(sc.B-proj(V(3*T,0,60))[1]*-1)*.8;y=(sc.B-proj(V(3*T,0,60))[1]*-1)
        k=(np.abs(t)<15-y*.10)&(y<14)&(y>-120);a=np.where(k,np.clip(1+y/120,0,1)*.5,0);a=np.floor(a*8+by*.95)/8
        return img+a[...,None]*V(40,120,88)*1.0
    s.bake((58,66,104));return s,dict(bloom=.55,vig=.5,fog=fog),'01_склеп_короля'
def forest():
    s=Scene(640,360,320,-60);s.plane('z',0,lambda x,y,z:x>-9000,'grass')
    cx,cy=4.9*T,4.9*T
    C=lambda sx,sy:((sx/64+sy/32+0)*T,(sy/32-sx/64)*T)  # экранное смещение -> мир
    def W(px,py):
        a=px-s.ox;b=py-s.oy;return ((a/64+b/64*1.0)*T*1.0+0*T,(b/64-a/64)*T) if 0 else ((b/16+a/32)/2*T,(b/16-a/32)/2*T)
    tr=[(60,150,130,17,1),(150,78,120,13,2),(255,52,110,11,9),(425,48,110,11,10),(560,120,130,16,3),(630,215,120,17,4),(10,290,120,18,5)]
    for i,(px,py,h,r,sd) in enumerate(tr):
        x,y=W(px,py);o,tips=tree(h,r,sd,7);s.add(o,(x,y,0),sd*1.3)
        for k,t in enumerate(tips):
            c=rz(sd*1.3)@t+V(x,y,6)
            if i in(0,4,1,5,6,2,3):s.stampleaf(c,(30,30,22) if r>13 else (22,22,17),520 if r>13 else 360,'leaf',sd*10+k)
    for i,(px,py,q) in enumerate([(30,20,60),(610,14,60),(180,6,34),(500,8,36),(330,2,26)]):
        x,y=W(px,py);x+=70;y+=70;s.stampleaf((x,y,80),(q,q,q*.7),q*34,'leaf',90+i)
    for i,(px,py,q) in enumerate([(225,95,14),(470,150,15),(520,260,18),(120,240,16),(200,330,20),(470,335,17),(395,92,13),(40,215,18),(565,190,14)]):
        x,y=W(px,py);s.stampleaf((x,y,q*.6),(q,q,q*.85),int(q*q*1.1),'leaf',200+i)
    kx,ky=W(318,205);s.add(dead_knight(),(kx,ky,0),-.95,0);s.add(blade((0,0,26),(.12,.05,-1),22),(kx+36,ky-8,-3));s.add(shield((0,0,3),'dred','steel','gold',9,True,(.1,.1,1)),(kx-12,ky+34,1),.5)
    for px,py in((250,225),(400,175),(352,262),(215,180),(420,245)):s.add(mush(px),W(px,py)+(0,))
    for i,(px,py) in enumerate(((150,200),(455,205),(270,300))):s.add(rubble(i+3,5,'mstone',10),W(px,py)+(0,))
    s.add(grave(1),W(505,170)+(0,),.4);s.add(grave(0),W(132,178)+(0,),.9);s.add(grave(0),W(95,200)+(0,),.5);s.add(skel_sit(),W(492,232)+(0,),1.5)
    h=lambda f,px,py,d,**k:s.add(f(pose(**k)),W(px,py)+(0,),YAW[d],.1 if d[0]=='N' else -.16)
    h(ranger,395,262,'NW');h(cleric,255,268,'NE');h(barbarian,436,290,'NW');h(goblin,190,118,'SE');h(wraith,452,112,'SW')
    s.tufts(2300,lambda x,y:True,'grass',5,5)
    rs=np.random.RandomState(8);fc=[MI['e_yel'],MI['white'],MI['red']]
    for _ in range(240):
        X,Y=rs.randint(120,520),rs.randint(90,330)
        if s.mat[Y,X]==MI['grass'] and s.P[Y,X,2]<4 and np.hypot((X-318)/190,(Y-205)/110)<1:s.mat[Y,X]=rs.choice(fc[1:]);s.m[Y,X]=1.5
    gx,gy=W(318,205);s.light((gx-20,gy-20,120),(255,225,110),250,.85,True,.02);s.light((gx,gy,50),(230,235,90),120,.4,False,.02)
    x,y=W(255,268);s.light((x+14,y+4,26),(255,190,90),70,.9,False,.1);x,y=W(190,118);s.light((x+8,y+8,24),(255,190,90),75,1.1,False,.12);x,y=W(452,112);s.light((x,y+10,40),(90,170,255),95,1.1,False,.08)
    for _ in range(70):
        u,v=rs.uniform(230,400),rs.uniform(10,240);x,y=W(u,v);s.spark((x,y,0),(255,236,140))
    def fog(sc,img,by,fr):
        Y,X=np.mgrid[0:sc.h,0:sc.w];A=np.zeros((sc.h,sc.w),F32)
        for x0,wd,q in((345,26,.5),(300,14,.34),(392,10,.28)):
            xc=x0-(Y*.17);k=np.abs(X-xc)<wd*(.7+Y/330);A+=np.where(k,q*np.clip(1-Y/262,0,1)**.8,0)
        A=np.floor(A*9+by*.95)/9;return img+A[...,None]*V(165,118,36)
    s.bake((66,112,100),(.35,-.2,1),(60,84,40));return s,dict(bloom=.3,vig=.6,fog=fog),'02_поляна_павшего_рыцаря'
def stair():
    s=Scene(512,320,256,106);room(s,6,6,112,'wfloor','wbrick')
    archx(s,1.1*T,23,36,'plank');s.plane('x',1.2,lambda x,y,z:(np.abs(np.hypot(y-1.1*T-12,z-30)-3)<1),'gold');s.plane('x',1.1,lambda x,y,z:(np.abs(y-1.1*T)<22)&((np.abs(z-14)<1.8)|(np.abs(z-46)<1.8)),'dsteel')
    st=stairs(8,32,14,10.5);s.add(st,(8+8*14,4.45*T,0),0)
    s.plane('x',.8,lambda x,y,z:(z>84)&(z<110)&(np.abs(y-4.45*T)<24),'void')
    for sd in(1,-1):
        for k in range(8):s.add([cone((0,0,0),(0,0,15),2.4,1.8,'mstone')],(8+8*14-(k+.5)*14,4.45*T+sd*33,(k+1)*10.5-2))
        s.add([cap((0,0,14),(-7*14,0,14+7*10.5),3.2,3.2,'mstone')],(8+8*14-7,4.45*T+sd*33,10.5))
        s.add([box((0,0,15),(6,6,15),'mstone',1),ell((0,0,34),6,'mstone')],(8+8*14+4,4.45*T+sd*33,0))
    winy(s,2.9*T,11,40,96,'glassP');winy(s,5.1*T,11,40,96,'glassP')
    s.add(shelf(22),(1.55*T,7,0),np.pi/2);s.add(shelf(22),(4.0*T,7,0),np.pi/2)
    for x,y,yaw,ax in((3,2.05*T,0,'x'),(3,.42*T,0,'x'),(2.25*T,3,np.pi/2,'y'),(5.65*T,3,np.pi/2,'y')):
        s.add(torch_w(),(x,y,52),yaw);d=rz(yaw)@V(7,0,0);P=V(x,y,66)+d;s.flame(P,1.05);s.light(P+d*1.6+V(0,0,4),(255,140,60),190,.95,True,.12)
    s.add(skel_sit(),(.6*T,2.1*T,0),.3);s.add(bones(3),(1.5*T,2.3*T,0));s.add(chest(),(5.1*T,.75*T,0),np.pi/2);s.add(mimic(pose(t=1)),(4.9*T,5.2*T,0),.6);s.add(barrel(),(.5*T,5.65*T,0));s.add(barrel(),(5.6*T,1.7*T,0));s.add(crate(),(5.5*T,2.4*T,0),.2);s.add(crate(),(3.1*T,5.6*T,0),.1)
    s.add(cauldron(),(2.5*T,1.45*T,0));s.light((2.5*T,1.45*T,30),(90,255,120),100,1.1,False,.08);s.light((5.1*T,.9*T,26),(255,210,90),70,.8,False,.05)
    s.add(candles(5,8),(2.3*T,.75*T,0));s.light((2.3*T,.75*T,14),(255,180,90),50,.7,False,.1)
    s.light((4.2*T,4.2*T,85),(255,180,110),200,.75,True,.04)
    s.add([box((0,0,.4),(50,40,.5),'dred',.3),box((0,0,.3),(54,44,.4),'gold',.3)],(3.6*T,3.4*T,0),ol=False)
    hero(s,fighter,(3.3,2.75),'SE');hero(s,mage,(3.6,3.9),'SW',glow=1.4,lh=(13,8,29));hero(s,rogue,(3.9,5.0),'SE');hero(s,necro,(5.0,3.2),'SE');s.light((5.1*T,3.3*T,30),(80,255,120),60,.8,False,.1);hero(s,goblin,(2.3,2.75),'SE');s.light((3.6*T,4.2*T,32),(90,160,255),75,.9,False,.08)
    hero(s,skel,(1.05,4.45,74),'SE')
    s.light((3*T,40,80),(170,110,255),190,.8,False,.02);s.tufts(30,lambda x,y:(x>5.5*T),'moss',2,3)
    rs=np.random.RandomState(4)
    for _ in range(34):s.spark((rs.uniform(20,250),rs.uniform(20,250),rs.uniform(5,90)),(255,170,80))
    s.bake((64,52,88));return s,dict(bloom=.5,vig=.5),'03_лестница_каземата'
def ruins():
    s=Scene(640,360,320,150)
    def W(px,py):
        a=px-s.ox;b=py-s.oy;return ((b/16+a/32)/2*T,(b/16-a/32)/2*T)
    s.plane('z',0,lambda x,y,z:(x+y>-40),'grass')
    # закатное небо
    s.plane('z',0,lambda x,y,z:(x+y<=-40),'void')
    s.plane('z',.1,lambda x,y,z:(x>-30)&(np.abs(y-2.9*T)<26+8*vn(x*.1,0*x,3)),'floor')
    s.plane('z',.2,lambda x,y,z:(np.abs(x-6.9*T-18*np.sin(y*.012))<20+6*vn(y*.06,0*y,5))&(np.abs(y-2.9*T)>30),'water')
    s.add(archgate(26,96,10),(1.0*T,2.9*T,0));
    for y in(1.15,4.65):s.add([box((0,0,62),(22,22,62),'brick',.5),box((0,0,126),(25,25,4),'stone',.5)]+[box((a*20,b*20,135),(6,6,7),'brick',.5) for a in(-1,1) for b in(-1,1)]+[box((22.4,0,78),(.6,4,12),'void'),box((0,22.4,78),(4,.6,12),'void')],(1.0*T,y*T,0))
    s.add(wallseg(130,88,9,'brick',3),(1.0*T,6.4*T,0));s.add(wallseg(120,80,9,'brick',5),(1.0*T,-.3*T,0));s.add(wallseg(110,60,8,'brick',8),(3.9*T,-.9*T,0),np.pi/2)
    s.add(banner(),(1.0*T+25,1.15*T,46));s.add(banner(),(1.0*T+25,4.65*T,46))
    for y in(1.15,4.65):
        for k in range(3):s.stampleaf((1*T+20-k*9,y*T+20,120-k*38),(9,9,15),110,'leafA' if k==0 else 'leaf',300+k)
    o,tips=tree(120,20,12,8);tx,ty=W(52,322);s.add(o,(tx,ty,0),.7)
    for k,t in enumerate(tips):s.stampleaf(rz(.7)@t+V(tx,ty,8),(40,40,28),900,'leafA',400+k)
    o,t2=tree(95,14,15,7);ux,uy=W(598,205);s.add(o,(ux,uy,0),.2)
    for k,t in enumerate(t2):s.stampleaf(rz(.2)@t+V(ux,uy,8),(32,32,22),640,'leafA' if k%2 else 'leaf',500+k)
    s.add(skel_sit(),W(112,330)+(0,),.35);s.add(blade((0,0,30),(.15,-.1,-1),24),W(150,338)+(-3,));s.add(bones(4),W(185,322)+(0,))
    for i,(px,py) in enumerate(((235,262),(430,262),(400,190),(500,235),(210,300))):s.add(rubble(i+9,8,'mstone',14),W(px,py)+(0,))
    s.add(pillar(72,'mstone',True),W(225,268)+(0,));s.add(pillar(50,'mstone',True),W(425,200)+(0,));s.add(pillar(90,'mstone'),W(478,222)+(0,));s.add(grave(1),W(548,322)+(0,),.2);s.add(grave(0),W(575,290)+(0,),.2);s.add(grave(0),W(612,305)+(0,),.5);s.add(lantern_post(),W(245,318)+(0,),.2)
    h=lambda f,px,py,d,**k:s.add(f(pose(**k)),W(px,py)+(0,),YAW[d],.1 if d[0]=='N' else -.16)
    h(fighter,335,262,'NW');h(paladin,392,268,'NW');h(necro,305,300,'NE');h(ranger,440,290,'NW');h(barbarian,370,312,'NW');h(skel,290,228,'SE');h(skel,335,200,'SE');h(goblin,372,222,'SE');h(wraith,268,206,'SE')
    s.tufts(1800,lambda x,y:abs(y-2.9*T)>24,'grass',7,5)
    rs=np.random.RandomState(8)
    for _ in range(900):
        X,Y=rs.randint(0,640),rs.randint(60,360)
        if s.mat[Y,X]==MI['grass'] and s.P[Y,X,2]<3 and fbm(X*.02,Y*.03,5)>.45:s.mat[Y,X]=MI['leafA'];s.m[Y,X]=rs.uniform(.6,1.2)
    x,y=W(245,318);s.light((x+12,y+3,42),(255,180,80),130,1.1,False,.08);x,y=W(372,222);s.light((x+8,y+8,20),(255,190,90),60,.9,False,.1);x,y=W(305,300);s.light((x,y-10,28),(80,255,120),55,.9,False,.1)
    for _ in range(50):u,v=rs.uniform(40,600),rs.uniform(40,330);s.spark(W(u,v)+(10,),(255,196,90))
    def fog(sc,img,by,fr):
        Y,X=np.mgrid[0:sc.h,0:sc.w];bg=sc.mat==MI['void'];bg&=(sc.P[...,0]+sc.P[...,1]<=-40)&~sc.sil
        t=np.clip(Y/128,0,1)+.16*(fbm(X*.012,Y*.05,71)-.5);r=MATS[MI['sky']]['ramp'];k=np.clip(t*5.4+by*.9-.3,0,5).astype(int);sky=r[k]
        sun=np.hypot(X-470,Y-86);sky=np.where((sun<17)[...,None],V(255,240,186),sky);sky=np.where(((sun>=17)&(sun<30+by*8))[...,None],sky*.5+V(255,190,96)*.5,sky)
        hz=(Y>118-26*fbm(X*.02,0*X,81))&(sun>=0);tow=((np.abs(X-520)<7)&(Y>70))|((np.abs(X-538)<13)&(Y>88))|((np.abs(X-30)<10)&(Y>80));sky=np.where((hz|tow)[...,None],V(96,56,70),sky)
        img=np.where(bg[...,None],sky,img);A=np.clip((470-X)*.0+1-np.abs((X-470)+(Y-86)*1.5)/150,0,1)*np.clip(1-Y/330,0,1)*.36;A=np.floor(A*9+by*.95)/9
        return img+A[...,None]*V(150,82,34)
    s.bake((86,72,104),(.15,-1,.62),(255,150,70));return s,dict(bloom=.28,vig=.5,fog=fog),'04_закатные_руины'
def run(fn):
    s,k,name=fn();fr=[s.render(i,**k) for i in range(6)];q,pal=quant(fr[0],128);os.makedirs(OUTD,exist_ok=True)
    q.resize((q.width*(3 if q.width==640 else 4),q.height*(3 if q.width==640 else 4)),0).save(os.path.join(OUTD,name+'.png'),optimize=True);Q=[quant(f,0,pal)[0].resize((s.w*2,s.h*2),0) for f in fr]
    Q[0].save(os.path.join(OUTD,name+'_анимация.gif'),save_all=True,append_images=Q[1:],duration=130,loop=0);print(name)
if __name__=='__main__':
    from multiprocessing import Pool
    L=[crypt,forest,stair,ruins];a=[f for f in L if not sys.argv[1:] or f.__name__ in sys.argv[1:]]
    with Pool(4) as p:p.map(run,a)
