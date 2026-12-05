# -*- coding: utf-8 -*-
"""Тропы огромного леса по эскизу (тропы_эскиз.webp -> тропы_эскиз.json, клетки леса 124 x 104).
Эскиз сшиваем на развилках, тропы слегка петляют, от них уходят глухие отростки-тупики, к каждому месту ведёт отвод.
Расстояние до троп - по сетке (иначе на огромной карте по сотням отрезков считалось бы часами).
python trails.py        - картинка проверки + путь Данте для F_ROAD в main.gd"""
import json,math,os
import numpy as np
from scipy import ndimage
T=45.2548
NF,MF=124,104
D=os.path.dirname(os.path.abspath(__file__))
SK=json.load(open(os.path.join(D,'тропы_эскиз.json'),encoding='utf-8'))
START=(96.4,92.2);TOWN=(112.0,93.4)
CHURCH=(107.,15.5)            # правый белый круг эскиза: заброшенная церквушка (вход в торце, с юго-запада)
WEST=(13.0,82.7)              # левый белый круг: пустая поляна под будущую локацию
HUT_IN=(54.,7.4);SWAMP_IN=(25.4,59.6);SKP=(75.2,34.9);RUINS_IN=(39.6,41.8);GRAVES_IN=(55.4,71.0);LAKE_IN=(15.6,7.8);OWL_IN=(29.3,19.0);CAMP_IN=(82.,55.6)
CHURCH_IN=(CHURCH[0],CHURCH[1]+3.2)
JOIN=[((13.3,11.5),(21.7,6.7))]   # разрыв эскиза у озера
def _rs(P,st=.5):   # ломаная -> точки через st клеток
    o=[np.array(P[0],float)]
    for a,b in zip(P,P[1:]):
        a,b=np.array(a,float),np.array(b,float);n=max(1,int(np.hypot(*(b-a))/st))
        o+=[a+(b-a)*k/n for k in range(1,n+1)]
    return np.array(o)
def _segnear(p,L):   # ближайшая точка ломаной L к p
    best=(1e9,None)
    for a,b in zip(L,L[1:]):
        a,b=np.array(a,float),np.array(b,float);d=b-a;t=np.clip(np.dot(p-a,d)/max(np.dot(d,d),1e-9),0,1);q=a+t*d;r=np.hypot(*(p-q))
        if r<best[0]:best=(r,q)
    return best
def wander(P,amp=.9,seed=0,keep=(True,True)):
    """тропа петляет: смещение вбок по сумме синусов вдоль длины; у концов (развилок) смещение гаснет"""
    q=_rs(P);rs=np.random.RandomState(seed);n=len(q)
    if n<4:return [tuple(v) for v in q]
    s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(q,axis=0).T))]);Ln=s[-1]
    off=np.zeros(n)
    for wl,a in((rs.uniform(7,11),1.),(rs.uniform(3.2,4.6),.45),(rs.uniform(14,22),.7)):off+=a*np.sin(s/wl*2*math.pi+rs.uniform(0,6.3))
    off*=amp/1.6
    tp=np.ones(n)
    if keep[0]:tp*=np.clip(s/2.5,0,1)
    if keep[1]:tp*=np.clip((Ln-s)/2.5,0,1)
    t=np.gradient(q,axis=0);t/=np.maximum(np.hypot(t[:,0],t[:,1]),1e-6)[:,None];nrm=np.stack([-t[:,1],t[:,0]],1)
    q=q+nrm*(off*tp)[:,None]
    return [tuple(v) for v in q[::2]]+[tuple(q[-1])]
def build():
    L=[[tuple(p) for p in l] for l in SK['lines'] if len(l)>=2]
    # сшить разрывы эскиза: конец тропы в 3.5 клетках от другой тропы дотягиваем до неё
    for i,l in enumerate(L):
        for end in(0,-1):
            p=np.array(l[end],float);best=(3.5,None)
            for j,m in enumerate(L):
                if j==i:continue
                r,q=_segnear(p,m)
                if r<best[0]:best=(r,q)
            if best[1] is not None and best[0]>.15:
                q=tuple(best[1])
                if end==0:l.insert(0,q)
                else:l.append(q)
    # на эскизе левая петля и верхняя дуга не сходятся у озера: соединяем их концы
    def endp(p):
        p=np.array(p,float);return min(((l,e) for l in L for e in(0,-1)),key=lambda le:np.hypot(*(np.array(le[0][le[1]])-p)))
    for a_,b_ in JOIN:
        (la,ea),(lb,eb)=endp(a_),endp(b_)
        if la is lb:continue
        L.append([la[ea],((la[ea][0]+lb[eb][0])/2+1.2,(la[ea][1]+lb[eb][1])/2+1.5),lb[eb]])
    # отводы к местам и к белым кругам: от ближайшей точки сети
    def spur(tgt):
        p=np.array(tgt,float);best=(1e9,None)
        for m in L:
            r,q=_segnear(p,m)
            if r<best[0]:best=(r,q)
        return [tuple(best[1]),tgt] if best[0]>.6 else None
    extra=[]
    for tgt in(HUT_IN,SWAMP_IN,SKP,RUINS_IN,GRAVES_IN,LAKE_IN,OWL_IN,CAMP_IN,CHURCH_IN,WEST,START):
        s=spur(tgt)
        if s:extra.append(s)
    out=[wander(l,.9,k) for k,l in enumerate(L)]+[wander(s,.55,100+k,(True,False)) for k,s in enumerate(extra)]
    # немного запутать: глухие отростки, уходящие в чащу и обрывающиеся
    rs=np.random.RandomState(42);dead=[]
    long_=[l for l in out if len(l)>30]
    for k in range(9):
        l=long_[rs.randint(len(long_))];i=rs.randint(6,len(l)-6);p=np.array(l[i]);t=np.array(l[i+2])-np.array(l[i-2]);t/=np.hypot(*t)+1e-6
        a=rs.choice([-1,1])*rs.uniform(.7,1.2);d=np.array([t[0]*math.cos(a)-t[1]*math.sin(a),t[0]*math.sin(a)+t[1]*math.cos(a)]);Ln=rs.uniform(5,9)
        e=p+d*Ln;m=p+d*Ln*.5+np.array([-d[1],d[0]])*rs.uniform(-1.5,1.5)
        if not(6<e[0]<NF-6 and 6<e[1]<MF-6):continue
        dead.append(wander([tuple(p),tuple(m),tuple(e)],.6,300+k,(True,False)))
    paths=out+dead+[[START,TOWN,(TOWN[0]+3,TOWN[1]+.2)]]
    return paths,extra,dead
PATHS,EXTRA,DEAD=build()
def dist_grid(res=4.):
    """расстояние до ближайшей тропы (в единицах мира) на сетке res"""
    nx,ny=int(NF*T/res)+2,int(MF*T/res)+2;g=np.ones((ny,nx),bool)
    for P in PATHS:
        q=_rs(P,.05)*T/res;ix=np.clip(np.round(q[:,0]).astype(int),0,nx-1);iy=np.clip(np.round(q[:,1]).astype(int),0,ny-1);g[iy,ix]=False
    return ndimage.distance_transform_edt(g)*res
_G=None
def pathd(x,y,res=4.):
    global _G
    if _G is None:_G=dist_grid(res)
    x=np.asarray(x,np.float32);y=np.asarray(y,np.float32);ny,nx=_G.shape
    ix=np.round(x/res).astype(np.int64);iy=np.round(y/res).astype(np.int64);inn=(ix>=0)&(iy>=0)&(ix<nx)&(iy<ny)
    v=_G[np.clip(iy,0,ny-1),np.clip(ix,0,nx-1)]
    return np.where(inn,v,1e4).astype(np.float32)
def route(a,b):
    """кратчайший путь по тропам (для Данте): точки сети - узлы, соседние точки и пересечения - рёбра"""
    pts=[];edges={}
    def node(p):
        pts.append(np.array(p,float));return len(pts)-1
    for P in PATHS:
        prev=None
        for p in P:
            i=node(p)
            if prev is not None:w=float(np.hypot(*(pts[i]-pts[prev])));edges.setdefault(i,[]).append((prev,w));edges.setdefault(prev,[]).append((i,w))
            prev=i
    A=np.array(pts)
    from scipy.spatial import cKDTree
    kd=cKDTree(A)
    for i,j in kd.query_pairs(.6):w=float(np.hypot(*(A[i]-A[j])));edges.setdefault(i,[]).append((j,w));edges.setdefault(j,[]).append((i,w))
    s=int(kd.query(a)[1]);e=int(kd.query(b)[1])
    import heapq
    dist={s:0.};pre={};h=[(0.,s)]
    while h:
        d,u=heapq.heappop(h)
        if u==e:break
        if d>dist.get(u,1e18):continue
        for v,w in edges.get(u,[]):
            if d+w<dist.get(v,1e18):dist[v]=d+w;pre[v]=u;heapq.heappush(h,(d+w,v))
    path=[e]
    while path[-1]!=s:path.append(pre[path[-1]])
    return [tuple(A[i]) for i in path[::-1]]
def thin(P,step=5.5):   # путь Данте: точка каждые ~step клеток
    o=[P[0]];acc=0.
    for a,b in zip(P,P[1:]):
        acc+=math.hypot(b[0]-a[0],b[1]-a[1])
        if acc>=step:o.append(b);acc=0.
    if o[-1]!=P[-1]:o.append(P[-1])
    return o
if __name__=='__main__':
    from PIL import Image,ImageDraw
    import sys
    S=sys.argv[1] if len(sys.argv)>1 else D
    k=8;im=Image.new('RGB',(NF*k,MF*k),(20,40,20));d=ImageDraw.Draw(im)
    for P in PATHS:d.line([(x*k,y*k) for x,y in P],fill=(170,130,80),width=int(k*.7))
    for P in EXTRA:d.line([(x*k,y*k) for x,y in P],fill=(80,170,255),width=2)
    for P in DEAD:d.line([(x*k,y*k) for x,y in P],fill=(255,80,80),width=2)
    R=thin(route(START,HUT_IN));d.line([(x*k,y*k) for x,y in R],fill=(255,240,0),width=2)
    for x,y in((54,4.2),(18,58),(75.7,33.7),(41,41),(53,69),(10.5,3.4),(28,17),(82,54.5),CHURCH,WEST,START,TOWN):d.ellipse((x*k-6,y*k-6,x*k+6,y*k+6),outline=(255,255,255),width=2)
    im.save(os.path.join(S,'trails_new.png'))
    print('F_ROAD',[ (round(x,1),round(y,1)) for x,y in R])
    print('segments',sum(len(P)-1 for P in PATHS))
