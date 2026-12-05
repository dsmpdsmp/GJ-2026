# -*- coding: utf-8 -*-
"""Культист и жрец культа для игры, нарисованы заново моделями cult_new.py в общем стиле персонажей:
почти чёрная ряса с рыжей отделкой, под капюшоном темнота.
python cult_game.py [папка assets]  ->  cultist.png и cultpriest.png (15x4 кадров по 72)"""
import cult_new as C
from cult_new import *
mat('crobe','050407 0a090c 100e13 17141b 201c26 2b2633',tex=C.robet)
mat('chood','050407 0a090c 100e13 17141b 201c26 2b2633',tex=C.hoodt)
mat('cmant','0d0b10 18151d 25202b 332d3b 453e4d 5b5266',tex=lambda P,N:(.92+.1*np.sin(np.arctan2(P[:,1],P[:,0])*7),None))
mat('ctrim','2a100a 52200f 862f14 b84a1c e06a2a ff9a4a',.1)
def eyes(b,z):   # под капюшоном только темнота, без глаз
    return []
C.eyes2=eyes
MAP={'cultist':'cultist','cultpriest':'cultmage'}
def one(a):
    key,D=a;f,kind=C.NEW2[MAP[key]];fr=frames(kind);im=Image.new('RGBA',(72*len(fr),72*4))
    for j,d in enumerate(('SE','SW','NW','NE')):
        for i,(nm,p) in enumerate(fr):im.paste(Image.fromarray(sprite(f(p),72,72,36,58,CS*(1.15 if key=='cultpriest' else 1.),3,YAW[d],tilt=.1 if d[0]=='N' else -.16)),(i*72,j*72))
    im.save(os.path.join(D,key+'.png'));return key,im.size
if __name__=='__main__':
    from multiprocessing import Pool
    D=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
    with Pool(2) as p:print(p.map(one,[(k,D) for k in MAP],1))
