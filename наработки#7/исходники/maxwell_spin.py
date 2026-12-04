# -*- coding: utf-8 -*-
"""пасхалка таверны: кот Максвелл крутится на камине, как в меме (spin + dance).
16 кадров полного оборота в одну строку, в разрешении фона таверны (960x540), рисуются в игре вдвое меньше.
python maxwell_spin.py [папка assets]  ->  tv_cat_spin.png и tv_cat_spin.json"""
import sys,os,json,math,numpy as np
from PIL import Image
import tavern as TV
from engine import sprite
N=16;W,H=120,100;SC=2.9;OY=28
def frame(i):
    a=i*2*math.pi/N;return sprite(TV.xf(TV.maxwell(),None,(-.6,-.4,0)),W,H,W//2,H-OY,SC,3,.18+a+math.pi/2,True,-.5)
if __name__=='__main__':
    G=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
    from multiprocessing import Pool
    with Pool(8) as p:fr=p.map(frame,range(N))
    im=np.concatenate(fr,1);Image.fromarray(im).save(os.path.join(G,'tv_cat_spin.png'))
    json.dump(dict(n=N,w=W,h=H,fx=W//2,fy=H-OY),open(os.path.join(G,'tv_cat_spin.json'),'w'));print('ok',im.shape)
