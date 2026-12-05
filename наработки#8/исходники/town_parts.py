# -*- coding: utf-8 -*-
"""Городская площадь: материалы, разные дома, лианы, деревья, прилавки, горожане."""
from lore3 import *
from bb import board,litter
R_=lambda s:np.random.RandomState(s)
# ================= материалы
mat('cobW','1c1822 332c36 50484e 756a66 9a8c7a c4b598',tex=cobt)
mat('slab','241d24 403540 63545a 8c7a70 b5a184 dcc9a0',tex=flagt)
mat('wat2','0c2236 124058 1c6480 339aae 7fd2cc dcf8e6',tex=watt)
mat('grassL','0c1a12 163018 25511f 3f7a2a 6ba838 a8cf52',tex=grasst)
mat('leafG','0a1a12 133020 1f5228 377c30 62a83c a6d458')
mat('leafP','2c1226 5a2342 94405f cc6a86 ee9fae ffd4d4')
mat('leafY','2c1a0c 5c3612 94601c c9932c ecc44a fff09a')
mat('ivy','08160f 10291a 1b4522 2f6a2c 559238 8ebf4e')
CLO={'R':'2a0c14 561624 8e2430 c43c3a e46a50 f8a47c','B':'101a38 1c3060 2e5092 4a7ac0 7aa8de b4d6f4','G':'0e2018 1c4028 306a3a 4e9a4c 80c468 bce694','Y':'30200c 644414 9c7420 d0a634 eccc5c faeea0','V':'1e1030 3c2058 623a86 8c5cb4 b68ad8 dcc0f2','O':'2e140a 602c10 9c4c18 d47c28 f0a848 fcd488'}
for n,r in(('flR','3a0c1c 6e1428 a8202e d8403c f07858 ffb48a'),('flY','4a2a0a 8a5410 c88a1c f0bc36 ffe070 fff6b8'),('flB','121c4a 223a80 3a62bc 5c92e4 90c2f8 d0ecff'),('flV','26104a 4a2080 7a3cb4 a868dc d09cf4 f0d4ff'),('flW','5a5866 8c8a90 b8b4b0 dcd8c8 f4f0e0 fffdf2')):mat(n,r)
def stripe(P,N): return np.ones(len(P)),np.where((np.floor((P[:,1]+200)/6)%2)>0,MI['flW'],-1)
for k,r in CLO.items():mat('clo'+k,r);mat('aw'+k,r,tex=stripe)
WC=dict(cream='3a2c2a 6a5444 9c8062 c8aa7e e6d09c f8ecc4',ochre='38200f 6c4018 a4662a d0923e ecbc5e fae09a',rose='341a1e 663034 9c5048 c8786a e6a48c f8d0b4',sage='18241c 304632 506e4a 7a9a66 a8c288 d6e4b4',sky='161e32 2c405e 4a688c 7496b4 a6c4d4 d8ecec',lilac='241a36 443460 6a5688 967fb0 bea8d0 e6d6ec',white='2e2a36 56525e 88848a b6b2ac dcd8c8 f6f2e0',terra='2a100c 58241a 8a3e2a b86244 dc8e64 f4bc90')
SH=dict(cream='cloG',ochre='cloB',rose='cloV',sage='cloR',sky='cloY',lilac='cloG',white='cloB',terra='cloY')
mat('wglass','0a1428 16283e 25465e 3c6e84 6aa4ae b4dcd4',.5)
mat('timD','120a0c 241410 3a2218 543222 6e4630 8c6244')
def wallt(sh,kind,seed):
    """штукатурка с балками / кирпич / камень / тёс; окна по этажам, ставни"""
    def f(P,N):
        fr=np.abs(N[:,0])>np.abs(N[:,1]);u=np.where(fr,P[:,1],P[:,0]+7)+440;z=P[:,2];c=np.floor(u/22);a=u%22
        if kind=='brick':m=np.asarray(brickt(P,N)[0],F32)*1.05
        elif kind=='plank':m=.8+.3*h2(np.floor(z/5),c*0,seed);m=np.where(z%5<.9,.5,m)
        else:m=.86+.26*(fbm(u*.05,z*.05,seed)-.3)
        o=np.full(len(P),-1)
        if kind=='timber':
            lv=np.minimum(np.abs(z-31),np.abs(z-61));t=(lv<1.6)|(a<2)|((np.abs(a-2-((z-9)%30)*.7)<1.3)&(c%3==0))|((np.abs(20-a-((z-9)%30)*.7)<1.3)&(c%3==2));o=np.where(t,MI['timD'],o);m=np.where(t,.85+.2*vn(u*.4,z*.1,4),m)
        if kind=='quoin':
            t=(np.abs(z-31)<1.4)|(np.abs(z-61)<1.4);o=np.where(t,MI['mstone'],o);m=np.where(t,1.1,m)
        zz=(z-12)%30;hi=z>12;k=np.floor((z-12)/30);w=(a>7)&(a<15)&(zz>1.5)&(zz<14)&hi;frm=(a>5.6)&(a<16.4)&(zz>0)&(zz<15.4)&hi&~w;bar=(np.abs(a-11)<.8)|(np.abs(zz-8)<.8)
        shu=(((a>2.2)&(a<5.6))|((a>16.4)&(a<19.8)))&(zz>0)&(zz<15.4)&hi&(h2(c,k,seed)>.3);lit=h2(c,k,seed+3)>.82
        o=np.where(shu,MI[sh],o);m=np.where(shu,np.where((zz%3)<1,.6,.95),m);o=np.where(frm,MI['flW'] if kind=='brick' else MI['timD'],o);m=np.where(frm,.95,m)
        o=np.where(w,np.where(bar,MI['timD'],np.where(lit,MI['e_yel'],MI['wglass'])),o);m=np.where(w,np.where(lit,.62,.7+.5*((a+zz)%9<3)),m)
        b=z<8;o=np.where(b,MI['mstone'],o);m=np.where(b,np.where(((u+np.floor(z/4)*5)%10<1)|(z%4<.8),.6,1.0),m);return m,o
    return f
KINDS=('timber','plain','brick','quoin','timber','plank')
for i,(k,r) in enumerate(WC.items()):
    for kd in('timber','plain','brick','quoin','plank'):mat(f'w_{k}_{kd}',r,tex=wallt(SH[k],kd,i*5+3))
    mat('gb_'+k,r)
RC=dict(red='260c10 521c18 8a3420 ba5230 de7c48 f4ac74',blue='0e1628 1c2e4c 304e78 4c74a0 7aa2c2 b4d2de',green='0c1c18 183830 2a5a46 448062 70a880 aad0a0',slate='14141e 282a38 424656 646a78 8e949c bcc0bc',thatch='2a1c0e 543a1a 866028 b48a3c d8b45c f2dc96',violet='1a1028 34224c 543c74 785c9a a084be ccb4de',teal='08202a 103e4a 1c6470 348e94 64b8b2 aae0d0',brown='1c100e 38221a 5a3826 805438 a87850 d0a478')
def rooft2(gb,ax,th):
    def f(P,N):
        g=np.abs(N[:,ax])>.8;q=P[:,1-ax];u=P[:,ax]+900
        if th:m=.75+.4*vn(u*.9,P[:,2]*.18,5);m=np.where((P[:,2]%14)<1.4,.6,m)
        else:
            r=np.floor(P[:,2]/4.4);uo=u+(r%2)*3.5;m=.72+.42*h2(np.floor(uo/7),r,6);m=np.where((P[:,2]%4.4)<1.1,.45,m);m=np.where((uo%7)<1,.55,m)
        return np.where(g,.95,m),np.where(g,np.where((q%13)<2,MI['timD'],MI[gb]),-1)
    return f
for a_ in RC:
    for b_ in WC:
        for c_ in(0,1):mat(f'r_{a_}_{b_}_{c_}',RC[a_],tex=rooft2('gb_'+b_,c_,a_=='thatch'))
def rmat(roof,wall,ax): return f'r_{roof}_{wall}_{ax}'
# ================= дома
def gable(x,y,h,w,L,rise,m,ax,ov=5):
    """двускатная крыша: ax=1 - конёк вдоль y, ax=0 - вдоль x"""
    def f(p):
        px,py=p[:,0]-x,p[:,1]-y;al,ac,la,wa=(py,px,L,w) if ax==1 else (px,py,w,L);return np.maximum(np.maximum(np.abs(al)-la-ov,h-3-p[:,2]),(p[:,2]-h)-rise*(1-np.abs(ac)/(wa+6)))*.6
    return Pr(f,m,(x,y,h+rise/2),math.hypot(L+ov,w+ov)+rise)
def hbox(x,y,w,L,z0,z1,m): return box((x,y,(z0+z1)/2),(w,L,(z1-z0)/2),m,.4)
DOOR=('cloR','cloB','cloG','plank','cloV','cloO')
def house6(seed,w=40,L=48,h=None,wall=None,roof=None,kind=None,ridge=None,extra=True):
    rs=R_(seed);wall=wall or list(WC)[rs.randint(len(WC))];roof=roof or list(RC)[rs.randint(len(RC))];kind=kind or KINDS[rs.randint(6)];h=h or (44,68,68,96)[rs.randint(4)];ridge=rs.randint(2) if ridge is None else ridge
    rise=rs.randint(30,46) if ridge==1 else rs.randint(34,52);W=f'w_{wall}_{kind}';rm=rmat(roof,wall,ridge);jet=extra and h>60 and rs.rand()<.45;F0=w;o=[]
    if jet:o+=[hbox(-2,0,w-3,L-2,0,33,W),hbox(0,0,w,L,32,h,W)]+[box((w-3,y,30),(3,1.6,2.4),'timD',.3) for y in np.arange(-L+6,L-4,14)];F0=w-5
    else:o+=[hbox(0,0,w,L,0,h,W)]
    o.append(gable(0,0,h,w,L,rise,rm,ridge))
    if not extra:return o+[box((-w*.3,L*.4,h+rise*.8),(5,5,14),'brick',.4)]
    cy=rs.choice([-1,1])*L*.45;o+=[box((-w*.35,cy,h+rise*.75),(5.5,5.5,16),'wbrick',.4),box((-w*.35,cy,h+rise*.75+16),(6.8,6.8,1.6),'mstone',.3),cone((-w*.35,cy,h+rise*.75+16),(-w*.35,cy,h+rise*.75+22),2.8,2.2,'rust')]
    dy=rs.choice([-.5,0,.5])*L*.6;dm=DOOR[rs.randint(6)]
    o+=[box((F0+.4,dy,13),(1.6,9.4,13.4),dm,.3),box((F0+.6,dy,27.5),(2.2,11.6,1.8),'timD',.3),box((F0+4,dy,1.4),(5,11,1.4),'mstone',.3),ell((F0+2.4,dy+5.5,13),1.2,'gold')]+[box((F0+.6,dy+s*10.4,14),(2,1.6,14.4),'timD',.2) for s in(1,-1)]+[box((F0+2.1,dy,z),(.4,8.6,.6),'timD') for z in(6,20)]
    e=rs.randint(5)
    if e in(0,3):  # навес
        o+=[box((F0+10,dy,35),(11,17,1),'aw'+'RGBYVO'[rs.randint(6)],.2,ry(-.42))]+[cap((F0+1,dy+s*15,30),(F0+17,dy+s*15,31),.7,.7,'timD') for s in(1,-1)]
    if e in(1,3):  # вывеска
        sy=dy+(18 if dy<=0 else -18);o+=[cap((F0,sy,42),(F0+15,sy,42),1,1,'dsteel'),box((F0+9,sy,35),(5.4,1,5),dm,.3),ell((F0+9,sy+1.4,35),(2.6,.8,2.6),'gold'),cap((F0+5,sy,42),(F0+5,sy,39),.4,.4,'dsteel'),cap((F0+13,sy,42),(F0+13,sy,39),.4,.4,'dsteel')]
    for y in np.arange(-77,90,22):  # ящики с цветами под окнами
        if abs(y)<L-9 and rs.rand()<.5 and abs(y-dy)>22:
            z=12 if h<60 or rs.rand()<.3 else 42;xx=F0 if z==12 else w
            o+=[box((xx+3,y,z-.5),(2.6,7,2),'timD',.3)]+[ell((xx+3.6,y+q,z+2.6),(2.4,2.2,2.2),('flR','flY','flV','flW','flB','cloG')[rs.randint(6)]) for q in(-5,-2,1.5,5)]
    if h>60 and e==2:  # балкон
        z=41;o+=[box((w+7,0,z-1),(8,L*.5,1.4),'timD',.3),box((w+14.4,0,z+9),(.9,L*.5,1.1),'timD',.2)]+[cap((w+14.4,y,z),(w+14.4,y,z+9),.7,.7,'timD') for y in np.arange(-L*.5,L*.5+1,L/6)]+[ell((w+14,y,z+11),(2.6,3.4,2.6),('flR','leafG','flY')[k%3]) for k,y in enumerate(np.arange(-L*.4,L*.45,6))]
    if ridge==1:   # мансарды
        for y in((-L*.45,L*.45) if L>44 else (0,)):
            if rs.rand()<.65:o+=[hbox(w*.5,y,12,9,h,h+rise*.5+6,'gb_'+wall),gable(w*.5,y,h+rise*.5+5,12,9,11,rmat(roof,wall,0),0,3),box((w*.5+12.2,y,h+rise*.28+5),(.7,4.6,5.4),'timD'),box((w*.5+12.8,y,h+rise*.28+5),(.6,3.4,4.2),'wglass')]
    else:o+=[tor((w+5.4,0,h+rise*.36),6,1.4,'timD',(1,0,0)),ell((w+5.2,0,h+rise*.36),(.8,5.2,5.2),'wglass')]
    return o
def rooft3(P,N):
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0])+900;r=np.floor(P[:,2]/4.4);uo=u+(r%2)*3.5;m=.72+.42*h2(np.floor(uo/7),r,6);m=np.where((P[:,2]%4.4)<1.1,.45,m);return np.where((uo%7)<1,.55,m),None
mat('towR',RC['teal'],tex=rooft3)
def tower(wall='cream'):
    o=[hbox(0,0,36,36,0,150,f'w_{wall}_quoin'),box((0,0,152),(40,40,4),'mstone',.6),hbox(0,0,31,31,154,196,'gb_'+wall),box((0,0,198),(36,36,3),'mstone',.6)]
    f=lambda p:np.maximum(200-p[:,2],np.maximum(np.abs(p[:,0]),np.abs(p[:,1]))-38*(1-(p[:,2]-198)/84))*.45
    o+=[Pr(f,'towR',(0,0,238),70),cap((0,0,276),(0,0,300),1.4,1,'gold'),ell((0,0,300),(3.4,3.4,3.4),'gold')]
    for M in(0,1):
        q=(lambda x,y,z:(x,y,z)) if M==0 else (lambda x,y,z:(y,x,z));d=(1,0,0) if M==0 else (0,1,0)
        o+=[ell(q(31.5,0,176),q(1.6,17,17),'flW'),tor(q(32.4,0,176),17,2,'gold',d),cap(q(33.6,0,176),q(33.6,0,188),1.2,.8,'dark'),cap(q(33.6,0,176),q(33.6,8,171),1.2,.8,'dark')]+[ell(q(33.4,14*math.cos(a),176+14*math.sin(a)),1.3,'dark') for a in np.arange(12)*math.pi/6]
        o+=[box(q(36.6,0,18),q(1.6,13,18),'cloR',.4),box(q(36.8,0,37.5),q(2.4,15,2.2),'mstone',.3)]+[box(q(36.6,s*14.6,18),q(2.2,2,19),'mstone',.3) for s in(1,-1)]
        o+=[box(q(37,s*22,104),q(.7,9,26),'cloB' if s>0 else 'cloR',.1) for s in(1,-1)]+[box(q(37.8,s*22,106),q(.5,3,3),'gold',.1) for s in(1,-1)]
    return o
def ivy(s,pos,yaw,x0,y0,y1,h,seed,n=5,dens=1.):
    rs=R_(seed);M=rz(yaw);pos=V(*pos);col=('ivy','ivy','leafG','ivy');fl=('flV','flW','flR','leafP')[seed%4];sx=abs(yaw)<.5;e=lambda a,b,c:(a,b,c) if sx else (b,a,c)
    for k in range(n):
        y=rs.uniform(y0,y1);z=0.;top=h*rs.uniform(.55,1.12);i=0
        while z<top:
            r=max(2.2,5.2*(1-.55*z/top));c=M@V(x0+1.5,np.clip(y,y0,y1),z+2)+pos;s.stampleaf(c,e(2.2,r,r*.9),int(13*dens),col[(i+k)%4],seed*100+k*20+i)
            if rs.rand()<.4:s.stampleaf(c+M@V(1.5,0,0),e(2,r*.8,r*.8),2,fl,seed+i)
            z+=r*1.05;y+=rs.uniform(-4,4);i+=1
        for q in range(2):   # боковые побеги
            yy=y;zz=top*rs.uniform(.5,.95);d=rs.choice([-1,1])
            for j in range(rs.randint(2,6)):
                yy+=d*4.4;zz+=rs.uniform(-2,1.6)
                if y0<yy<y1:s.stampleaf(M@V(x0+1.5,yy,zz)+pos,e(2,3.4,3),8,col[j%4],seed+j)
def tree6(s,x,y,kind='leafG',h=62,seed=1,q=17):
    o,t=tree(h,5.5,seed,5);s.add(o,(x*T,y*T,0),seed,sc=.9);hi={'leafG':'leaf','leafP':'leafP','leafY':'leafY','leafA':'leafA','leaf':'leafG'}[kind]
    for k,z in enumerate(t):s.stampleaf(rz(seed)@z*.9+V(x*T,y*T,5),(q,q,q*.75),230,kind if k%3 else hi,seed*10+k)
    s.stampleaf(rz(seed)@t[0]*.9+V(x*T,y*T,h*.2),(q*1.1,q*1.1,q*.8),240,kind,seed*10+9)
def bush(s,x,y,r=9,m='leafG',fl=None,seed=1):
    s.add([ell((0,0,r*.5),(r*.8,r*.8,r*.6),'ivy')],(x*T,y*T,0),0,sc=1.);s.stampleaf((x*T,y*T,r*.6),(r,r,r*.75),int(r*16),m,seed)
    if fl:s.stampleaf((x*T,y*T,r*.8),(r*.95,r*.95,r*.75),int(r*1.8),fl,seed+1)
def flowers(s,x,y,r,cols,n=60,seed=1):
    rs=R_(seed)
    for k in range(n):
        a=rs.uniform(0,6.28);q=r*math.sqrt(rs.rand());c=V(x*T+q*math.cos(a),y*T+q*math.sin(a),1.5);s.stampleaf(c,(1.6,1.6,1.4),3,'leafG',k+seed);s.stampleaf(c+V(0,0,2.4),(1.2,1.2,.9),2,cols[k%len(cols)],k)
# ================= городские предметы
GOODS=dict(fruit=('flR','cloG','cloO','flY'),bread=('hair','cloO','tan','hair'),fish=('steel','cloB','steel','dsteel'),cloth=('cloV','cloR','cloB','cloY'),pots=('rust','cloO','mstone','rust'),flower=('flV','flR','flY','flW'),potion=('e_pur','e_grn','e_blu','e_red'),cheese=('flY','cloY','flW','cloO'))
def stall6(aw='R',g='fruit',seed=1):
    rs=R_(seed);c=GOODS[g];o=[cap((a*16,b*25,0),(a*16,b*25,46 if a<0 else 37),1.6,1.5,'wood') for a in(1,-1) for b in(1,-1)]
    o+=[box((0,0,44),(20,29,1.2),'aw'+aw,.3,ry(-.24)),box((20,0,36.4),(.8,29,3),'aw'+aw,.2),box((5,0,13),(9,25,1.6),'plank',.3),box((13,0,6.5),(1,25,6.5),'plank',.2),box((-8,0,19),(6,25,1.4),'plank',.3),box((-13,0,10),(1,25,10),'plank',.2)]
    for x,z,n in((6,14.6,8),(-8,20.4,7)):
        for k,y in enumerate(np.linspace(-21,21,n)):
            m=c[(k//2+(x<0))%4]
            if g in('fruit','cheese'):o+=[ell((x+dx,y+dy,z+dz),2.5,m) for dx,dy,dz in((-3,-1.5,1.8),(-3,1.8,1.8),(1.6,0,1.8),(-1,0,4.6))]
            elif g=='bread':o+=[ell((x,y,z+2.2),(6,2.4,2.6),m)]
            elif g=='fish':o+=[ell((x,y,z+1.4),(6.4,2,1.8),m),cone((x-6,y,z+1.4),(x-9,y,z+1.4),.4,2.4,m)]
            elif g=='cloth':o+=[cap((x-6,y,z+2.6),(x+6,y,z+2.6),2.6,2.6,m)]
            elif g=='pots':o+=[ell((x,y,z+3.4),(3.4,3,3.6),m),cone((x,y,z+6),(x,y,z+8.4),1.4,2.2,m)]
            elif g=='flower':o+=[cone((x,y,z),(x,y,z+4),2,2.8,'rust')]+[ell((x+rs.uniform(-2,2),y+rs.uniform(-2,2),z+6+rs.uniform(0,2)),1.9,m if q else 'cloG') for q in range(4)]
            else:o+=[ell((x,y,z+3),(2.6,2.6,3),m),cone((x,y,z+5),(x,y,z+8),1.1,1.1,'flW')]
    return o
def fountain():
    o=[sub(cone((0,0,0),(0,0,13),44,43,'mstone'),cone((0,0,5),(0,0,20),38,38,'mstone')),cone((0,0,6),(0,0,8.5),38.5,38.5,'wat2'),tor((0,0,13),41,3,'mstone'),cone((0,0,-1),(0,0,3),50,48,'mstone')]
    o+=[cone((0,0,6),(0,0,34),7,4.6,'mstone'),sub(cone((0,0,28),(0,0,36),6,19,'mstone'),cone((0,0,32),(0,0,42),13,18,'mstone')),cone((0,0,33),(0,0,34.6),16.5,17,'wat2'),cone((0,0,34),(0,0,50),4,2.6,'mstone'),tor((0,0,36),18,1.6,'mstone')]
    o+=[ell((0,0,54),(5,5,6),'cloG'),cap((0,0,56),(6,0,66),4,3,'cloG'),ell((9,0,67),(5,3.6,3.4),'cloG'),cap((-2,0,52),(-9,0,62),3,1,'cloG')]
    for k in range(8):
        a=k*math.pi/4;d=V(math.cos(a),math.sin(a),0);o+=[cap(d*18+V(0,0,35),d*24+V(0,0,31),.9,1.1,'flW'),cap(d*24+V(0,0,31),d*27+V(0,0,9),1.1,1.5,'flW')]
    return o
def bench(): return [box((0,0,8),(5,17,1.2),'plank',.3),box((-5,0,15),(1,17,4),'plank',.3,ry(-.2))]+[box((0,s*14,4),(4.4,1.4,4),'dsteel',.3) for s in(1,-1)]
def planter(): return [box((0,0,5.5),(9,9,5.5),'wbrick',.5),box((0,0,11),(10,10,1.2),'mstone',.3)]
def pole(h=78): return [cap((0,0,0),(0,0,h),2,1.5,'timD'),cone((0,0,0),(0,0,4),6,4,'mstone'),ell((0,0,h+2),2.6,'gold')]
def bunting(s,a,b,za,zb,n=11,seed=0):
    A,B=V(a[0]*T,a[1]*T,za),V(b[0]*T,b[1]*T,zb);P=[A+(B-A)*t-V(0,0,56*t*(1-t)) for t in np.linspace(0,1,n+1)];d=B-A;M=rz(math.atan2(d[1],d[0]));C=('cloR','cloY','cloB','cloG','cloO','cloV')
    for i in range(n):   # по кускам: так быстрее
        o=[cap(P[i]-A,P[i+1]-A,.5,.5,'tan')]
        for j in range(4):o.append(box(P[i+1]-A-V(0,0,1.4+j*1.9),(3.4-j*.9,.5,1.1),C[(i+seed)%6],0,M))
        s.add(lore._Lay(o),A,0,sc=1.)
def boat(): return [sub(inter(ell((0,0,6),(30,11,11),'plank'),box((0,0,1),(31,12,6),'plank')),ell((0,0,9),(26,8.4,9),'plank')),box((0,0,6),(2,9,1),'wood'),box((-13,0,6),(2,8,1),'wood'),cap((4,-14,7),(-4,14,8),.8,.8,'wood')]
def duck(m='flW'): return [ell((0,0,2),(4,2.4,2.2),m),cap((3,0,3),(4,0,6),1.1,1.1,m),ell((4.4,0,7),1.6,m if m!='fur' else 'cloG'),cone((5.6,0,6.8),(7.6,0,6.6),.8,.3,'flY')]
def arch6(w=30): return [box((0,s*w,27),(5,5,27),'mstone',.5) for s in(1,-1)]+[sub(box((0,0,62),(5,w+6,14),'wbrick',.4),Pr(lambda p:np.hypot(p[:,1],p[:,2]-48)-w+6,'wbrick',(0,0,48),60)),box((0,0,77),(7,w+8,2),'mstone',.3)]
def cart6(): return [box((0,0,12),(16,10,1.4),'plank',.3)]+[box((0,s*10,16),(16,1,4),'plank',.3) for s in(1,-1)]+wheel(-2,12)+wheel(-2,-12)+[cap((15,s*6,12),(30,s*6,6),1,1,'wood') for s in(1,-1)]+[ell((x,y,17),(3.6,3.6,3.2),m) for x,y,m in((-9,-5,'cloO'),(-9,4,'cloO'),(-2,-4,'cloG'),(-2,5,'cloO'),(6,-4,'cloO'),(7,4,'cloG'))]
# ================= горожане
def folk(body,top,head,hat=None,hair='hair',apron=None,basket=None,beard=None,fat=1.):
    def f(p):
        b=p['bob'];H=(1.5,0,42+b);rh,_,lh,_=hands(p,(8,-9,22),(1,0,0),(8,9,22))
        o=[cone((0,0,.5),(0,0,32+b),9.6*fat,5.2*fat,body,1.,7),torso(b,top,(5.4*fat,6.8*fat,8.5),28),tor((0,0,22+b),6.8*fat,1.1,'leather')]+arm((0,-7*fat,32+b),rh,top,top,2.6,'skin',-1)+arm((0,7*fat,32+b),lh,top,top,2.6,'skin')+[ell(H,(6.5,6.3,7.2),'skin'),ell((8.2,0,41+b),1.1,'skin')]
        if apron:o+=[box((7.4*fat,0,15+b),(1.2,4.6,9),apron,.4,basis((-.18,0,1)))]
        o+=[ell((-1.6,0,43.4+b),(6.8,7,7.2),hair)]
        if head=='scarf':o+=[ell((-1.2,0,44.2+b),(7.4,7.4,7.4),hat),cone((-5,0,40+b),(-9,0,32+b),3.4,1,hat)]
        if head=='bun':o+=[ell((-6,0,48+b),(3.6,3.6,3.6),hair),ell((-.6,0,47+b),(6.6,6.8,4),hair)]
        if head=='hat':o+=[cone((0,0,47+b),(0,0,48.4+b),11,10.6,hat),ell((0,0,50+b),(6.6,6.6,5),hat),tor((0,0,48.6+b),6.6,.9,'leather')]
        if head=='cap':o+=[ell((-.6,0,48+b),(7.2,7.2,4),hat),box((6,0,47+b),(3,5,.7),hat,.3)]
        if beard:o+=[ell((5.6,0,37.6+b),(3,5,4.2),beard)]
        if basket:
            c=V(*lh)+V(3,1,-4);o+=[sub(ell(c,(5,5,4.6),'tan'),box(c+V(0,0,4),(6,6,2.4),'tan')),tor(c+V(0,0,2),4.4,.6,'wood',(1,0,0))]+[ell(c+V(q,r,3),1.8,basket) for q,r in((-1.6,0),(1.6,1.4),(1,-2))]
        return o+eyepair(H,2.6,6,1,'human')
    return f
FOLK=dict(woman=(folk('cloR','cloY','scarf','cloB','hair','flW','flR'),'none'),woman2=(folk('cloG','flW','bun',None,'cloO','cloV','flY'),'none'),man=(folk('cloB','cloO','hat','tan','fur',None,None,'fur'),'none'),man2=(folk('dleather','cloG','cap','cloR','black'),'none'),merchant=(folk('cloV','cloV','hat','cloY','black','flW',None,'black',1.25),'none'))
SM.update(FOLK)
if __name__=='__main__':
    from multiprocessing import Pool
    from export import sheet
    G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
    for k,(f,t) in FOLK.items():sh((k,G));sheet((k,f,t))
    print('ok')
