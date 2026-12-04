# -*- coding: utf-8 -*-
"""Изометрический пиксель-рендер: 3D-примитивы (SDF) -> низкое разрешение -> палитры-рампы + обводка.
Проекция 2:1, тайл 64x32. Нужны numpy и Pillow."""
import numpy as np, os
from PIL import Image
F32=np.float32
def V(*a): return np.array(a,F32)
s2=np.sqrt(.5); ce=np.cos(np.pi/6)
R=V(s2,-s2,0); F=V(ce*s2,ce*s2,.5); U=V(-.5*s2,-.5*s2,ce)
TILE=64*s2                                     # длина ребра тайла в мировых единицах
KEY=-.55*R+.62*U+.56*F; KEY/=np.linalg.norm(KEY)
RIM=.85*R+.25*U-.46*F; RIM/=np.linalg.norm(RIM)
OUT=(13,9,18)
def hx(s): return [tuple(int(c[i:i+2],16) for i in (0,2,4)) for c in s.split()]
MATS=[]; MI={}
def mat(name,ramp,spec=0,emit=0,tex=None,pri=0,alpha=1):
    MI[name]=len(MATS); MATS.append(dict(name=name,ramp=np.array(hx(ramp),F32),spec=spec,emit=emit,tex=tex,pri=pri)); return MI[name]
# ---------- шум
def h2(a,b,s=0):
    a=np.asarray(a).astype(np.int64);b=np.asarray(b).astype(np.int64)
    n=(a*374761393+b*668265263+s*974634777)&0x7fffffff
    n=((n^(n>>13))*1274126177)&0x7fffffff
    return ((n^(n>>16))&0xffff)/65535.
def vn(x,y,s=0):
    i=np.floor(x);j=np.floor(y);u=x-i;v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v)
    return (h2(i,j,s)*(1-u)+h2(i+1,j,s)*u)*(1-v)+(h2(i,j+1,s)*(1-u)+h2(i+1,j+1,s)*u)*v
def fbm(x,y,s=0): return vn(x,y,s)*.55+vn(x*2.1,y*2.1,s+1)*.3+vn(x*4.3,y*4.3,s+2)*.15
# ---------- глаза-штампы (левый глаз; правый зеркалится): мелкий и крупный вариант
EYES=dict(angry=(['o.','oo'],['oo...','oooo.','.oooo','..ooo']),
 mage=(['o.','oo','oo'],['oo..','oooo','oooo','oooo','.oo.']),
 skull=(['ddd','dod','ddd'],['.dddd.','dddddd','ddoodd','ddoodd','.dddd.']),
 human=(['hh','wd'],['hhh..','.hhhh','wwdd.','wwdd.']),
 goblin=(['dd','oo','.d'][:2],['ddd..','odddd','ooodd','.ooo.']))
# ---------- примитивы
class Pr:
    __slots__=('f','m','c','r','eye')
    def __init__(s,f,m,c,r): s.f=f;s.m=MI[m];s.c=np.asarray(c,F32);s.r=float(r);s.eye=None
def ln(q): return np.sqrt((q*q).sum(-1))
def basis(d,up=(0,0,1)):
    d=np.asarray(d,F32);d=d/np.linalg.norm(d);up=np.asarray(up,F32)
    if abs(d@up)>.97: up=V(1,0,0)
    y=np.cross(up,d);y/=np.linalg.norm(y);return np.stack([np.cross(d,y),y,d]).astype(F32)  # строки: локальные x,y,z(вдоль d)
def cap(a,b,ra,rb=None,m='steel'):
    a=V(*a);b=V(*b);rb=ra if rb is None else rb;ba=b-a;L=max(ba@ba,1e-6)
    def f(p):
        q=p-a;t=np.clip((q@ba)/L,0,1);return ln(q-t[:,None]*ba)-(ra+(rb-ra)*t)
    return Pr(f,m,(a+b)/2,np.sqrt(L)/2+max(ra,rb))
def ell(c,r,m='steel',rot=None):
    c=V(*c);r=V(*((r,)*3 if np.isscalar(r) else r));rr=r.max()
    def f(p):
        q=p-c
        if rot is not None:q=q@rot.T
        k0=ln(q/r);k1=ln(q/(r*r));return k0*(k0-1)/np.maximum(k1,1e-4)
    return Pr(f,m,c,rr)
def box(c,h,m='steel',r=0.,rot=None):
    c=V(*c);h=V(*h)
    def f(p):
        q=p-c
        if rot is not None:q=q@rot.T
        q=np.abs(q)-h+r;return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
    return Pr(f,m,c,np.linalg.norm(h))
def cone(a,b,ra,rb,m='steel',wave=0,n=7,hollow=0):
    a=V(*a);b=V(*b);ba=b-a;L=np.linalg.norm(ba);B=basis(ba)
    def f(p):
        q=(p-a)@B.T;t=np.clip(q[:,2]/L,0,1);rad=np.hypot(q[:,0],q[:,1]);R0=ra+(rb-ra)*t
        if wave:R0=R0+wave*(1-t)*np.sin(np.arctan2(q[:,1],q[:,0])*n)
        d=rad-R0
        if hollow:d=np.abs(d)-hollow
        k=np.sqrt(1+((rb-ra)/L)**2)
        return np.maximum(d/k,np.abs(q[:,2]-L/2)-L/2)
    return Pr(f,m,(a+b)/2,L/2+max(ra,rb)+wave)
def tor(c,Rr,r,m,ax=(0,0,1)):
    c=V(*c);B=basis(ax)
    def f(p):
        q=(p-c)@B.T;return np.hypot(np.hypot(q[:,0],q[:,1])-Rr,q[:,2])-r
    return Pr(f,m,c,Rr+r)
def sub(a,b):
    return _mk(lambda p:np.maximum(a.f(p),-b.f(p)),a)
def inter(a,b): return _mk(lambda p:np.maximum(a.f(p),b.f(p)),a)
def _mk(f,a):
    o=Pr.__new__(Pr);o.f=f;o.m=a.m;o.c=a.c;o.r=a.r;o.eye=None;return o
def xf(prims,M=None,t=(0,0,0),s=1.):
    """поворот M (столбцы = образы осей), сдвиг t, масштаб s"""
    M=np.eye(3,dtype=F32) if M is None else np.asarray(M,F32);t=V(*t);o=[]
    for p in prims:
        q=Pr.__new__(Pr);q.f=(lambda P,g=p.f:g(((P-t)@M)/s)*s);q.m=p.m;q.c=M@p.c*s+t;q.r=p.r*s;q.eye=None if p.eye is None else [M@e*s+t for e in p.eye[:3]]+p.eye[3:];o.append(q)
    return o
def rz(a):
    c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]],F32)
def ry(a):
    c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]],F32)
def rx(a):
    c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]],F32)
YAW=dict(SE=.38,SW=np.pi/2-.38,NW=np.pi+.25,NE=-np.pi/2-.25)
def proj(P):
    P=np.asarray(P,F32);return P@R,-(P@U),P@F
def evalall(prims,p,want=False):
    d=np.full(len(p),1e9,F32);m=np.zeros(len(p),np.int32) if want else None
    for k in prims:
        e=k.f(p);w=e<d;d[w]=e[w]
        if want:m[w]=k.m
    return (d,m) if want else d
def trace(prims,x0,y0,w,h,ss=2,scale=1.,steps=56):
    """x0,y0 — экранная позиция левого верхнего пикселя относительно начала координат"""
    ys,xs=np.mgrid[0:h*ss,0:w*ss].astype(F32)
    a=(x0+(xs+.5)/ss)/scale;b=-(y0+(ys+.5)/ss)/scale
    tf=max(float(p.c@F)+p.r for p in prims)+2;tn=min(float(p.c@F)-p.r for p in prims)-2
    O=(a[...,None]*R+b[...,None]*U+tf*F).reshape(-1,3).astype(F32)
    # грубое отсечение по кругам примитивов
    A=a.ravel();Bb=b.ravel();hit=np.zeros(len(A),bool)
    for p in prims: hit|=(A-p.c@R)**2+(Bb-p.c@U)**2<(p.r+1.5)**2
    idx=np.where(hit)[0];t=np.zeros(len(A),F32);ok=np.zeros(len(A),bool);eps=.12/scale
    act=idx
    for i in range(steps):
        if not len(act):break
        d=evalall(prims,O[act]-t[act,None]*F)
        hh=d<eps;ok[act[hh]]=True;t[act]+=np.where(hh,0,np.maximum(d*.85,.06))
        act=act[~hh];act=act[t[act]<tf-tn]
    ix=np.where(ok)[0];P=O[ix]-t[ix,None]*F
    if not len(ix): return None
    m=evalall(prims,P,True)[1];e=.35
    N=np.zeros_like(P)
    for k in ((1,-1,-1),(-1,-1,1),(-1,1,-1),(1,1,1)):
        k=V(*k);N+=k*evalall(prims,P+k*e)[:,None]
    N/=np.maximum(ln(N),1e-6)[:,None]
    n=w*h;sp=((ix//(w*ss))//ss)*w+(ix%(w*ss))//ss
    cov=np.bincount(sp,minlength=n)
    # главный материал пикселя: приоритет, затем большинство
    pri=np.array([q['pri'] for q in MATS],F32);key=sp.astype(np.int64)*len(MATS)+m
    cnt=np.bincount(key,minlength=n*len(MATS)).reshape(n,len(MATS))
    sc=np.where(cnt>0,cnt+pri*10,0);best=sc.argmax(1)
    g=best[sp]==m;w8=np.bincount(sp[g],minlength=n).astype(F32)
    av=lambda q:np.stack([np.bincount(sp[g],q[g,i],n) for i in range(3)],-1)/np.maximum(w8,1)[:,None]
    Pm=av(P);Nm=av(N);Nm/=np.maximum(ln(Nm),1e-6)[:,None]
    mask=cov>=max(1,ss*ss/2)
    sh=(h,w)
    best=best.reshape(sh);Dm=(Pm@F).reshape(sh);mk=mask.reshape(sh)
    for p in prims:
        if p.eye is None:continue
        a,b,fr,kind,col=p.eye
        if (fr-(a+b)/2)@F<=.15:continue
        if a@R>b@R:a,b=b,a
        big=scale>1.5;pat=EYES[kind][big];W=len(pat[0]);cy=int(round(-((a+b)/2@U)*scale-y0))
        cx=(a+b)/2@R*scale-x0;half=max(abs((b-a)@R)*scale/2,(W+1)/2)
        for sd,e in((-1,a),(1,b)):
            l=int(round(cx-half-W/2));l=l if sd<0 else l+max(int(round(2*half)),W+1)
            X0,Y0=int(round(e@R*scale-x0)),cy
            if not(0<=X0<w and 0<=Y0<h) or not mk[Y0,X0] or Dm[Y0,X0]>e@F+3:continue
            for j,row in enumerate(pat):
                for i,ch in enumerate(row if sd<0 else row[::-1]):
                    X,Y=l+i,cy-len(pat)//2+j
                    if ch!='.' and 0<=X<w and 0<=Y<h and mk[Y,X] and Dm[Y,X]<e@F+3:best[Y,X]=MI[{'o':col,'d':'dark','h':'hair','w':'white'}[ch]];Nm.reshape(h,w,3)[Y,X]=KEY
    return dict(mask=mask.reshape(sh),mat=best,N=Nm.reshape(h,w,3).astype(F32),P=Pm.reshape(h,w,3).astype(F32),D=(Pm@F).reshape(sh))
BAY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16
def bayer(h,w): return np.tile(BAY,(h//4+1,w//4+1))[:h,:w]
def edges(G,dth=2.5):
    """внутренние контуры по разрыву глубины/материала"""
    D=np.where(G['mask'],G['D'],-1e4);e=np.zeros(D.shape,bool);mt=np.zeros(D.shape,bool)
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
        n=np.roll(D,(dy,dx),(0,1));nm=np.roll(G['mat'],(dy,dx),(0,1));ok=np.roll(G['mask'],(dy,dx),(0,1))
        e|=(n-D>dth)&ok
        if dy==1:mt|=(nm!=G['mat'])&ok&(n>=D-.2)
    return e&G['mask'],mt&G['mask']
def texture(G,lut=None):
    m=np.ones(G['mask'].shape,F32);mat2=G['mat'].copy()
    for i in np.unique(G['mat'][G['mask']]):
        t=MATS[i]['tex']
        if t is None:continue
        s=G['mask']&(G['mat']==i);k,o=t(G['P'][s],G['N'][s]);m[s]=k
        if o is not None:mat2[s]=np.where(o>=0,o,i)
    G['m']=m;G['mat']=mat2;return G
def shade(G,outline=True,ao=True):
    h,w=G['mask'].shape;img=np.zeros((h,w,4),np.uint8);N=G['N']
    d=np.maximum(N@KEY,0);rim=np.maximum(N@RIM,0)
    v=.17+.62*d+.10*np.maximum(N[...,2],0)
    H=KEY+F;H=H/np.linalg.norm(H);sp=np.maximum(N@H,0)**18
    if 'm' in G:v=v*G['m']
    e,mt=edges(G)
    for i in np.unique(G['mat'][G['mask']]):
        s=G['mask']&(G['mat']==i);M=MATS[i];r=M['ramp'];n=len(r)
        if M['emit']: k=np.clip(((.45+.6*d[s])*(G['m'][s] if 'm' in G else 1)*n).astype(int),0,n-1)
        else:
            q=v[s]+M['spec']*sp[s];q=np.where((rim[s]>.62),q+.16,q)
            k=np.clip((q*n).astype(int),0,n-1);k=np.where(mt[s],np.maximum(k-1,0),k);k=np.where(e[s],0,k)
        img[s,:3]=r[k];img[s,3]=255
    if outline:
        a=G['mask'];o=np.zeros_like(a)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):o|=np.roll(a,(dy,dx),(0,1))
        o&=~a;img[o]=OUT+(255,)
    return img
def sprite(prims,w=96,h=96,ox=48,oy=78,scale=1.,ss=3,yaw=0.,outline=True,tilt=-.16):
    M=rz(yaw)@ry(tilt);G=trace(xf(prims,M),-ox,-oy,w,h,ss,scale)
    if G is None:return np.zeros((h,w,4),np.uint8)
    # текстуры считаем в локальных координатах модели
    W=G['P'];WN=G['N'];G['P']=W@M;G['N']=WN@M;texture(G);G['P']=W;G['N']=WN
    return shade(G,outline)
def up(img,k): return Image.fromarray(img).resize((img.shape[1]*k,img.shape[0]*k),0)
# ---------- материалы
mat('steel','14141f 2a2c3d 454a60 6c7489 9aa6b4 d3dee0',.45)
mat('dsteel','0f0e18 1d1c2b 323347 4d5066 70778a a3adb5',.4)
mat('rust','170d10 331a18 57291f 823e27 a85f38 cf9257',.15)
mat('gold','241016 54281d 8d4f22 c98a33 efc659 fff0a8',.4)
mat('red','1b0712 3c0d1b 6b1522 9c2329 c8403a e8735a')
mat('dred','12060f 270a17 47101d 6b1a24 8d2c2e b04a3f')
mat('white','231f2e 4b4654 7f7a7c b5ad9f ddd3b8 f7efd5')
mat('bone','21161c 4a332f 7d6049 b3976b dcc795 f5ebc4')
mat('blue','0b0d22 151c42 223369 31529a 4a7fc4 86b8e4')
mat('purple','110a22 24123f 3f1f66 5f338f 8657b5 b98cd9')
mat('green','0a1216 14241f 21402b 366239 5a8a48 92b461')
mat('dgreen','0a0f14 121d1c 1e3027 304834 4b6542 748656')
mat('black','08070e 11101b 1d1a2a 2c283c 423d53 615c70')
mat('leather','150c10 2c1818 4a2a20 6f432c 966240 bd8c5c')
mat('dleather','0f090e 1e1216 34201f 4e3229 6d4a38 8c6850')
mat('skin','2c131b 5a2a2b 8f4b3b c27a56 e2a678 f6cfa1')
mat('paleskin','1c1826 3a3446 625a6b 928a90 bfb8b1 dfdccb')
mat('gob','101a12 1f3518 345623 527d31 7aa542 acc95f')
mat('hair','1b0c0c 3b1812 692c17 99481f c9702d e89b4b')
mat('fur','140f14 2a2022 453631 665145 8b735e b39a7c')
mat('wood','160c0e 2e1a16 4d2d1f 71462b 96653d b78a58')
mat('void','06040b 06040b 0b0713 0f0a1a 150f22 1d162d')
mat('slime','0a2a22 12503a 1e7d4b 3fb061 7be07c d1ffb0',.5)
mat('demon','16060f 320d18 5b1720 8a2728 b84533 de7a4a',.15)
mat('e_yel','c97a1c f2b632 ffe274 fffbd0',emit=1,pri=1)
mat('e_grn','1c9a4a 45e06a a4ff8c f2ffd8',emit=1,pri=1)
mat('e_blu','2f62d8 52a8ff a6e4ff f0fdff',emit=1,pri=1)
mat('e_pur','7a2fd0 b25cff dfa2ff fdeaff',emit=1,pri=1)
mat('e_red','a3101c ee2c24 ff7044 ffd09a',emit=1,pri=1)
mat('e_y2','f0b02a ffd84e',emit=1,pri=1)
mat('e_g2','2fd858 7dff7a',emit=1,pri=1)
mat('e_b2','45a0ff 8fdcff',emit=1,pri=1)
mat('e_r2','e8261f ff4a34',emit=1,pri=1)
mat('dark','050308 050308 07050c 0b0811',pri=.12)
def zig(P,N):
    a=np.arctan2(P[:,1],P[:,0])*11;z=P[:,2]
    b=np.abs(((a/np.pi)%2)-1)*3.2;w=(np.abs(z-3.2-b)<1.1)|(z<1.6)
    return np.ones(len(P)),np.where(w,MI['gold'],-1)
mat('robezig','110a22 24123f 3f1f66 5f338f 8657b5 b98cd9',tex=zig)
def trim(P,N):
    return np.ones(len(P)),np.where(P[:,2]<3.2,MI['gold'],-1)
mat('wtrim','231f2e 4b4654 7f7a7c b5ad9f ddd3b8 f7efd5',tex=trim)
def tat(P,N): # рваный/грязный низ
    return np.where(P[:,2]+3*h2(P[:,0]/2,P[:,1]/2)<7,.72,1.),None
mat('tatter','08070e 11101b 1d1a2a 2c283c 423d53 615c70',tex=tat)
def crossf(P,N):
    y=np.abs(P[:,1]);z=P[:,2];c=((y<1.1)&(z<33)&(z>12))|((np.abs(z-27)<1.2)&(y<4));c&=P[:,0]>0
    return np.ones(len(P)),np.where(c,MI['gold'],-1)
mat('crosstab','231f2e 4b4654 7f7a7c b5ad9f ddd3b8 f7efd5',tex=crossf)
def blood(P,N):
    n=fbm(P[:,1]*.45+3,P[:,2]*.45,5);return np.ones(len(P)),np.where(n>.63,MI['dred'],-1)
mat('bsteel','14141f 2a2c3d 454a60 6c7489 9aa6b4 d3dee0',.45,tex=blood)
