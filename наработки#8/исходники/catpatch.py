# -*- coding: utf-8 -*-
"""пасхалка: спрайт кота Максвелла с прозрачностью и фон камина без кота (заплатка), для таверны выбора героев"""
import sys,os,numpy as np,time
from PIL import Image
import tavern as TV
G=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
t0=time.time()
s,kw,tint=TV.tavern();A=s.render(0,**kw);np.save('catA.npy',A)
orig=TV.maxwell;TV.maxwell=lambda:[TV.ell((-60,0,40),(.6,.6,.6),'dark')]   # пустышка за стеной
s2,kw2,_=TV.tavern();B=s2.render(0,**kw2);TV.maxwell=orig
print('render',time.time()-t0,A.shape)
d=np.abs(A[...,:3].astype(int)-B[...,:3].astype(int)).sum(-1)>18;ys,xs=np.where(d)
x0,x1,y0,y1=xs.min()-2,xs.max()+3,ys.min()-2,ys.max()+3;print('box',x0,y0,x1,y1)
cat=np.zeros((y1-y0,x1-x0,4),np.uint8);cat[...,:3]=A[y0:y1,x0:x1,:3];cat[...,3]=np.where(d[y0:y1,x0:x1],255,0)
Image.fromarray(cat).save(os.path.join(G,'tv_cat.png'));Image.fromarray(B[y0:y1,x0:x1,:3]).save(os.path.join(G,'tv_cat_bg.png'))
import json;json.dump(dict(x=int(x0),y=int(y0),w=int(x1-x0),h=int(y1-y0)),open(os.path.join(G,'tv_cat.json'),'w'));print('ok')
