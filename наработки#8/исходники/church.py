# -*- coding: utf-8 -*-
"""НАРАБОТКИ#7: заброшенная церквушка в лесу главы 2.
Снаружи (church_ext) её ставит в лес forest_big.py, внутри - отдельная комната church.
Церковь деревянная, собрана без единого гвоздя: балки прогнили, пол местами провалился, окна выбиты или заколочены.
У входа в пол врезан остывший знак культа (кольцо с ВОСЕМЬЮ длинными шипами: это ключ к гримуару), под лавкой гримуар.
запуск: python church.py          - комната church в игру (+ rooms.json)
        python church.py ext out  - превью наружного вида"""
from dwarfhome import *
import lore4 as L4
from lore4 import save_n
import lore2
import slav_new   # материал soot
mat('cdust','1c1412 2e211c 46322a 5e4537 785a46 8e6c54')   # пыль и труха на полу
mat('ypaper','2a2418 4a3f28 6e5e3a 948050 b6a26a d4c48c')  # пожелтевшая бумага
# ---------------- знак культа: то же шипастое кольцо, что и печать на скале (8 длинных шипов), но лёжа на полу
def floor_sign(cx,cy,k):
    """кольцо, ровно ВОСЕМЬ длинных шипов наружу (их считают: это ключ к гримуару) и руна-крюк внутри"""
    def uv(x,y):return (x-cx)/k,(y-cy)/k
    def disk(x,y,z):u,v=uv(x,y);return np.hypot(u,v)<84
    def ring(x,y,z):
        u,v=uv(x,y);r=np.hypot(u,v);a=np.arctan2(v,u);sp=np.zeros_like(r,bool)
        for q in range(8):
            d=np.abs(np.angle(np.exp(1j*(a-q*math.pi/4))));sp|=(r>86)&(r<150)&(d<.2*(1-(r-86)/64))
        return (np.abs(r-86)<6)|sp
    pts=[[(0,40),(0,-40)],[(0,40),(22,58),(31,45)],[(0,-40),(-30,-40),(-35,-28)]]
    def hook(x,y,z):
        u,v=uv(x,y);d=np.full(np.shape(u),1e9,F32)
        for P in pts:
            for (ax,ay),(bx,by) in zip(P,P[1:]):
                dx,dy=bx-ax,by-ay;t=np.clip(((u-ax)*dx+(v-ay)*dy)/(dx*dx+dy*dy),0,1);d=np.minimum(d,np.hypot(u-ax-t*dx,v-ay-t*dy))
        return d<8
    return disk,ring,hook
def pew(L=34,broken=False):
    """церковная лавка: сиденье, спинка, боковины"""
    o=[box((0,0,9),(L,6,1.3),'plank',.3),box((0,-5.4,17),(L,1.1,8),'plank',.3)]+[box((s*(L-1.5),0,8),(1.4,6.4,8),'wood',.2) for s in(1,-1)]
    if broken:o=[box((-L*.3,0,9),(L*.7,6,1.3),'plank',.3),box((-L*.3,-5.4,17),(L*.7,1.1,8),'plank',.3),box((-(L-1.5),0,8),(1.4,6.4,8),'wood',.2),box((L*.55,1,3),(L*.4,5,1.2),'plank',.3,ry(.35))]
    return o
def board_x(y,z,w,h,n=3,seed=1):
    """доски крест-накрест поверх окна на стене x=0"""
    rs=np.random.RandomState(seed);return [box((2,y,z+rs.uniform(-h*.6,h*.6)),(1.2,w+4,2.2),'plank',.3,rx(rs.uniform(-.5,.5))) for _ in range(n)]
def board_y(x,z,w,h,n=3,seed=1):
    rs=np.random.RandomState(seed);return [box((x,2,z+rs.uniform(-h*.6,h*.6)),(w+4,1.2,2.2),'plank',.3,ry(rs.uniform(-.5,.5))) for _ in range(n)]
def scraps(s,rs,x0,y0,x1,y1,n):
    for i in range(n):
        x,y=rs.uniform(x0,x1)*T,rs.uniform(y0,y1)*T
        s.add(lore._Lay([box((0,0,.5),(rs.uniform(2.4,4.4),rs.uniform(3,5.4),.4),'ypaper',0,rz(rs.uniform(0,3)))]),(x,y,0),sc=1.,ol=False)
def grimoire(): return [box((0,0,2),(6,8,2),'dleather',.6),box((.6,0,2),(5.4,7.4,1.5),'ypaper',.3),box((0,0,4.1),(6.2,8.2,.4),'dleather',.4),ell((0,0,4.6),(2,2,.4),'dred')]
CHURCH_N,CHURCH_M,CHURCH_H=11,9,120
DOOR_Y=7.0           # дверь на стене x=0
SIGN=(3.0,6.8)       # знак культа у самого входа
GRIM=(7.6,5.4)       # лавка, под которой гримуар
def church_in():
    n,m,H=CHURCH_N,CHURCH_M,CHURCH_H;s=lore2.mk(n,m,H,'plank','plank');rs=np.random.RandomState(3)
    archx(s,DOOR_Y*T,17,40,'void')   # вход: дверной проём, за ним ночь
    s.add([box((3,0,20),(1.2,15,20),'charw',.3,rz(.9))],(0,(DOOR_Y+.5)*T,0),sc=1.)   # створка висит на одной петле
    # окна: на левой стене выбитое и заколоченное, на правой заколоченное и выбитое
    winx(s,2.2*T,11,48,96,'void');winx(s,4.6*T,11,48,96,'glassP');s.add(board_x(4.6*T,72,11,22,3,2),(0,0,0),sc=1.)
    winy(s,3.2*T,11,48,96,'glassP');s.add(board_y(3.2*T,72,11,22,3,4),(0,0,0),sc=1.)
    winy(s,8.6*T,11,48,96,'void')
    for y in(2.2,):s.light((24,y*T,70),(120,150,230),190,.9,False)   # лунный свет из выбитых окон
    s.light((8.6*T,24,70),(120,150,230),190,.9,False)
    s.add([box((1.4,2.2*T+rs.uniform(-8,8),48+k*7),(.6,2,1.2),'glassP',.1,rx(rs.uniform(-1,1))) for k in range(3)],(0,0,0),sc=1.)   # осколки в раме
    # опорные балки: часть сгнила и рухнула
    for x in(3.4,7.6):s.add([box((0,0,H/2),(3.4,3.4,H/2),'wood',.4)],(x*T,.5*T,0),sc=1.)
    for x,y,a,t in((10.2,2.2,.3,.08),(1.6,1.6,1.9,.05)):s.add([cap((0,0,3),(90,0,3),3.4,2.8,'charw')],(x*T,y*T,0),a,sc=1.)
    s.add([cap((0,0,3),(0,0,96),3.4,2.6,'charw')],(9.6*T,6.4*T,0),.6,1.15,sc=1.)   # балка рухнула наискось
    # алтарь у правой стены: голый, с остатками ткани, огарки
    s.add([box((0,0,12),(26,9,12),'wood',.4),box((0,0,24.4),(28,10,1),'plank',.3),box((6,4,19),(10,.8,6),'rag',.2)],(5.4*T,1.0*T,0),sc=1.)
    s.add(candle_stubs(),(4.8*T,1.0*T,25),sc=1.);s.add(candle_stubs(),(6.1*T,1.1*T,25),1.2,sc=.8)
    s.add([box((0,0,2),(4,24,2),'charw',.3)],(5.4*T,.2*T,58),sc=1.)   # перекладина: креста больше нет
    # лавки рядами, проход посередине; одна перевёрнута, одна сломана
    for row,y in enumerate((3.0,4.2,5.4)):
        for x in(2.6,7.6):
            br=(row,x)==(1,2.6);tip=(row,x)==(0,7.6)
            if tip:s.add(xf(pew(),rx(1.4),(0,0,0)),(x*T,y*T,6),.15,sc=1.)
            else:s.add(pew(broken=br),(x*T,y*T,0),.04*(row-1),sc=1.)
    s.add(grimoire(),(GRIM[0]*T+6,GRIM[1]*T+2,0),.5,sc=1.)
    # знак культа, врезан в пол у входа: остыл давно
    dk,rg,hk=floor_sign(SIGN[0]*T,SIGN[1]*T,.4)
    s.plane('z',.12,dk,'soot');s.plane('z',.18,rg,'dred');s.plane('z',.22,hk,'dred')
    s.light((SIGN[0]*T,SIGN[1]*T,24),(170,50,36),110,.5,False,.05)
    # провалы в полу: сквозь доски темнота; ходить по ним нельзя
    for (x,y,r,sd) in((9.4,7.6,30,5),(1.8,3.0,22,6)):
        g=lambda a,b,z,x=x,y=y,r=r,sd=sd:np.hypot(a-x*T,(b-y*T)*1.2)+16*(fbm(a*.08,b*.08,sd)-.5)<r
        s.plane('z',.25,lambda a,b,z,g=g:g(a,b,z),'void')
        s.plane('z',.24,lambda a,b,z,g=g,x=x,y=y,r=r,sd=sd:(np.hypot(a-x*T,(b-y*T)*1.2)+16*(fbm(a*.08,b*.08,sd)-.5)<r+5)&((a%9)<1.4),'charw')
        s.occ.append(([ell((0,0,15),(r*.9,r*.75,12),'stone')],V(x*T,y*T,0)))
        for k in range(3):s.add([box((0,0,1),(r*.4,3.6,1.2),'plank',.2,ry(rs.uniform(-.6,.6)))],(x*T+rs.uniform(-r,r)*.6,y*T+rs.uniform(-r,r)*.6,0),rs.uniform(0,3),sc=1.)
    # огарки повсюду, клочья бумаги, пыль, паутина
    for x,y in((1.2,1.2),(9.8,1.0),(10.4,4.6),(1.0,5.6),(4.6,7.6),(6.4,8.2),(10.2,8.4)):s.add(candle_stubs(),(x*T,y*T,0),rs.uniform(0,6),sc=1.)
    scraps(s,rs,.6,.8,10.6,8.6,26)
    s.plane('z',.1,lambda a,b,z:(a>4)&(b>4)&(a<CHURCH_N*T-4)&(b<CHURCH_M*T-4)&(fbm(a*.05,b*.05,17)>.76),'cdust')
    s.add(corner_web(),(1.5,1.5,40),sc=1.);s.add(hanging_webs(),(5.6*T,3,40),np.pi/2,sc=1.);s.add(hanging_webs(),(3,8.0*T,40),sc=1.)
    s.tufts(60,lambda a,b:(a>9.8*T)|(b>8.4*T),'moss',3,3)
    s.outdoor=(.05,.06,.1);s.bake((52,56,86));return s,dict(bloom=.35,vig=0)
# ---------------- снаружи: деревянная церквушка с колокольней, для forest_big.py (вход смотрит в +x)
CH_W,CH_L,CH_H=30,48,46
def church_ext():
    """вход в торце +y под колокольней, окна на длинном боку +x; оба фасада видны с камеры"""
    w,L,h=CH_W,CH_L,CH_H;o=[box((0,0,h/2),(w,L,h/2),'plank',.3)]
    roof=roofgable(L,w,h,34,'charw')
    o.append(sub(roof,box((w*.45,-L*.3,h+16),(12,14,16),'charw')))   # дыра в крыше на видимом скате
    o+=[cap((w*.45+a,-L*.3+q,h+6),(w*.45+a-3,-L*.3+q,h+26),1.3,1,'wood') for a,q in((-4,-8),(3,1),(6,9))]   # торчат голые стропила
    # колокольня над входом: сруб, высокий шатёр, шпиль сломан и свернулся набок
    tY=L-10
    o+=[box((0,tY,h+30),(11,11,30),'plank',.3),box((0,tY,h+61),(13,13,2),'wood',.2),cone((0,tY,h+62),(0,tY,h+108),16,1.5,'charw',0,4)]
    o+=[box((11.4,tY,h+42),(.6,4,7),'void'),box((0,tY+11.4,h+42),(4,.6,7),'void')]   # проёмы звонницы
    o+=[cap((0,tY,h+104),(6,tY+4,h+114),1.2,.6,'charw')]
    # вход в торце: проём, висящая створка, ступени
    door_=[box((.4,0,17),(1.2,10,17),'void'),box((1.4,0,35),(1.6,12,1.6),'wood',.2),box((5,0,1.2),(5,15,1.2),'stone',.4),box((9,0,.6),(4,13,.6),'stone',.4)]+[box((1.4,s*11,17),(1.4,1.4,18),'wood',.2) for s in(1,-1)]
    door_+=[box((7,-15,16),(1,9,16),'charw',.2,rz(.95))]
    o+=onwall(door_,'y',L)
    # окна на длинном боку +x: выбитые и заколоченные по очереди
    side=[]
    for y,boarded in((-34,True),(-12,False),(10,True),(32,False)):
        side+=[box((.4,y,26),(.8,5,10),'void'),box((1.,y,37.5),(1.4,6.6,1),'wood',.2)]
        if boarded:side+=[box((1.6,y,26+d),(1.2,7.5,1.5),'plank',.2,rx(a)) for d,a in((-4,.45),(3,-.5))]
        else:side+=[box((1.4,y+3,20),(.6,1.6,3),'glassP',.1,rx(.6))]
    o+=onwall(side,'x',w)
    o+=[box((w+3,y,1.5),(4,6,1.5),'charw',.3,rz(a)) for y,a in((-22,.5),(18,-.3))]   # отвалившиеся доски у стены
    return o
# ---------------- старое высохшее дерево у левой стены (-x) рядом с входом
mat('deadw','0e0c10 221e21 3b3537 5c5552 857c72 b2a796',tex=barkt)   # серебристо-серая мёртвая древесина, кора облезла
def old_tree(sd=5):
    """очень старое сухое дерево: толстый перекрученный ствол с дуплом и трещиной, вершина обломана,
    редкие голые корявые сучья тянутся в стороны и над крышей церкви, корни вылезли из земли, рядом обломанный сук"""
    rs=np.random.RandomState(sd);o=[]
    def limb(p,d,L,r,depth):   # корявая ветвь: ломаная с изгибами, сужается, ветвится
        n=4;seg=L/n
        for i in range(n):
            d=d+V(rs.uniform(-.45,.45),rs.uniform(-.45,.45),rs.uniform(-.15,.25));d=d/np.linalg.norm(d)
            q=p+d*seg;r2=max(r*.72,.7);o.append(cap(p,q,r,r2,'deadw'));p,r=q,r2
            if depth>0 and i in(1,3) and rs.rand()<.8:
                a=rs.uniform(.6,1.1)*rs.choice([-1,1]);sd_=V(d[0]*math.cos(a)-d[1]*math.sin(a),d[0]*math.sin(a)+d[1]*math.cos(a),d[2]+rs.uniform(-.1,.4))
                limb(p,sd_/np.linalg.norm(sd_),L*.5,r*.7,depth-1)
        if depth==0 and rs.rand()<.5:o.append(cap(p,p+d*6+V(0,0,-3),r,.6,'deadw'))   # обломанный кончик
    # ствол: толстый, кривой, с наклоном к церкви (+x), перекручен
    pts=[V(0,0,-6),V(2,1,30),V(-3,4,62),V(4,2,95),V(9,-1,122)];rad=[24,19,16,13,11]
    for i in range(4):o.append(cap(pts[i],pts[i+1],rad[i],rad[i+1],'deadw'))
    o.append(ell((0,0,10),(31,29,16),'deadw'))   # раздутый комель
    o.append(cap(V(9,-1,122),V(14,-3,138),11,8,'deadw'));o.append(cone((14,-3,138),(15,-4,150),8,2,'deadw',3,6))   # обломанная расщеплённая вершина
    o+=[ell((-11,12,46),(4,8,13),'void'),ell((-9,11,46),(6,10,15),'charw')]   # дупло к камере
    o+=[box((-21+k*7,8,70),(1.4,3.5,26),'charw',.2,rz(.3*k)) for k in range(2)]   # трещины коры
    for k in range(9):   # корни вылезли из земли
        a=k*math.tau/9+rs.uniform(-.2,.2);d=V(math.cos(a),math.sin(a),0);L=rs.uniform(55,85)
        o+=[cap(V(0,0,16)+d*14,d*L*.45+V(0,0,7),13,8,'deadw'),cap(d*L*.45+V(0,0,7),d*L+V(0,0,-3),8,2,'deadw')]
    # сучья: несколько толстых обломанных и несколько длинных корявых
    for z,a,L,r,dz in((58,2.3,95,7,.1),(82,-.5,130,6.5,.25),(96,1.3,115,6,.3),(110,3.7,105,5.5,.35),(124,.2,95,5,.5),(134,2.1,80,4,.6),(70,4.9,70,5,.15)):
        d=V(math.cos(a),math.sin(a),dz);d/=np.linalg.norm(d);c=V(0,0,z)+V(rs.uniform(-3,3),rs.uniform(-3,3),0)
        limb(c+d*10,d,L,r,2)
    for z,a in((40,4.4),(74,.9)):d=V(math.cos(a),math.sin(a),.2);o.append(cap(V(0,0,z),V(0,0,z)+d*30,8,6,'deadw'));o.append(ell(V(0,0,z)+d*30,(6,6,6),'charw'))   # спиленные культи
    o.append(cap(V(-60,40,4),V(-15,78,6),7,4,'deadw'));o.append(cap(V(-32,60,5),V(-38,75,14),3,1.2,'deadw'))   # отломившийся сук на земле
    return o
OLD_TREE=(-92,38)   # от центра церкви (до масштаба 1.25 не умножать): у левой (-x) стены, ближе к двери в торце +y
if __name__=='__main__':
    if len(sys.argv)>2 and sys.argv[1]=='ext':
        s=outdoor(7,7,'grass',hi=260,top=260);s.add(church_ext(),(3.5*T,3.5*T,0),0,sc=1.25);s.add(old_tree(),(3.5*T+OLD_TREE[0],3.5*T+OLD_TREE[1],0),.0,sc=1.);s.bake((90,90,120),(.3,-.6,.8),(120,120,150));Image.fromarray(s.render(0,bloom=.3,vig=0)).save(sys.argv[2]);print(sys.argv[2])
    else:
        G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
        n,J=save_n(('church',church_in,(),G))
        from scipy import ndimage
        f=os.path.join(G,n+'_walk.png');w=np.array(Image.open(f))>127;lab,_=ndimage.label(w);q=np.argwhere(w);k=q[np.abs(q-[int(DOOR_Y*T/3),int(1.2*T/3)]).sum(1).argmin()]
        Image.fromarray(((lab==lab[tuple(k)])*255).astype(np.uint8)).save(f)
        fn=os.path.join(G,'rooms.json');o=json.load(open(fn));o[n]=J;json.dump(o,open(fn,'w'));print('ok',n,J['w'],J['h'])
