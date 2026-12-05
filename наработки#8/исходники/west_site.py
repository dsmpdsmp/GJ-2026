# -*- coding: utf-8 -*-
"""НАРАБОТКИ#7: новая локация в лесу главы 2 - «Поляна расправы» на западной поляне (trails.WEST, 13 x 82.7).
Здесь кто-то перебил отряд культистов: двое лежат в крови, одного пригвоздило копьё, в другом торчит меч.
Повсюду воткнутые копья, сломанное знамя культа, брошенный щит. В центре пень, к нему ножом приколота
ЗАПИСКА 3 (шифр, читается дешифровщиком): культисты не стареют, но от стали умирают, как все.
В лес её ставит forest_big.py (west_site), тут только превью:
python west_site.py [out.png]"""
import os,sys,math
from church import *          # материалы ypaper и т.п., модели
import lore,lore3
from lore import lay,blood
from lore3 import cultist,outdoor
from chars import pose,shield
from world import T,banner
NOTE3=(0.,0.)   # пень с запиской: смещение от центра поляны (единицы мира)
def spear(a,b,m='wood'):
    """древко от a к b, наконечник на конце b"""
    a=V(*a);b=V(*b);d=(b-a)/np.linalg.norm(b-a)
    return [cap(a,b,1.1,1.1,m),cone(b,b+d*9,2.2,.2,'dsteel'),tor(b,1.4,.6,'rust',d)]
def sword_in(p,d=(.2,.1,1)):
    """меч воткнут в тело: из точки p торчит рукоять"""
    p=V(*p);d=V(*d);d/=np.linalg.norm(d);B=basis(d,(0,1,0))
    return [cap(p-d*6,p+d*16,1.2,.9,'dsteel'),cap(p+d*16-B[1]*6,p+d*16+B[1]*6,1,1,'rust'),cap(p+d*16,p+d*24,1.1,1.1,'dleather'),ell(p+d*25,1.6,'rust')]
def stump():
    o=[cone((0,0,0),(0,0,13),13,11,'bark'),cone((0,0,13),(0,0,13.6),10.6,10.6,'tan')]
    o+=[cap((0,0,3),(math.cos(a)*19,math.sin(a)*19,0),3.4,1.4,'bark') for a in(.4,2.3,4.1,5.4)]
    return o
def note_pinned():
    """записка на пне, приколота ножом"""
    return [box((0,0,14.6),(7,8.8,.6),'white',.2,rz(.35))]+[box((.9*k-1,.5*k,15.3),(.5,5.4,.3),'dred',0,rz(.35)) for k in(-2,0,2)]+[cap((0,0,13),(1,.6,22),.5,.4,'dsteel'),cap((1,.6,22),(1.3,.8,27),.9,.9,'dleather')]
def flag_down():
    """знамя культа сломано и брошено: древко лежит, полотнище в грязи"""
    o=[box((-16,0,.9),(15,11,.7),'dred',.4,rz(.08)),box((-4,2,1.0),(4,9,.8),'dred',.3,rz(.5)),tor((-16,0,1.7),5.5,1.1,'gold',(0,0,1)),cap((-16,-4,1.9),(-16,4,1.9),.8,.8,'gold')]
    return o+[cap((0,0,1.6),(-70,0,1.6),1.4,1.4,'wood'),cap((0,0,1.6),(10,4,1.8),1.3,.8,'wood'),cap((-70,0,1.6),(-74,3,4),1.2,.6,'wood'),cap((-31,-12,1.6),(-31,12,1.6),1.2,1.2,'wood')]
def west_site(s,X,Y):
    """X,Y - центр поляны в единицах мира"""
    tx,ty=X/T,Y/T
    # тела культистов с копьём и мечом
    for k,(dx,dy,a,what) in enumerate(((-62,-18,.5,'spear'),(58,40,2.4,'sword'))):
        bx,by=X+dx,Y+dy;blood(s,tx+dx/T,ty+dy/T,26,k+5)
        s.add(lay(cultist),(bx,by,0),a)
        ca,sa=math.cos(a),math.sin(a);rot=lambda x,y:(bx+x*ca-y*sa,by+x*sa+y*ca)
        cx,cy=rot(-6,0)   # грудь
        if what=='spear':
            tx2,ty2=rot(-36,10);s.add(spear((tx2-cx,ty2-cy,74),(0,0,2)),(cx,cy,0),0.,sc=1.)
        else:s.add(sword_in((0,0,10),(.25,.1,1)),(cx,cy,0),0.,sc=1.)
    # пень с запиской 3
    s.add(stump(),(X+NOTE3[0],Y+NOTE3[1],0),.3,sc=1.);s.add(note_pinned(),(X+NOTE3[0],Y+NOTE3[1],0),0.,sc=1.)
    # копья воткнуты в землю, брошенный щит, знамя
    for i,(dx,dy,lx,ly) in enumerate(((-30,72,-8,6),(96,-30,10,-4),(-104,40,-6,-10),(20,-96,6,8))):
        s.add(spear((lx,ly,0),(lx*-.4,ly*-.4,70+i*5)),(X+dx,Y+dy,0),0.,sc=1.)
    s.add(shield((0,0,1.6),'dsteel','rust','rust',9,False,(0,0,1)),(X+26,Y-50,0),0.,sc=1.)
    s.add(flag_down(),(X+110,Y+40,0),2.2,sc=1.)
    s.add(rubble(31,5,'mstone',10),(X-80,Y-70,0),sc=1.)
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else 'west_site_preview.png'
    N=8;s=outdoor(N,N,'grass',hi=260,top=200);X=Y=N/2*T
    s.plane('z',.1,lambda x,y,z:np.hypot(x-X,(y-Y)*1.1)<150+40*fbm(x*.03,y*.03,23),'dirt')
    west_site(s,X,Y)
    for i,(x,y) in enumerate(((.8,1.2),(6.9,.9),(.6,6.6),(3.6,.3),(.3,3.9),(7.6,3.4))):L4.ftree(s,x,y,70+i*6,8,i+40)
    s.bake((64,74,104),(.3,-.6,.8),(90,90,120))
    Image.fromarray(np.clip(s.render(0,bloom=.35,vig=0),0,255).astype(np.uint8)).save(out);print('ok',out)
