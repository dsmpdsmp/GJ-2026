# -*- coding: utf-8 -*-
"""Анимированные задники главного меню: три сцены от первого лица в мире игры, в духе рисованного пиксель-арта.
Это маленький трёхмерный рендер: камера-обскура, грани домов и стен с текстурами в мировых координатах,
стволы-цилиндры, листва из шаров, точечные источники (огонь, окна, фонарь), туман по глубине, отражения в воде,
лучи света. Сцена режется по глубине на слои (дальний, средний, ближний) - в игре они сдвигаются с разной силой,
и получается живой дрейф камеры. Потом всё сводится к палитре сцены с упорядоченным дизером.
  forest  - осенний лес в тумане, на тропе стоит культист Чёрного Рога
  village - горящая деревня в сумерках, вид с холма с опушки соснового бора
  city    - ночной город за рекой, вид с набережной у фонаря
python menu_bg.py [папка assets] [сцены через запятую]"""
import sys,os,math,numpy as np
from PIL import Image,ImageDraw
SS=2;W0,H0=520,290;W,H=W0*SS,H0*SS
BAYER=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.-.47

# ---------------- шум
def _hash(ix,iy,s):
    h=(ix*374761393+iy*668265263+s*1442695040)&0xffffffff;h=(h^(h>>13))*1274126177&0xffffffff;return ((h^(h>>16))&0xffff)/65535.
def vnoise(x,y,s=0):
    x=np.asarray(x,float);y=np.asarray(y,float)
    ix=np.floor(x).astype(np.int64);iy=np.floor(y).astype(np.int64);fx=x-ix;fy=y-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy)
    a=_hash(ix,iy,s);b=_hash(ix+1,iy,s);c=_hash(ix,iy+1,s);d=_hash(ix+1,iy+1,s)
    return a+(b-a)*fx+(c-a)*fy+(a-b-c+d)*fx*fy
def fbm(x,y,s=0,o=4):
    t=0.;a=.5;f=1.
    for i in range(o):t=t+a*vnoise(np.asarray(x)*f,np.asarray(y)*f,s+i*17);f*=2.03;a*=.5
    return t/(1-.5**o)
def C(h):h=h.lstrip('#');return np.array([int(h[i:i+2],16) for i in(0,2,4)],float)/255.
def ramp(cols,t):
    cols=[C(c) if isinstance(c,str) else np.asarray(c,float) for c in cols];t=np.clip(np.asarray(t,float),0,1)*(len(cols)-1)
    i=np.clip(np.floor(t).astype(int),0,len(cols)-2);f=(t-i)[...,None];A=np.stack(cols);return A[i]*(1-f)+A[i+1]*f
def nrm(v):v=np.asarray(v,float);return v/np.linalg.norm(v)
def nrma(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def sstep(a,b,x):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)

# ---------------- сцена
class Scene:
    def __init__(s,cam,f,hz,bands,dens,sun,suncol,amb,fogfn,extra=()):
        s.cam=np.array(cam,float);s.f=f*SS;s.hz=hz*SS;s.cx=260*SS
        s.L=nrm(sun);s.suncol=np.array(suncol,float);s.amb=np.array(amb,float);s.dens=dens;s.bands=bands
        s.lay={}
        for n in [b[0] for b in bands]+['sky']+list(extra):s.lay[n]=[np.zeros((H,W,3)),np.zeros((H,W)),np.full((H,W),1e9)]
        s.glow=np.zeros((H,W,3));s.lights=[];s.shadow=None
        yy,xx=np.mgrid[0:H,0:W]+.5;s.YY,s.XX=yy,xx;s.fog=fogfn(s,yy,xx)
    def proj(s,p):d=np.asarray(p,float)-s.cam;z=max(d[2],1e-3);return np.array([s.cx+s.f*d[0]/z,s.hz-s.f*d[1]/z,d[2]])
    def band(s,z):
        for n,zm in s.bands:
            if z<zm:return n
        return s.bands[-1][0]
    def grid(s,x0,y0,x1,y1):
        x0=max(0,int(math.floor(x0)));y0=max(0,int(math.floor(y0)));x1=min(W,int(math.ceil(x1))+1);y1=min(H,int(math.ceil(y1))+1)
        if x1<=x0 or y1<=y0:return None
        return x0,y0,x1,y1,s.YY[y0:y1,x0:x1],s.XX[y0:y1,x0:x1]
    def ray(s,yy,xx):return np.stack([(xx-s.cx)/s.f,(s.hz-yy)/s.f,np.ones_like(xx)],-1)
    def put(s,name,x0,y0,m,col,z,fog=True):
        L=s.lay[name];sl=(slice(y0,y0+m.shape[0]),slice(x0,x0+m.shape[1]));zb=L[2][sl];w=m&(z<zb)
        if not w.any():return
        if fog:
            t=(1-np.exp(-np.maximum(z,0)*s.dens))[...,None];col=col*(1-t)+s.fog[sl]*t
        L[0][sl][w]=col[w];L[1][sl][w]=1;zb[w]=z[w]
    def light(s,P,N,alb,rim=0.,trans=0.,shade=True):
        ndl=np.clip((N*s.L).sum(-1),0,1)
        sh=s.shadow(P) if (s.shadow is not None and shade) else 1.
        c=s.amb*(.6+.4*N[...,1])[...,None]+s.suncol*(ndl*sh)[...,None]
        for lp,lc,lr in s.lights:
            d=np.asarray(lp,float)-P;dist=np.linalg.norm(d,axis=-1)+1e-6
            if dist.min()>lr*7:continue
            nd=np.clip((N*d).sum(-1)/dist,0,1)*.75+.25;att=1/(1+(dist/lr)**2)
            c=c+np.asarray(lc,float)*(att*nd)[...,None]
        out=alb*c
        if rim or trans:
            V=nrma(s.cam-P);bk=np.clip(-(V*s.L).sum(-1),0,1)**.7;nv=np.abs((N*V).sum(-1))
            if rim:out=out+s.suncol*(rim*(1-nv)**3*bk)[...,None]*(.4+alb)
            if trans:out=out+alb*s.suncol*(trans*(1-nv)**1.5*bk)[...,None]
        return out
    # --- примитивы
    def face(s,pts,alb,N=None,layer=None,emis=None,two=False,rim=0.,glow=None):
        pts=np.asarray(pts,float)
        if N is None:N=nrm(np.cross(pts[1]-pts[0],pts[2]-pts[0]))
        c=pts.mean(0)
        if np.dot(N,c-s.cam)>0:
            if not two:return
            N=-N
        pr=np.array([s.proj(p) for p in pts])
        if (pr[:,2]<.3).any():return
        g=s.grid(pr[:,0].min()-1,pr[:,1].min()-1,pr[:,0].max()+1,pr[:,1].max()+1)
        if g is None:return
        x0,y0,x1,y1,yy,xx=g;im=Image.new('L',(x1-x0,y1-y0));ImageDraw.Draw(im).polygon([(p[0]-x0,p[1]-y0) for p in pr],fill=255);m=np.array(im)>0
        if not m.any():return
        R=s.ray(yy,xx);den=R@N;den=np.where(np.abs(den)<1e-6,-1e-6,den);t=np.dot(pts[0]-s.cam,N)/den;P=s.cam+R*t[...,None]
        Nn=np.broadcast_to(N,P.shape).copy();a=alb(P,Nn)
        if isinstance(a,tuple):a,Nn=a
        col=s.light(P,Nn,a,rim)
        if emis is not None:
            e=emis(P);col=col+e
            if glow is not None:s.glow[y0:y1,x0:x1]+=np.where(m[...,None],e*glow,0)
        s.put(layer or s.band(c[2]),x0,y0,m,col,t)
    def box(s,c,size,alb,yaw=0.,layer=None,rim=0.,top=None):
        """прямоугольный брусок: c - центр основания"""
        w,h,d=size;ca,sa=math.cos(yaw),math.sin(yaw)
        def P(lx,ly,lz):return np.array([c[0]+lx*ca-lz*sa,c[1]+ly,c[2]+lx*sa+lz*ca])
        a,b=w/2,d/2;lay=layer or s.band(c[2])
        F=[[P(-a,0,-b),P(-a,h,-b),P(a,h,-b),P(a,0,-b)],[P(a,0,-b),P(a,h,-b),P(a,h,b),P(a,0,b)],[P(a,0,b),P(a,h,b),P(-a,h,b),P(-a,0,b)],[P(-a,0,b),P(-a,h,b),P(-a,h,-b),P(-a,0,-b)],[P(-a,h,-b),P(-a,h,b),P(a,h,b),P(a,h,-b)]]
        for i,f in enumerate(F):s.face(f,top if (i==4 and top is not None) else alb,layer=lay,rim=rim)
    def capsule(s,p0,p1,r0,r1,alb,layer=None,rim=0.,trans=0.):
        p0=np.asarray(p0,float);p1=np.asarray(p1,float)
        if p0[2]-s.cam[2]<.3 or p1[2]-s.cam[2]<.3:return
        a=s.proj(p0);b=s.proj(p1);ra=r0*s.f/a[2];rb=r1*s.f/b[2];rm=max(ra,rb)+1
        g=s.grid(min(a[0],b[0])-rm,min(a[1],b[1])-rm,max(a[0],b[0])+rm,max(a[1],b[1])+rm)
        if g is None:return
        x0,y0,x1,y1,yy,xx=g;dx,dy=b[0]-a[0],b[1]-a[1];L2=max(dx*dx+dy*dy,1e-6)
        t=np.clip(((xx-a[0])*dx+(yy-a[1])*dy)/L2,0,1);px=a[0]+dx*t;py=a[1]+dy*t;rs=np.maximum(ra+(rb-ra)*t,.35)
        dist=np.hypot(xx-px,yy-py);m=dist<rs
        if not m.any():return
        perp=((xx-px)*(-dy)+(yy-py)*dx)/math.sqrt(L2);u=np.clip(perp/rs,-1,1)
        A=p0+(p1-p0)*t[...,None];rad=r0+(r1-r0)*t;dv=nrma(A-s.cam);ax=nrm(p1-p0)
        side=nrma(np.cross(ax,dv))
        # сторона на экране: side должен смотреть туда же, куда экранный перпендикуляр (-dy,dx)
        mid=(p0+p1)/2;sd=nrm(np.cross(ax,nrm(mid-s.cam)));q0=s.proj(mid);q1=s.proj(mid+sd*.05)
        sgn=1. if ((q1[0]-q0[0])*(-dy)+(q1[1]-q0[1])*dx)>=0 else -1.
        N=nrma(side*sgn*u[...,None]-dv*np.sqrt(np.clip(1-u*u,0,1))[...,None]);P=A+N*rad[...,None]
        al=alb(P,u) if callable(alb) else np.broadcast_to(alb,P.shape)
        col=s.light(P,N,al,rim,trans)
        s.put(layer or s.band((p0[2]+p1[2])/2),x0,y0,m,col,P[...,2])
    def ball(s,c,r,alb,layer=None,rim=0.,trans=0.,rough=0.,seed=0,sq=1.,speck=0.,shade=True,cn=None):
        c=np.asarray(c,float)
        if c[2]-s.cam[2]-r<.3:return
        p=s.proj(c);rs=r*s.f/p[2]
        if rs<.4:return
        g=s.grid(p[0]-rs-1,p[1]-rs*sq-1,p[0]+rs+1,p[1]+rs*sq+1)
        if g is None:return
        x0,y0,x1,y1,yy,xx=g;dx=(xx-p[0])/rs;dy=(yy-p[1])/(rs*sq);d2=dx*dx+dy*dy
        lim=1-rough*vnoise(xx*2.2/SS,yy*2.2/SS,seed) if rough else 1.
        m=d2<lim
        if not m.any():return
        nz=np.sqrt(np.clip(1-d2,0,1));N=nrma(np.stack([dx,-dy,-nz],-1));P=c+N*r
        if cn is not None:N=nrma(N*(1-cn[1])+nrma(P-np.asarray(cn[0],float))*cn[1])
        al=alb(P) if callable(alb) else np.broadcast_to(np.asarray(alb,float),P.shape)
        if speck:al=al*(1-speck/2+speck*_hash(xx.astype(np.int64)//SS,yy.astype(np.int64)//SS,seed)[...,None])
        col=s.light(P,N,al,rim,trans,shade)
        s.put(layer or s.band(c[2]),x0,y0,m,col,P[...,2])
    def ground(s,alb,y0=0.,zmin=0.,zmax=1e9,layer=None,keep=None,emis=None):
        r0=int(s.hz)+1
        yy,xx=s.YY[r0:],s.XX[r0:];z=s.f*(s.cam[1]-y0)/(yy-s.hz);x=s.cam[0]+(xx-s.cx)*z/s.f
        P=np.stack([x,np.full_like(x,y0),z+s.cam[2]],-1);m=(z>=zmin)&(z<zmax)
        if keep is not None:m&=keep(P)
        Nn=np.zeros_like(P);Nn[...,1]=1
        a=alb(P,Nn)
        if isinstance(a,tuple):a,Nn=a
        col=s.light(P,Nn,a)
        if emis is not None:col=col+emis(P)
        if layer:s.put(layer,0,r0,m,col,z);return
        zl=0
        for n,zm in s.bands:s.put(n,0,r0,m&(z>=zl)&(z<zm),col,z);zl=zm
    def wall2d(s,z,xs,tops,base,alb,layer=None):
        """плоский силуэт (дальние холмы и лес) на глубине z: вершины по x с высотами"""
        pts=[(xs[0],base,z)]+[(x,y,z) for x,y in zip(xs,tops)]+[(xs[-1],base,z)]
        s.face(pts,alb if callable(alb) else flat(alb),N=np.array([0,0,-1.]),layer=layer,two=True)
    def addglow(s,p,r,col,k=1.):
        q=s.proj(p);rs=r*SS
        g=s.grid(q[0]-rs*3,q[1]-rs*3,q[0]+rs*3,q[1]+rs*3)
        if g is None:return
        x0,y0,x1,y1,yy,xx=g;d=np.hypot(xx-q[0],yy-q[1])/rs;s.glow[y0:y1,x0:x1]+=np.asarray(col,float)*(k*np.exp(-d*d*.5)+k*.35*np.exp(-d*.9))[...,None]
    def flame(s,base,hgt,wid,seed,layer):
        """язык пламени (светится сам, без освещения)"""
        q=s.proj(base);sc=s.f/q[2];hs=hgt*sc;ws=wid*sc
        g=s.grid(q[0]-ws*1.4,q[1]-hs*1.1,q[0]+ws*1.4,q[1]+ws*.3)
        if g is None:return
        x0,y0,x1,y1,yy,xx=g;v=(q[1]-yy)/hs
        xc=q[0]+np.sin(v*5+seed)*ws*.25*v;w=ws*np.clip(1-v,0,1)**.65*(.55+.45*np.sin(v*2.5+seed*.7))
        n=fbm((xx-q[0])/ws*1.6+seed*7,v*2.2-seed,int(seed*13)%997,3)
        dd=np.abs(xx-xc)/np.maximum(w,1e-3);m=(v>-.08)&(dd<.55+.9*n)&(v<1.05)
        if not m.any():return
        heat=np.clip((1-v)*1.3*(1-dd*.6)+(n-.5)*.4,0,1)
        col=ramp(['5a0c06','b02a10','e86020','ffa83a','ffe08a','fff8d8'],heat**.9)
        z=np.full(xx.shape,q[2]-.3)
        L=s.lay[layer];sl=(slice(y0,y1),slice(x0,x1));w_=m&(z<L[2][sl]+2.)
        L[0][sl][w_]=col[w_];L[1][sl][w_]=1;L[2][sl][w_]=z[w_]
    # --- выход
    def bake(s,order,glow_k=1.,ncol=80):
        """слои -> 1x, общая палитра сцены, дизер"""
        out={}
        for n in s.lay:
            rgb,a,_=s.lay[n]
            if n=='sky':a=np.ones_like(a)
            pa=(rgb*a[...,None]).reshape(H0,SS,W0,SS,3).sum((1,3));aa=a.reshape(H0,SS,W0,SS).mean((1,3))
            col=pa/np.maximum(aa*SS*SS,1e-6)[...,None]
            out[n]=[np.clip(col,0,1),aa>.45]
        comp=np.zeros((H0,W0,3))
        for n in order:
            if n in out:c,a=out[n];comp[a]=c[a]
        pal=_palette(comp,ncol)
        res={}
        for n,(c,a) in out.items():
            q=_quant(c,pal);o=np.zeros((H0,W0,4),np.uint8);o[...,:3]=q;o[...,3]=a*255
            res[n]=o
        g=s.glow.reshape(H0,SS,W0,SS,3).mean((1,3))*glow_k;mx=g.max(-1);ga=np.clip(mx,0,1);gc=g/np.maximum(mx,1e-6)[...,None]
        o=np.zeros((H0,W0,4),np.uint8);o[...,:3]=np.clip(gc*255,0,255);o[...,3]=np.floor(ga*10)/10*255;res['glow']=o
        res['_comp']=comp;res['_pal']=pal
        return res
def _palette(comp,n):
    im=Image.fromarray((np.clip(comp,0,1)*255).astype(np.uint8)).quantize(n,method=Image.Quantize.MEDIANCUT)
    return np.array(im.getpalette()[:n*3],float).reshape(-1,3)
def _quant(c,pal):
    yy,xx=np.mgrid[0:H0,0:W0];v=c*255+BAYER[yy%4,xx%4][...,None]*12
    best=np.zeros((H0,W0),int);bd=np.full((H0,W0),1e18)
    for i,p in enumerate(pal):
        d=((v-p)**2).sum(-1);w=d<bd;bd[w]=d[w];best[w]=i
    return pal[best].astype(np.uint8)
def godrays(src,mask,steps=48,decay=.965,k=1.):
    """лучи: радиальное размытие ярких просветов к источнику"""
    yy,xx=np.mgrid[0:H0,0:W0].astype(float);acc=np.zeros((H0,W0));w=1.;tot=0
    for i in range(steps):
        t=i/steps*.85;sx=np.clip((xx+(src[0]-xx)*t).astype(int),0,W0-1);sy=np.clip((yy+(src[1]-yy)*t).astype(int),0,H0-1)
        acc+=mask[sy,sx]*w;tot+=w;w*=decay
    return np.clip(acc/tot*k,0,1)

# ---------------- материалы
def bark(base='3a2c26',dark='1a1210',lite='6a5446',moss=True):
    def f(P,u):
        th=np.arcsin(np.clip(u,-1,1));g=vnoise(th*9+P[...,0]*3,P[...,1]*.9,5);g2=vnoise(th*16+P[...,2]*3,P[...,1]*2.2,7);n=fbm(P[...,1]*2.5,th*2+P[...,2],6,3)
        t=np.clip(.55+(n-.5)*1.1-(g>.6)*.4-(g2>.7)*.25,0,1);c=ramp([dark,base,lite],t)
        if moss:
            mm=(fbm(th*2+P[...,0],P[...,1]*.8,8,3)>.6)&(P[...,1]<3.5-1.5*np.abs(u));c=np.where(mm[...,None],ramp(['1e2412','34401c','4e5a26'],t),c)
        return c
    return f
def flat(c):
    c=C(c) if isinstance(c,str) else np.asarray(c,float)
    return lambda P,N=None:np.broadcast_to(c,P.shape)

# ================= осенний лес и культист
def forest():
    def fogfn(s,yy,xx):
        sp=s.proj(s.cam+s.L*100);d=np.hypot((xx-sp[0])*.8,yy-sp[1])/(H*1.2)
        return ramp(['fff6e0','f2e6cc','dccfb4','b8b0a0','8e8c84'],np.clip(d,0,1))
    s=Scene((0,1.65,0),300,122,[('near',6.),('mid',17.),('far',1e9)],.045,(.22,.62,1),np.array([1.0,.82,.58])*1.35,np.array([.62,.58,.54])*.62,fogfn)
    xp=lambda z:3.1*(np.maximum(z,0)/12.)**1.45
    s.shadow=lambda P:.15+.85*sstep(.42,.6,fbm(P[...,0]*.32+P[...,1]*.18,P[...,2]*.32+P[...,1]*.25,9,3))
    s.lay['sky'][0][:]=s.fog
    cx,cz=float(xp(12.)),12.
    def galb(P,N):
        x,z=P[...,0],P[...,2];d=np.abs(x-xp(z));pw=.75+.04*z
        n1=fbm(x*.55,z*.55,1,4);n2=vnoise(x*6.5,z*6.5,2);n3=vnoise(x*13,z*13,3)
        leaves=ramp(['3a0e0a','6a1a10','9a2e14','c24a1c','dc7428','e8a040'],np.clip(n1*.85+n2*.45-.3+(n3>.8)*.15,0,1))
        dirt=ramp(['3e2c20','5a4430','7a6046','94785a'],fbm(x*1.4,z*1.4,4,3)*.9+n3*.15)
        pm=np.clip((pw-d)/.35+(n2-.5)*1.4,0,1)*(n2<.74)
        a=leaves*(1-pm[...,None])+dirt*pm[...,None]
        sh=1-.75*np.exp(-(((x-cx)/.42)**2+((z-cz+.9)/1.5)**2))
        return a*sh[...,None]
    s.ground(galb)
    rng=np.random.default_rng(11);T=[(-2.4,2.9,.5),(2.7,3.6,.46),(1.5,8.,.3),(5.6,9.5,.36),(-1.6,10.,.3),(7.6,15.,.4),(1.4,17.,.3),(-4.,7.,.38),(10.,22.,.5)]
    while len(T)<120:
        x,z=rng.uniform(-34,40),rng.uniform(4,80)
        if abs(x-xp(z))<1.6+z*.03 or (abs(x)<3 and z<12):continue
        T.append((x,z,rng.uniform(.16,.42)))
    for i,(x,z,r) in enumerate(T):
        lean=rng.uniform(-.6,.6)
        s.capsule((x,-.3,z),(x+lean,26,z+rng.uniform(-.5,.5)),r,r*.55,bark('4a3428','140c0a','7a6450'),rim=1.6)
        s.capsule((x,-.2,z),(x+lean*.02,.7,z),r*1.45,r*1.02,bark('4a3428','140c0a','7a6450'),rim=1.2)
        if z<45:
            for k in range(rng.integers(1,4)):
                y=rng.uniform(4,9);sd=rng.choice([-1,1]);ln=rng.uniform(1.2,3.)
                s.capsule((x+lean*y/26,y,z),(x+lean*y/26+sd*ln,y+ln*.6,z+rng.uniform(-1,1)),r*.35,r*.12,bark(),rim=1.2)
    leafc=[['6a1a12','a2281a','d0461f','f07a2c','ffb04a'],['7a2a12','b4501c','e07e28','f8b040','ffd870'],['5a1412','8e2218','c03a20','e8642a','f8984a']]
    def bush(x,y,z,R,n,pal,seed,layer=None,sq=.8,tr=1.6,rmin=.14,rmax=.3):
        rr=np.random.default_rng(seed)
        for j in range(n):
            a=rr.uniform(0,6.283);b=rr.uniform(-1,1);rad=R*rr.uniform(0,1)**.5
            p=(x+math.cos(a)*rad*math.sqrt(1-b*b),y+b*rad*sq,z+math.sin(a)*rad*math.sqrt(1-b*b))
            hi=(b+1)/2   # верх кроны светлее
            k=int(np.clip(rr.normal(1.2+hi*2.2,.8),0,len(pal)-1))
            s.ball(p,rr.uniform(rmin,rmax),C(pal[k]),rim=.8,trans=tr,rough=.55,seed=int(rr.integers(1,99999)),speck=.7,shade=False,layer=layer,cn=((x,y,z),.8))
    for i,(x,z,r) in enumerate(T):
        if z>60:continue
        rr=np.random.default_rng(100+i);nc=int(rr.integers(2,5)) if z>8 else 6;pal=leafc[i%3]
        for k in range(nc):
            ccx=x+rr.uniform(-2.8,2.8);ccy=rr.uniform(5.5,11) if z>6 else rr.uniform(3.6,6.8);ccz=z+rr.uniform(-1.5,1.5);R=rr.uniform(1.3,2.5)
            bush(ccx,ccy,ccz,R,int(min(260,4000/(z*z)+30)),pal,i*100+k,sq=.6,rmin=.03+.012*z,rmax=.07+.022*z)
    for i in range(28):
        z=rng.uniform(6.,30.);sd=rng.choice([-1,1]);x=xp(z)+sd*(rng.uniform(1.1,3.5)+z*.03)
        bush(x,.15,z,rng.uniform(.35,.6),22,['3a0c0a','6a1a12','9a2a16','c24a1c','d8782a'],5000+i,sq=.35,tr=1.4,rmin=.06,rmax=.13)
    cultist(s,(cx,0,cz),1.9)
    for i,(x,z) in enumerate(((-1.9,2.1),(-1.1,2.5),(1.9,2.3),(2.7,2.1),(-2.8,2.7))):
        bush(x,.3,z,.6,220,['1e0808','3a0c0c','5a1410','8a2214','b23e1c'],7000+i,layer='near',sq=.5,tr=.9,rmin=.03,rmax=.06)
    res=s.bake(['sky','far','mid','near'])
    comp=res['_comp'];lum=comp.mean(-1);sp=s.proj(s.cam+s.L*100)/SS
    rays=godrays((sp[0],sp[1]),(lum>.8).astype(float),k=2.2)
    o=np.zeros((H0,W0,4),np.uint8);o[...,:3]=(C('fff0c8')*255).astype(np.uint8);o[...,3]=np.floor(rays*6)/6*255;res['rays']=o
    return res,'forest'

def cultist(s,base,hgt):
    """фигура в балахоне с капюшоном и чёрными рогами; стоит против света"""
    q=s.proj(base);sc=s.f/q[2];Hs=hgt*sc
    g=s.grid(q[0]-.6*sc,q[1]-Hs-.5*sc,q[0]+.6*sc,q[1]+.1*sc)
    x0,y0,x1,y1,yy,xx=g;v=(yy-(q[1]-Hs))/Hs
    pv=[0,.04,.09,.15,.2,.25,.32,.5,.72,.9,1.];ph=[0,.07,.15,.17,.15,.25,.3,.31,.34,.39,.42]
    hw=np.interp(v,pv,ph)*sc;xc=q[0]+np.interp(v,[0,.15,1],[.035,0,0])*sc
    bot=1-.02*(1+np.sin((xx-q[0])/sc*30))
    m=(np.abs(xx-xc)<hw)&(v>=0)&(v<=bot)
    nx=np.clip((xx-xc)/np.maximum(hw,1e-3),-1,1)
    fold=np.where(v>.45,.35*np.sin((xx-xc)/sc*19+v*4)*np.clip((v-.45)*2.5,0,1),0)
    nx2=np.clip(nx+fold,-.98,.98);ny=np.where(v<.2,(.2-v)*3,0)
    N=nrma(np.stack([nx2,ny,-np.sqrt(1-nx2**2)],-1))
    P=np.stack([base[0]+(xx-q[0])/sc,base[1]+(1-v)*hgt,np.full(xx.shape,float(base[2]))],-1)
    alb=ramp(['0c0a10','15121a','1e1a24'],fbm(xx/sc*3,yy/sc*3,71,2))
    col=s.light(P,N,alb,rim=2.2)
    fo=((xx-q[0]-.03*sc)/(.075*sc))**2+((yy-(q[1]-Hs+.13*Hs))/(.085*sc))**2<1
    col[fo]=C('030205')
    seam=(v>.5)&(np.abs(xx-q[0])<.02*sc);col[seam]*=.5
    sl=(v>.42)&(v<.47)&(np.abs(nx)<.85);col[sl]*=.55
    s.put(s.band(base[2]),x0,y0,m,col,P[...,2]-.4)
    for sd in(-1,1):
        pts=[(.07,-.09),(.19,.0),(.27,.12),(.25,.24),(.19,.3)]
        for i in range(len(pts)-1):
            a=pts[i];b=pts[i+1]
            s.capsule((base[0]+sd*a[0]+.03,base[1]+hgt+a[1],base[2]),(base[0]+sd*b[0]+.03,base[1]+hgt+b[1],base[2]),.045*(1-i/5),.045*(1-(i+1)/5)+.006,flat('2a2420'),rim=2.)

# ================= горящая деревня
def village():
    def fogfn(s,yy,xx):
        t=np.clip((yy-s.hz)/(-200*SS),0,1)
        return ramp(['e8784a','c84a3a','8a2c3a','4a1a30','221022'],t**.8)
    hill=5.5
    s=Scene((0,hill+1.7,0),300,100,[('near',8.),('mid',45.),('far',1e9)],.0055,(-.5,.12,1),np.array([1.,.45,.3])*.5,np.array([.42,.26,.36])*.7,fogfn,('fire0','fire1','fire2'))
    sky=s.lay['sky'][0];sky[:]=s.fog
    yy,xx=s.YY,s.XX;up=np.maximum(s.hz-yy,1);zc=s.f*120/up;xc=(xx-s.cx)*zc/s.f
    u=xc*.004;v=zc*.004;wu=u+fbm(u*.6,v*.6,31,3)*1.6;wv=v+fbm(u*.6+5,v*.6,32,3)*1.6
    dn=fbm(wu,wv,30,5);dl=fbm(wu,wv-.08,30,5);dens=sstep(.42,.62,dn)*(yy<s.hz)
    lit=np.clip((dn-dl)*9+.3,0,1)*np.clip(1-(s.hz-yy)/(160*SS),0,1)
    cc=ramp(['1a0c1c','3a1628','6a2430','b04a34','f08a4a'],np.clip(lit*.9+(1-np.clip((s.hz-yy)/(120*SS),0,1))*.35,0,1))
    sky[:]=sky*(1-dens[...,None]*.92)+cc*(dens[...,None]*.92)
    rr=np.random.default_rng(4)
    for k,(z,hb,amp) in enumerate(((420,10,26),(300,4,14),(200,1,8))):
        xs=np.linspace(-z*1.2,z*1.2,300);tops=hb+amp*fbm(xs*.004+k*9,np.zeros_like(xs),40+k,4)
        tops=tops+np.where(rr.random(300)<.85,rr.uniform(2,9,300)*(z/250),0)*((np.arange(300)%2)==1)
        s.wall2d(z,xs,tops,-5,['2a1426','3a1a2c','4a2030'][k])
    VX=lambda z:.5+.08*(z-16)
    def galb(P,N):
        x,z=P[...,0],P[...,2];n=fbm(x*.3,z*.3,50,4);n2=vnoise(x*3,z*3,51)
        a=ramp(['24121a','3a1c1e','523024','6a4428'],n*.9+n2*.2)
        rd=np.abs(x-VX(z))<2.+(n2-.5)*1.;a=np.where(rd[...,None],ramp(['3a2a26','5a4436','6e5440'],n2),a)
        return a
    crest=lambda x:3.6+.5*np.sin(np.asarray(x)*.5)+.6*fbm(np.asarray(x)*.6,0*np.asarray(x),53,2)
    houses=[(-9,22,.3,7,5,3.2,True),(8,24,-.35,7.5,5.5,3.3,False),(-1,33,-.05,6.5,5,3.,True),(-18,32,.45,7,5,3.,False),(16,37,-.2,7,5,3.2,True),
            (-11,43,.15,6.5,5,3.,False),(7,47,.05,7,5,3.,True),(24,51,-.3,7,5,3.,False),(-23,53,.3,7,5,3.,True),(-3,59,-.2,7,5,3.,False),(13,65,.2,6.5,5,3.,True),
            (30,69,-.1,6,5,3.,False),(-15,71,.1,6,5,3.,False),(4,77,0,6,5,3.,False)]
    for i,(x,z,yw,w,d,h,burn) in enumerate(houses):
        if burn:s.lights.append(((x,h+2.5,z),(4.2,1.7,.55),7.5))
    s.ground(galb,y0=0.,zmin=8)
    for i,(x,z,yw,w,d,h,burn) in enumerate(houses):izba(s,x,z,yw,w,d,h,burn,i)
    church(s,-21,92)
    for (xa,za,xb,zb) in((-26,20,-36,90),(30,24,42,90)):   # частокол по краям села
        n=int(math.hypot(xb-xa,zb-za)/.34)
        for k in range(n):
            t=k/n;x=xa+(xb-xa)*t;z=za+(zb-za)*t;hh=3.2+.4*math.sin(k*1.7);r=.17
            s.capsule((x,-.2,z),(x,hh,z),r,r*.95,flat('3a2418'),rim=.5)
            s.capsule((x,hh,z),(x,hh+.45,z),r*.95,.02,flat('3a2418'),rim=.5)
    def halb(P,N):
        x,z=P[...,0],P[...,2];n=fbm(x*.8,z*.8,60,4);n2=vnoise(x*5,z*5,61)
        return ramp(['140a10','24121a','3a1a1c','5a2a20'],n*.8+n2*.3)
    s.ground(halb,y0=hill,zmax=40,keep=lambda P:P[...,2]<crest(P[...,0]))
    rng=np.random.default_rng(8)
    for i in range(1400):   # трава по гребню холма
        x=rng.uniform(-9,9);zc_=float(crest(x));z=zc_-rng.uniform(0,.5)
        hh=rng.uniform(.08,.32);b=rng.uniform(-.15,.15)
        s.capsule((x,hill-.05,z),(x+b,hill+hh,z+rng.uniform(-.1,.1)),.02,.004,flat(['1e0e12','2a1418','4a2018'][rng.integers(3)]),rim=1.6,layer='near')
    for i in range(160):
        x=rng.choice([-1,1])*rng.uniform(1.,3.);z=rng.uniform(2.,3.);hh=rng.uniform(.15,.4)
        s.capsule((x,hill-.05,z),(x+rng.uniform(-.2,.2),hill+hh,z),.012,.003,flat('1a0c10'),rim=1.,layer='near')
    def limb(p,dv,ln,r,dep,rr):
        e=(p[0]+dv[0]*ln,p[1]+dv[1]*ln,p[2]+dv[2]*ln);s.capsule(p,e,r,r*.65,bark('2a1a14','0e0808','5a3a28',False),rim=1.8,layer='near')
        if dep<=0:return
        for k in range(2 if dep>1 else 3):
            a=rr.uniform(-.9,.9);nd=nrm((dv[0]+a,dv[1]+rr.uniform(-.1,.5),dv[2]+rr.uniform(-.3,.3)))
            limb(e,nd,ln*rr.uniform(.55,.8),r*.65,dep-1,rr)
    for x,z,r,sd in((-2.5,3.6,.17,1),(2.9,4.,.15,-1)):   # мёртвые деревья на опушке
        rr=np.random.default_rng(int(abs(x)*10))
        s.capsule((x,hill-.3,z),(x+sd*.25,hill+2.6,z),r,r*.6,bark('2a1a14','0e0808','5a3a28',False),rim=1.8,layer='near')
        limb((x+sd*.25,hill+2.6,z),nrm((sd*.5,1,0)),1.2,r*.6,3,rr);limb((x+sd*.12,hill+1.5,z),nrm((-sd*1,.7,.2)),.9,r*.4,2,rr);limb((x+sd*.2,hill+2.,z),nrm((sd*1,.5,-.2)),1.,r*.4,2,rr)
    bx,bz=1.1,3.;tip=(bx,hill-.1,bz);top=(bx+.08,hill+.62,bz+.03)
    s.capsule(tip,top,.012,.035,flat('8a8a96'),rim=2.5,layer='near')
    s.capsule((top[0]-.2,top[1],top[2]),(top[0]+.2,top[1]+.02,top[2]),.025,.025,flat('6a5a3a'),rim=2,layer='near')
    s.capsule(top,(top[0]+.025,top[1]+.24,top[2]),.03,.028,flat('3a2014'),rim=1.5,layer='near')
    s.ball((top[0]+.03,top[1]+.28,top[2]),.045,C('8a7a4a'),rim=2,layer='near')
    for fr in range(3):
        for i,(x,z,yw,w,d,h,burn) in enumerate(houses):
            if not burn:continue
            rr=np.random.default_rng(i*7+fr*101)
            for k in range(10):
                lx=rr.uniform(-w*.45,w*.45);base=(x+lx*math.cos(yw),h+1.3+rr.uniform(-.3,.6),z+lx*math.sin(yw)-.5)
                s.flame(base,rr.uniform(2.,4.2)*(1.3 if abs(lx)<w*.2 else 1),rr.uniform(.7,1.2),rr.uniform(0,50),'fire%d'%fr)
    for i,(x,z,yw,w,d,h,burn) in enumerate(houses):
        if burn:s.addglow((x,h+2,z),260/z,(1.,.45,.12),.32)
    for i,(x,z,yw,w,d,h,burn) in enumerate(houses):
        if not burn:continue
        for k in range(60):
            t=k/59;p=(x+t*t*40,h+5+t*60,z+t*30);q=s.proj(p);rs=(2.5+t*13)*s.f/q[2]
            g=s.grid(q[0]-rs,q[1]-rs,q[0]+rs,q[1]+rs)
            if g is None:continue
            x0,y0,x1,y1,yy2,xx2=g;d_=np.hypot(xx2-q[0],yy2-q[1])/rs;m=d_<1-.45*vnoise(xx2/(rs*.35),yy2/(rs*.35),i*50+k)
            low=np.clip(1-t*2.5,0,1);c=ramp(['1c1018','34202a','5a3034'],np.clip(.5-(yy2-q[1])/rs*.4,0,1))+C('c85a2a')*low*.6
            al=(.3*(1-t*.6))*m*np.clip(1-d_,0,1)**.5;sk=s.lay['sky'][0][y0:y1,x0:x1];sk[:]=sk*(1-al[...,None])+c*al[...,None]
    res=s.bake(['sky','far','mid','fire0','near'])
    return res,'village'

def izba(s,x,z,yaw,w,d,h,burn,seed):
    ca,sa=math.cos(yaw),math.sin(yaw);rh=w*.42;ov=.5
    def P(lx,ly,lz):return np.array([x+lx*ca-lz*sa,ly,z+lx*sa+lz*ca])
    a,b=w/2,d/2;lay=s.band(z);rr=np.random.default_rng(seed)
    def inwin(au,Pw,wc,k=1.):return (np.abs(au-wc)<.38*k)&(Pw[...,1]>h*(.38-.06*(k-1)/.37))&(Pw[...,1]<h*(.72+.08*(k-1)/.37))
    def logs(o,along,wins):
        def f(Pw,N):
            fr=(Pw[...,1]/.3)%1;cur=(2*fr-1)
            Nn=nrma(N*np.sqrt(1-cur**2*.6)[...,None]+np.array([0,1,0])*(cur*.75)[...,None])
            g=fbm((Pw[...,0]+Pw[...,2])*2,Pw[...,1]*12,seed,2)
            col=ramp(['2a180e','4a2c18','6a4224','84582e'],np.clip(.35+(g-.5)*.8+.25*np.sqrt(1-cur**2),0,1))
            col=np.where(((fr<.07)|(fr>.95))[...,None],C('140a06'),col)
            if burn:col=col*.6
            au=((Pw-o)*along).sum(-1)
            for wc in wins:
                iw=inwin(au,Pw,wc);fw=inwin(au,Pw,wc,1.37)
                col=np.where((fw&~iw)[...,None],C('a89878')*(.5 if burn else 1),col);col=np.where(iw[...,None],C('0c0608'),col)
                Nn=np.where(fw[...,None],N,Nn)
            return col,Nn
        return f
    def emis(o,along,wins,on):
        def f(Pw):
            au=((Pw-o)*along).sum(-1);e=np.zeros(Pw.shape)
            if not on:return e
            for wc in wins:e=e+inwin(au,Pw,wc)[...,None]*np.array([1.6,.7,.2])*(2. if burn else 1.)
            return e
        return f
    walls=[([P(-a,0,-b),P(-a,h,-b),P(a,h,-b),P(a,0,-b)],P(-a,0,-b),nrm(P(a,0,-b)-P(-a,0,-b)),w),([P(a,0,-b),P(a,h,-b),P(a,h,b),P(a,0,b)],P(a,0,-b),nrm(P(a,0,b)-P(a,0,-b)),d),
           ([P(a,0,b),P(a,h,b),P(-a,h,b),P(-a,0,b)],P(a,0,b),nrm(P(-a,0,b)-P(a,0,b)),w),([P(-a,0,b),P(-a,h,b),P(-a,h,-b),P(-a,0,-b)],P(-a,0,b),nrm(P(-a,0,-b)-P(-a,0,b)),d)]
    on=burn or rr.random()<.5
    for pts,o,al,ln in walls:
        wins=[ln*.3,ln*.7] if ln>6 else [ln*.5]
        s.face(pts,logs(o,al,wins),layer=lay,emis=emis(o,al,wins,on),glow=.25,rim=.3)
    def roof(Pw,N):
        g=fbm(Pw[...,0]*3+Pw[...,2],Pw[...,1]*6,seed+7,3);st=vnoise((Pw[...,0]*ca+Pw[...,2]*sa)*8,Pw[...,1]*.5,seed+3)
        c=ramp(['24160c','3e2814','5a3c1c','7a5426'],np.clip(g*.7+st*.4-.1,0,1))
        if burn:c=c*np.where(fbm(Pw[...,0]*.8,Pw[...,2]*.8,seed+9,2)>.5,.35,.8)[...,None]
        return c
    hr=h+rh
    s.face([P(-a-ov,h-.3,-b-ov),P(-a-ov,hr,0),P(a+ov,hr,0),P(a+ov,h-.3,-b-ov)],roof,layer=lay,rim=.6)
    s.face([P(a+ov,h-.3,b+ov),P(a+ov,hr,0),P(-a-ov,hr,0),P(-a-ov,h-.3,b+ov)],roof,layer=lay,rim=.6)
    def gable(Pw,N):
        u=((Pw[...,0]*ca+Pw[...,2]*sa)/.22)%1;return ramp(['2a1a0e','4a3018','5e3e20'],np.clip(.3+.6*np.sqrt(1-(2*u-1)**2),0,1))*(.6 if burn else 1)
    s.face([P(-a,h,-b),P(-a,hr-.1,0),P(-a,h,b)],gable,layer=lay,two=True);s.face([P(a,h,b),P(a,hr-.1,0),P(a,h,-b)],gable,layer=lay,two=True)

def church(s,x,z):
    lay=s.band(z);w=9
    def wood(Pw,N):u=((Pw[...,0]+Pw[...,2])/.25)%1;return ramp(['24140c','3a2412','52341a'],.3+.5*np.sqrt(np.clip(1-(2*u-1)**2,0,1)))
    s.box((x,0,z),(w,8,w),wood,layer=lay,rim=.4)
    for k,(r,y0,hh) in enumerate(((3.2,8,4),(2.2,12,4))):
        pts=lambda y:[(x+r*math.cos(i*math.pi/4+.39),y,z+r*math.sin(i*math.pi/4+.39)) for i in range(8)]
        A=pts(y0);B=pts(y0+hh)
        for i in range(8):s.face([A[i],B[i],B[(i+1)%8],A[(i+1)%8]],wood,layer=lay,rim=.4,two=True)
    s.ball((x,17.6,z),2.4,C('8a6a3a'),layer=lay,rim=1.5,sq=1.2);s.capsule((x,18.5,z),(x,22.5,z),1.5,.02,flat('8a6a3a'),layer=lay,rim=1.5)
    s.capsule((x,22.4,z),(x,24.4,z),.08,.08,flat('6a5a3a'),layer=lay);s.capsule((x-.7,23.6,z),(x+.7,23.6,z),.07,.07,flat('6a5a3a'),layer=lay)

# ================= ночной город за рекой
def city():
    def fogfn(s,yy,xx):
        mp=s.proj(s.cam+nrm((.35,.42,1))*1000);d=np.hypot(xx-mp[0],yy-mp[1])/(150*SS)
        base=ramp(['3a4a6a','26324e','161e36','0c1226','070a18'],np.clip((s.hz-yy)/(200*SS)+.05,0,1))
        return base+C('5a6a8a')*np.exp(-d*d)[...,None]*.45
    s=Scene((0,2.4,0),300,176,[('near',8.),('mid',60.),('far',1e9)],.007,(.35,.42,1),np.array([.55,.65,.9])*.55,np.array([.2,.26,.42])*.75,fogfn,('water',))
    MOON=s.L.copy();s.L=nrm((.55,.6,-.6));s.suncol=np.array([.5,.6,.85])*1.05
    yy,xx=s.YY,s.XX;sky=s.lay['sky'][0];sky[:]=s.fog
    rng=np.random.default_rng(5)
    for i in range(320):
        x,y=rng.integers(0,W),rng.integers(0,int(s.hz-30*SS))
        b=rng.random();k=2 if b>.93 else 1;sky[y:y+k*SS,x:x+k*SS]=ramp(['5a6a8a','a0b0cc','e8eef8'],b)
    mp=s.proj(s.cam+MOON*1000);md=np.hypot(xx-mp[0],yy-mp[1]);mr=17*SS
    mt=fbm(xx*.06/SS,yy*.06/SS,4,4);mc=ramp(['8a96aa','c8d2de','eef2f8','ffffff'],np.clip(.75-((xx-mp[0])+(yy-mp[1]))/(mr*2.4)+(mt-.5)*.7,0,1))
    sky[md<mr]=mc[md<mr]
    up=np.maximum(s.hz-yy,1);zc=s.f*90/up;xc=(xx-s.cx)*zc/s.f;u=xc*.005;v=zc*.005
    wu=u+fbm(u*.5,v*.5,21,3)*1.4;wv=v+fbm(u*.5+3,v*.5,22,3)*1.4;dn=fbm(wu,wv,20,5);dl=fbm(wu-.05,wv-.06,20,5)
    dens=sstep(.5,.66,dn)*(yy<s.hz);lit=np.clip((dn-dl)*10+.35,0,1);near_m=np.exp(-(md/(110*SS))**2)
    cc=ramp(['0c1226','1c2848','34466e','6a80a8','b8c8e0'],np.clip(lit*.75+near_m*.35,0,1))
    sky[:]=sky*(1-dens[...,None]*.9)+cc*(dens[...,None]*.9)
    for k,(z,hb,amp) in enumerate(((500,30,40),(360,16,22))):
        xs=np.linspace(-z*1.2,z*1.2,200);tops=hb+amp*fbm(xs*.003+k*5,np.zeros_like(xs),80+k,4)
        s.wall2d(z,xs,tops,-5,['141a30','10162a'][k])
    QZ=70.
    def stone(seed,dark=0.,sc=1.):
        def f(Pw,N):
            al=(Pw[...,0]*np.abs(N[...,2])+Pw[...,2]*np.abs(N[...,0])+Pw[...,0]*np.abs(N[...,1])*.7+Pw[...,2]*np.abs(N[...,1])*.7)/sc;py=Pw[...,1]/sc+Pw[...,2]*np.abs(N[...,1])/sc*1.3
            row=np.floor(py/.55);off=(row%2)*.5
            blk=np.floor(al/1.1+off);fr=(al/1.1+off)%1;fy=(py/.55)%1
            t=.35+.4*_hash(blk.astype(np.int64),row.astype(np.int64),seed)+(fbm(al*.3,Pw[...,1]*.3,seed+1,3)-.5)*.5-dark
            c=ramp(['141826','222838','343c50','4a5468'],np.clip(t,0,1))
            return np.where(((fr<.05)|(fy<.08))[...,None],C('0a0c14'),c)
        return f
    def slate(Pw,N):
        r_=(Pw[...,1]/.35)%1;return ramp(['0e1220','1a2034','283048'],np.clip(.3+.4*fbm(Pw[...,0]*2,Pw[...,1]*2,9,2)-(r_<.15)*.2,0,1))
    s.face([(-200,0,QZ),(-200,2.6,QZ),(200,2.6,QZ),(200,0,QZ)],stone(1,.1),layer='far')
    s.face([(-200,2.6,QZ),(-200,2.6,QZ+3),(200,2.6,QZ+3),(200,2.6,QZ)],flat('1a2030'),layer='far')
    WZ=QZ+3
    s.face([(-200,2.6,WZ),(-200,10.5,WZ),(200,10.5,WZ),(200,2.6,WZ)],stone(2),layer='far',rim=.5)
    for k in range(-90,91):s.box((k*1.9,10.5,WZ-.3),(1.1,1.1,.8),stone(3),layer='far',rim=.6)
    lights=[]
    def tower(x,z,r,hh,roofh):
        s.box((x,2.6,z),(r*2,hh,r*2),stone(4),layer='far',rim=.7)
        top=(x,2.6+hh+roofh,z);cs=[(x-r-.4,2.6+hh,z-r-.4),(x+r+.4,2.6+hh,z-r-.4),(x+r+.4,2.6+hh,z+r+.4),(x-r-.4,2.6+hh,z+r+.4)]
        for i in range(4):s.face([cs[i],top,cs[(i+1)%4]],slate,layer='far',rim=1.,two=True)
        for wy in(hh*.45,hh*.75):lights.append((x,2.6+wy,z-r-.02))
    for x in(-38,-13,14,41):tower(x,WZ-1,2.6,13,7)
    rr=np.random.default_rng(12);homes=[]
    for row in range(7):
        z=WZ+5+row*9;yb=2.6+(z-WZ)*.62;x=-90+rr.uniform(0,6)
        while x<90:
            w=rr.uniform(5,9);hh=rr.uniform(6,10);homes.append((x+w/2,yb,z+rr.uniform(-1,1),w,hh));x+=w+rr.uniform(.3,2.5)
    homes.sort(key=lambda t:-t[2])
    def plaster(seed):
        def f(Pw,N):
            n=fbm(Pw[...,0]*.6,Pw[...,1]*.6,seed,3);c=ramp(['161c2c','222a3e','303a52'],n)
            beam=((np.abs((Pw[...,0]%2.2)-1.1)<.09)|(np.abs((Pw[...,1]%2.6)-1.3)<.09))&(N[...,2]<-.5)
            return np.where(beam[...,None],C('0e0f18'),c)
        return f
    for i,(x,yb,z,w,hh) in enumerate(homes):
        s.box((x,yb,z),(w,hh,6),plaster(i),layer='far',rim=.5)
        top=yb+hh+w*.55
        s.face([(x-w/2-.3,yb+hh,z-3.3),(x-w/2-.3,top,z),(x+w/2+.3,top,z),(x+w/2+.3,yb+hh,z-3.3)],slate,layer='far',rim=.9)
        s.face([(x-w/2,yb+hh,z-3),(x-w/2,top-.1,z),(x-w/2,yb+hh,z+3)],plaster(i),layer='far',two=True)
        s.face([(x+w/2,yb+hh,z+3),(x+w/2,top-.1,z),(x+w/2,yb+hh,z-3)],plaster(i),layer='far',two=True)
        for fl in range(int(hh//3)):
            for c in range(max(1,int(w//2.4))):
                if rr.random()<.6:lights.append((x-w/2+1.2+c*2.4+rr.uniform(-.2,.2),yb+1.5+fl*3,z-3.02))
    cz=WZ+44;cyb=2.6+(cz-WZ)*.62
    s.box((-22,cyb,cz),(14,22,18),stone(7),layer='far',rim=.6)
    for sx in(-27,-17):
        s.box((sx,cyb,cz-8),(4.5,34,4.5),stone(8),layer='far',rim=.7)
        top=(sx,cyb+34+16,cz-8);cs=[(sx-2.6,cyb+34,cz-10.6),(sx+2.6,cyb+34,cz-10.6),(sx+2.6,cyb+34,cz-5.4),(sx-2.6,cyb+34,cz-5.4)]
        for i in range(4):s.face([cs[i],top,cs[(i+1)%4]],slate,layer='far',rim=1.1,two=True)
    rose=(-22,cyb+16,cz-9.05);tz=WZ+28;tyb=2.6+(tz-WZ)*.62
    s.box((24,tyb,tz),(6,30,6),stone(9),layer='far',rim=.7)
    top=(24,tyb+30+12,tz);cs=[(20.5,tyb+30,tz-3.5),(27.5,tyb+30,tz-3.5),(27.5,tyb+30,tz+3.5),(20.5,tyb+30,tz+3.5)]
    for i in range(4):s.face([cs[i],top,cs[(i+1)%4]],slate,layer='far',rim=1.1,two=True)
    clock=(24,tyb+25,tz-3.05)
    for p in lights:
        q=s.proj(p);rs=max(.55*s.f/q[2],1.2)
        g=s.grid(q[0]-rs,q[1]-rs*1.5,q[0]+rs,q[1]+rs*1.5)
        if g is None:continue
        x0,y0,x1,y1,yy2,xx2=g;m=(np.abs(xx2-q[0])<rs*.7)&(np.abs(yy2-q[1])<rs*1.1)
        col=np.broadcast_to(C('ffc864'),yy2.shape+(3,)).copy();col[(yy2-q[1])>rs*.4]=C('e88a3a')
        s.put('far',x0,y0,m,col,np.full(xx2.shape,q[2]-.1),fog=False)
    for p,r,c in((rose,2.6,'ffb84a'),(clock,2.1,'f0e0a0')):
        q=s.proj(p);rs=r*s.f/q[2];g=s.grid(q[0]-rs,q[1]-rs,q[0]+rs,q[1]+rs);x0,y0,x1,y1,yy2,xx2=g
        d=np.hypot(xx2-q[0],yy2-q[1])/rs;m=d<1;col=ramp(['5a3a1a',c],np.clip(1.2-d,0,1))
        if c=='f0e0a0':col[np.abs(np.arctan2(yy2-q[1],xx2-q[0])+1.1)<.12]*=.3;col[(np.abs(xx2-q[0])<rs*.08)&(yy2<q[1])]*=.3
        s.put('far',x0,y0,m,col,np.full(xx2.shape,q[2]-.1),fog=False);s.addglow(p,4,(1.,.7,.3),.2)
    s.ground(flat('0a1224'),y0=0.,zmin=5.5,zmax=QZ,layer='water')
    def cobble(P,N):
        x,z=P[...,0],P[...,2];row=np.floor(z/.32);bx=np.floor(x/.42+(row%2)*.5);fx=(x/.42+(row%2)*.5)%1;fz=(z/.32)%1
        t=.3+.5*_hash(bx.astype(np.int64),row.astype(np.int64),77);c=ramp(['1a1e2a','2a3040','3e4658','586074'],t)
        return np.where(((fx<.1)|(fz<.12))[...,None],C('0a0c12'),c)
    lp=(2.9,3.3,3.8);s.lights.append((lp,(3.,1.7,.6),4.))
    s.ground(cobble,y0=.9,zmax=5.5,layer='near')
    s.face([(-30,.9,5.5),(30,.9,5.5),(30,-.5,5.5),(-30,-.5,5.5)],stone(11,0.,.4),layer='near',N=np.array([0,0,-1.]))
    moss=lambda P,N:ramp(['16221a','24341f','34482a'],fbm(P[...,0]*4,P[...,2]*4,33,3))
    for i in range(8):
        x=-7.8+i*.95;hh=[1.05,1.05,.75,1.05,.6,1.05,.4,.0][i]
        if hh<=0:continue
        s.box((x,.9,4.6),(.9,hh,.7),stone(20+i,0.,.32),layer='near',rim=1.,top=moss)
    s.capsule((lp[0],.9,lp[2]),(lp[0],lp[1]-.35,lp[2]),.06,.05,flat('1a1c24'),layer='near',rim=1.)
    q=s.proj(lp);rs=.18*s.f/q[2];g=s.grid(q[0]-rs,q[1]-rs*1.6,q[0]+rs,q[1]+rs*1.6);x0,y0,x1,y1,yy2,xx2=g
    m=(np.abs(xx2-q[0])<rs*(1-(yy2-q[1]+rs*1.6)/(rs*3.2)*.3))&(np.abs(yy2-q[1])<rs*1.4)
    col=np.broadcast_to(C('ffe0a0'),yy2.shape+(3,)).copy();col[np.abs(xx2-q[0])<rs*.12]=C('2a2018');col[np.abs(yy2-q[1])>rs*1.15]=C('1a1610')
    s.put('near',x0,y0,m,col,np.full(xx2.shape,q[2]-.3),fog=False);s.addglow(lp,14,(1.,.62,.22),.35)
    for i in range(70):
        x=rng.uniform(3.6,9.);z=rng.uniform(5.2,6.6);hh=rng.uniform(.6,1.5)
        s.capsule((x,-.1,z),(x+rng.uniform(-.25,.25),hh,z),.02,.006,flat(['0c1410','16201a','1e2c22'][rng.integers(3)]),rim=1.6,layer='near')
    res=s.bake(['sky','far','water','near'])
    comp=res['_comp'];K=4.8*300/QZ;H_=s.hz/SS
    yy1,xx1=np.mgrid[0:H0,0:W0];ry=np.clip((2*H_+K-yy1).astype(int),0,H0-1)
    rip=(np.sin(yy1*.9+np.sin(xx1*.05)*2)*1.5+fbm(xx1*.08,yy1*.6,90,2)*3-1.5)*np.clip((yy1-H_)/40,.3,1.5)
    rx=np.clip((xx1+rip).astype(int),0,W0-1);refl=comp[ry,rx]
    zz=np.where(yy1>H_,300*2.4/np.maximum(yy1-H_,.1),1e9);F=np.clip(.35+.55*(1-np.exp(-zz/25)),0,1)[...,None]
    wa=res['water'];a=wa[...,3]>0;wcol=wa[...,:3]/255.;mix=wcol*(1-F)+refl*F*np.array([.75,.85,1.])
    gl=(np.abs(xx1-mp[0]/SS)<4+(yy1-H_)*.18)&(fbm(xx1*.12,yy1*.9,91,2)>.64)&(yy1>H_);mix[gl]=mix[gl]*.55+C('c8d8f0')*.45
    wq=_quant(np.clip(mix,0,1),res['_pal']);wa[...,:3]=np.where(a[...,None],wq,0)
    return res,'city'

def fog_tex():
    w,h=1040,140;y,x=np.mgrid[0:h,0:w].astype(float);a=x/w
    n=fbm(x*.012,y*.04,70,5)*(1-a)+fbm((x-w)*.012,y*.04,70,5)*a
    al=np.clip((n-.42)*2.2,0,1)*np.clip(1-np.abs(y-h/2)/(h/2),0,1)**.8;B=BAYER[y.astype(int)%4,x.astype(int)%4]+.47
    al=np.floor(al*5+B)/5;o=np.zeros((h,w,4),np.uint8);o[...,:3]=255;o[...,3]=np.clip(al*170,0,255);return Image.fromarray(o)

if __name__=='__main__':
    D=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
    names=sys.argv[2].split(',') if len(sys.argv)>2 else ['forest','village','city']
    for nm in names:
        res,n=globals()[nm]()
        for k,v in res.items():
            if k.startswith('_'):continue
            Image.fromarray(v).save(os.path.join(D,'mb_%s_%s.png'%(n,k)))
        Image.fromarray((res['_comp']*255).astype(np.uint8)).save(os.path.join(D,'..','..','исходники','_mb_%s_comp.png'%n)) if False else None
        print(n,flush=True)
    fog_tex().save(os.path.join(D,'mb_fog.png'))
