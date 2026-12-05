# -*- coding: utf-8 -*-
"""НАРАБОТКИ#7: «Брошенные повозки» в лесу главы 2 (вместо забытых могил, клетка L4.GRAVES = 53 x 69).
Три повозки обоза, что вёз сено в ныне сожжённую деревню:
  - сгоревшая: от неё остался горелый пустырь, пепел, обугленные балки и железные ободья колёс;
  - разбитая: завалилась набок, колесо отлетело, сено разбросано повсюду;
  - почти целая: под рваным тентом, в ней герои находят записку 4.
В лес её ставит forest_big.py (wagons_site), а в готовую игру - one_chunk.py (перерисовывает ОДИН квадрат леса).
python wagons_site.py [out.png]   - превью"""
import os,sys,math
from church import *
import lore3
from lore3 import wheel,charbeam,outdoor
from world import T
WAG_A=(42.,-34.)    # почти целая повозка с запиской (смещение от центра поляны, единицы мира)
WAG_B=(-62.,26.)    # разбитая, сено
WAG_C=(30.,92.)     # сгоревшая
def cart(cover=True,torn=False):
    """кузов на четырёх колёсах; тент рваный или без тента"""
    o=[box((0,0,15),(24,12,1.6),'plank',.3)]+[box((0,s*12,20),(24,1.2,5),'plank',.3) for s in(1,-1)]+[box((-24,0,20),(1.2,12,5),'plank',.3)]
    for x in(-15,15):
        for y in(-15,15):o+=wheel(x,y)
    if cover:
        t=inter(sub(cone((-22,0,24),(16,0,24),14,14,'white'),cone((-24,0,24),(18,0,24),12.6,12.6,'white')),box((-3,0,33),(22,16,9),'white'))
        o.append(sub(t,ell((6,-12,32),(8,6,7),'white')) if torn else t)
        o+=[cap((x,-13,24),(x,13,24),.0,.0,'wood') for x in()]+[tor((x,0,24),13.4,.7,'wood',(1,0,0)) for x in(-20,-3,14)]
    return o
def note_box():
    """ящик в кузове, на нём записка"""
    return [box((-8,4,19),(6,5,4),'plank',.5),box((-8,4,23.4),(3.4,4.2,.3),'white',.1,rz(.3)),box((-8.4,4,23.8),(.3,3,.15),'dred',0,rz(.3))]
def hay_pile(r=12,sd=1):
    rs=np.random.RandomState(sd);o=[ell((0,0,r*.2),(r,r*.8,r*.4),'tan'),ell((r*.1,0,r*.38),(r*.7,r*.55,r*.25),'gold')]
    for k in range(10):
        a=rs.uniform(0,6.3);d=rs.uniform(.3,1.1)*r;p=V(d*math.cos(a),d*math.sin(a),.8);q=p+V(math.cos(a+1.4)*5,math.sin(a+1.4)*5,rs.uniform(0,1.5))
        o.append(cap(p,q,.5,.4,'gold'))
    return o
def broken_cart():
    """разбитая повозка: завалилась на сломанную ось, одного колеса нет, борт выбит"""
    o=[box((0,0,15),(24,12,1.6),'plank',.3),box((0,12,20),(24,1.2,5),'plank',.3),box((-24,0,20),(1.2,12,5),'plank',.3),box((14,-12,18),(9,1.2,4),'plank',.3,rz(.25))]
    for x,y in((-15,15),(15,15),(-15,-15)):o+=wheel(x,y)
    o+=[cap((15,-16,10),(26,-14,3),1.4,1.2,'wood')]   # сломанная ось
    o+=hay_pile(11,4)
    return xf(o,ry(.15)@rx(-.42),(0,0,-4))
def charred():
    """что осталось от сгоревшей: обугленный остов, железные ободья, головешки"""
    o=[box((0,0,3),(20,10,1.6),'charw',.4,rz(.1))]
    o+=[tor((-14,-15,1.4),8.4,1.4,'dsteel',(0,0,1)),tor((13,17,1.6),8.4,1.4,'dsteel',(.15,0,1)),tor((19,-12,8),8.4,1.4,'dsteel',(0,.9,.4))]
    o+=xf(charbeam(26),rz(.4),(-10,6,0))+xf(charbeam(20,-1),rz(2.2),(12,-4,0))+xf(charbeam(16),rz(4.1),(4,10,0))
    for k in range(7):o.append(cap((k*7-22,(k%3-1)*9,1.6),(k*7-15,(k%3-1)*9+4,1.8),1.6,1.2,'charw'))
    o+=[cap((x,y,0),(x+2,y-1,h),2,1.3,'charw') for x,y,h in((-20,-10,22),(19,9,17),(-18,11,12))]   # обгорелые стойки кузова
    return o
def wagons_site(s,X,Y,ground=False):
    """X,Y - центр поляны (единицы мира). Плоскости земли - в рамке (forest_big.clip ставит её снаружи)"""
    cx,cy=X+WAG_C[0],Y+WAG_C[1]
    s.plane('z',.1,lambda x,y,z:np.hypot(x-X,(y-Y)*1.1)<150+30*fbm(x*.03,y*.03,29),'dirt')
    s.plane('z',.13,lambda x,y,z:np.hypot(x-cx,(y-cy)*1.1)<46+16*fbm(x*.05,y*.05,37),'ash')      # горелый пустырь
    s.plane('z',.15,lambda x,y,z:np.hypot(x-cx,(y-cy)*1.1)<26+10*fbm(x*.08,y*.08,38),'soot')
    bx,by=X+WAG_B[0],Y+WAG_B[1]   # сено разбросано по всей поляне, гуще у разбитой
    s.plane('z',.14,lambda x,y,z:(np.hypot(x-bx,y-by)<95+30*fbm(x*.04,y*.04,41))&(fbm(x*.09,y*.09,42)>.52),'tan')
    s.plane('z',.16,lambda x,y,z:(np.hypot(x-X,y-Y)<170)&(fbm(x*.21,y*.21,43)>.72),'gold')
    if ground:return
    s.add(cart(True,True),(X+WAG_A[0],Y+WAG_A[1],0),.55,sc=1.);s.add(note_box(),(X+WAG_A[0],Y+WAG_A[1],0),.55,sc=1.)
    s.add([cap((24,0,4),(52,8,1.5),1,1,'wood'),cap((24,-12,4),(50,-8,1.5),1,1,'wood')],(X+WAG_A[0],Y+WAG_A[1],0),.55,sc=1.)   # оглобли на земле, лошадей нет
    s.add(broken_cart(),(bx,by,0),2.5,sc=1.);s.add(wheel(0,0),(bx+46,by-6,-9),0.,1.45,sc=1.)   # отлетевшее колесо лежит плашмя
    rs=np.random.RandomState(17)
    for k in range(7):s.add(hay_pile(rs.uniform(5,9),k+20),(bx+rs.uniform(-90,90),by+rs.uniform(-70,80),0),rs.uniform(0,6),sc=1.)
    s.add(charred(),(cx,cy,0),.3,sc=1.)
    s.add(rubble(51,5,'mstone',9),(X-30,Y-80,0),sc=1.)
    ring_trees(s,X/T,Y/T)
def ring_trees(s,cx,cy):
    """деревья плотным кольцом по краю поляны (3.1 - 4.6 клетки от центра): тропа к повозкам остаётся свободной.
    Правее центра (по экрану) не ставим: крона ушла бы в соседний квадрат леса, а перерисовывается только один"""
    rs=np.random.RandomState(73);n=0;got=[]
    for k in range(60):
        a=rs.uniform(0,2*math.pi);r=rs.uniform(3.1,4.6);x,y=cx+r*math.cos(a),cy+r*math.sin(a)
        if (x-cx)-(y-cy)>4.3 or L4.pathd(np.float32(x*T),np.float32(y*T))<1.5*T or any(math.hypot(x-p,y-q)<1.25 for p,q in got):continue
        got.append((x,y))
        sd=int(rs.randint(1000));k_=sd%6
        if k_<2:s.add(L4.pine(int(70+sd%50),8+sd%4,sd),(x*T,y*T,0),sd*.7,sc=.9)
        elif k_==5:L4.ftree(s,x,y,60+sd%30,7,sd,dead=True)
        else:L4.ftree(s,x,y,70+sd%60,8+sd%4,sd,('leaf','leafA','leafG')[sd%3])
        n+=1
        if n>=16:break
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else 'wagons_preview.png'
    N=8;s=outdoor(N,N,'grass',hi=260,top=200);X=Y=N/2*T
    wagons_site(s,X,Y)
    for i,(x,y) in enumerate(((.8,1.2),(6.9,.9),(.6,6.6),(3.6,.3),(.3,3.9),(7.6,3.4))):L4.ftree(s,x,y,70+i*6,8,i+40)
    s.bake((64,74,104),(.3,-.6,.8),(90,90,120))
    Image.fromarray(np.clip(s.render(0,bloom=.35,vig=0),0,255).astype(np.uint8)).save(out);print('ok',out)
