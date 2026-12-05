# -*- coding: utf-8 -*-
"""Фон стартового меню 480x270 с названием (кнопки рисует игра). Стиль из меню_старта.png."""
import os,inspect,numpy as np,scenes
from PIL import Image,ImageDraw
src=inspect.getsource(scenes.forest)
for x,y in((";h(goblin,190,118,'SE')",""),("h(cleric,255,268,'NE')","h(cleric,320,258,'NE')"),("W(255,268)","W(320,258)"),(";x,y=W(190,118);s.light((x+8,y+8,24),(255,190,90),75,1.1,False,.12)",""),(";s.add(grave(0),W(132,178)+(0,),.9);s.add(grave(0),W(95,200)+(0,),.5)",""),("(215,180),",""),("(150,200),","")):
    assert x in src,x
    src=src.replace(x,y)
exec(src,scenes.__dict__);s_,k_,_=scenes.forest();bg=scenes.quant(s_.render(0,**k_),128)[0].convert('RGB').crop((100,60,580,330))
m=inspect.getsource(__import__('importlib').util) if 0 else open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'menu.py'),encoding='utf-8').read()
H=os.path.dirname(os.path.abspath(__file__));a=np.asarray(bg).astype(float);Y,X=np.mgrid[0:270,0:480]
B=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16;by=np.tile(B,(68,120))[:270]
k=np.clip(1.12-X/260,0,1)*.86;k=np.maximum(k,np.clip(1-Y/60,0,1)*.45);k=np.floor(k*10+by)/10
im=Image.fromarray((a*(1-k[...,None])+np.array([9,9,17])*k[...,None]).astype(np.uint8))
i=m.index('F=lambda s');j=m.index('# --- кнопки');t=m[i:j].replace("'TEST UNITY',48","'TEST UNITY',40").replace('x0,y0=36,44','x0,y0=26,28').replace("y=y0+h+17","y=y0+h+14")
from PIL import ImageFont
exec(t)
im.save(os.path.join(H,'..','игра','assets','menu_bg.png'))
