# -*- coding: utf-8 -*-
"""Огонь для набросков меню: несколько языков, ядро, отрывающиеся язычки, бегущая вверх рябь.
Цикл ровно 6 единиц fr (как у прежнего огня), частоты целые, поэтому анимация зациклена без шва."""
import numpy as np
from engine import bayer,F
FIRE=[(110,20,22),(196,46,26),(238,104,30),(250,166,46),(255,220,104),(255,250,214)]
TONG=((-.52,3,0.),(-.18,5,1.3),(.2,4,2.6),(.5,3,4.1),(.02,6,5.2))
def fire(s,img,em,fr,depth=14.):
    tau=fr/6.;T=2*np.pi*tau;h_,w_=img.shape[:2]
    for k,(P,sz,cols) in enumerate(s.fl):
        if isinstance(cols,tuple) and cols[0]=='wide':bonfire(s,img,em,T,tau,P,sz,cols[1]);continue
        x,y=s.px(P)
        if s.D[min(max(y,0),h_-1),min(max(x,0),w_-1)]>P@F+depth*getattr(s,'K',1):continue
        H=15*sz;Wd=4.3*sz;ph=k*1.7
        x0,x1,y0,y1=max(0,int(x-Wd*1.8)),min(w_,int(x+Wd*1.8)+2),max(0,int(y-H*1.55)),min(h_,int(y+3))
        if x1<=x0 or y1<=y0:continue
        Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32);dx=(X+.5-x)/Wd;h=(y-(Y+.5))/H;hc=np.clip(h,0,1)
        hb=.42+.07*np.sin(T*4+ph);w=.95*np.clip(1-h/hb,0,1)**.6*np.sqrt(np.clip(1-((np.clip(-h,0,1))/.1)**2,0,1))*(h>-.1)   # тело у основания
        heat=np.clip(1-np.abs(dx)/np.maximum(w,1e-3),0,1)*(w>0)*.95
        for i,(o,m,a) in enumerate(TONG):                                                      # языки
            hi=(.6+.4*(.5+.5*np.sin(T*m+ph+a)))*(1.18 if i==4 else 1)
            cx=o*(1-hc)*.9+.24*hc**1.2*np.sin(T*m+ph*1.3+a-h*4.5)
            ww=.36*np.clip(1-h/hi,0,1)**.75*np.clip((h+.1)/.25,0,1)
            heat=np.maximum(heat,np.clip(1-np.abs(dx-cx)/np.maximum(ww,1e-3),0,1)*(ww>0)*(1-.3*np.clip(h/hi,0,1)))
        for j in range(3):                                                                     # отрывающиеся язычки
            u=(tau*(3+j)+j*.37+k*.31)%1;ch=.72+.7*u;cxx=.28*np.sin(T*(3+j)+ph+j*2);r=.19*(1-u)+.03
            heat=np.maximum(heat,np.clip(1-np.hypot(dx-cxx,(h-ch)/1.5)/r,0,1)*(1-u)*.8)
        tb=.5*np.sin(h*9-T*5+dx*3+ph)+.5*np.sin(h*14-T*7-dx*5+ph*2)                            # рябь вверх
        heat=heat*(.8+.24*tb)+.3*np.clip(1-h*2.4,0,1)*(heat>.12)
        q=heat+(bayer(y1-y0,x1-x0)-.5)*.035;lv=np.searchsorted([.14,.3,.47,.64,.8,.93],q.ravel(),side='right').reshape(q.shape)-1;m=lv>=0
        c=np.array(FIRE,np.float32)[np.clip(lv,0,5)];img[y0:y1,x0:x1][m]=c[m];em[y0:y1,x0:x1][m]=c[m]*np.where(lv[m]>0,1,.5)[:,None]
        for q in range(4):                                                                     # искры
            u=(tau*2+q*.29+k*.21)%1;X=int(x+np.sin(u*6+q*2)*5*sz);Y=int(y-H*.95-u*24*sz)
            if 0<=X<w_ and 0<=Y<h_ and u<.8:img[Y,X]=FIRE[4 if u<.4 else 3];em[Y,X]=FIRE[3]

WT=((-.86,4,.3,.55),(-.62,5,1.9,.75),(-.38,3,3.1,.9),(-.14,6,.9,1.),(.1,4,4.4,1.),(.34,5,2.4,.92),(.58,3,5.3,.78),(.82,6,3.7,.56))
def bonfire(s,img,em,T,tau,P,sz,hw):
    """сплошной костёр во всю ширину очага: общее тело + языки, без дизеринга; заслоняется тем, что ближе (поленья спереди)"""
    K=getattr(s,'K',1);h_,w_=img.shape[:2];x,y=s.px(P);xa,_=s.px(P-V3(0,hw,0));xb,_=s.px(P+V3(0,hw,0));Wh=abs(xb-xa)/2;x=(xa+xb)/2;H=15*sz
    x0,x1,y0,y1=max(0,int(x-Wh-4)),min(w_,int(x+Wh+4)),max(0,int(y-H*1.7)),min(h_,int(y+3))
    if x1<=x0 or y1<=y0:return
    Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32);dx=(X+.5-x)/Wh;h=(y-(Y+.5))/H;env=np.sqrt(np.clip(1-dx*dx,0,1))
    hb=(.52+.07*np.sin(T*3+dx*5)+.05*np.sin(T*5-dx*9))*env**.7                                     # сплошное тело
    heat=np.clip(1-h/np.maximum(hb,1e-3),0,1)**.5*(hb>0)*(h>-.08)
    for c,m,a,amp in WT:                                                                         # языки
        hi=(.75+.45*(.5+.5*np.sin(T*m+a)))*amp*(.4+.6*env.max())
        cx=c+.05*np.sin(T*m*.5+a)+.07*np.clip(h,0,1)**1.2*np.sin(T*m+a-h*5)
        ww=.24*np.clip(1-h/hi,0,1)**.8
        heat=np.maximum(heat,np.clip(1-np.abs(dx-cx)/np.maximum(ww,1e-3),0,1)**.6*(ww>0)*(1-.45*np.clip(h/hi,0,1)))
    for j in range(5):                                                                           # отрывающиеся язычки
        u=(tau*(2+j%3)+j*.23)%1;cx=-.7+.35*j+.05*np.sin(T*3+j);ch=.75+.75*u;r=.07*(1-u)+.02
        heat=np.maximum(heat,np.clip(1-np.hypot((dx-cx)*Wh/H,(h-ch)/1.4)/r,0,1)**.5*(1-u)*.75)
    heat=heat*(.9+.12*np.sin(h*10-T*6+dx*7))+.35*np.clip(1-h*3,0,1)*(heat>.1)
    lv=np.searchsorted([.1,.26,.44,.62,.79,.93],heat.ravel(),side='right').reshape(heat.shape)-1
    m=(lv>=0)&(s.D[y0:y1,x0:x1]<=P@F+3*K)
    c=np.array(FIRE,np.float32)[np.clip(lv,0,5)];img[y0:y1,x0:x1][m]=c[m];em[y0:y1,x0:x1][m]=c[m]*np.where(lv[m]>0,1,.6)[:,None]
    for q in range(9):                                                                           # искры
        u=(tau*2+q*.37)%1;Xs=int(x+(q/4-1)*Wh*.8+np.sin(u*6+q*2)*4*sz);Ys=int(y-H*.9-u*26*sz)
        if 0<=Xs<w_ and 0<=Ys<h_ and u<.8:img[Ys,Xs]=FIRE[4 if u<.4 else 3];em[Ys,Xs]=FIRE[3]
def V3(*a):return np.array(a,np.float32)
