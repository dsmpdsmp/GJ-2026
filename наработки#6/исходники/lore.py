# -*- coding: utf-8 -*-
"""Персонажи сценария + запекание комнат, портретов, кадров и звуков для демки Godot."""
from scenes import *
import json,wave,sys
mat('teal','08131a 10262e 1b414a 2d6468 4d928a 8cc4ae')
mat('tan','1a1012 35221c 5a3c2a 85603f b08a5c d8ba86')
def basil(p):
    b=p['bob'];H=(2,0,43.5+b);rh,rw,lh,lw=hands(p,(8,-10,20),(.9,.1,.35),(7,10,21),(.9,-.1,.3))
    o=legs(p,'black','dleather',2.9)+[torso(b,'white',(5.2,6.6,9)),cone((0,0,8+b*.5),(0,0,34+b),8.6,6.6,'teal',1.2,6),box((6.4,0,27+b),(2,2.2,8),'white',.8),box((7.2,1.2,30+b),(1,2,2),'dred',.5),tor((0,0,21+b),6.9,1.3,'leather'),cap((5,6,33+b),(6.4,-5,22+b),1.1,1.1,'leather')]
    o+=arm((0,-7,32+b),rh,'teal','teal',2.6,'skin',-1)+arm((0,7,32+b),lh,'teal','teal',2.6,'skin')
    o+=[ell(H,(6.6,6.4,7.4),'skin'),ell((-1.4,0,43.5+b),(6.8,7,7.4),'black'),cap((-2,5,42+b),(0,6,36+b),2,1.2,'black'),cap((-2,-5,42+b),(0,-6,36+b),2,1.2,'black'),ell((8.6,0,42.6+b),1.2,'skin'),cap((7.6,-2,40+b),(7.9,2,40.6+b),.55,.4,'black'),ell((7,0,37.8+b),(1.6,1.6,2),'black')]
    o+=[ell((0,0,48.4+b),(12,11,1.5),'dleather',ry(.1)),ell((-.6,0,50.5+b),(7,6.8,4.4),'dleather'),tor((-.5,0,49.6+b),6.8,.9,'teal'),cap((-2,6,50+b),(-9,9,58+b),1.5,.5,'red'),cape('teal',36+b,9,7.5,sway=math.sin(p['t'])*.7)]
    o+=eyepair(H,2.6,6,1.2,'human')
    return o+blade(rh,rw,13,1.5,guard='gold')+blade(lh,lw,11,1.4,guard='gold')
def king(p):
    b=p['bob'];H=(1.5,0,47+b);rh,rw,lh,_=hands(p,(9,-13,24),(.25,-.15,.95),(8,12,21))
    o=legs(p,'black','dsteel',4)+[torso(b,'dsteel',(7.6,9.4,10.5),28),cone((0,0,8+b*.5),(0,0,22+b),9.4,7.4,'black',1.4,6),tor((0,0,21+b),7.8,1.6,'gold'),ell((7.6,0,30+b),(1.4,3.4,4),'gold'),cape('dred',38+b,1,12,flare=8,sway=math.sin(p['t'])*.6)]
    for s in(1,-1):o+=[ell((0,s*10.5,36+b),(6.6,6,5.6),'dsteel'),tor((0,s*11.5,33.5+b),5.2,1.1,'gold'),ell((-2,s*7,39+b),(6,6,4),'fur'),cap((0,s*12,40+b),(0,s*15,45+b),1.6,.4,'gold')]
    o+=arm((0,-10,33+b),rh,'dsteel','dsteel',3.5,'dsteel',-1)+arm((0,10,33+b),lh,'dsteel','dsteel',3.5,'dsteel')
    o+=[cone((1.5,0,37+b),(1.5,0,42+b),5,5,'white'),ell((5,2.4,39.5+b),(1.6,2,2),'dred'),ell(H,(7.4,7.2,8),'skin'),ell((-2,0,47+b),(7,7.8,8.2),'hair'),ell((6,0,42.4+b),(4,5.2,4.4),'hair'),ell((9,0,46.4+b),1.4,'skin'),tor((1,0,53+b),6.8,1.5,'gold'),ell((8,0,53+b),1.3,'e_red')]
    for k in range(8):
        a=k*math.pi/4;o.append(cap((1+6.6*math.cos(a),6.6*math.sin(a),53+b),(1+7.6*math.cos(a),7.6*math.sin(a),59+b),1.5,.4,'gold'))
    return o+eyepair(H,2.9,6.8,1.4,'human')+blade(rh,rw,36,3.4,'steel','gold',1.2)
def topgun(p):
    b=p['bob'];H=(2,0,43.5+b);rh,_,lh,_=hands(p,(13,-6,27),(1,0,0),(6,10,19))
    o=legs(p,'dleather','dleather',3)+[torso(b,'black',(5.4,6.8,9)),cone((0,0,6+b*.5),(0,0,34+b),9,6.8,'tan',1.2,6),box((7,0,26+b),(2,2,9),'black',.6),tor((0,0,21+b),7.2,1.3,'leather'),ell((8,0,21+b),(1.2,2.2,2),'gold')]
    o+=arm((0,-7,32+b),rh,'tan','tan',2.8,'leather',-1)+arm((0,7,32+b),lh,'tan','tan',2.8,'leather')
    o+=[ell(H,(6.6,6.4,7.4),'skin'),ell((-1.6,0,43+b),(6.4,6.8,7),'dleather'),ell((8.6,0,42.6+b),1.2,'skin'),cap((7.4,-2.6,40.6+b),(7.4,2.6,40.6+b),1.2,1.2,'dleather'),ell((0,0,48.4+b),(13,10,1.5),'leather',ry(.05)),ell((-.4,0,51+b),(6.6,6,5),'leather'),tor((-.3,0,49.8+b),6.6,.9,'red'),cap((8,1.5,39.4+b),(12,3,39.4+b),.8,.8,'tan'),ell((12.6,3.2,39.4+b),.9,'e_red')]
    r=V(*rh);o+=[cap(r+V(1,0,1),r+V(15,0,3),1.5,1.2,'dsteel'),box(r+V(2,0,1.6),(3,1.6,2),'dsteel',.4),cap(r,r+V(-2,0,-4),1.5,1.3,'wood')]
    return o+eyepair(H,2.6,6,1.2,'human')
def augur(p):
    b=p['bob']+2;rh,rw,lh,_=hands(p,(9,-12,25),(.05,-.08,1),(11,11,30));H=(2,0,46+b)
    o=[cone((0,0,.5),(0,0,37+b),11.5,5.6,'tatter',2.2,9),torso(b,'black',(6,7.6,8.5),31),box((6.8,0,16+b*.5),(2,3.2,15),'purple',.5,basis((-.2,0,1))),tor((0,0,24+b),7.6,1.3,'gold')]
    for s,hd in((1,lh),(-1,rh)):
        o+=[cap((0,s*8,35+b),V(*hd)-V(1,0,-1),3.2,4.4,'black'),ell(hd,2.3,'bone'),ell((-1,s*9.5,38+b),(5,5,4),'black')]+[cap((-2+k,s*(9+k),40+b),(-5+k,s*(14+k),48+b-k),1.6,.3,'black') for k in(0,2,4)]
    o+=[sub(ell((-.4,0,47+b),(9.2,8.8,9.8),'tatter'),ell((7.6,0,46+b),(6.8,6.2,7.6),'tatter')),ell((2.2,0,46.5+b),(6.4,6.2,6.8),'paleskin'),cap((6,0,41+b),(8,0,33+b),2.6,.6,'white')]+eyepair((2.2,0,46.5+b),2.7,5.8,.8,'human')
    for k in range(7):
        a=(k-3)*.5;o.append(cap((1+5*math.cos(a),7*math.sin(a),53+b),(2+6*math.cos(a),11*math.sin(a),61+b-abs(k-3)),1.5,.3,'bone'))
    d=V(*rw);d/=np.linalg.norm(d);t=V(*rh)+d*30
    return o+[cap(V(*rh)-d*22,t,1.4,1.4,'dleather'),ell(t+d*3,(4.2,3.8,4.2),'bone'),ell(t+d*9,3,'e_pur'),ell(V(*lh)+V(3,0,5),3.2,'e_pur')]+eyepair((t[0],t[1],t[2]+3),1.8,4,0,'skull','e_pur')
def doctor(p):
    b=p['bob'];H=(1.5,0,43+b);rh,_,lh,_=hands(p,(8,-9,21),(1,0,0),(8,9,21))
    o=[cone((0,0,.5),(0,0,34+b),9,5.6,'white',.8,7),torso(b,'white',(5.6,7,8.5),28),box((7,1,18),(2,4,10),'dred',.6,basis((-.2,0,1)))]+arm((0,-7,32+b),rh,'white','white',2.7,'leather',-1)+arm((0,7,32+b),lh,'white','white',2.7,'leather')
    return o+[ell(H,(6.8,6.6,7.4),'leather'),cap((7,0,42+b),(14,0,38+b),3,.8,'leather'),ell((0,0,48+b),(9.5,9,1.4),'black'),ell((0,0,50+b),(6,6,4),'black')]+eyepair(H,2.8,6.2,1,'skull','dark')
def guard(p):
    o=fighter(p)
    for q in o:
        n=MATS[q.m]['name']
        if n=='red':q.m=MI['blue']
        if n=='dred':q.m=MI['blue']
    return o
def lay(f,face=False): return _Lay(xf(f(pose(rh=(1,-11,20),rw=(0,-.5,-1),lh=(1,12,20))),ry(-math.pi/2),(24,0,9)))
def table(m='plank'): return [box((0,0,17),(16,11,1.6),m,.4)]+[cap((a*13,c*8,0),(a*13,c*8,16),1.6,1.6,'wood') for a in(1,-1) for c in(1,-1)]
def optable(): return [box((0,0,14),(13,26,2),'dsteel',.6),box((0,0,6),(5,8,6),'dsteel',.4),box((0,0,16.4),(10,22,.8),'white',.4)]+[box((0,y,17.2),(12,1.5,.8),'leather',.3) for y in(-14,0,13)]+[ell((3,6,17),(4,6,.6),'dred')]
def machine(): return [box((0,0,20),(11,14,20),'dsteel',1),cone((0,0,40),(0,0,58),9,9,'e_pur'),cone((0,0,56),(0,0,62),11,4,'rust'),cone((0,0,39),(0,0,42),11,11,'rust')]+[cap((11,k,30),(11,k,30),2.4,2.4,m) for k,m in((-7,'e_red'),(0,'e_yel'),(7,'e_grn'))]+[cap((0,14*s,30),(6,20*s,2),1.4,1.4,'rust') for s in(1,-1)]
def flasks(): return table()+[cone((x,y,19),(x,y,25),2.6,1.2,m) for x,y,m in((-9,-5,'e_grn'),(-2,4,'e_pur'),(7,-3,'e_red'),(10,6,'e_grn'))]+[box((2,-6,19.2),(4,3,.5),'white')]
def paper(): return _Lay([box((0,0,1),(4,5.5,.5),'white',0,rz(.4))])
def straw(): return [ell((0,0,.6),(16,11,2.2),'tan')]+[cap((math.cos(k*2.4)*13,math.sin(k*2.4)*9,1.6),(math.cos(k*2.4+.5)*7,math.sin(k*2.4+.5)*9,2.6),.6,.6,'gold') for k in range(14)]
def bars(x0,y0,x1,y1,h=58):
    a=V(x0,y0,0);b=V(x1,y1,0);n=max(2,int(np.linalg.norm(b-a)/8));o=[cap(a+(b-a)*k/n,a+(b-a)*k/n+V(0,0,h),1.15,1.15,'dsteel') for k in range(n+1)]
    return o+[cap(a+V(0,0,z),b+V(0,0,z),1.3,1.3,'rust') for z in(9,18,h-3)]
def key(): return [tor((0,0,1.4),2.4,.7,'gold'),cap((2.4,0,1.4),(8,0,1.4),.7,.7,'gold'),cap((7,0,1.4),(7,2,1.4),.6,.6,'gold')]
def blood(s,x,y,r,sd=1): s.plane('z',.15,lambda a,b,z:(np.hypot(a-x*T,b-y*T)+18*(fbm(a*.12,b*.12,sd)-.5)<r*.8),'dred')
def puddle(s,x,y,r,sd=1): s.plane('z',.12,lambda a,b,z:(np.hypot(a-x*T,(b-y*T)*1.4)+22*(fbm(a*.07,b*.07,sd)-.5)<r),'water')
class _Lay(list): pass
_add=Scene.add
def _a2(s,pr,*a,**k):
    if isinstance(pr,_Lay):k['shadow']=False
    return _add(s,pr,*a,**k)
Scene.add=_a2
def mkroom(n,m,H,fl,wl):
    s=Scene((n+m)*32+64,H+ (n+m)*16+54,m*32+32,H+8);room(s,n,m,H,fl,wl);s.rn,s.rm=n,m;return s
def torchx(s,y,k=1.):
    s.add(torch_w(),(3,y*T,52));P=V(10,y*T,66);s.flame(P,1.05);s.light(P+V(10,0,4),(255,140,60),200,1.05*k,True,.12)
def torchy(s,x,k=1.):
    s.add(torch_w(),(x*T,3,52),np.pi/2);P=V(x*T,10,66);s.flame(P,1.05);s.light(P+V(0,10,4),(255,140,60),200,1.05*k,True,.12)
def archy(s,c,w,H,m='void'):
    g=lambda k:(lambda x,y,z:(z>=0)&(np.where(z<H,np.abs(x-c),np.hypot(x-c,z-H))<w+k))
    s.plane('y',.3,g(7),'mstone');s.plane('y',.5,g(1),'void');s.plane('y',.7,g(0),m)
def prison(op):
    s=mkroom(8,6,88,'floor','brick');archx(s,4.2*T,20,38,'plank' if not op else 'void')
    for i,x in enumerate((.6,2.9,5.2,7.5)):s.add(bars(x*T,2,x*T,2.3*T),(0,0,0))
    for i,x in enumerate((.6,2.9,5.2)):
        x0,x1=x*T,(x+2.3)*T;a,b=x0+.75*T,x1-.75*T
        s.add(bars(x0,2.3*T,a,2.3*T),(0,0,0));s.add(bars(b,2.3*T,x1,2.3*T),(0,0,0))
        if op:s.add(bars(a,2.3*T,a+6,3.05*T),(0,0,0))
        else:s.add(bars(a,2.3*T,b,2.3*T),(0,0,0))
        s.add(straw(),((x+.55)*T,.5*T,0),i);s.add(barrel() if i==1 else bones(i+3,5),((x+1.9)*T,.45*T,0))
        winy(s,(x+1.15)*T,7,58,80,'glassG')
        s.light(((x+1.15)*T,20,60),(90,180,200),95,.75,False)
    puddle(s,3.6,3.6,30,3);puddle(s,6.6,4.9,36,5);puddle(s,1.7,1.5,18,8)
    blood(s,3.4,2.9,20,3);s.add(lay(guard),(3.6*T,2.95*T,0),2.6)
    if not op:s.add(key(),(2.6*T,2.6*T,0),.5)
    blood(s,1.4,4.9,24,9);s.add(lay(guard),(1.3*T,4.9*T,0),.6);s.add(paper(),(4.4*T,1.4*T,0));s.add(paper(),(2.2*T,4.5*T,0))
    s.add(crate(),(7.4*T,5.4*T,0),.2);s.add(barrel(),(6.7*T,5.5*T,0));s.add(rubble(4,8),(5.3*T,5.5*T,0));s.add(rubble(6,6),(.4*T,5.6*T,0));s.add(shelf(20),(7,5.45*T,0))
    torchx(s,3.2);torchx(s,5.0 if 0 else 2.6,.2) if 0 else None;s.add(brazier(),(7.4*T,3.3*T,0));s.flame((7.4*T,3.3*T,27),1.3);s.light((7.4*T,3.3*T,42),(255,130,55),170,1,True,.12)
    s.tufts(60,lambda x,y:y>5.3*T or x<20,'moss',3,3);s.bake((66,80,108));return s,dict(bloom=.5,vig=.0)
def post():
    s=mkroom(6,7,92,'floor','brick');archy(s,3*T,22,42)
    for i,(x,y,a) in enumerate(((1.6,1.6,.4),(4.6,2.6,2.2),(2.2,4.3,-.8),(4.8,5.2,1.2))):blood(s,x,y,24,i+4);s.add(lay(guard if i!=2 else doctor),(x*T,y*T,0),a)
    s.add(table(),(1.2*T,3.2*T,0),.1);s.add(xf(candles(4,2),None,(0,0,18)),(1.2*T,3.2*T,0));s.light((1.2*T,3.2*T,34),(255,180,90),90,.9,False,.1)
    s.add(crate(),(.5*T,.5*T,0));s.add(crate(),(.5*T,1.1*T,0),.2);s.add(barrel(),(5.5*T,.6*T,0));s.add(shelf(22),(7,5.2*T,0));s.add(banner(),(2,1.9*T,30));s.add(rubble(3,9),(5.4*T,6.4*T,0));s.add(paper(),(1.9*T,3.9*T,0));s.add(paper(),(4.9*T,1.2*T,0))
    s.plane('x',.4,lambda x,y,z:(np.abs(y-3.9*T)<14)&(np.abs(z-44)<17),'tan');s.plane('x',.5,lambda x,y,z:(np.abs(y-3.9*T)<9)&(np.abs(z-46)<9)&(fbm(y*.3,z*.3,3)>.45),'dleather');s.plane('x',.5,lambda x,y,z:(np.abs(y-3.9*T)<11)&(np.abs(z-33)<1.5),'dred')
    torchy(s,1.9);torchy(s,4.2);torchx(s,6.2);s.tufts(40,lambda x,y:x>5.4*T,'moss',3,3);s.bake((60,66,96));return s,dict(bloom=.5,vig=0)
def lab():
    s=mkroom(7,7,96,'wfloor','brick');archx(s,2.2*T,22,42)
    for x,y in((2.2,1.4),(4.1,1.4),(6.0,1.4)):s.add(optable(),(x*T,y*T,0),np.pi/2)
    s.add(machine(),(1.0*T,.8*T,0));s.light((1.0*T+8,.8*T+8,52),(180,90,255),190,1.1,True,.06);s.add(flasks(),(.8*T,4.3*T,0),np.pi/2);s.light((.9*T,4.3*T,36),(90,255,120),120,.9,False,.06);s.add(shelf(22),(3.2*T,7,0),np.pi/2);s.add(shelf(22),(5.2*T,7,0),np.pi/2)
    for i,(x,y,a) in enumerate(((3.1,2.5,.4),(5.2,2.6,2.4),(1.9,5.5,-.6))):blood(s,x,y,26,i+14);s.add(lay(doctor),(x*T,y*T,0),a)
    s.add(cage(),(6.5*T,.5*T,0));s.add(paper(),(3.8*T,3.2*T,0));s.add(paper(),(1.6*T,3.3*T,0));s.add(rubble(8,12,'stone',18),(6.4*T,4.0*T,0));s.add(cauldron(),(6.2*T,6.2*T,0));s.light((6.2*T,6.2*T,30),(90,255,120),100,.9,False,.08);s.add(crate(),(.6*T,6.4*T,0),.1)
    torchx(s,3.2);torchx(s,5.6);torchy(s,4.2,.9);s.bake((70,60,104));return s,dict(bloom=.5,vig=0)
def hall(op):
    s=mkroom(8,8,108,'floor','brick')
    if op:
        archx(s,4*T,34,52);s.add(rubble(3,10,'stone',26),(.45*T,3.0*T,0));s.add(rubble(5,8,'stone',20),(.5*T,5.0*T,0));s.light((20,4*T,50),(170,80,255),220,1.2,False,.1)
        for sg,yy in((1,14),(-1,-14)):pass
    else:
        archx(s,4*T,34,52,'plank');
        for z in(18,40,62):s.plane('x',1.1,lambda x,y,z_,z=z:(np.abs(y-4*T)<33)&(np.abs(z_-z)<2.5),'dsteel')
    winy(s,2*T,13,36,96,'glassP');winy(s,6*T,13,36,96,'glassP');s.light((2*T,50,70),(150,100,255),200,.75,False);s.light((6*T,50,70),(150,100,255),200,.75,False)
    for x,y in((.5,.5),(7.4,.6),(.6,7.4),(4.0,1.0)):s.add(pillar(100),(x*T,y*T,0))
    s.add(pillar(50,broken=True),(6.4*T,3.2*T,0))
    for i,(x,y,a) in enumerate(((2.0,2.0,.4),(5.4,2.2,2.2),(2.0,6.0,-.8),(5.6,6.2,1.2))):s.add(lay(skel),(x*T,y*T,0),a);s.add(bones(i+2,5),((x+.5)*T,(y+.4)*T,0))
    blood(s,3.3,5.2,20,3);s.add(sarco(),(6.8*T,5.0*T,0),.1);s.add(throne(),(4.0*T+0,.0*T+26,0),np.pi/2) if 0 else None
    for x,y in((1.0,1.8),(1.0,6.4),(6.9,1.6),(7.2,6.9)):s.add(brazier(),(x*T,y*T,0));s.flame((x*T,y*T,27),1.35);s.light((x*T,y*T,42),(255,125,52),200,1.05,True,.12)
    s.add(banner(),(2,2.2*T,36));s.add(banner(),(2,5.8*T,36));s.bake((66,68,108));return s,dict(bloom=.5,vig=0)
# ---------- кадры воспоминаний
def W_(s,px,py): a=px-s.ox;b=py-s.oy;return (b/16+a/32)/2*T,(b/16-a/32)/2*T
def sky(s,cols,sunp=None,hzc=(60,36,56)):
    r=np.array(cols,F32)
    def fog(sc,img,by,fr):
        Y,X=np.mgrid[0:sc.h,0:sc.w];bg=(sc.P[...,0]<-5000)&~sc.sil;t=np.clip(Y/sc.oy+.2*(fbm(X*.012,Y*.05,71)-.5),0,1);k=np.clip(t*(len(r)-1)+by*.9,0,len(r)-1).astype(int);c=r[k]
        if sunp:
            d=np.hypot(X-sunp[0],Y-sunp[1]);c=np.where((d<20)[...,None],V(*sunp[2]),c);c=np.where(((d>=20)&(d<34+by*8))[...,None],c*.55+V(*sunp[2])*.4,c)
        hz=Y>sc.oy-34*fbm(X*.02,0*X,81)-4;c=np.where(hz[...,None],V(*hzc),c);return np.where(bg[...,None],c,img)
    return fog
def ground(m='grass'):
    s=Scene(480,270,240,96);s.plane('z',0,lambda x,y,z:x+y>-10,m);return s
def put(s,f,px,py,d,sc=1.,**k): s.add(f(pose(**k)),W_(s,px,py)+(0,),YAW[d],.1 if d[0]=='N' else -.16,sc=sc)
def st_battle():
    s=ground('dirt');x,y=W_(s,240,150);put(s,king,236,172,'SE',1.5,rh=(2,-13,42),rw=(-.4,-.2,1))
    for px,py,f,d in((330,190,fighter,'NW'),(300,232,barbarian,'NW'),(170,222,mage,'NE'),(140,190,ranger,'NE'),(225,240,paladin,'NW')):put(s,f,px,py,d,1.,glow=1.5,rh=(13,-8,30) if f not in(mage,ranger) else None,rw=(1,.3,.1) if f not in(mage,ranger) else None)
    put(s,basil,200,148,'SE',1,rh=(14,-4,40),rw=(.8,.3,.4));put(s,topgun,408,140,'SW',1)
    for i,(px,py) in enumerate(((60,150),(95,225),(380,235),(420,190),(270,205))):s.add(lay(guard),W_(s,px,py)+(0,),i*1.3);blood(s,0,0,0) if 0 else None
    for i,(px,py) in enumerate(((40,120),(90,112),(140,118),(300,118),(350,114),(460,120))):put(s,guard,px,py,'SE' if px<240 else 'SW',1)
    s.add(archgate(26,96,10,iron=False),W_(s,90,100)+(0,),.0) if 0 else None
    for px,py in((30,200),(450,240),(350,160)):s.add(rubble(px,7,'mstone',12),W_(s,px,py)+(0,))
    a,b=W_(s,425,235);s.add(bones(3),(a,b,0));a,b=W_(s,60,190);s.flame((a,b,4),2);s.light((a,b,24),(255,130,50),150,1.1,False);a,b=W_(s,440,165);s.flame((a,b,4),1.7);s.light((a,b,24),(255,130,50),130,1,False)
    s.bake((86,66,92),(.2,-1,.7),(255,130,60));return s,dict(bloom=.4,vig=.5,fog=sky(s,[(50,22,44),(104,38,52),(176,70,56),(232,132,70)],(380,62,(255,226,160))))
def st_army():
    s=ground('dirt');put(s,augur,240,150,'SW',1.5)
    for r in range(4):
        for c in range(9):
            px=26+c*54+(r%2)*26;py=122+r*34
            if abs(px-240)<52 and py<190:continue
            put(s,wraith if (r*3+c)%7==0 else skel,px,py,'SW',1.,t=c,rh=(9,-10,26+(c%3)*4))
    a,b=W_(s,240,160);s.light((a,b,70),(170,80,255),240,1.5,False);s.light((a+20,b+40,30),(120,60,220),150,.9,False)
    s.bake((62,60,100));return s,dict(bloom=.55,vig=.5,fog=sky(s,[(10,8,26),(26,16,52),(56,28,92),(104,52,140)],(120,44,(210,235,190)),(24,16,40)))
def st_lab():
    s,k=lab_base();return s,k
def lab_base():
    s=Scene(480,270,200,70);room(s,6,6,96,'wfloor','brick');s.add(machine(),(1.0*T,.8*T,0));s.light((1.2*T,1*T,52),(180,90,255),220,1.2,True)
    for x in(2.3,4.2):s.add(optable(),(x*T,1.5*T,0),np.pi/2)
    s.add(xf(prisoner_flat(),None),(4.2*T,1.5*T,18),np.pi/2)
    hero(s,basil,(2.4,2.7),'SE',rh=(14,-4,36),rw=(.9,.3,.2));hero(s,doctor,(3.4,3.0),'SW') if 0 else s.add(doctor(pose(rh=(6,-12,38),lh=(6,12,38))),(3.3*T,2.9*T,0),np.pi+.3,-.2);hero(s,doctor,(4.9,2.6),'SW',rh=(6,-12,36),lh=(6,12,36))
    blood(s,2.0,4.2,30,4);s.add(lay(doctor),(2.0*T,4.2*T,0),.5);s.add(shelf(22),(3.2*T,7,0),np.pi/2);torchx(s,3.2);s.light((3*T,3.6*T,60),(255,90,70),150,.7,False);s.bake((64,54,100));return s,dict(bloom=.5,vig=.5)
def prisoner_flat(): return [q for q in xf(barbarian(pose(rh=(1,-11,20),lh=(1,11,20),rw=(0,0,-1))),ry(-math.pi/2),(22,0,6)) if MATS[q.m]['name'] not in('steel','bone','rust','wood')]
# ---------- экспорт
F2=float(F[0])
def save_room(a):
    name,fn,arg,D=a;s,k=fn(*arg);fr=[s.render(i,**k) for i in range(6)];q,pal=quant(fr[0],150);w,h=s.w,s.h
    strip=Image.new('RGB',(w,h*6))
    for i,f in enumerate(fr):strip.paste(quant(f,0,pal)[0].convert('RGB'),(0,i*h))
    strip.save(os.path.join(D,name+'.png'),optimize=True)
    dep=np.where(s.D<-9e4,-400,s.D);d16=np.clip((dep+400)/1600*65535,0,65535).astype(np.uint16);im=np.zeros((h,w,3),np.uint8);im[...,0]=d16>>8;im[...,1]=d16&255;Image.fromarray(im).save(os.path.join(D,name+'_depth.png'))
    WX,WY=s.rn*T,s.rm*T;r=3.;nx,ny=int(WX/r),int(WY/r);z0=int((6+4)/3);z1=int((30+4)/3);i0=int(round(120/3))
    occ=s.vg[i0:i0+nx,i0:i0+ny,z0:z1].any(2);occ[:2]=occ[-2:]=True;occ[:,:2]=occ[:,-2:]=True
    o2=occ.copy()
    for dx in(-2,-1,0,1,2):
        for dy in(-2,-1,0,1,2):
            if dx*dx+dy*dy<=5:o2|=np.roll(occ,(dx,dy),(0,1))
    Image.fromarray(((~o2)*255).astype(np.uint8).T).save(os.path.join(D,name+'_walk.png'))
    gx,gy=np.meshgrid((np.arange(int(WX/12))+.5)*12,(np.arange(int(WY/12))+.5)*12);P=np.stack([gx.ravel(),gy.ravel(),np.full(gx.size,20)],-1).astype(F32);N=np.tile(KEY,(len(P),1)).astype(F32);L=np.zeros((len(P),3),F32)+V(*s.ambc)/255*.8
    for Lp,col,rad,kk,sh,f in s.lights:
        d=Lp-P;rr=ln(d);att=np.clip(1-rr/rad,0,1)**1.5*kk*.8;L+=(att*(s.vis(P,N*0,Lp,rad,20) if sh else 1))[:,None]*col
    L=np.clip(.30+1.0*(1-np.exp(-1.5*L)),0,1);Image.fromarray((L.reshape(gx.shape+(3,))*255).astype(np.uint8)).save(os.path.join(D,name+'_light.png'))
    return name,dict(w=w,h=h,ox=s.ox,oy=s.oy,wx=float(WX),wy=float(WY))
_bk=Scene.bake
def _b(s,amb,*a): s.ambc=amb;return _bk(s,amb,*a)
Scene.bake=_b
def save_still(a):
    n,fn,D=a;s,k=fn();quant(s.render(0,**k),200)[0].save(os.path.join(D,n+'.png'))
HEADS=dict(fighter=fighter,paladin=paladin,barbarian=barbarian,rogue=rogue,mage=mage,cleric=cleric,ranger=ranger,necro=necro,basil=basil,king=king,topgun=topgun,augur=augur,boss=boss)
def portrait(a):   # портреты теперь пиксельные по пояс: см. portraits.py
    import portraits;return portraits.portrait(a[0])
def portrait_old(a):
    k,D=a;f=HEADS[k];o=sprite(f(pose()),240,240,120,200,2.2,3,YAW['SW' if k in('ranger','paladin') else 'SE']);c=Image.fromarray(o).crop((82,72 if k in('mage','augur','king','boss','ranger','cleric') else 84,158,148 if k in('mage','augur','king','boss','ranger','cleric') else 160));b=Image.new('RGBA',c.size,(24,19,34,255));b.paste(c,(0,0),c);b.save(os.path.join(D,'p_'+k+'.png'))
def snd(D):
    R_=22050;rs=np.random.RandomState(1)
    def w(n,a):
        a=np.clip(a,-1,1);f=wave.open(os.path.join(D,n+'.wav'),'wb');f.setnchannels(1);f.setsampwidth(2);f.setframerate(R_);f.writeframes((a*26000).astype('<i2').tobytes());f.close()
    t=lambda d:np.arange(int(R_*d))/R_
    x=t(.14);w('hit',rs.uniform(-1,1,len(x))*np.exp(-x*34)*.7+np.sin(2*np.pi*110*x)*np.exp(-x*26)*.6)
    x=t(.16);w('swing',rs.uniform(-1,1,len(x))*np.sin(np.pi*x/.16)**2*.25)
    x=t(.22);w('bolt',np.sign(np.sin(2*np.pi*(700-2200*x)*x))*np.exp(-x*14)*.25)
    x=t(.5);w('boom',rs.uniform(-1,1,len(x))*np.exp(-x*9)*.7+np.sin(2*np.pi*55*x)*np.exp(-x*7)*.6)
    x=t(.05);w('dice',rs.uniform(-1,1,len(x))*np.exp(-x*110)*.6)
    x=t(.6);w('ok',sum(np.sign(np.sin(2*np.pi*f*x))*(x>i*.1)*np.exp(-np.maximum(x-i*.1,0)*8)*.13 for i,f in enumerate((440,554,659,880))))
    x=t(.5);w('fail',sum(np.sign(np.sin(2*np.pi*f*x))*(x>i*.13)*np.exp(-np.maximum(x-i*.13,0)*8)*.14 for i,f in enumerate((220,196,155))))
    x=t(.03);w('blip',np.sign(np.sin(2*np.pi*520*x))*np.exp(-x*60)*.12)
    x=t(.7);w('door',rs.uniform(-1,1,len(x))*(np.exp(-x*6)*.3)*(1+np.sin(2*np.pi*18*x))/2+np.sin(2*np.pi*70*x)*np.exp(-x*8)*.5)
    x=t(8.);a=np.zeros(len(x))
    for f,g in((55,.16),(82.5,.1),(110.25,.06),(65.5,.06)):a+=np.sin(2*np.pi*f*x)*g*(1+.5*np.sin(2*np.pi*x/8*(1+int(f)%3)))
    for k in range(7):
        q=x-rs.uniform(.2,7);a+=(q>0)*np.sin(2*np.pi*rs.uniform(900,1500)*np.maximum(q,0))*np.exp(-np.maximum(q,0)*22)*.07
    w('amb',a*np.minimum(1,np.minimum(x,8-x)*6))
if __name__=='__main__':
    from export import sheet,SP
    from multiprocessing import Pool
    G=os.path.join(HERE_:=os.path.dirname(os.path.abspath(__file__)),'..','игра','assets');os.makedirs(G,exist_ok=True)
    with Pool(12) as p:
        a=p.map_async(sheet,[('basil',basil,'dual'),('king',king,'melee'),('topgun',topgun,'none'),('augur',augur,'cast'),('doctor',doctor,'none'),('guard',guard,'melee')],1)
        b=p.map_async(save_room,[('prison',prison,(False,),G),('prison_open',prison,(True,),G),('post',post,(),G),('lab',lab,(),G),('hall',hall,(False,),G),('hall_open',hall,(True,),G)],1)
        c=p.map_async(save_still,[('st_battle',st_battle,G),('st_army',st_army,G),('st_lab',st_lab,G)],1);d=p.map_async(portrait,[(k,G) for k in HEADS],1)
        c.get();d.get();J=dict(b.get());a.get()
    json.dump(J,open(os.path.join(G,'rooms.json'),'w'));snd(G)
    import shutil
    for f in os.listdir(SP):shutil.copy(os.path.join(SP,f),G)
    shutil.copy(os.path.join(HERE_,'pixel.ttf'),G);print(J)
