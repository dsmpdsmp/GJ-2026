# -*- coding: utf-8 -*-
"""НАРАБОТКИ#6: глава 1. Новые персонажи, локации, кадры и портреты."""
from lore2 import *
import lore2,json
# ================= материалы
mat('cult','0a0509 1a0b12 2e1219 471a20 632a28 86423a')
mat('cultb','07050a 100c14 1b1620 2a2330 3d3444 574c5c')
mat('gh','0f2a3c 1c4c66 2f7896 55aac4 93d8e4 d8f8f4')
mat('ghd','0a1c2c 123450 1d5070 2f7592 4d9cb4 80c6d2')
mat('ghl','1c4c66 3784a0 63b8cc 9ee0e6 d0f6f2 f4fffc')
mat('rag','17110f 2c211b 47362a 64503c 836b50 a08a6a')
mat('charw','050407 0c0a0d 151216 221d20 332c2c 4a403c',tex=plankt)
mat('charf','08060a 110e12 1e1a1c 2e2827 423935 5c5048',tex=plankt)
def asht(P,N): return .6+.6*(fbm(P[:,0]*.08,P[:,1]*.08,55)-.3)+.2*(vn(P[:,0]*.5,P[:,1]*.5,52)>.75),None
mat('ash','0a090c 151316 221f21 343031 4c4745 6b645d',tex=asht)
def cobt(P,N):
    S=11.;x=P[:,0]+9000;y=P[:,1]+9000;r=np.floor(y/S);xo=x+(r%2)*S*.5+3*h2(r,0,4);c=np.floor(xo/S);fx=(xo%S)/S-.5;fy=(y%S)/S-.5;q=h2(c,r,2)
    d=np.sqrt((fx*1.02)**2+(fy*1.05)**2);m=.78+.34*q+.2*(fbm(x*.02,y*.02,5)-.5)-.18*(fx+fy);m=np.where((np.abs(fx)>.43)|(np.abs(fy)>.43)|(d>.6),.36,m)
    g=fbm(x*.025,y*.025,13);return m,np.where((g>.62)&(vn(x*.4,y*.4,3)>.5),MI['moss'],-1)
mat('cob','0e0c14 1d1a24 322d36 4c454a 6c6260 92857a',tex=cobt)
def plast(P,N):
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0])+390;z=P[:,2];f=u%26;c=np.floor(u/26)
    m=.78+.3*fbm(u*.06,z*.06,3);b=(f<3)|(np.abs(z-33)<2)|(z>63)|((np.abs(f-3-(z-4)*.8)<1.5)&(z<33)&(c%2>0))
    st=z<9;w=(f>9)&(f<21)&(z>41)&(z<57);fr=(f>7)&(f<23)&(z>39)&(z<59)&~w;bar=(np.abs(f-15)<1)|(np.abs(z-49)<1);lit=h2(c,0,7)>.35
    o=np.where(b|fr,MI['wood'],-1);m=np.where(b|fr,.75+.2*vn(u*.5,z*.2,4),m);o=np.where(w,np.where(bar,MI['wood'],np.where(lit,MI['e_yel'],MI['void'])),o);m=np.where(w&~bar&lit,.62,m);o=np.where(st,MI['stone'],o)
    return m,o
mat('plaster','1c161e 3d3136 665450 94806c bda78a dccfae',tex=plast)
mat('plasterp','1c161e 3d3136 665450 94806c bda78a dccfae')
def rooft(P,N):
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0])+900;r=np.floor(P[:,2]/5);uo=u+(r%2)*4;q=h2(np.floor(uo/8),r,6);m=.7+.45*q;m=np.where((P[:,2]%5)<1.2,.42,m);m=np.where((uo%8)<1,.5,m)
    g=np.abs(N[:,1])>.8;return np.where(g,.7+.3*fbm(P[:,0]*.1,P[:,2]*.1,3),m),np.where(g,np.where((P[:,0]%14)<2,MI['wood'],MI['plasterp']),-1)
mat('roofR','120a10 291318 48201f 6d3327 93502f b87848',tex=rooft)
mat('roofB','0a0c16 161b2b 252f44 384862 526684 7a8ea4',tex=rooft)
def striped(P,N): return np.ones(len(P)),np.where((np.floor((P[:,1]+200)/7)%2)>0,MI['white'],-1)
mat('awn','1b0712 3c0d1b 6b1522 9c2329 c8403a e8735a',tex=striped)
# ================= персонажи
def horn(p0,s=1.,m='cultb',side=0):
    x,z=p0;return [cap((x,side*3,z),(x+4*s,side*5,z+6*s),2.3*s,1.8*s,m),cap((x+4*s,side*5,z+6*s),(x+3*s,side*6,z+13*s),1.8*s,1.1*s,m),cap((x+3*s,side*6,z+13*s),(x-1*s,side*6,z+18*s),1.1*s,.3,m)]
def hood(b,m,z=45): return [sub(ell((-.4,0,z+b),(9.2,8.8,9.6),m),ell((7.6,0,z-2+b),(6.6,6.,7.4),m)),cap((-4,0,z+6+b),(-9,0,z+7+b),3.6,.6,m),ell((1.6,0,z-2+b),(6.4,6.2,6.8),'void')]
def cultist(p):
    b=p['bob'];rh,rw,lh,_=hands(p,(8,-11,21),(.45,-.15,.85),(7,11,21))
    o=[cone((0,0,1),(0,0,34+b),9.8,5.4,'cult',1.5,8),torso(b,'cultb',(6.2,7.8,9),28),box((6.4,0,15+b*.5),(1.6,2.6,12),'dred',.5,basis((-.2,0,1))),tor((0,0,22+b),7.3,1.3,'leather'),ell((7.4,0,22+b),(1.4,2.2,2.2),'bone')]
    for s in(1,-1):o+=[ell((0,s*8.6,35+b),(5.2,4.8,4.4),'dsteel'),tor((0,s*9.6,32.6+b),4,.9,'rust')]
    o+=arm((0,-8,32+b),rh,'cult','dsteel',2.8,'leather',-1)+arm((0,8,32+b),lh,'cult','dsteel',2.8,'leather')
    return o+hood(b,'cult')+[ell((5.6,0,40.5+b),(3.2,4.6,3.4),'dsteel')]+horn((5,50+b),1.05)+[ell((3.8,0,43.2+b),(4.8,4.5,5.2),'skin')]+eyepair((3.8,0,43.2+b),2.3,4.5,1.4,'nyx','hairk')+blade(rh,rw,22,2.2,'dsteel','rust')
def cultmage(p):
    b=p['bob'];rh,rw,lh,_=hands(p,(8,-11,23),(.05,-.08,1),(9,10,25))
    o=[cone((0,0,.5),(0,0,34+b),9.6,4.8,'cultb',1.7,9),torso(b,'cultb',(5.2,6.6,8),28),box((6.2,0,16+b*.5),(1.8,2.2,13),'red',.5,basis((-.2,0,1))),tor((0,0,23+b),6.9,1,'red'),ell((0,0,36+b),(7,8.2,2.8),'cult')]
    for s,hd in((1,lh),(-1,rh)):o+=[cap((0,s*7,32+b),V(*hd)-V(1,0,-1),2.7,3.8,'cultb'),ell(hd,2.2,'paleskin')]
    d=V(*rw);d/=np.linalg.norm(d);t=V(*rh)+d*26
    o+=hood(b,'cultb')+horn((2,51+b),.85,'dark')+[ell((3.8,0,43.2+b),(4.8,4.5,5.2),'skin')]+eyepair((3.8,0,43.2+b),2.3,4.5,1.2,'nyx','hairk')+[cap(V(*rh)-d*20,t,1.2,1.2,'dleather'),cap(t,t+V(3,0,6),1.9,1.5,'cultb'),cap(t+V(3,0,6),t+V(0,0,12),1.5,.3,'cultb')]
    return o+[ell(V(*lh)+V(3,0,4),1.9*p['glow'],'e_red')]
def gravano(p):
    b=p['bob'];H=(1.5,0,43.5+b);rh,_,lh,_=hands(p,(6,-10,20),(1,0,0),(6,10,20))
    o=[cone((0,0,.5),(0,0,34+b),9.4,5.2,'cultb',1.2,7),torso(b,'cultb',(5.6,7.2,9),28),cone((0,0,20+b),(0,0,36+b),7.6,6.4,'cult',.6,6),tor((0,0,22+b),7,1.2,'leather'),ell((-3.5,0,37+b),(6.5,8.4,4),'cult'),ell((7.6,0,28+b),(1.2,1.6,1.8),'steel'),cap((6.6,2,33+b),(7.6,0,29+b),.5,.5,'steel'),cap((6.6,-2,33+b),(7.6,0,29+b),.5,.5,'steel')]
    o+=arm((0,-7.5,32+b),rh,'cult','cultb',2.7,'paleskin',-1)+arm((0,7.5,32+b),lh,'cult','cultb',2.7,'paleskin')
    o+=[ell(H,(6.8,6.6,7.6),'paleskin'),ell((-1.6,0,45+b),(7.2,7.4,7.6),'black'),cap((2,6,48+b),(3,6.4,41+b),2,.8,'black'),cap((2,-6,48+b),(2,-6.4,38+b),2,.8,'black'),cap((5,-3,50+b),(7.4,-4.6,45.6+b),1.8,.7,'black'),ell((8.6,0,42.4+b),1.1,'paleskin'),cap((7.6,-1.4,39.6+b),(7.6,1.4,39.6+b),.5,.5,'dred'),cap((-5,0,38+b),(-9,3,26+b),2.2,1,'cult')]
    return o+eyepair(H,2.6,6.2,.9,'human')
def gravsit(p):
    o=xf(gravano(p),None,(0,0,-9));return [q for q in o if q.c[2]>9]+[cap((2,s*5,9),(12,s*5.5,9),3.6,3,'cultb') for s in(1,-1)]+[cap((12,s*5.5,9),(13,s*5.5,2),2.8,2.4,'dleather') for s in(1,-1)]+[ell((0,0,9),(7.5,7.5,5),'cultb')]
def dwarf(p):
    rh,rw,lh,_=hands(p,(7,-9,14),(.5,-.1,.9),(7,9,16));z=0.
    if p['ph'] is not None:z=abs(math.sin(p['ph']))*4
    b=p['bob']+1+z;H=(2,0,29+b);rh=V(*rh)+V(0,0,z);lh=V(*lh)+V(0,0,z)
    o=[cap((0,2.6,13+b),(1,2.8,4+z),3.1,2.7,'ghd'),box((2.4,2.8,2+z),(4.4,2.8,2),'ghd',1.2),cap((0,-3.4,13+b),(0,-3.8,9.4+b),3,2.4,'ghd'),ell((0,-3.8,8.6+b),(2.2,2.2,1.2),'ghl')]
    o+=[torso(b,'gh',(7,8,7.6),19),cone((0,0,9+b),(0,0,14+b),7.6,7,'ghd',1,6),tor((0,0,14+b),7,1.3,'ghl'),box((7,0,14+b),(1,2,1.8),'ghl',.3)]
    o+=arm((0,-7.5,23+b),rh,'gh','gh',2.7,'ghl',-1)+arm((0,7.5,23+b),lh,'gh','gh',2.7,'ghl')
    o+=[ell(H,(7.2,7.2,7),'gh'),ell((6.2,0,24+b),(4.6,6.2,5),'ghl'),cap((7.6,0,22+b),(9,0,12+b),4,1.2,'ghl'),cap((7,4,23+b),(8,5,15+b),2,.8,'ghl'),cap((7,-4,23+b),(8,-5,15+b),2,.8,'ghl'),ell((9,0,28+b),(2.2,2,1.8),'ghl'),ell((-1,0,33+b),(7.6,7.6,4.6),'ghd'),cap((-3,0,36+b),(-9,0,39+b),3.2,.8,'ghd'),tor((0,0,32+b),7.8,1.1,'ghl')]
    d=V(*rw);d/=np.linalg.norm(d);B=basis(d,(0,1,0));c=V(*rh)+d*9
    return o+eyepair(H,2.9,6.6,.6,'goblin','white')+([cap(V(*rh)-d*4,V(*rh)+d*3,1.2,1.2,'dred'),box(c+B[0]*1.2,(2.2,.8,7),'steel',.3,B)] if not p.get('norazor') else [])
def dwarf2(p): return dwarf(dict(p,norazor=1))
def boy(p):
    b=p['bob'];rh,_,lh,_=hands(p,(6,-7,13),(1,0,0),(6,7,13));H=(1.5,0,27+b)
    o=legs(p,'rag','skin',2.2,10,3)+[torso(b,'rag',(4.6,5.6,6.6),17),cone((0,0,7+b),(0,0,18+b),6.2,4.6,'rag',1.6,6),box((4.6,2,16+b),(1.2,1.6,1.8),'tan',.2),tor((0,0,12+b),5.2,.9,'dleather')]
    o+=arm((0,-5,21+b),rh,'rag','skin',1.8,'skin',-1)+arm((0,5,21+b),lh,'rag','skin',1.8,'skin')
    o+=[ell(H,(6.8,6.8,7),'skin'),ell((-1.4,0,29.4+b),(7.2,7.4,6.6),'hair'),cap((3,-4,33+b),(6.4,-3,30+b),2,.8,'hair'),cap((3,2,34+b),(7,2.6,30.6+b),2,.8,'hair'),cap((-2,0,35+b),(-5,2,38+b),1.8,.6,'hair'),ell((8.2,0,26+b),1,'skin')]+[cap((7.6,s*2.8,25.4+b),(7.3,s*3,22.8+b),.65,.5,'e_blu') for s in(1,-1)]
    return o+eyepair(H,2.7,6.2,.4,'human')
def clerk(p):
    b=p['bob'];H=(1.5,0,43+b);rh,_,lh,_=hands(p,(8,-8,24),(1,0,0),(8,8,24))
    o=[cone((0,0,.5),(0,0,34+b),8.8,5.4,'teal',.8,7),torso(b,'teal',(5.6,7,8.5),28),tor((0,0,22+b),6.8,1.2,'leather'),ell((0,0,36.4+b),(7,8.4,2.6),'white')]+arm((0,-7,32+b),rh,'teal','teal',2.7,'skin',-1)+arm((0,7,32+b),lh,'teal','teal',2.7,'skin')
    return o+[ell(H,(6.6,6.4,7.4),'skin'),ell((-1.4,0,43+b),(6.8,7,7.4),'fur'),ell((0,0,49+b),(8.6,8.2,2.6),'dred'),ell((-2,0,50.4+b),(6.4,6.4,2.8),'dred'),ell((8.4,0,42+b),1.2,'skin'),box((9.6,0,25+b),(.7,5.4,4),'white',.2,ry(-.35))]+eyepair(H,2.6,6,1,'human')
def rogue_old(p):   # прежний плут в капюшоне (из наработок#5): на нём держится лист разведчика

    b=p['bob']-1;H=(2,0,43+b);rh,rw,lh,lw=hands(p,(8,-10,20),(.9,.1,.35),(8,10,20),(.9,-.1,.35))
    o=legs(p,'black','dleather',2.9)+[torso(b,'black',(5.4,6.6,9)),cone((0,0,11+b*.5),(0,0,23+b),7.6,5.4,'black',1.5,6),tor((0,0,21+b),5.9,1.4,'leather'),cap((4.5,6,33+b),(5.5,-5,22+b),1.1,1.1,'leather')]
    for k in(-3,0,3):o.append(cap((5.8,k,23+b),(6.4,k,19+b),1,.6,'steel'))
    o+=arm((0,-7,32+b),rh,'black','dleather',2.4,'dleather',-1)+arm((0,7,32+b),lh,'black','dleather',2.4,'dleather')
    hood=sub(ell((0,0,44.5+b),(9,8.8,9.4),'dred'),ell((7.4,0,43+b),(6.4,5.8,6.6),'dred'))
    o+=[hood,cap((-5,0,50+b),(-11,0,51+b),4,.6,'dred'),ell((1.5,0,43+b),(6.6,6.4,7),'void'),ell((6.2,0,39.4+b),(3,4.6,2.8),'black')]+eyepair((1.5,0,43+b),2.6,6,.9,'angry','e_y2')
    o+=[ell((0,0,36.5+b),(7.6,8.4,3),'red'),cap((-5,4,36+b),(-13,7,29+b+math.sin(p['t'])*2),2.2,1.6,'red'),cap((-13,7,29+b+math.sin(p['t'])*2),(-18,8,22+b-math.sin(p['t'])*2),1.8,.6,'red'),cape('black',34+b,9,7,sway=math.sin(p['t'])*.7)]
    return o+blade(rh,rw,12,1.4,guard='rust')+blade(lh,lw,12,1.4,guard='rust')
def scout(p):
    o=rogue_old(p)
    for q in o:
        n=MATS[q.m]['name']
        if n=='dred':q.m=MI['dgreen']
        elif n=='red':q.m=MI['tan']
        elif n=='black':q.m=MI['dleather']
        elif n=='e_y2':q.m=MI['skin']
    return o
def arion(p):
    o=king(p)
    for q in o:
        n=MATS[q.m]['name']
        if n=='dred':q.m=MI['blue']
        elif n=='hair':q.m=MI['black']
    return [q for q in o if not(MATS[q.m]['name'] in('gold','e_red') and q.c[2]>51)]+[ell((-1.6,0,50+p['bob']),(8,8,7),'black'),cap((4,-3,54+p['bob']),(6.6,2,52+p['bob']),2.6,2,'black'),tor((.6,0,52+p['bob']),7.6,.8,'gold')]
# ================= реквизит
def house(w=40,L=52,h=66,rise=40,roof='roofR',door=1):
    f=lambda p:np.maximum(np.maximum(np.abs(p[:,1])-L-5,h-3-p[:,2]),(p[:,2]-h)-rise*(1-np.abs(p[:,0])/(w+7)))*.6
    o=[box((0,0,h/2),(w,L,h/2),'plaster',.4),Pr(f,roof,(0,0,h+rise/2),math.hypot(L+5,w+rise)),box((-w*.4,L*.5,h+rise*.8),(6,6,16),'brick',.4)]
    if door:o+=[box((w+.3,0,14),(1,10,14),'plank',.3),box((w+.5,0,29),(1.4,12,1.6),'wood',.2)]+[box((w+.5,s*11,14),(1.4,1.6,15),'wood',.2) for s in(1,-1)]+[ell((w+1.6,6,14),1.2,'gold')]
    return o
from bb import board,litter
def stall(): return [cap((a*14,c*20,0),(a*14,c*20,34 if a<0 else 28),1.3,1.3,'wood') for a in(1,-1) for c in(1,-1)]+[box((0,0,33),(17,23,1.2),'awn',.3,ry(.22)),box((4,0,12),(8,20,1.6),'plank',.3),box((10,0,6),(1,20,6),'plank',.2)]+[ell((4,y,15),(2.6,2.6,2.4),m) for y,m in((-15,'red'),(-11,'red'),(-7,'green'),(-3,'gold'),(2,'gold'),(7,'hair'),(11,'hair'),(15,'green'))]
def wellp(burn=False):
    w='charw' if burn else 'plank';w2='charw' if burn else 'wood'
    o=[sub(cone((0,0,0),(0,0,17),17,16,'stone'),cone((0,0,7),(0,0,22),12.5,12.5,'stone')),cone((0,0,6),(0,0,8),12.6,12.6,'water'),tor((0,0,17),14.4,2.4,'mstone')]
    return o+[cap((0,s*14,10),(0,s*14,48),1.8,1.6,w2) for s in(1,-1)]+[cap((0,-15,38),(0,15,38),2.2,2.2,w2),cap((0,0,38),(0,0,22),.6,.6,'tan'),cone((0,0,17),(0,0,23),3,3.8,w),box((6,0,50),(9,19,1.4),w,.3,ry(.6)),box((-6,0,50),(9,19,1.4),w,.3,ry(-.6))]
def wheel(x,y): return [tor((x,y,10),8.4,1.5,'wood',(0,1,0)),ell((x,y,10),(2,2.2,2),'dsteel')]+[cap((x,y,10),(x+8*math.cos(a),y,10+8*math.sin(a)),.8,.8,'wood') for a in np.arange(6)*math.pi/3]
def wagon():
    o=[box((0,0,15),(24,12,1.6),'plank',.3)]+[box((0,s*12,20),(24,1.2,5),'plank',.3) for s in(1,-1)]+[box((s*24,0,20),(1.2,12,5),'plank',.3) for s in(1,-1)]
    for x in(-15,15):
        for y in(-15,15):o+=wheel(x,y)
    o+=[inter(sub(cone((-22,0,24),(16,0,24),14,14,'white'),cone((-24,0,24),(18,0,24),12.6,12.6,'white')),box((-3,0,33),(22,16,9),'white')),box((-8,-4,20),(6,5,5),'plank',.5),ell((6,4,20),(6,5,4.6),'tan')]
    return o+[cap((24,s*6,15),(52,s*7,17),1,1,'wood') for s in(1,-1)]
def horse(m='fur'):
    o=[ell((0,0,25),(16,7,8),m),ell((9,0,26),(8,7,8.4),m),ell((-10,0,26),(8,7.2,8.2),m),cap((13,0,30),(21,0,43),5.4,3.8,m),cap((21,0,44),(29,0,38),4,2.5,m),cap((20,2.4,47),(20,3,51),1.2,.4,m),cap((20,-2.4,47),(20,-3,51),1.2,.4,m),cap((10,0,35),(19,0,48),2,1.8,'black'),cap((-17,0,28),(-21,0,14),2.2,1.2,'black'),tor((11,0,28),8.6,1.2,'leather',(1,0,.3))]+[ell((23,s*3.5,44),.9,'dark') for s in(1,-1)]
    for x,y,k in((9,4,2),(9,-4,-1),(-10,4,-2),(-10,-4,1)):o+=[cap((x,y,22),(x+k,y,11),3,2,m),cap((x+k,y,11),(x,y,2),1.9,1.6,m),ell((x+.6,y,1.6),(2.4,2,1.8),'dark')]
    return o
def cloth(): return [ell((0,0,2),(17,7,5),'white'),ell((13,0,4),(5,4.6,4.4),'white')]
def barrier(a,b):
    a=V(*a,0);b=V(*b,0);o=[]
    for p in(a,b):o+=[cap(p,p+V(0,0,22),1.7,1.5,'wood')]
    return o+[cap(a+V(0,0,18),b+V(0,0,18),1.2,1.2,'red'),cap(a+V(0,0,10),b+V(0,0,10),1.2,1.2,'white')]
def charbeam(L,s=1): return [cap((0,0,0),(L*.35*s,L*.1,L),2.6,1.6,'charw')]
def found(w,d,seed):
    o=[]
    for x,y,yw,L in((-w,0,0,2*d),(0,-d,1,2*w),(0,d,1,2*w)):o+=xf(wallseg(L,20+((seed*7+int(x+y))%9),5,'stone',seed+x*.01+y*.02),rz(math.pi/2) if yw else None,(x,y,0))
    return o
def burnhouse(w=44,d=48,h=62):
    def f(p):
        top=h-fbm(np.floor(p[:,1]/7)*.31+np.floor(p[:,0]/7)*.27,0*p[:,0],7)*30;q=np.maximum(np.abs(p[:,0])-w,np.abs(p[:,1])-d);return np.maximum(np.maximum(np.abs(q+3)-3,-p[:,2]),p[:,2]-top)*.6
    o=[Pr(f,'charw',(0,0,h/2),math.hypot(w,d)+h/2),box((0,0,5),(w+1.5,d+1.5,5),'stone',.6),box((w+.6,0,19),(1.6,12,19),'void'),box((w+2,-5,16),(1.4,6,15),'charf',.2,rz(.5)),box((w+2,0,39),(2,14,1.8),'wood',.2)]+[box((w+2,s*13,19),(2,1.8,20),'wood',.2) for s in(1,-1)]
    for k,y in enumerate((-36,-16,6,28)):o+=[cap((-w,y,50),(w*(.9 if k%2 else .2),y+4,44+k*3),2.4,1.6,'charw'),cap((-w+6,y,52),(0,y+6,76-k*4),2.2,1.4,'charw')]
    return o
# ================= локации
def outdoor(n,m,fl,hi=170,top=160):
    s=Scene((n+m)*32+64,top+(n+m)*16+30,m*32+32,top);s.rn,s.rm=n,m;s.vhi=(n*T+60,m*T+60,hi);s.plane('z',0,lambda x,y,z:x>-9000,fl);return s
def row(s,n,m):
    for i,y in enumerate(np.arange(-.2,m+2,2.75)):s.add(house(38,50,66,44,'roofB' if i%2 else 'roofR',0),(-150,y*T,0),0,sc=1.)
    for i,x in enumerate(np.arange(.6,n+2,2.75)):s.add(house(38,50,66,44,'roofR' if i%2 else 'roofB',0),(x*T,-150,0),math.pi/2,sc=1.)
    for i,y in enumerate(np.arange(1.2,m+1,2.75)):s.add(house(38,50,66,40+i%3*6,'roofR' if i%2 else 'roofB'),(-26,y*T,0),0,sc=1.)
    for i,x in enumerate(np.arange(1.9,n+1,2.75)):s.add(house(38,50,66,42+(i*2)%3*5,'roofB' if i%2 else 'roofR'),(x*T,-26,0),math.pi/2,sc=1.)
def lamp(s,x,y):
    s.add(lantern_post(),(x*T,y*T,0),.6,sc=.8);s.flame((x*T+6,y*T+4,33),.4);s.light((x*T+8,y*T+6,36),(255,180,90),150,.9,False,.06)
def boardsc():
    n,m=14,12;s=outdoor(n,m,'cob');row(s,n,m);s.add(board(),(5*T,4*T,0),math.pi/4,sc=1.);s.light((5*T+40,4*T+40,48),(255,202,144),190,.72,False,.04);litter(s,5.2,4.2)
    for k in(1,-1):s.light((5*T+8-k*28,4*T+8+k*28,60),(255,180,90),90,.45,False,.06)
    for x,y,a in((10.2,2.2,math.pi/2),(2.2,8.6,0)):s.add(stall(),(x*T,y*T,0),a,sc=1.)
    for x,y in((3.2,2.2),(8.2,2.4),(2.2,6.4),(11.6,8.4),(7.2,10.2)):lamp(s,x,y)
    for x,y in((7,1.2),(12.6,1.3),(1.3,4.6),(1.2,10.8),(12.6,10.4)):stuff(s,x,y,x)
    s.add(wellp(),(9.4*T,6.2*T,0),.3,sc=.9);s.add(wagon(),(11.4*T,5.0*T,0),1.3,sc=.8)
    for x,y in((3.4,10.4),(10.2,10.6)):
        o,t=tree(70,8,int(x),6);s.add(o,(x*T,y*T,0),x,sc=.9)
        for k,q in enumerate(t):s.stampleaf(rz(x)@q*.9+V(x*T,y*T,5),(18,18,14),240,'leafA',int(x*10)+k)
    puddle(s,6.4,7.8,22,3);puddle(s,10.6,8.6,18,5);s.tufts(220,lambda x,y:(x<40)|(y<40)|(y>10*T),'grass',3,3);s.outdoor=(.3,.24,.2);s.bake((96,84,104),(.25,-1,.8),(170,112,74));return s,dict(bloom=.3,vig=0)
def crater(s,cx,cy,r):
    X,Y=cx*T,cy*T;d=lambda x,y:np.hypot(x-X,y-Y)+26*(fbm(x*.05,y*.05,17)-.5)
    s.plane('z',.06,lambda x,y,z:d(x,y)<r*2.1,'ash')
    s.plane('z',.1,lambda x,y,z:(np.abs(fbm(np.arctan2(y-Y,x-X)*3+20,np.hypot(x-X,y-Y)*.006,31)-.5)<.03)&(d(x,y)<r*2.9),'ash')
    s.plane('z',.16,lambda x,y,z:d(x,y)<r,'charf');s.plane('z',.2,lambda x,y,z:d(x,y)<r*.72,'void');s.plane('z',.22,lambda x,y,z:(d(x,y)<r*.8)&(np.abs(fbm(x*.04,y*.04,91)-.5)<.022),'lavaT')
    for k in range(26):
        a=k*.2417;q=r*(1.02+.1*math.sin(k*3.1));s.add(rubble(k+2,4,'stone',9),(X+q*math.cos(a),Y+q*math.sin(a),0),a,sc=.9)
    s.light((X,Y,20),(255,80,50),r*2.6,1.1,False,.1)
def square():
    n,m=22,18;s=outdoor(n,m,'cob');row(s,n,m);cx,cy=10,8.4;crater(s,cx,cy,78)
    N=20;R_=4.1
    for i in range(N):
        a,b=2*math.pi*(i+.08)/N,2*math.pi*(i+.92)/N;s.add(barrier(((cx+R_*math.cos(a))*T,(cy+R_*math.sin(a))*T),((cx+R_*math.cos(b))*T,(cy+R_*math.sin(b))*T)),(0,0,0),sc=1.)
    rs=np.random.RandomState(4)
    for i in range(20):
        a=i*.63+rs.uniform(-.2,.2);q=rs.uniform(2.35,3.7) if i<13 else rs.uniform(4.6,5.6);x,y=cx+q*math.cos(a),cy+q*math.sin(a);blood(s,x,y,20,i)
        s.add(lore._Lay(xf(cloth(),None)),(x*T,y*T,0),rs.uniform(0,6))
    for x,y in((2.2,3.0),(6,1.6),(14,1.6),(19,2.0),(1.8,9),(1.8,14.4),(20,8),(16,15),(7,15.6)):lamp(s,x,y)
    for x,y,a in((17.4,2.4,math.pi/2),(2.4,12,0),(2.4,6,0)):s.add(stall(),(x*T,y*T,0),a,sc=1.)
    for x,y in((3.6,1.3),(11.2,1.2),(20.6,1.3),(1.2,16),(19.6,16)):stuff(s,x,y,x)
    s.add(wagon(),(18.2*T,14.4*T,0),.2,sc=.8);s.add(horse(),(19.75*T,14.75*T,0),.2,sc=.8);s.add(wagon(),(16.0*T,16.6*T,0),.1,sc=.8);s.add(horse('dleather'),(17.55*T,16.8*T,0),.1,sc=.8)
    s.add(table(),(16.6*T,6.2*T,0),.3);s.add(xf(candles(4,2),None,(0,0,18)),(16.6*T,6.2*T,0));s.light((16.6*T,6.2*T,26),(255,180,90),90,.9,False,.1);s.add(paper(),(16.2*T,6.9*T,0))
    for x,y in((5.2,12.6),(14.6,11.6),(13.6,3.4)):s.add(banner('bannerR'),(x*T,y*T,0),.5,sc=.7)
    s.tufts(260,lambda x,y:(x<40)|(y<40)|(y>17*T),'grass',3,3);s.outdoor=(.3,.24,.2);s.bake((92,82,108),(.25,-1,.8),(150,100,72));return s,dict(bloom=.32,vig=0)
def village():
    n,m=22,18;s=outdoor(n,m,'ash');s.plane('z',.05,lambda x,y,z:(fbm(x*.012+3,y*.012,23)+.12*(np.hypot(x-11*T,y-9*T)>9*T)>.55),'grass');s.plane('z',.08,lambda x,y,z:np.abs(y-9.6*T-30*np.sin(x*.007))<30+16*fbm(x*.03,y*.03,3),'dirt')
    s.add(burnhouse(),(3*T,6*T,0),0,sc=1.);s.add(burnhouse(40,44,56),(12*T,2*T,0),math.pi/2,sc=1.)
    for i,(x,y,w,d) in enumerate(((6.6,13.4,56,44),(17,5.2,52,48),(15.4,14.4,48,50),(6.8,2.2,44,40),(1.8,15.2,40,40))):
        s.plane('z',.12,lambda a,b,z,x=x,y=y,w=w,d=d:(np.abs(a-x*T)<w)&(np.abs(b-y*T)<d),'charf')
        s.add(found(w,d,i+2),(x*T,y*T,0),0,sc=1.);s.add(rubble(i+9,12,'stone',20),((x-.4)*T,(y+.3)*T,0));s.add(charbeam(58),((x-.7)*T,(y-.6)*T,0),i,sc=1.);s.add(charbeam(46,-1),((x+.6)*T,(y-.7)*T,0),i*2,sc=1.)
        if i%2==0:s.flame((x*T+10,y*T+6,3),1.0);s.light((x*T+10,y*T+6,22),(255,120,50),170,1.,False,.14)
    s.add(wellp(True),(11*T,9*T,0),.3,sc=1.)
    for x,y,sd in((5,.2,2),(9,-.4,3),(17,-.2,5),(20.6,1,6),(8,17.4,8),(12,17.6,9),(19.5,17,10),(21.4,11,11),(.4,10.5,12),(.2,1.6,13)):
        o,_=tree(80,9,sd,6)
        for q in o:q.m=MI['charw'] if sd%3 else q.m
        s.add(o,(x*T,y*T,0),sd*1.3,sc=.9)
    for k,(x,y,z,h) in enumerate(((18.2,12.2,10,15),(19.0,11.8,7,9),(17.7,12.9,8,7),(18.9,12.9,6,6))):s.add([ell((0,0,h*.35),(z*1.3,z*1.1,h*.75),'mstone')],(x*T,y*T,0),k,sc=1.)
    for i,(x,y) in enumerate(((8.4,7),(13.6,11.6),(9.6,11.8),(16,9.2),(5.6,9.6))):s.add(lay(goblin) if i%2 else bones(i+3,8),(x*T,y*T,0),i*1.3);blood(s,x,y,20,i)
    for x,y in((14,7.4),(8,10.6),(5.4,3.8)):s.add(rubble(int(x),8,'mstone',12),(x*T,y*T,0));s.add(crate(),((x+.5)*T,y*T,0),.4)
    s.add(wagon(),(20*T,9.4*T,0),math.pi-.1,sc=.8)
    s.tufts(1600,lambda x,y:fbm(x*.02,y*.02,3)>.45,'grass',7,4);s.outdoor=(.16,.13,.16);s.bake((78,74,108),(.2,-1,.7),(120,78,70));return s,dict(bloom=.35,vig=0)
def house_in(op):
    s=mk(9,8,84,'charf','charw');archx(s,4*T,15,32,'sky' if op else 'plank')
    if not op:
        for z in(12,30):s.plane('x',1.1,lambda x,y,zz,z=z:(np.abs(y-4*T)<15)&(np.abs(zz-z)<2),'dsteel')
    s.add(table(),(4.4*T,1.6*T,0),.3);s.add(xf(candles(3,2),None,(0,0,18)),(4.4*T,1.6*T,0));s.light((4.4*T,1.6*T,28),(255,170,80),130,.9,False,.14)
    s.add(shelf(24),(6,1.4*T,0));s.add(shelf(24),(6,6.6*T,0));s.add([box((0,0,6),(11,20,6),'charw',.6),box((0,0,12.6),(10,19,1.4),'rag',.6)],(7.6*T,1.0*T,0));s.add(barrel(),(1.0*T,7.3*T,0));s.add(crate(),(8.3*T,6.9*T,0),.3);s.add(cauldron(),(2.2*T,.9*T,0),sc=.5)
    body(s,cultist,6.2,5.4,.8,5);s.add(bones(4,6),(3.0*T,6.4*T,0))
    for x,y,k in((8.2,3.4,3),(5.4,7.2,5),(1.2,5.4,8)):s.add(rubble(k,9,'stone',15),(x*T,y*T,0))
    for x,y,a in((6.4,.6,1),(.8,2.6,2),(8.6,5.2,4),(2.8,7.6,5)):s.add(charbeam(60),(x*T,y*T,0),a,sc=.9)
    winy(s,6.6*T,9,40,66,'glassP');s.light((6.6*T,34,50),(110,140,220),150,.8,False)
    if op:s.light((30,4*T,30),(255,180,110),160,1.,False)
    s.outdoor=(.05,.06,.1);s.bake((84,84,120));return s,dict(bloom=.4,vig=0)
# ================= кадры
def st_crater():
    s=ground('cob');x,y=W_(s,240,150);crater(s,x/T,y/T,62)
    for i,(px,py) in enumerate(((60,150),(110,215),(150,120),(340,122),(400,170),(370,225),(90,180),(250,240),(310,205),(430,215),(180,225),(440,130),(40,230))):
        x,y=W_(s,px,py);blood(s,x/T,y/T,26,i);s.add(lay([guard,clerk,goblin,cleric,scout,boy,guard][i%7]),(x,y,0),i*1.3,sc=1.)
    for px,py,f,d in((40,120,guard,'SE'),(450,118,guard,'SW'),(400,250,clerk,'NW'),(105,118,scout,'SE')):put(s,f,px,py,d,1.)
    s.bake((86,72,96),(.2,-1,.7),(170,90,60));return s,dict(bloom=.4,vig=.5,fog=sky(s,[(40,30,54),(84,50,70),(150,84,76),(214,140,92)]))
def sign(x,y,k=1.):
    """знак Чёрного Рога: два кольца и изогнутый рог"""
    def f(a,b,z):
        u,v=((a-x)-(b-y))*.7071/k,-((a-x)+(b-y))*.7071/k;r=np.hypot(u,v)
        h=(np.hypot(u+2,v-4)<60)&(np.hypot(u+30,v-18)>60)&(v>-40);h|=(np.abs(v+45)<4)&(np.abs(u-12)<30);h|=(np.abs(v+54)<3)&(np.abs(u-12)<22)
        return (np.abs(r-96)<4)|(np.abs(r-80)<2)|(h&(r<80))
    return f
def cult_mark(img,sc,cx,cy,wd):
    """метка культа (cult_mark.png, белый фон = прозрачный) лежит на земле под лучом, освещена огнём"""
    m=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cult_mark.png')).convert('RGB');ht=int(round(wd*m.height/m.width))
    a=np.array(m.resize((wd,ht),Image.BILINEAR)).astype(F32);al=np.clip((735-a.sum(2))/90,0,1)
    x0,y0=cx-wd//2,cy-ht//2;sub=img[y0:y0+ht,x0:x0+wd];gm=(sc.mat[y0:y0+ht,x0:x0+wd]==MI['cob'])
    Y,X=np.mgrid[0:ht,0:wd];d=np.hypot((X-wd/2)/(wd/2),(Y-ht/2)/(ht/2));k=(.95+.7*np.exp(-d*1.4))[...,None]
    col=np.clip(a*k+V(40,12,4)*np.exp(-d*2.2)[...,None],0,255);w=(al*gm)[...,None];img[y0:y0+ht,x0:x0+wd]=sub*(1-w)+col*w;return img
def rift(img,sc,cx,cy,rx,ry,seed=3):
    """мощный разлом в земле под основанием луча: рваный провал с магмой, раскалённый край, трещины во все стороны"""
    H_,W_n=img.shape[:2];Y,X=np.mgrid[0:H_,0:W_n].astype(F32);gm=np.isin(sc.mat,[MI[m] for m in('cob','ash','rust','e_red')]);rs=np.random.RandomState(seed)
    an=np.arctan2((Y-cy)/ry,(X-cx)/rx);re=1+.16*(vn(np.cos(an)*3+5,np.sin(an)*3+5,seed)-.5)*2+.05*np.sin(an*13)
    d=np.hypot((X-cx)/rx,(Y-cy)/ry)/re
    halo=np.exp(-np.clip(d-1,0,None)*2.2)*(d>.9);img=np.where(gm[...,None],img+V(120,40,14)*halo[...,None]*.55,img)
    cr=np.zeros((H_,W_n),bool);core=np.zeros((H_,W_n),bool)
    for i in range(13):   # трещины от края
        a0=i*2*np.pi/13+rs.uniform(-.2,.2);px,py=cx+rx*np.cos(a0)*.95,cy+ry*np.sin(a0)*.95;L=rs.uniform(45,120);n=int(L/4);ang=a0
        for j in range(n):
            ang+=rs.uniform(-.45,.45)*.6;nx,ny=px+4*np.cos(ang),py+2.2*np.sin(ang);t=1-j/n;wd=.6+2.0*t
            for q in np.linspace(0,1,5):
                qx,qy=px+(nx-px)*q,py+(ny-py)*q;m=(np.abs(X-qx)<wd+1.2)&(np.abs(Y-qy)<wd*.6+1.2);cr|=m;core|=(np.abs(X-qx)<wd*.55)&(np.abs(Y-qy)<wd*.35+.5)
            if j>3 and rs.rand()<.12:   # ответвление
                ba=ang+rs.choice([-1,1])*rs.uniform(.5,1.)
                bx,by_=px,py
                for k_ in range(int(n*.35)):
                    ba+=rs.uniform(-.3,.3);bx2,by2=bx+4*np.cos(ba),by_+2.2*np.sin(ba)
                    m=(np.abs(X-bx2)<1.6)&(np.abs(Y-by2)<1.2);cr|=m;core|=(np.abs(X-bx2)<.6)&(np.abs(Y-by2)<.5);bx,by_=bx2,by2
            px,py=nx,ny
    cr&=gm&(d>.98);core&=gm&(d>.98)
    img=np.where(cr[...,None],V(26,12,14),img);img=np.where(core[...,None],V(255,140,48),img);img=np.where((core&(vn(X*.3,Y*.3,seed+4)>.55))[...,None],V(255,228,150),img)
    gr=gm|(d<1.35);rim=(d>=.9)&(d<1.08)&gr;lit=rim&(Y<cy+ry*.2)
    img=np.where(rim[...,None],V(92,46,36),img);img=np.where((rim&(d<.98))[...,None],V(255,150,70),img);img=np.where((lit&(d>=1.0))[...,None],V(170,92,60),img)
    pit=(d<.9);t=np.clip(1-d/.9,0,1);n=fbm(X*.09,Y*.18,seed+9)
    lava=np.where((t>.55)[...,None],V(255,236,170),np.where((t>.28)[...,None],V(255,160,56),np.where((t>.1)[...,None],V(214,70,26),V(70,16,16))))
    crust=(n>.56)&(t<.75);lava=np.where(crust[...,None],np.where((n>.62)[...,None],V(30,12,14),V(96,30,22)),lava)
    img=np.where(pit[...,None],lava,img)
    for i in range(18):   # вывороченные плиты по краю
        a0=rs.uniform(0,2*np.pi);r=rs.uniform(.98,1.25);bx,by_=cx+rx*r*np.cos(a0),cy+ry*r*np.sin(a0);s_=rs.uniform(3,6.5)
        m=(np.abs(X-bx)+np.abs(Y-by_)*1.7<s_)&gr;top=m&(Y<by_-s_*.15)
        img=np.where(m[...,None],V(74,48,44),img);img=np.where(top[...,None],V(186,120,84),img)
    return img
mat('sealin','160a12 24101c 341626 451e32 56283e 6a3450',tex=lambda P,N:(.82+.36*(fbm(P[:,0]*.045,P[:,1]*.045,5)-.5)+.12*(vn(P[:,0]*.3,P[:,1]*.3,6)>.7),None))
mat('rust2','3a1a0c 6e3214 a24e1c cc6c26 ec8e36 ffb860',.2)   # ржавое железо печати, светлее обычной ржавчины
def _sd(u,v,a,b):
    ax,ay=a;bx,by=b;dx,dy=bx-ax,by-ay;t=np.clip(((u-ax)*dx+(v-ay)*dy)/(dx*dx+dy*dy),0,1);return np.hypot(u-ax-t*dx,v-ay-t*dy)
RR=101.   # радиус пояса злых рун; руны в своих координатах: x поперёк, y от центра наружу, высота 22
EVIL=[[((-4,-11),(-4,11)),((-4,6),(4,0)),((4,0),(-4,-6))],                       # Турисаз
      [((-5,-11),(-5,11)),((5,-11),(5,11)),((-5,4),(5,-4))],                       # Хагалаз
      [((0,-11),(0,11)),((-5,5),(5,-1))],                                           # Наутиз
      [((0,-11),(0,11)),((0,-3),(-6,-11)),((0,-3),(6,-11))]]                        # Ир
def seal(x,y):
    """печать культа по референсу: ржавый терновый венец из витой колючей проволоки с четырьмя шипами по сторонам,
    тонкое внутреннее кольцо, тёмно-бордовое поле и руна Эйваз в центре (ствол с крюками: вверху вправо, внизу влево).
    Возвращает маски слоёв: поле, ржавый металл, тлеющая сердцевина руны"""
    def uv(a,b):return ((a-x)-(b-y))*.7071,-((a-x)+(b-y))*.7071
    R1,R2=150.,128.
    rs=np.random.RandomState(7);NB=46;BA=rs.uniform(0,2*np.pi,NB);BT=rs.uniform(-1.1,1.1,NB);BL=rs.uniform(7,12,NB);BR=R1+rs.uniform(-6,6,NB)
    def parts(a,b):
        u,v=uv(a,b);r=np.hypot(u,v);th=np.arctan2(v,u)
        tw=5.2*np.sin(th*34)+1.5*np.sin(th*7+1)
        wire=(np.abs(r-R1-tw)<3.6)|(np.abs(r-R1+tw)<3.6)|(np.abs(r-R1-3*np.sin(th*11+2))<2.2)   # две витые жилы и третья поверх
        barb=np.zeros(r.shape,bool)
        for k in range(NB):   # колючки торчат во все стороны
            cx,cy=BR[k]*np.cos(BA[k]),BR[k]*np.sin(BA[k]);d=BA[k]+BT[k];l=BL[k]
            barb|=_sd(u,v,(cx-np.cos(d)*l,cy-np.sin(d)*l),(cx+np.cos(d)*l,cy+np.sin(d)*l))<2.1
        spike=np.zeros(r.shape,bool)
        for k in range(4):   # большие шипы наружу и внутрь по четырём сторонам
            d=k*np.pi/2;c,s_=np.cos(d),np.sin(d);al=u*c+v*s_;pe=-u*s_+v*c
            spike|=(al>R1-16)&(al<R1+34)&(np.abs(pe)<4.2*np.clip((R1+34-al)/30,0,1))
        inner=np.abs(r-R2)<3.2
        # руна Эйваз: ствол и два крюка
        rune=(np.abs(u)<8.5)&(np.abs(v)<70)
        rune|=_sd(u,v,(0,66),(30,44))<8.5;rune|=_sd(u,v,(0,-66),(-30,-44))<8.5
        core=(np.abs(u)<2.2)&(np.abs(v)<64)
        core|=_sd(u,v,(0,64),(27,45))<2.2;core|=_sd(u,v,(0,-64),(-27,-45))<2.2
        # пояс злых рун внутри круга: Турисаз (шип, хаос), Хагалаз (разрушение), Наутиз (нужда, страдание), Ир (смерть)
        ev=np.zeros(r.shape,bool);evc=np.zeros(r.shape,bool)
        for k in range(8):
            g=EVIL[k%4];ak=k*np.pi/4+np.pi/8;er=(np.cos(ak),np.sin(ak));et=(-np.sin(ak),np.cos(ak));cx,cy=RR*er[0],RR*er[1]
            lx=((u-cx)*et[0]+(v-cy)*et[1])/1.4;ly=((u-cx)*er[0]+(v-cy)*er[1])/1.4;near=(np.abs(lx)<16)&(np.abs(ly)<16)
            if not near.any():continue
            for p0,p1 in g:
                dd=_sd(lx,ly,p0,p1);ev|=near&(dd<2.2);evc|=near&(dd<.8)
        field=(r<R1-2)
        metal=wire|barb|spike|inner|rune|ev
        return field,metal,(core&(fbm(a*.08,b*.08,4)>.32))|(evc&(fbm(a*.1,b*.1,6)>.4))
    return parts
def st_incident():
    s=ground('cob');x,y=W_(s,240,168);tg=[];P=seal(x,y)
    s.plane('z',.12,lambda a,b,z:P(a,b)[0],'sealin');s.plane('z',.2,lambda a,b,z:P(a,b)[1],'rust2');s.plane('z',.26,lambda a,b,z:P(a,b)[2],'e_red');zp=s.px((x,y,0))[1]-s.px((x,y,100))[1];zp/=100;ds=(V(x,y,0)+V(0,0,(168-96)/zp))@F
    for px,py,f,dd in((70,160,barbarian,'SE'),(410,150,cleric,'SW'),(120,225,clerk,'NE'),(370,232,mage,'NW'),(60,235,guard,'NE'),(440,220,ranger,'NW'),(150,122,guard,'SE'),(340,116,clerk,'SW')):put(s,f,px,py,dd,1.,lh=(4,13,34),rh=(4,-13,34) if f not in(mage,ranger) else None);a,b=W_(s,px,py);tg.append((px,py-26,(V(a,b,0)+V(0,0,26/zp))@F))
    s.light((x,y,60),(255,90,50),340,1.7,True);base=sky(s,[(16,8,22),(40,14,30),(90,24,34),(150,44,40)],None,(34,16,28))
    def fog(sc,img,by,fr):
        img=base(sc,img,by,fr);img=rift(img.astype(F32),sc,240,170,80,27);Y,X=np.mgrid[0:sc.h,0:sc.w]
        for px,py,dt in tg:
            ax,ay=240,96;L=math.hypot(px-ax,py-ay);ux,uy=(px-ax)/L,(py-ay)/L;t=(X-ax)*ux+(Y-ay)*uy;q=np.abs((X-ax)*uy-(Y-ay)*ux);bd=ds+(dt-ds)*np.clip(t/L,0,1.6);g=(t>0)&(t<L+34-q*2)&(bd>sc.D+1)
            img=np.where((g&(q<3.2))[...,None],V(226,74,28),img);img=np.where((g&(q<1.3))[...,None],V(255,240,190),img)
        w=30+5*np.sin(Y*.11)+4*by+np.clip((Y-110)*.3,0,14);q=np.abs(X-240)
        for k,c in((1.,(150,30,26)),(.78,(226,74,28)),(.55,(247,150,42)),(.34,(255,214,96)),(.16,(255,248,214))):
            g=(q<w*k)&(Y<172-q*.25);img=np.where(g[...,None],img*.2+V(*c)*.8,img)
        return img
    s.bake((70,44,60));return s,dict(bloom=.6,vig=.45,fog=fog)
def st_sign():
    s=ground('cob');x,y=W_(s,240,150);P=seal(x,y)   # тот же знак культа с рунами, что и под герцогом
    s.plane('z',.06,lambda a,b,z:np.hypot(a-x,b-y)<150,'ash');s.plane('z',.12,lambda a,b,z:P(a,b)[0],'sealin');s.plane('z',.2,lambda a,b,z:P(a,b)[1],'rust2');s.plane('z',.26,lambda a,b,z:P(a,b)[2],'e_red')
    s.light((x,y,40),(255,60,40),300,1.4,False)
    for px,py in((90,130),(400,140),(60,220),(420,235)):
        a,b=W_(s,px,py);s.add(rubble(px,8,'stone',14),(a,b,0))
    s.bake((46,36,56));return s,dict(bloom=.7,vig=.6,fog=sky(s,[(10,6,16),(22,10,22),(44,14,26)],None,(20,12,22)))
def st_road():
    s=ground('cob');x,y=W_(s,240,180);ca,sa=math.cos(-.5),math.sin(-.5);na,nb=-sa,ca
    s.plane('z',.1,lambda a,b,z:np.abs(-(a-x)*sa+(b-y)*ca)<34,'dirt')
    for i,d in enumerate(np.arange(-560,600,128)):
        k=-150-12*(i%2);s.add(house(40,52,66,40+(i*5)%3*6,'roofR' if i%2 else 'roofB',1),(x+d*ca+k*na,y+d*sa+k*nb,0),-.5+math.pi/2,sc=1.)
    for i,d in enumerate((40,-72)):
        a,b=x+d*ca,y+d*sa;s.add(wagon(),(a,b,0),-.5,sc=.95);s.add(horse('fur' if i else 'dleather'),(a+58*ca,b+58*sa,0),-.5,sc=.95);s.light((a+20,b+20,40),(255,180,90),120,.7,False)
    for px,py,f in((330,222,fighter),(150,246,ranger),(255,240,rogue),(290,250,mage)):put(s,f,px,py,'NE',.75)
    for px,py in((110,150),(380,140)):a,b=W_(s,px,py);lamp(s,a/T,b/T)
    a,b=W_(s,40,236);s.add(stall(),(a,b,0),-.5+math.pi/2,sc=1.);a,b=W_(s,440,232);stuff(s,a/T,b/T,2);a,b=W_(s,470,180);s.add(wellp(),(a,b,0),.3,sc=.9)
    s.outdoor=(.3,.24,.2);s.bake((88,74,100),(.2,-1,.6),(240,140,70));return s,dict(bloom=.35,vig=.5,fog=sky(s,[(44,32,70),(112,54,84),(196,96,78),(246,176,102)],(370,58,(255,232,170))))
# ================= запуск
NEW=dict(cultist=(cultist,'melee'),cultmage=(cultmage,'cast'),gravano=(gravano,'none'),gravsit=(gravsit,'none'),dwarf=(dwarf,'gob'),dwarf2=(dwarf2,'none'),boy=(boy,'none'),clerk=(clerk,'none'),scout=(scout,'dual'))
SM.update(NEW)
HEADS3=dict(cultist=cultist,cultmage=cultmage,gravano=gravano,dwarf=dwarf,boy=boy,guard=guard,arion=arion,clerk=clerk)
def portrait3(a):   # портреты теперь пиксельные по пояс: см. portraits.py
    import portraits;return portraits.portrait(a[0])
def portrait3_old(a):
    k,D=a;f=HEADS3[k];o=sprite(f(pose()),240,240,120,200,2.2,3,YAW['SE']);ys,xs=np.where(o[...,3]>0);x=int(np.median(xs[ys<ys.min()+30]))+4;y0=max(ys.min()-4,0)
    c=Image.fromarray(o).crop((x-37,y0,x+37,y0+74));b=Image.new('RGBA',c.size,(24,19,34,255));b.paste(c,(0,0),c);b.save(os.path.join(D,'p_'+k+'.png'))
if __name__=='__main__':
    from multiprocessing import Pool
    from export import sheet
    G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets');only=sys.argv[1:];ok=lambda n:not only or n in only
    ROOMS=[('square',square,(),G),('village',village,(),G),('board',boardsc,(),G),('house',house_in,(False,),G),('house_open',house_in,(True,),G)]
    ST=[(n,f,G) for n,f in(('st_crater',st_crater),('st_incident',st_incident),('st_sign',st_sign),('st_road',st_road)) if ok(n)]
    with Pool(12) as p:
        a=p.map_async(save,[r for r in ROOMS if ok(r[0])],1);b=p.map_async(save_still,ST,1)
        c=p.map_async(sh,[(k,G) for k in NEW if ok(k) or 'chars' in only],1);d=p.map_async(portrait3,[(k,G) for k in HEADS3 if ok(k) or 'chars' in only],1)
        e=p.map_async(sheet,[(k,f,t) for k,(f,t) in NEW.items() if ok(k) or 'chars' in only],1)
        b.get();c.get();d.get();e.get();J=dict(a.get())
    st=dict(board=(10.5,9),square=(20.2,11.6),village=(18.4,9.4),house=(1.5,4),house_open=(1.5,4))
    for n in J:   # закрыть недостижимые карманы
        f=os.path.join(G,n+'_walk.png');w=np.array(Image.open(f))>127;r=np.zeros_like(w);q=np.argwhere(w);k=q[np.abs(q-[int(st[n][1]*T/3),int(st[n][0]*T/3)]).sum(1).argmin()];r[tuple(k)]=1
        while 1:
            g=r.copy();g[1:]|=r[:-1];g[:-1]|=r[1:];g[:,1:]|=r[:,:-1];g[:,:-1]|=r[:,1:];g&=w
            if (g==r).all():break
            r=g
        Image.fromarray((r*255).astype(np.uint8)).save(f)
    fn=os.path.join(G,'rooms.json');o=json.load(open(fn));o.update(J);json.dump(o,open(fn,'w'));print('ok',list(J))
