# -*- coding: utf-8 -*-
"""Сектанты v2 (по референсу): культист в остроконечном капюшоне и жрец с рогами и посохом.
Пишет в отдельную папку, игру не трогает:  python cult_new.py [папка]"""
from lore3 import *
PORTRAIT=[False];FOC=dict(cultist=-1.5,cultmage=1.5)
# ---------- материалы
mat('ctrim','1e0c08 3f170c 6a2a12 9a421c c4602a e38a45',.1)
mat('cbelt','0d080a 1b1013 2e1c1c 45291f 5e3a28 7a5034')
mat('antler','150e0d 2e211b 4d3a2c 6f573f 94785a b9a07c')
mat('cwood','120a0b 26160f 3f2617 5c3a20 7c522c 9a6c3c')
mat('cskin','150f14 2a1f26 433540 5f4f58 7d6c70 9c8b88')
mat('e_or','c8501a f07a28 ffb054 ffe6b0',emit=1,pri=1)
mat('e_o2','e8641c ffa040',emit=1,pri=1)
def _seg(y,z,a,b):
    a=np.asarray(a,F32);b=np.asarray(b,F32);ba=b-a;t=np.clip(((y-a[0])*ba[0]+(z-a[1])*ba[1])/(ba@ba),0,1)
    return np.hypot(y-a[0]-t*ba[0],z-a[1]-t*ba[1])
def rune(y,z,cz,s=1.,w=.75):
    """руна-молния (как на знамёнах): зигзаг"""
    P=[(1.9,4),(-1.6,1.2),(1.6,-1.2),(-1.9,-4)];d=np.full(y.shape,1e3,F32)
    for a,b in zip(P,P[1:]):d=np.minimum(d,_seg(y/s,(z-cz)/s,a,b))
    return d<w
def robet(P,N):
    x,y,z=P[:,0],P[:,1],P[:,2];a=np.arctan2(y,x)
    m=.9+.12*np.sin(a*9+z*.05)+.1*(fbm(x*.15+y*.15,z*.12,7)-.5)   # складки
    o=np.where((z<2.6)|((z>3.6)&(z<4.4)),MI['ctrim'],-1)
    o=np.where((np.abs(y)<1.05)&(x>3)&(z<21.5)&(z>2),MI['ctrim'],o)
    return m,o
mat('crobe','0a090c 17141a 25202a 352e38 48404a 615660',tex=robet)
def hoodt(P,N):
    x,y,z=P[:,0],P[:,1],P[:,2];a=np.arctan2(y,x-2)
    m=.92+.11*np.sin(a*5+z*.25+2.5*fbm(y*.12,z*.1,3))+.16*(fbm(x*.22+y*.22,z*.09,9)-.5)
    return m,None
mat('chood','0a090c 17141a 25202a 352e38 48404a 615660',tex=hoodt)
mat('cface','050307 0a070c 120c14 1c141c 281c24 36262c')
mat('cmant','0b0a0d 1a161c 29232c 3a323c 4e4550 685d66',tex=lambda P,N:(.92+.1*np.sin(np.arctan2(P[:,1],P[:,0])*7),None))
def stolet(P,N):
    y,z=P[:,1],P[:,2];o=np.where(np.abs(y)>2.35,MI['ctrim'],-1);o=np.where(rune(y,z,24.5,1.,.8),MI['ctrim'],o)
    o=np.where((z<4.2)&(np.abs(y)<2.35)&((np.abs(y)+z*.0)<(z-1)*1.4),MI['ctrim'],o);return np.ones(len(P)),o
mat('cstole','09070a 141015 211a20 2f262c 41353a 574849',tex=stolet)
# ---------- детали
def sleeve(sh,hand,r=3.,out=1):
    sh=V(*sh);hand=V(*hand);mid=(sh+hand)/2;d=np.linalg.norm(hand-sh);b=max(0,11**2-d*d)**.5*.35;el=mid+V(-.5,out*.5,-.7)*b
    u=hand-el;u/=np.linalg.norm(u)
    return [cap(sh,el,r,r*1.02,'crobe'),cap(el,hand-u*1.2,r*1.02,r*1.2,'crobe'),tor(hand-u*1.25,r*1.12,.5,'ctrim',u),ell(hand-u*.1,r*.62,'paleskin')]
def phood(b,z=45,peak=1.):
    sh=ell((-.6,0,z+b),(8.4,8.,8.8),'chood');cav=ell((7.4,0,z-2.2+b),(6.4,5.4,7.0),'chood')
    o=[sub(sh,cav),
       sub(inter(ell((4.6,0,z-1.8+b),(4.2,7.4,8.9),'chood'),ell((-.6,0,z+.2+b),(9.6,8.6,9.4),'chood')),ell((7.6,0,z-2.4+b),(6.2,5.1,6.7),'chood')),  # толстый край
       cap((-1.6,0,z+4.5+b),(-3.4,0,z+11.5*peak+b),4.8,1.3,'chood'),cap((-3.4,0,z+11.5*peak+b),(-5.6,0,z+13.6*peak+b),1.3,.5,'chood'),
       ell((1.4,0,z-2.2+b),(6.2,5.4,6.4),'void'),
       ell((-.8,0,z-8.2+b),(7.6,9.6,3.8),'chood')]   # ниспадает на плечи
    if 0:o+=[ell((2.6,0,z-3.4+b),(3.6,4.2,5.4),'cface'),ell((4.9,0,z-6.6+b),(1.6,2.6,1.4),'cface'),ell((5.8,0,z-3.4+b),(1.,.8,1.6),'cface')]   # подбородок и нос в тени
    return o
def body(b,rbot=10.4):
    return [cone((0,0,.4),(0,0,33+b),rbot,5.4,'crobe',1.3,8),torso(b,'crobe',(5.8,7.4,9),28),
            cone((-.4,0,30.4+b),(-.4,0,37.6+b),10.2,6.6,'cmant',.6,7),cone((-.4,0,29.6+b),(-.4,0,31+b),10.55,10.1,'ctrim',.6,7),
            tor((0,0,22+b),7.0,1.15,'cbelt'),box((7.6,0,22+b),(.7,1.6,1.5),'ctrim',.3)]+\
           [ell((5.4,s*3.6,1.3),(3,2,1.5),'dleather') for s in(1,-1)]
def antler(z,s,b,k=1.):
    y=lambda v:s*v
    A=(0,y(4.6),z+b);B=(-1,y(7.6*k),z+5.5*k+b);C=(-2.4,y(8.6*k),z+11*k+b);D=(-1.6,y(7.4*k),z+15*k+b)
    o=[cap(A,B,1.25,1.0,'antler'),cap(B,C,1.0,.75,'antler'),cap(C,D,.75,.35,'antler'),
       cap(B,(1.2,y(10.4*k),z+8.6*k+b),.8,.35,'antler'),cap(C,(.6,y(11.2*k),z+13.4*k+b),.6,.3,'antler'),cap(C,(-4.2,y(7.2*k),z+14.4*k+b),.55,.3,'antler')]
    return o
FOC=dict(cultist=-1.5,cultmage=1.5)
def eyes2(b,z):
    return []   # без глаз: под капюшоном только темнота
    if not PORTRAIT[0]:return eyepair((1.4,0,43+b),2.4,6,z,'mage','e_o2')
    o=[]
    for s in(1,-1):o+=[ell((5.7,s*2.25,43.0+z+b),(.6,1.0,.62),'e_or'),ell((5.8,s*2.25,43.75+z+b),(.8,1.4,.3),'cface')]
    return o
# ---------- персонажи
def cultist2(p):
    b=p['bob'];rh,rw,lh,_=hands(p,(8,-10.5,21),(.45,-.15,.85),(7.4,10.5,21))
    o=body(b)+sleeve((0,-8.2,32+b),rh,3.0,-1)+sleeve((0,8.2,32+b),lh,3.0)
    o+=phood(b)+eyes2(b,.6)
    return o+blade(rh,rw,15,1.7,'steel','ctrim',.8)
def cultmage2(p):
    b=p['bob'];rh,rw,lh,_=hands(p,(8,-11,23),(.05,-.08,1),(9,10,25))
    o=body(b,10.8)+[box((7.0,0,16.5+b*.5),(1.2,3.,14.5),'cstole',.4,basis((-.16,0,1))),
       cap((4.6,-4.2,36+b),(6.6,0,30+b),.45,.45,'cbelt'),cap((4.6,4.2,36+b),(6.6,0,30+b),.45,.45,'cbelt'),ell((7.2,0,29.4+b),(.9,1.6,1.9),'ctrim'),
       cone((-.6,0,35.5+b),(-.6,0,39.5+b),10.6,7.6,'cmant',.8,6)]
    o+=sleeve((0,-8.2,32+b),rh,3.1,-1)+sleeve((0,8.2,32+b),lh,3.1)
    o+=phood(b,45,.7)+antler(49,1,b)+antler(49,-1,b)+eyes2(b,.4)
    d=V(*rw);d/=np.linalg.norm(d);t=V(*rh)+d*30;B=basis(d,(0,1,0));sd=B[0] if abs(B[0][1])>.3 else B[1]
    o+=[cap(V(*rh)-d*22,t,1.05,.95,'cwood'),tor(V(*rh)+d*1.6,1.35,.55,'ctrim',d),
        cap(t,t+d*4.5+sd*3.2,.8,.45,'antler'),cap(t,t+d*4.5-sd*3.2,.8,.45,'antler'),cap(t+d*2.4+sd*1.8,t+d*7+sd*4.6,.5,.3,'antler'),cap(t+d*2.4-sd*1.8,t+d*7-sd*4.6,.5,.3,'antler'),
        cap(t,t+d*5,.7,.3,'antler'),cap(t-d*1+sd*1.2,t-d*5+sd*2,.2,.2,'cbelt'),ell(t-d*5.8+sd*2.2,(.9,.9,1.3),'ctrim')]
    return o+[ell(V(*lh)+V(3,0,4),1.9*p['glow'],'e_or')]
NEW2=dict(cultist=(cultist2,'melee'),cultmage=(cultmage2,'cast'))
def _sheet(a):
    k,D,n,sc,ox,oy=a;f,kind=NEW2[k];fr=frames(kind);im=Image.new('RGBA',(n*len(fr),n*4))
    for j,d in enumerate(('SE','SW','NW','NE')):
        for i,(nm,p) in enumerate(fr):im.paste(Image.fromarray(sprite(f(p),n,n,ox,oy,sc,3,YAW[d],tilt=.1 if d[0]=='N' else -.16)),(i*n,j*n))
    im.save(os.path.join(D,k+('_hd' if n>72 else '')+'.png'));return k
def glow(o,sc):
    from PIL import ImageFilter
    e=((o[...,0]>215)&(o[...,1]>95)&(o[...,0].astype(int)-o[...,2]>80)).astype(np.uint8)*255
    g=np.asarray(Image.fromarray(e).filter(ImageFilter.GaussianBlur(sc*1.6)),np.float32)/255
    g=np.clip(g*3.2,0,1);g=np.floor(g*4)/4   # ступенчатый ореол (пиксельный)
    c=np.array([255,120,40],np.float32);f=o.astype(np.float32);a=(f[...,3]>0)
    f[...,:3]=np.where(a[...,None],f[...,:3]+(c-f[...,:3])*(g[...,None]*.42),f[...,:3]);return f.astype(np.uint8)
def portrait(a):
    k,D,n,sc=a;PORTRAIT[0]=True;f=NEW2[k][0];W=int(240*sc/2.2);o=sprite(f(pose()),W,W,W//2,int(200*sc/2.2),sc,3,YAW['SE'])
    import engine as E_
    M=rz(YAW['SE'])@ry(-.16);P=M@V(1.,0,43.+FOC.get(k,0));x=int(W//2+(P@E_.R)*sc);zc=int(int(200*sc/2.2)-(P@E_.U)*sc)
    y0=zc-int(n*.56)
    o=glow(o,sc);c=Image.fromarray(o).crop((x-n//2,y0,x+n//2,y0+n));b=Image.new('RGBA',c.size,(24,19,34,255));b.paste(c,(0,0),c);PORTRAIT[0]=False
    b.save(os.path.join(D,'p_'+k+('_hd' if n>74 else '')+'.png'));return k
if __name__=='__main__':
    from multiprocessing import Pool
    D=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','сектанты_v2');os.makedirs(D,exist_ok=True)
    J=[(k,D,72,CS,36,58) for k in NEW2]+[(k,D,112,1.,56,88) for k in NEW2]
    with Pool(4) as p:print(p.map(_sheet,J,1));print(p.map(portrait,[(k,D,74,2.2) for k in NEW2]+[(k,D,192,5.6) for k in NEW2],1))
