# -*- coding: utf-8 -*-
from chars import *
T=TILE
# ---------- фактуры окружения
def brickt(P,N,H=9.,W=19.):
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0]);z=P[:,2]+200
    r=np.floor(z/H);uo=u+(r%2)*W/2+h2(r,0,3)*5+900;c=np.floor(uo/W);fu=uo%W;fz=z%H;q=h2(c,r,1)
    m=.72+.42*q+.18*(vn(u*.6,z*.6,4)-.5);m=np.where(fz>H-1.9,m*1.28,m);m=np.where(fz<2.5,m*.78,m)
    m=np.where((q<.06),m*.45,m);m=np.where((fu<1.5)|(fz<1.1),.28,m)
    o=np.where((fbm(u*.045+7,P[:,2]*.06,9)>.56+P[:,2]*.0022)&(vn(u*.8,z*.8,2)>.3)&(P[:,2]<70),MI['moss'],-1)
    top=N[:,2]>.6
    if top.any():
        a,_=flagt(P,N);m=np.where(top,a*1.15,m);o=np.where(top,-1,o)
    return m,o
def flagt(P,N,S=None):
    S=S or T/2;x=P[:,0]+5000*S/10;y=P[:,1]+5000*S/10
    r=np.floor(y/S);xo=x+(r%2)*S*.5;L=S*1.0;c=np.floor(xo/L);fx=xo%L;fy=y%S;q=h2(c,r,2)
    m=.8+.3*q+.22*(fbm(x*.16,y*.16,6)-.5);m=np.where((fx<3)|(fy<3),m*1.2,m);m=np.where((fx>L-3)|(fy>S-3),m*.8,m)
    m=np.where((fx<1.1)|(fy<1.1),.3,m)
    k=np.abs(fbm(x*.07,y*.07,21)-.5)<.009;m=np.where(k&(q>.35),.35,m)      # трещины
    g=fbm(x*.03,y*.03,13);o=np.where((g>.58)&(vn(x*.45,y*.45,3)>.42),MI['moss'],-1)
    side=N[:,2]<.5
    if side.any():
        u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0]);b=.6+.25*vn(u*.2,P[:,2]*.3,7);b=np.where((P[:,2]%8)<1,.3,b);m=np.where(side,b,m);o=np.where(side,-1,o)
    return m,o
def stonet(P,N):
    u=P[:,0]*.35+P[:,1]*.25;m=.86+.35*(fbm(u+3,P[:,2]*.22+P[:,1]*.2,31)-.5)*1.6
    m=np.where(np.abs(fbm(u*.8,P[:,2]*.12,33)-.5)<.012,.5,m)
    return m,np.where((fbm(P[:,0]*.09+2,P[:,1]*.09+P[:,2]*.05,35)>.62)&(N[:,2]>-.1),MI['moss'],-1)
def grasst(P,N):
    x,y=P[:,0],P[:,1];g=fbm(x*.022,y*.022,41);f=vn(x*.35+y*.12,y*.35,42)
    m=.5+.55*g+.35*(f>.62)-.16*(f<.25)
    d=fbm(x*.016+30,y*.016,47);o=np.where((d>.67)&(f<.7),MI['dirt'],-1)
    return m,o
def dirtt(P,N): return .7+.5*(fbm(P[:,0]*.1,P[:,1]*.1,51)-.3)+.2*(vn(P[:,0]*.5,P[:,1]*.5,52)>.8),None
def barkt(P,N):
    a=np.arctan2(N[:,1],N[:,0])*5;s=fbm(a+P[:,0]*.1-P[:,1]*.1+np.sin(P[:,2]*.06)*.7,P[:,2]*.05,61)
    m=.55+1.*s;m=np.where(np.abs(s-.5)<.035,.38,m)
    return m,np.where((fbm(P[:,0]*.06,P[:,2]*.05+P[:,1]*.06,66)>.63)&(N[:,2]>-.2),MI['moss'],-1)
def plankt(P,N):
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0]);f=(u+500)%6
    m=.8+.3*h2(np.floor((u+500)/6),0,5)+.25*(vn(u*.8,P[:,2]*.08,6)-.5);return np.where(f<1.2,.35,m),None
def bookt(P,N):
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0])+400;z=P[:,2]%14;c=np.floor(u/4);r=np.floor(P[:,2]/14);q=h2(c,r,8);ht=8+4*h2(c,r,9)
    pal=[MI[k] for k in('red','blue','green','leather','purple','gold')];o=np.array(pal)[(q*6).astype(int).clip(0,5)]
    o=np.where(z>ht,MI['void'],o);o=np.where((z<1.8),MI['wood'],o);m=np.where((u%4)<1,.5,.95);m=np.where(np.abs(z-ht+2)<.7,1.3,m)
    return m,o
def bant(P,N):
    y=np.abs(P[:,1]);z=P[:,2];c=((y<1.4)&(z>18)&(z<48))|((np.abs(z-38)<1.6)&(y<6))|((np.abs(np.hypot(y,z-38)-6)<1)&(z>30));c|=(y>8.2)|(z>56)
    return .85+.25*np.sin(P[:,1]*.7+z*.05),np.where(c,MI['gold'],-1)
def stain(P,N):
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0]);z=P[:,2];a=(u+z*.9)%12;b=(u-z*.9)%12;l=(np.abs(a-6)<1.1)|(np.abs(b-6)<1.1)
    return np.where(l,.35,.8+.35*h2(np.floor((u+z)/12),np.floor((u-z)/12))),None
mat('moss','0d1412 182419 2a3c22 43592c 647a39 8e9c50')
mat('floor','0c0c15 191a27 2b2d3a 42444e 5f6064 85827c',tex=flagt)
mat('wfloor','100b10 211720 392831 573c3d 7a584b a07f61',tex=flagt)
mat('brick','0b0c16 181b29 2a303f 424b57 606c70 89938c',tex=brickt)
mat('wbrick','0f0a10 221620 41272a 693f31 98613d c48f58',tex=brickt)
mat('stone','0c0d16 1b1d2a 31343f 4e5057 72726f a09a8b',tex=stonet)
mat('mstone','13101a 2a2532 4a424a 70655f 998a76 c4b491',tex=stonet)
mat('grass','08120f 10211a 1b3621 2f5227 527531 8a9c3f',tex=grasst)
mat('dirt','0f0c10 1d181d 322a26 4b3e31 6b5a42 93805a',tex=dirtt)
mat('bark','0c080d 1c1115 331f1d 502f25 744630 a06a43',tex=barkt)
mat('plank','130b0d 271617 43291f 653e29 8a5b38 b0804f',tex=plankt)
mat('books','130b0d 271617 43291f 653e29 8a5b38 b0804f',tex=bookt)
mat('bannerR','16060f 320b18 5a121f 8a2026 b23a34 d8694e',tex=bant)
mat('leaf','07120f 0e211a 18391f 2c5a27 558432 9db447')
mat('leafA','140c10 33161a 5e2a1c 8f4a20 c47a2c ebb549')
mat('glassG','0f4a3c 1c7a5c 3fb083 86e0a4 c8f7c0 f4ffe0',emit=1,tex=stain)
mat('glassP','2a1a5c 4a2c96 7a4ac8 a878e8 d8b0fa f6e6ff',emit=1,tex=stain)
def lavat(P,N):
    n=fbm(P[:,0]*.07,P[:,1]*.07,91);c=np.abs(n-.5);return np.where(c<.03,1.1,np.where(c<.07,.72,.5)),np.where(c>.13,MI['dleather'],-1)
mat('lava','5c0f12 a3201a e24a1c f78a2a ffc94a fff2a0',emit=1)
mat('lavaT','5c0f12 a3201a e24a1c f78a2a ffc94a fff2a0',emit=1,tex=lavat)
mat('sky','241a35 4a2b48 83434d c0684a e89a55 f8cf7e',emit=1)
def watt(P,N):
    r=np.sin(P[:,1]*.16+3*vn(P[:,0]*.15,P[:,1]*.03,3)+P[:,0]*.5);return np.where((r>.86)&(vn(P[:,1]*.1,P[:,0]*.2,8)>.45),1.7,np.where(r<-.7,.6,.8)),None
mat('water','07121c 0b1c2b 112f40 1c4a5c 3a7480 9cd0c0',0,tex=watt)
# ---------- предметы
def pillar(h=96,m='stone',broken=False):
    o=[box((0,0,4),(13,13,4),m,1),box((0,0,10),(10.5,10.5,3),m,1),cone((0,0,12),(0,0,h-10),8.5,7.8,m)]
    if broken:return o[:2]+[sub(cone((0,0,12),(0,0,h),8.5,8,m),box((6,4,h),(18,18,h*.28),m,0,basis((.5,.3,1))))]
    return o+[box((0,0,h-8),(10,10,3),m,1),box((0,0,h-2.5),(12.5,12.5,3.5),m,1)]
def barrel(): return [ell((0,0,11),(8.6,8.6,17),'plank') if 0 else inter(ell((0,0,11),(9.2,9.2,19),'plank'),box((0,0,11),(12,12,11),'plank')),tor((0,0,5),8.8,.9,'rust'),tor((0,0,17),8.8,.9,'rust'),cone((0,0,21),(0,0,22.2),6.6,6.6,'dleather')]
def crate(): return [box((0,0,10),(10,10,10),'plank',.5)]+[box((sx*9.4,sy*9.4,10),(1.6,1.6,10.6),'wood',.3) for sx in(1,-1) for sy in(1,-1)]+[box((0,s*9.6,19.4),(10.6,1.6,1.4),'wood',.3) for s in(1,-1)]+[box((s*9.6,0,19.4),(1.6,10.6,1.4),'wood',.3) for s in(1,-1)]
def chest(op=True):
    o=[sub(box((0,0,7),(8,11,7),'wood',.6),box((0,0,13),(6.4,9.4,4),'wood'))]+[box((0,y,7),(8.6,1.2,7.2),'rust',.3) for y in(-8,0,8)]+[box((8.6,0,10),(.8,2,2.4),'gold',.3)]
    lid=[inter(cone((0,-11,0),(0,11,0),8,8,'wood'),box((0,0,5),(9,12,5),'wood'))]+[inter(cone((0,y-1.1,0),(0,y+1.1,0),8.7,8.7,'rust'),box((0,0,5),(9.6,12,5.2),'rust')) for y in(-8,0,8)]
    M=ry(-1.25 if op else 0);o+=xf(lid,M,V(-8,0,14)-M@V(-8,0,0))
    if op:
        rs=np.random.RandomState(3);o+=[ell((rs.uniform(-5,5),rs.uniform(-8,8),11.5+rs.uniform(0,2.4)),1.9,'gold') for _ in range(22)]+[ell((1,3,14),2,'e_grn'),ell((-2,-4,14),1.8,'e_red')]
    return o
def brazier(): return [cone((0,0,18),(0,0,25),5,9.5,'dsteel'),tor((0,0,25),9,1.2,'rust'),ell((0,0,25),(7.5,7.5,2),'lava')]+[cap((8*math.cos(a),8*math.sin(a),0),(4*math.cos(a),4*math.sin(a),20),1.1,1.1,'dsteel') for a in(0.3,2.4,4.5)]
def candles(n=5,s=1):
    rs=np.random.RandomState(s);o=[]
    for i in range(n):
        x,y,h=rs.uniform(-7,7),rs.uniform(-7,7),rs.uniform(4,11);o+=[cone((x,y,0),(x,y,h),1.9,1.6,'white'),ell((x,y,.6),(2.8,2.8,.9),'white'),ell((x,y,h+1.8),(.95,.95,1.9),'e_yel')]
    return o
def grave(k=0):
    if k==0:return [box((0,0,10),(2.4,8,10),'stone',.6),cone((-2.4,0,20),(2.4,0,20),8,8,'stone'),box((2.6,0,19),(.5,.9,5),'void'),box((2.6,0,20.5),(.5,3,.9),'void'),box((0,0,1.4),(4.4,10,1.4),'stone',.5)]
    return [box((0,0,13),(2,2.2,15),'stone',.5),box((0,0,19),(2,8,2.2),'stone',.5),box((0,0,1.6),(5,7,1.6),'stone',.5)]
def sarco():
    return [box((0,0,3),(17,30,3),'stone',.8),box((0,0,11),(14,27,7),'stone',.6),box((2,-2,20),(15.5,29,2.6),'mstone',.6,rz(.12))]+xf([cap((0,-18,24),(0,10,24),3.6,3,'mstone'),ell((0,17,24.5),4,'mstone'),cap((0,-12,27),(0,14,27),.9,.9,'steel'),cap((-4,8,27),(4,8,27),.9,.9,'steel')],rz(.12),(2,-2,-.6))
def bones(s=1,n=7):
    rs=np.random.RandomState(s);o=[ell((rs.uniform(-5,5),rs.uniform(-5,5),3.6),(4,3.8,3.8),'bone')];c=o[0].c;o+=[ell(c+V(3.2,k,.3),1.15,'dark') for k in(-1.5,1.5)]
    for _ in range(n):
        x,y,a=rs.uniform(-11,11),rs.uniform(-11,11),rs.uniform(0,3.1);d=V(math.cos(a),math.sin(a),0)*5;p=V(x,y,1.2);o+=[cap(p-d,p+d,.8,.8,'bone'),ell(p-d,1.4,'bone'),ell(p+d,1.4,'bone')]
    return o
def rubble(s=1,n=7,m='stone',r=12):
    rs=np.random.RandomState(s);o=[]
    for _ in range(n):
        h=rs.uniform(2,5);o.append(box((rs.uniform(-r,r),rs.uniform(-r,r),h*.6),(h*1.2,h,h*.8),m,.8,rz(rs.uniform(0,3))@rx(rs.uniform(-.4,.4))))
    return o
def cauldron(): return [sub(ell((0,0,13),(13,13,11),'dsteel'),box((0,0,24),(16,16,5),'dsteel')),tor((0,0,19),11.2,1.6,'dsteel'),ell((0,0,17.5),(10.5,10.5,2),'e_grn')]+[cap((9*math.cos(a),9*math.sin(a),4),(11*math.cos(a),11*math.sin(a),0),1.4,1.2,'dsteel') for a in(0,2.1,4.2)]+[ell((3*k,2*k-3,19+k%2),1.4,'e_grn') for k in(-2,0,2)]
def shelf(w=20): return [box((0,0,24),(5,w,24),'books'),box((0,0,48.5),(6.4,w+1.6,1.6),'wood',.3),box((0,w,24),(6,1.4,25),'wood',.3),box((0,-w,24),(6,1.4,25),'wood',.3)]
def banner(m='bannerR'):
    f=lambda p:np.maximum(np.maximum(np.abs(p[:,0]-np.sin(p[:,1]*.5)*.8)-.8,np.abs(p[:,1])-9.6),np.maximum(np.abs(p[:,1])*-.9+9+0*p[:,0]-p[:,2]+0,p[:,2]-60))*.7
    return [Pr(f,m,(0,0,32),34),cap((0,-12,60),(0,12,60),1.4,1.4,'wood'),ell((0,12,60),2.2,'gold'),ell((0,-12,60),2.2,'gold')]
def throne(): return [box((0,0,9),(13,14,9),'stone',.8),box((-11,0,32),(3.4,15,32),'stone',.8),box((2,0,18.6),(10,9,1.4),'dred',.6)]+[box((1,s*13,20),(10,3,6),'stone',.8) for s in(1,-1)]+[cone((-11,s*12,60),(-11,s*13,78),4,.6,'stone') for s in(1,-1)]+[cone((-11,0,62),(-11,0,84),4,.6,'stone'),ell((-7.5,0,52),(2.6,5,5.4),'bone'),ell((-5,2.2,53),1.5,'e_red'),ell((-5,-2.2,53),1.5,'e_red')]
def stairs(n=6,w=34,sx=13,sz=9,m='wbrick'):
    return [box((-(i+.5)*sx,0,(i+1)*sz/2),(sx/2+.1,w,(i+1)*sz/2),m,.4) for i in range(n)]
def cage(): return [cone((0,0,0),(0,0,2),9,9,'dsteel'),cone((0,0,32),(0,0,38),9.5,2,'dsteel'),cap((0,0,38),(0,0,80),.7,.7,'dsteel')]+[cap((8.4*math.cos(a),8.4*math.sin(a),1),(8.4*math.cos(a),8.4*math.sin(a),33),.8,.8,'rust') for a in np.arange(8)*math.pi/4]
def mush(s=1,m='e_grn'):
    rs=np.random.RandomState(s);o=[]
    for _ in range(4):
        x,y,h=rs.uniform(-7,7),rs.uniform(-7,7),rs.uniform(3,8);o+=[cap((x,y,0),(x,y,h),1.1,.9,'white'),ell((x,y,h+.5),(3.2,3.2,1.9),'red'),ell((x+1.4,y+1.4,h+1.8),.8,'white')]
    return o
def lantern_post(): return [box((0,0,2),(5,5,2),'stone',.5),cap((0,0,2),(0,0,50),1.5,1.2,'dsteel'),cap((0,0,48),(9,0,50),1.1,1,'dsteel'),cap((9,0,50),(9,0,46),.5,.5,'dsteel'),cone((9,0,37),(9,0,44),3.2,3.6,'e_yel'),cone((9,0,44),(9,0,48),4.6,1,'dsteel'),cone((9,0,35),(9,0,37),2.4,3.6,'dsteel')]+[cap((9+3.4*a,3.4*b,37),(9+3.4*a,3.4*b,44),.6,.6,'dsteel') for a in(1,-1) for b in(1,-1)]
def torch_w(): return [cap((0,0,0),(6,0,6),1.6,1.2,'dsteel'),cap((6,0,2),(7,0,12),1.5,2.2,'wood'),ell((7,0,13),(2.4,2.4,2),'lava')]
def tree(h=120,r=15,s=1,roots=6):
    rs=np.random.RandomState(s);p=V(0,0,-4);o=[];R0=r;pts=[p]
    for i in range(5):
        q=p+V(rs.uniform(-5,5),rs.uniform(-5,5),h/5);R1=R0*.86;o.append(cap(p,q,R0*1.06,R1,'bark'));p,R0=q,R1;pts.append(q)
    for k in range(roots):
        a=k*6.28/roots+rs.uniform(-.3,.3);d=V(math.cos(a),math.sin(a),0);L=rs.uniform(1.9,3.1)*r;e=V(*(d*L));t=V(-d[1],d[0],0)*rs.uniform(-9,9)
        o+=[cap(V(0,0,r*.95),d*L*.5+t*.3+V(0,0,r*.28),r*.6,r*.33,'bark'),cap(d*L*.5+t*.3+V(0,0,r*.28),e+t+V(0,0,-1),r*.33,r*.13,'bark')]
    tips=[p]
    for k in range(5):
        a=k*1.26+rs.uniform(-.3,.3);b=pts[3 if k%2 else 4];e=b+V(math.cos(a)*r*2.3,math.sin(a)*r*2.3,rs.uniform(12,28));o.append(cap(b,e,r*.42,r*.16,'bark'));tips.append(e)
    return o,tips
def wallseg(L,H,th=7,m='stone',seed=0,broken=True):
    """обломанная стена вдоль y"""
    def f(p):
        top=H-(fbm(np.floor(p[:,1]/9)*.37+seed,0*p[:,1],77)*H*.75-4 if broken else 0)
        return np.maximum(np.maximum(np.abs(p[:,0])-th,np.abs(p[:,1])-L/2),np.maximum(-p[:,2],p[:,2]-top))*.5
    return [Pr(f,m,(0,0,H/2),math.hypot(L/2,H/2)+th)]
def archgate(W=26,H=88,th=8,m='brick',iron=True,full=62):
    body=box((0,0,H/2),(th,full,H/2),m,.4);hole=box((0,0,18),(20,W,40),m)
    def f(p):
        d=body.f(p);q=np.maximum(np.abs(p[:,1])-W,p[:,2]-44);r=np.hypot(p[:,1],p[:,2]-44)-W
        return np.maximum(d,-np.minimum(q,r))
    o=[Pr(f,m,body.c,body.r)]
    for a in np.linspace(0,math.pi,11):o.append(box((th,(W+4)*math.cos(a),44+(W+4)*math.sin(a)),(2.4,3.2,4.4),'mstone',.6,rx(-(a-math.pi/2)) if 0 else rx(a-math.pi/2)))
    for s in(1,-1):
        for k in range(5):o.append(box((th,s*(W+4),4+k*9),(2.2,4.2,4.1),'mstone',.6))
    if iron:o+=[cap((0,y,16),(0,y,68),1.1,1.1,'rust') for y in range(-21,24,7)]+[cap((0,-W,z),(0,W,z),1.1,1.1,'rust') for z in(22,38,54)]+[cap((0,y,16),(0,y,10),1.1,.2,'rust') for y in range(-21,24,7)]
    return o
def skel_sit():
    p=pose();o=skel(p)[8:]
    o=[q for q in skel(p,True,False)[8:]];o=xf(o,ry(-.5),(0,0,-10))
    for s in(1,-1):o+=[cap((4,s*4,5),(15,s*6,10 if s>0 else 3),1.5,1.2,'bone'),ell((15,s*6,10 if s>0 else 3),2,'bone'),cap((15,s*6,10 if s>0 else 3),(26,s*7,2),1.2,1,'bone'),cap((26,s*7,2),(29,s*8,3.5),1.5,1.2,'bone')]
    return o
def dead_knight():
    o=fighter(pose(rh=(1,-11,24),rw=(0,-.4,-1),lh=(1,11,22)))
    o=o[:-5] if 0 else [q for q in o if MATS[q.m]['name'] not in('dred',)]
    for q in o:
        if MATS[q.m]['name'] in('steel','bsteel'):q.m=MI['dsteel']
    return xf(o,ry(-math.pi/2),(24,0,9))
# ============ СЦЕНА
class Scene:
    def __init__(s,w,h,ox,oy):
        s.w,s.h,s.ox,s.oy=w,h,ox,oy;z=lambda *k:np.zeros((h,w)+k,F32)
        s.D=z()-1e5;s.mat=np.zeros((h,w),int)+MI['void'];s.N=z(3);s.N[...,2]=1;s.P=z(3)-9999;s.m=z()+1;s.line=np.zeros((h,w),bool);s.occ=[];s.lights=[];s.fl=[];s.over=z(3);s.pts=[];s.sil=np.zeros((h,w),bool)
        ys,xs=np.mgrid[0:h,0:w].astype(F32);s.A=xs+.5-ox;s.B=-(ys+.5-oy)
    def px(s,P): a,b,_=proj(P);return int(round(a+s.ox)),int(round(b+s.oy))
    def plane(s,ax,val,cond,m,flip=False):
        n='xyz'.index(ax);t=(val-s.A*R[n]-s.B*U[n])/F[n];P=s.A[...,None]*R+s.B[...,None]*U+t[...,None]*F
        g=cond(P[...,0],P[...,1],P[...,2])&(t>s.D);N=np.zeros(3,F32);N[n]=1
        G=dict(mask=g,mat=np.full(g.shape,MI[m]),P=P.astype(F32),N=np.broadcast_to(N,P.shape).copy(),D=t);texture(G)
        for k in('D','mat','N','P','m'):getattr(s,k)[g]=G[k][g]
        s.sil[g]=False;return s
    def add(s,prims,pos=(0,0,0),yaw=0.,tilt=0.,ol=True,shadow=True,ss=2,sc=1.):
        pos=V(*pos);M=rz(yaw)@ry(tilt);pr=xf(prims,M,(0,0,0),sc)
        x=[[p.c@R-p.r,p.c@R+p.r] for p in pr];y=[[-(p.c@U)-p.r,-(p.c@U)+p.r] for p in pr]
        X,Y=s.px(pos);x0=max(int(min(a for a,_ in x))-3,-X);x1=min(int(max(b for _,b in x))+4,s.w-X);y0=max(int(min(a for a,_ in y))-3,-Y);y1=min(int(max(b for _,b in y))+4,s.h-Y)
        if x1<=x0 or y1<=y0:return s
        G=trace(pr,x0,y0,x1-x0,y1-y0,ss)
        if G is None:return s
        W,WN=G['P'],G['N'];G['P']=(W@M)/sc;G['N']=WN@M;texture(G);G['N']=WN;e,mt=edges(G)
        sl=(slice(Y+y0,Y+y1),slice(X+x0,X+x1));D=G['D']+pos@F;g=G['mask']&(D>s.D[sl])
        if ol:
            a=G['mask'];o=np.zeros_like(a);dn=np.full(D.shape,-1e6,F32);DD=np.where(a,D,-1e6)
            for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
                q=np.roll(a,(dy,dx),(0,1));o|=q;dn=np.maximum(dn,np.roll(DD,(dy,dx),(0,1)))
            o&=~a&(dn>s.D[sl]+.5);o[0]=o[-1]=False;o[:,0]=o[:,-1]=False;e[0]=e[-1]=False;e[:,0]=e[:,-1]=False;s.sil[sl]|=o
        s.sil[sl]&=~g
        for k,v in(('D',D),('mat',G['mat']),('N',WN),('P',W+pos),('m',G['m'])):getattr(s,k)[sl][g]=v[g]
        s.line[sl]=np.where(g,e,s.line[sl]);s.m[sl][g&mt]*=.85
        if shadow:s.occ.append((pr,pos))
        return s
    def stampleaf(s,c,r,n,m,seed=0,jit=.5,size=1):
        """облако листьев на поверхности эллипсоида"""
        rs=np.random.RandomState(seed);c=V(*c);r=V(*((r,)*3 if np.isscalar(r) else r))
        q=rs.normal(size=(n,3));q/=ln(q)[:,None];rad=rs.uniform(.82,1.08,n);P=c+q*r*rad[:,None]
        Ns=q*.8+rs.normal(size=(n,3))*jit*.5;Ns/=ln(Ns)[:,None]
        o=np.argsort(P@F);sh=[[(0,0),(1,0),(0,1)],[(0,0),(1,0),(2,0),(1,1)],[(0,0),(1,-1),(1,0),(2,-1)],[(0,0),(-1,0),(0,1),(1,1)],[(0,0),(1,0),(-1,0),(0,-1),(0,1)]]
        for i in o:
            x,y=s.px(P[i]);d=P[i]@F
            for dx,dy in sh[rs.randint(5)]:
                X,Y=x+dx,y+dy
                if 0<=X<s.w and 0<=Y<s.h and d>s.D[Y,X]:
                    s.D[Y,X]=d;s.mat[Y,X]=MI[m];s.N[Y,X]=Ns[i];s.P[Y,X]=P[i];s.m[Y,X]=.72+.5*rad[i]-.3+(.25 if dy<=0 else -.08);s.line[Y,X]=False;s.sil[Y,X]=False
        s.occ.append(([ell((0,0,0),r*.8,m)],c));return s
    def tufts(s,n,cond,m='grass',seed=0,hmax=5):
        rs=np.random.RandomState(seed);ys,xs=rs.randint(4,s.h,n*3),rs.randint(0,s.w,n*3);k=0
        for y,x in sorted(zip(ys,xs)):
            P=s.P[y,x]
            if s.mat[y,x] not in(MI['grass'],MI['dirt'],MI['moss'],MI['floor']) or abs(P[2])>.6 or not cond(P[0],P[1]):continue
            k+=1
            if k>n:break
            for b in range(rs.randint(1,4)):
                H=rs.randint(2,hmax+1);bx=x+b*1-1;ln_=rs.choice([-1,0,1])
                for j in range(H):
                    X=bx+(ln_ if j>H*.6 else 0);Y=y-j
                    if 0<=X<s.w and 0<=Y<s.h and s.D[Y,X]<=P@F+j*.6+3:
                        s.mat[Y,X]=MI[m];s.N[Y,X]=(.3,.3,.9);s.m[Y,X]=.5+.75*j/H;s.P[Y,X]=P+V(0,0,j);s.D[Y,X]=P@F+j*.5;s.sil[Y,X]=False;s.line[Y,X]=False
        return s
    def light(s,pos,col,rad,k=1.,shadow=True,fl=0.): s.lights.append((V(*pos),V(*col)/255,rad,k,shadow,fl));return s
    def flame(s,P,size=1.,cols=None): s.fl.append((V(*P),size,cols or [(120,22,20),(226,74,28),(247,150,42),(255,214,96),(255,248,200)]));return s
    def spark(s,P,c): s.pts.append((V(*P),c));return s
    def voxels(s,lo=(-120,-120,-4),hi=(480,480,170),res=3.):
        lo=V(*lo);n=((V(*hi)-lo)/res).astype(int);g=np.zeros(tuple(n),bool)
        for pr,pos in s.occ:
            a=np.min([p.c-p.r for p in pr],0)+pos;b=np.max([p.c+p.r for p in pr],0)+pos
            i0=np.maximum(((a-lo)/res).astype(int),0);i1=np.minimum(((b-lo)/res).astype(int)+2,n)
            if (i1<=i0).any():continue
            ax=[lo[k]+(np.arange(i0[k],i1[k])+.5)*res for k in range(3)];Q=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3).astype(F32)-pos
            g[i0[0]:i1[0],i0[1]:i1[1],i0[2]:i1[2]]|=(evalall(pr,Q)<.6).reshape(i1-i0)
        s.vg,s.vlo,s.vr=g,lo,res
    def vis(s,P,N,L,maxd,skip=12,step=3.2):
        Q=P+N*5+KEY*.0;d=L-Q;L_=ln(d);d=d/L_[:,None];v=np.ones(len(P),F32);n=int(min(maxd,L_.max())/step)
        for i in range(1,n):
            t=i*step;k=t<L_-skip
            if not k.any():break
            idx=((Q[k]+d[k]*t-s.vlo)/s.vr).astype(int);ok=((idx>=0)&(idx<np.array(s.vg.shape))).all(1);h=np.zeros(len(idx),bool);h[ok]=s.vg[tuple(idx[ok].T)]
            w=np.where(k)[0];v[w[h]]=0
        return v
    def bake(s,amb,sun=None,sunc=(0,0,0)):
        s.voxels();P=s.P.reshape(-1,3);N=s.N.reshape(-1,3);ok=P[:,0]>-5000
        hemi=.55+.45*np.clip(N@(KEY*.6+V(0,0,.4)),-1,1);s.base=hemi[:,None]*V(*amb)/255
        # мягкая контактная тень
        ao=np.ones(len(P),F32)
        for dx,dy,dz in((1,0,.5),(-1,0,.5),(0,1,.5),(0,-1,.5),(0,0,1)):
            dr=V(dx,dy,dz)+N
            for t in(4,8):
                idx=((P+N*2+dr*t-s.vlo)/s.vr).astype(int);g=((idx>=0)&(idx<np.array(s.vg.shape))).all(1)&ok;h=np.zeros(len(P),bool);h[g]=s.vg[tuple(idx[g].T)];ao-=h*.09
        ao=np.clip(ao,.35,1);s.base*=ao[:,None]
        if sun is not None:
            sd=V(*sun);sd/=np.linalg.norm(sd);c=np.maximum(N@sd,0);v=np.zeros(len(P),F32);w=np.where((c>0)&ok)[0];v[w]=s.vis(P[w],N[w],P[w]+sd*260,230);s.base+=(c*v)[:,None]*V(*sunc)/255
        s.lc=[]
        for L,col,rad,k,sh,f in s.lights:
            d=L-P;r=ln(d);a=np.clip(1-r/rad,0,1)**1.5;c=np.clip((d/np.maximum(r,1)[:,None]*N).sum(1)*.75+.25,0,1)*a*k
            w=np.where((c>.02)&ok)[0];c2=np.zeros(len(P),F32);c2[w]=c[w]*(s.vis(P[w],N[w],L,rad) if sh else 1);s.lc.append((c2[:,None]*col,f))
    def render(s,fr=0,bloom=.5,vig=.35,fog=None):
        h,w=s.h,s.w;rs=np.random.RandomState(100+fr);L=s.base.copy()
        for i,(c,f) in enumerate(s.lc):L+=c*(1+f*(math.sin(fr*2.1+i*1.7)*.6+.4*math.sin(fr*4.2+i)))
        L=L.reshape(h,w,3);lum=L@V(.35,.45,.2)*1.0;ch=L/np.maximum(L.max(-1),.02)[...,None]
        by=bayer(h,w);v=lum*s.m;img=np.zeros((h,w,3),F32);em=np.zeros((h,w,3),F32)
        for i in np.unique(s.mat):
            g=s.mat==i;M=MATS[i];r=M['ramp'];n=len(r)
            if M['emit']:
                k=np.clip((.4+.5*np.maximum(s.N[g]@KEY,0)+.0)*s.m[g]*n+ (by[g]-.5)*.5,0,n-1).astype(int);img[g]=r[k];em[g]=r[k]
            else:
                sp=0
                if M['spec']:
                    H=KEY+F;H/=np.linalg.norm(H);sp=M['spec']*np.maximum(s.N[g]@H,0)**14*lum[g]
                q=(1-np.exp(-1.25*np.maximum(v[g]+sp,0)))*1.22*n+(by[g]-.5)*.34;k=np.clip(np.floor(q),0,n-1).astype(int);c=r[k]*(.42+.58*ch[g])*1.12;c=np.where(q[:,None]<.35,c*.6,c);img[g]=c
        dk=s.line&~np.isin(s.mat,[i for i,M in enumerate(MATS) if M['emit']]);img[dk]*=.42;img[s.sil]=np.array(OUT)
        em[s.sil]=0
        if fog is not None:img=fog(s,img,by,fr)
        for k,(P,sz,cols) in enumerate(s.fl):
            x,y=s.px(P);H=int(13*sz);phs=fr*1.05+k*1.3
            if s.D[min(max(y,0),h-1),min(max(x,0),w-1)]>P@F+14:continue
            for j in range(H,-3,-1):
                t=j/H;hw=4.6*sz*(1-t)**.75*(1 if t>0 else .8)*(1+.15*math.sin(j*1.3+phs*2));cx=x+math.sin(t*4+phs)*1.8*t*sz
                for X in range(int(cx-hw-1),int(cx+hw+2)):
                    d=abs(X+.5-cx)
                    if d<hw and 0<=X<w and 0<=y-j<h:
                        q=(1-d/max(hw,.1))*(1.15-max(t,0)*.9);c=cols[int(np.clip(q*5.4,0,4))];img[y-j,X]=c;em[y-j,X]=c
            for q in range(3):
                t=((fr/6+q*.37+k*.21)%1);X=int(x+math.sin(t*6+q*2)*5*sz);Y=int(y-H-t*22)
                if 0<=X<w and 0<=Y<h:img[Y,X]=cols[3 if t<.5 else 2];em[Y,X]=cols[2]
        for k,(P,c) in enumerate(s.pts):
            t=fr/6*2*math.pi;x,y=s.px(P+V(0,0,3*math.sin(t+k)));x+=int(round(2*math.sin(t+k*2.4)))
            if 0<=x<w and 0<=y<h and (k+fr)%6!=0:img[y,x]=c;em[y,x]=np.array(c)*.8
        # свечение ступенями
        if bloom:
            b=em.copy();acc=np.zeros_like(b)
            for rad,kk in((3,.55),(9,.5),(22,.42)):
                q=Image.fromarray(np.clip(em,0,255).astype(np.uint8));from PIL import ImageFilter
                acc+=np.asarray(q.filter(ImageFilter.GaussianBlur(rad)),F32)*kk
            st=14.;acc=np.floor(acc/st+by[...,None]*.9)*st;img=img+acc*bloom*(1-img/330)
        Y,X=np.mgrid[0:h,0:w];r=np.hypot((X/w-.5)*1.15,(Y/h-.5)*1.15);vv=1-vig*np.clip((r-.36)/.36,0,1);img*=np.clip(vv,0,1)[...,None]
        return np.clip(img,0,255).astype(np.uint8)
def hero(s,f,pos,d='SE',tilt=-.16,**k): return s.add(f(pose(**k)),(pos[0]*T,pos[1]*T,pos[2] if len(pos)>2 else 0),YAW[d],.1 if d[0]=='N' else tilt)
def quant(img,n=72,pal=None):
    im=Image.fromarray(img)
    if pal is None:
        pal=im.quantize(n,Image.Quantize.MEDIANCUT,kmeans=3);ex=[c for M in MATS if M['name'].startswith(('e_','lava','gold')) for c in M['ramp'].astype(int).ravel()]
        pal.putpalette((pal.getpalette()[:n*3]+ex)[:768])
    return im.quantize(palette=pal,dither=0),pal
