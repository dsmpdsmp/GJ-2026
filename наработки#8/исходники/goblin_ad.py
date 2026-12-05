# -*- coding: utf-8 -*-
"""гоблин из игры (модель chars.goblin) для объявления «общества забывчивых»:
в руке молоток, к макушке гвоздём прибита доска. Рисуется тем же рендером, что и персонажи.
python goblin_ad.py [yaw] -> goblin_ad.png рядом со скриптом"""
import sys,os,math,numpy as np
from PIL import Image
from chars import *
def model():
    p=dict(BASE);b=0.;rh=V(6,-12,33);rw=V(.25,-.25,.95);lh=V(6,9,15);H=(2,0,29+b)
    o=legs(p,'gob','dleather',2.5,11,3.6)+[torso(b,'leather',(5.6,6.4,7),18),cone((0,0,7+b),(0,0,13+b),6.8,5.6,'dleather',1.2,6),tor((0,0,13.5+b),5.8,1.1,'rust')]
    o+=arm((0,-6,22+b),tuple(rh),'gob','gob',2,'gob',-1)+arm((0,6,22+b),tuple(lh),'gob','gob',2,'gob')
    o+=[ell(H,(7.6,8,7.2),'gob'),cap((9,0,28.5+b),(12.5,0,26+b),2,1.2,'gob'),box((8.2,0,24.6+b),(1.4,4.4,1),'dark')]
    for k in(-3,-1,1.6,3.4):o.append(cap((9.4,k,25.4+b),(9.6,k,23.8+b),.8,.4,'white'))
    for s in(1,-1):o+=[cap((0,s*7,30+b),(-3,s*18,34+b),2.8,.5,'gob')]
    o+=eyepair(H,3.2,7,.7,'goblin','e_y2')
    # молоток: рукоять вверх из кулака, боёк поперёк
    d=rw/np.linalg.norm(rw);top=rh+d*11
    o+=[cap(rh-d*3,top,1.,1.,'wood'),box(tuple(top),(2.6,5.5,2.6),'steel',.4)]
    # доска на макушке и гвоздь
    o+=[box((1,0,37.2),(4.5,13,1.1),'wood',.2),cap((1.5,1,37),(1.5,1,40.5),.45,.45,'steel'),cone((1.5,1,40.3),(1.5,1,40.9),1.6,1.6,'steel')]
    return o
def forget():
    """знак вопроса (pix2d) сверху и гоблин снизу -> forget2d.png для объявления"""
    import pix2d as P
    c=P.Cv(70,44);pts=[(35+math.cos(a)*9,14-math.sin(a)*8) for a in np.linspace(math.pi*1.08,-math.pi*.45,14)]
    for p,q in zip(pts,pts[1:]):c.seg(p,q,3.3,'ink',2)
    c.seg(pts[-1],(35,29),3.3,'ink',2);c.ell(35,37,3.4,3.2,'ink',2);q=c.img();q=q.crop(q.getbbox())
    g=Image.fromarray(sprite(model(),80,96,40,86,1.55,3,.6,True,-.25));g=g.crop(g.getbbox())
    W=max(q.width,g.width)+4;o=Image.new('RGBA',(W,q.height+g.height+6),(0,0,0,0))
    o.paste(q,((W-q.width)//2,0),q);o.paste(g,((W-g.width)//2,q.height+6),g);return o
if __name__=='__main__':
    D=os.path.dirname(os.path.abspath(__file__))
    forget().save(os.path.join(D,'forget2d.png'));print('ok')
