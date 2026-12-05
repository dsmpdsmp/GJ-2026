# -*- coding: utf-8 -*-
"""Персонажи v4 по референсу: реалистичные пропорции (тело длиннее, голова меньше), почти фронтальный ракурс,
тёмная тёплая приглушённая палитра, руны/вышивка. Игру не трогает:  python chars_v4.py [папка]"""
import cult_new
_phood0=cult_new.phood
import chars_v3 as C3
from chars_v3 import *
cult_new.phood=_phood0          # капюшон как в референсе: округлый с острым верхом
import engine as E_
# ---------- палитра: темнее, теплее, приглушённее
WARM=np.array([1.04,.98,.9],F32)
for M in MATS:
    r=np.asarray(M['ramp'],F32)
    if M['emit']:continue
    l=r@np.array([.3,.55,.15],F32);r=(r*.62+l[:,None]*.38)*WARM*.86;M['ramp']=np.clip(r,0,255)
for k,v in dict(gold='1a0f0c 3a1e14 63341d 8f4f26 b06a32 c98a4a').items():MATS[MI[k]]['ramp']=np.array(hx(v),F32)
E_.OUT=(20,15,14)
MATS[MI['beard']]['tex']=lambda P,N:((.94+.1*np.sin(np.arctan2(P[:,1],P[:,0]-4)*40+P[:,2]*.3))*(.95+.1*fbm(P[:,1]*.8,P[:,2]*.5,31)),None)
# ---------- руны на одежде (зигзаг-руна как на знамёнах)
def runes(P,N):
    y,z,x=P[:,1],P[:,2],P[:,0];o=np.full(len(P),-1)
    hit=np.zeros(len(P),bool)
    for cz in(20.,34.):hit|=cult_new.rune(y,z,cz,.9,.55)&(x>2)
    o=np.where(hit,MI['ctrim'],o);return np.ones(len(P),F32),o
for k in('crobe','cult','cultb','tatter','robezig','wtrim','teal','black','dgreen','dred','red','purple','white','green','blue','tan','rag'):
    if k in MI:C3.wrap(k,runes)
# ---------- пропорции
def stretch(prims,neck,k=1.55,hs=.82,wxy=1.0):
    o=[]
    Nn=V(0,0,neck);Nn2=V(0,0,neck*k)
    for p in prims:
        q=Pr.__new__(Pr);q.m=p.m
        if p.c[2]>neck:   # голова и всё, что выше шеи: уменьшить и поднять
            t=Nn2-Nn*hs;q.f=(lambda P,g=p.f,t=t:g((P-t)/hs)*hs);q.c=p.c*hs+t;q.r=p.r*hs
            q.eye=None if p.eye is None else [e*hs+t for e in p.eye[:3]]+p.eye[3:]
        else:             # тело: вытянуть по высоте
            S=V(1/wxy,1/wxy,1/k);q.f=(lambda P,g=p.f,S=S:g(P*S)*min(wxy,1.));q.c=p.c*V(wxy,wxy,k);q.r=p.r*max(k,wxy)
            q.eye=None if p.eye is None else [e*V(wxy,wxy,k) for e in p.eye[:3]]+p.eye[3:]
        o.append(q)
    return o
NECK=dict(boy=21.,dwarf=22.)
def model(k,p):
    f,_=REG[k];return stretch(f(p),NECK.get(k,36.5),1.25 if k in('dwarf',) else 1.55,.86 if k in('dwarf','boy') else .8)
YAWF=.62;TILT=-.4
def full(a):
    k,D,n,sc=a;o=sprite(model(k,pose()),n,n,n//2,int(n*.93),sc,3,YAWF,tilt=TILT)
    Image.fromarray(o).save(os.path.join(D,k+'_full.png'));return k
def portrait(a):
    k,D,N=a;sc=N/30.;W=int(N*3.6);oy=int(W*.96);pr=model(k,pose());o=sprite(pr,W,W,W//2,oy,sc,3,YAWF,tilt=TILT)
    neck=NECK.get(k,36.5)*(1.25 if k=='dwarf' else 1.55)
    hd=sprite([q for q in pr if q.c[2]>neck and q.r<12 and abs(float(q.c[1]))<6.5 and float(q.c[0])>-7],W,W,W//2,oy,sc,1,YAWF,tilt=TILT)   # только голова
    ys,xs=np.where(hd[...,3]>0);x=int((xs.min()+xs.max())/2);yc=int(ys.max()-(ys.max()-ys.min())*.45)
    y0=yc-int(N*.42)
    c=Image.fromarray(o).crop((x-N//2,y0,x+N//2,y0+N));bg=Image.new('RGBA',c.size,(36,33,33,255));bg.paste(c,(0,0),c)
    bg.save(os.path.join(D,'p_'+k+'.png'));return k
if __name__=='__main__':
    from multiprocessing import Pool
    D=sys.argv[1];os.makedirs(D,exist_ok=True);ks=sys.argv[2:] or list(REG)
    with Pool(4) as p:print(p.map(full,[(k,D,128,1.4) for k in ks],1));print(p.map(portrait,[(k,D,64) for k in ks],1))
