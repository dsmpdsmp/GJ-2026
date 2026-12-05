# -*- coding: utf-8 -*-
"""НАРАБОТКИ#8: глава 3 «Тиран». Темница с клетками (в средней - герцог Арион за барьером), огромный коридор со статуями,
в конце которого сидит культист Карпо де Бронтон. Листы герцога и Карпо (стоя: ходьба; сидя: дышит и клюёт носом), портрет Карпо.
Зал Бафомета - комната altar из lore4.py (глава 2 уже отрендерила её заранее).
запуск: python lore5.py [ключи...]   ключи: dungeon corridor arion karpo portraits"""
from lore4 import *
import lore2,lore3,chars,json,portraits
from lore4 import save_n,_wall,_fl
from lore3 import hood,horn
# ================= Карпо де Бронтон: старый сгорбленный культист в рваной робе, лысый, с длинной седой бородой и клюкой.
# Роба до колен, из-под неё видны ноги в обмотках - поэтому у него настоящая ходьба. Капюшон откинут на спину, на шее рог-амулет
def karpo(p):
    b=p['bob'];nod=p.get('nod',0.);hb=b-.6-abs(nod)*.5   # сутулость: голова и плечи ниже и вперёд; nod - клюёт носом (сидя)
    rh,rw,lh,_=hands(p,(9,-10,19),(.15,-.1,1),(7,10,22))
    o=legs(p,'rag','dleather',2.8,17,3.6)
    o+=[cone((0,0,12+b*.5),(0,0,33+b),8.6,5.4,'cultb',1.9,7),cone((0,0,11+b*.5),(0,0,15+b*.5),9.0,8.6,'tatter',2.6,9)]   # роба, рваный подол
    o+=[torso(hb,'cultb',(6.4,7.6,8.6),27),ell((-2.5,0,31+hb),(6.6,8.2,6.2),'cultb'),tor((0,0,20+b),7.2,1.2,'sack'),ell((7,2.6,20+b),(1.6,2.4,3),'sack')]
    o+=[ell((4.6,-3.4,24+b),(1.6,2.6,2.4),'rag'),ell((-5.8,3.6,16+b),(1.4,2.8,3),'rag')]   # заплаты
    o+=[sub(ell((-6.4,0,35+hb),(5.4,8.4,5.6),'cult'),ell((-3.2,0,37+hb),(4.4,7,5),'cult'))]   # откинутый капюшон
    o+=arm((1,-7.4,31+hb),rh,'cultb','rag',2.6,'paleskin',-1)+arm((1,7.4,31+hb),lh,'cultb','rag',2.6,'paleskin')
    H=V(3.2+nod*.8,0,42.5+hb-abs(nod)*.6)
    o+=[ell(H,(5.4,5.2,6.2),'skin'),ell(H+V(-1,0,1.4),(5,5.2,5),'skin'),ell(H+V(5.2,0,-.6),(1.2,1.3,1.5),'skin')]   # лысая голова, нос
    for s in(1,-1):o+=[ell(H+V(3.8,s*2.2,2),(1.1,1.6,.6),'beard'),ell(H+V(-.6,s*4.9,-.4),(1.6,1.2,2.4),'beard')]   # брови, остатки волос
    o+=[cap(H+V(4.4,0,-2.6),H+V(5.4,0,-15),3.8,1.2,'beard'),cap(H+V(4,2.2,-2),H+V(4.4,1.8,-12),2.2,.8,'beard'),cap(H+V(4,-2.2,-2),H+V(4.4,-1.8,-12),2.2,.8,'beard'),cap(H+V(5,-2,-.6),H+V(5.6,2,-.6),.9,.9,'beard')]
    o+=[cap((7,0,32+hb),(9.4,0,25+hb),.4,.4,'leather'),cone((9.4,0,25+hb),(10.6,0,20+hb),1.4,.3,'bone')]   # рог-амулет на шнурке
    d=V(*rw);d/=np.linalg.norm(d);t=V(*rh)
    o+=[cap(t+d*8,t-d*22,1.1,1,'wood'),ell(t+d*9,(2,2,1.8),'wood'),cap(t+d*9,t+d*9+V(3,0,3),.8,.5,'wood')]   # клюка
    return o+eyepair(H,2.3,5.2,.9,'human')
def karposit(p):
    """сидит на каменной плите (плиту рисует комната): ноги вперёд, клюка прислонена к плечу. Дышит и клюёт носом (кадры idle)"""
    q=dict(p,ph=None,rh=(9,-8,13),rw=(-.15,-.2,1),lh=(10,7,12),nod=math.sin(p['t'])*1.6);o=xf(karpo(q),None,(0,0,-10))
    o=[k for k in o if k.c[2]>7]
    o+=[cap((1,s*4.4,8),(11,s*5,8.6),3.2,2.9,'rag') for s in(1,-1)]+[cap((11,s*5,8.6),(12,s*5.4,1.6),2.8,2.4,'rag') for s in(1,-1)]+[ell((13,s*5.4,1.4),(3.2,2.2,1.6),'dleather') for s in(1,-1)]
    return o+[cone((0,0,4),(0,0,10),9.4,8.8,'tatter',2.2,8)]
def stone_of(o):
    for q in o:q.m=MI['stone']
    return o
def cultist_statue():
    """статуя первого культиста: культист в капюшоне с рогами, высеченный в камне, на постаменте"""
    from chars import pose
    o=stone_of(lore3.cultist(pose()))
    ped=[box((0,0,7),(18,18,7),'stone',.8),box((0,0,15),(14,14,1.6),'mstone',.5)]
    return ped+xf(o,None,(0,0,16.5),1.5)
# координаты совпадают с main.gd (D_ARION, D_DOOR, D_START, D_SKELS, D_EMPTY)
DOOR_Y=4.2     # красная дверь в зал Бафомета на стене x=0
IN_Y=7.8       # дверь из лаборатории (за спиной, заперта)
CELL_Y=2.2     # линия решёток
ARION_CELL=2   # клетка 2: x 5..7
def _skel_lay(p): return chars.skel(p,armor=False,weapon=False)
def dungeon():
    """ТЕМНИЦА: шесть клеток вдоль стены y=0. В 0 и 4 - скелеты, в 2 - герцог (живой, его ставит игра), 5 - пустая со свежей соломой.
    Красная арка в стене x=0 ведёт к Бафомету, у входа из лаборатории - запертая дверь"""
    s=mk(14,10,96,'floor','brick')
    archx(s,IN_Y*T,17,32,'plank');door_bands(s,'x',IN_Y*T);s.light((30,IN_Y*T,40),(140,160,255),110,.5,False)
    archx(s,DOOR_Y*T,24,44,'void');s.light((20,DOOR_Y*T,30),(255,70,40),190,1.2,False,.14);sigil_paint(s,'x',DOOR_Y*T,74,12)
    for i in range(7):s.add(bars((1+i*2)*T,2,(1+i*2)*T,CELL_Y*T,46),sc=1.)
    for i in range(6):
        x0,x1=(1+i*2)*T,(3+i*2)*T;s.add(bars(x0,CELL_Y*T,x1,CELL_Y*T,46),sc=1.)
        s.add(straw(),(x0+.5*T,.5*T,0),i)
        if i in(1,3):s.add(bones(i+3,5),(x1-.4*T,.5*T,0),shadow=False)
        if i==3:s.add(bucket(),(x0+.4*T,1.5*T,0))
    # скелеты в клетках 0 и 4, кандалы на стене над ними
    body(s,_skel_lay,1.9,1.2,.4,31,False);body(s,_skel_lay,10.1,1.0,2.3,32,False)
    for x in(2.0,10.0):_wall(s,chains_w(2),'y',x,0)
    s.add(skull(),(12.4*T,.7*T,0),.6,sc=1.)
    # клетка герцога: миска, ведро, огарок; слабый голубой свет барьера
    s.add(bucket(),(5.4*T,.6*T,0));s.add(candles(2,51),(6.7*T,.5*T,0));s.light((6*T,1.1*T,30),(110,190,255),120,.9,False,.1)
    # зал: жаровни, колонны, стол тюремщика, бочки, кровь и лужи
    br(s,4.6,5.8);br(s,9.6,5.8);tx(s,6.0);tx(s,2.6,.8)
    for x,y in((4.0,8.4),(8.6,8.4),(12.0,5.0)):s.add(pillar(120),(x*T,y*T,0))
    s.add(table(),(11.4*T,7.6*T,0),.2);s.add(xf(candles(4,5),None,(0,0,18)),(11.4*T,7.6*T,0));s.light((11.4*T,7.6*T,26),(255,180,90),80,.8,False,.1)
    for dx,dy in((-.6,-.4),(.6,.5)):s.add(stool(),((11.4+dx)*T,(7.6+dy)*T,0),sc=1.)
    s.add(keyboard_w(),(12.6*T,0,42),math.pi/2,sc=1.)
    stuff(s,13.1,9.1);s.add(cage(),(13.3*T,3.6*T,0));_fl(s,skull_pile(8,3),13.2,7.0);_fl(s,rat(),7.4,9.3,1.2,False);_fl(s,rat(),3.0,3.2,4.0,False)
    for x,y,r,d in((3.4,6.6,30,3),(8.0,4.4,40,5),(12.3,3.0,24,8),(6.6,9.0,26,9)):puddle(s,x,y,r,d)
    blood(s,6.0,2.9,14,4);blood(s,2.4,4.8,12,6);s.add(bones(41,6),(8.8*T,6.6*T,0),shadow=False)
    carpet(s,1.5*T,DOOR_Y*T,1.5*T)
    cobweb(s,(0,0),110)
    s.tufts(140,lambda x,y:y>9*T or x>13.5*T,'moss',3,3);s.bake((60,66,100));return s,dict(bloom=.45,vig=0)
# ================= КОРИДОР: огромный, вдоль оси x. Вход - с открытого края (x=26), в конце - у стены x=0 - врата в зал Бафомета.
# По красной дорожке посередине; слева и справа чередуются статуи первых культистов и самого Бафомета, между ними жаровни.
# Координаты совпадают с main.gd (C_START, C_KARPO, C_GATE)
CN,CM=26,7
CY=3.5          # ось дорожки
KARPO=(2.0,1.9) # где сидит Карпо (каменная плита у врат, сбоку от дорожки)
def corridor():
    s=mk(CN,CM,130,'floor','brick')
    archx(s,CY*T,34,72,'void');door_bands(s,'x',CY*T,(22,46),34);sigil_paint(s,'x',CY*T,104,16)   # врата
    s.light((20,CY*T,40),(255,60,30),260,1.3,False,.14)
    for y in(CY-1.3,CY+1.3):s.add(pillar(140),(.6*T,y*T,0))
    carpet(s,CN*T/2,CY*T,CN*T/2,W=24)
    xs=np.arange(4.4,CN-1,3.4)
    for i,x in enumerate(xs):
        for row,(y,a) in enumerate(((0.95,math.pi/2),(CM-0.95,-math.pi/2))):
            st=statue() if (i+row)%2 else cultist_statue()
            s.add(st,(x*T,y*T,0),a,sc=1.)
            s.light((x*T,y*T+(26 if row==0 else -26),20),(255,120,60),90,.55,False,.1)
        if i<len(xs)-1:
            for y in(1.0,CM-1.0):br(s,x+1.7,y)
    for x in xs[::2]+1.7:s.add(banner('bannerR'),(x*T,2,64),np.pi/2,sc=1.)
    for x in(2.8,CN-2.0):ty(s,x)
    # плита, на которой сидит Карпо, огарки и миска рядом
    s.add([box((0,0,4.5),(8,9,4.5),'stone',.8)],(KARPO[0]*T-4,KARPO[1]*T,0),sc=1.)
    s.add(candles(4,61),((KARPO[0]+.9)*T,(KARPO[1]-.8)*T,0));s.add(candles(3,62),(1.4*T,(CY+1.9)*T,0))
    _fl(s,bucket(),KARPO[0]-.2,KARPO[1]-.9);_fl(s,skull_pile(6,4),1.2,CM-.7);_fl(s,rat(),9.0,CY-1.4,.6,False);_fl(s,bones(51,5),15.6,CM-2.0,0,False)
    blood(s,6.2,CY+.4,10,3);blood(s,19.0,CY-.6,12,5);cobweb(s,(0,0),140)
    s.tufts(160,lambda x,y:y>CM*T-20 or x>CN*T-30,'moss',3,3);s.bake((64,48,80));return s,dict(bloom=.55,vig=0)
ROOMS5=[('dungeon',dungeon,()),('corridor',corridor,())]
START5=dict(dungeon=(1.4,IN_Y),corridor=(CN-1.4,CY))
NPC5=dict(arion=(lore3.arion,'none'),karpo=(karpo,'none'),karposit=(karposit,'none'))
def npc_sheet(a):
    """лист <ключ>.png: 15 кадров x 8 направлений, клетка 72 (как у gravano.png)"""
    k,G=a;import dirs8
    lore2.SM.update(NPC5)
    dirs8.rows(k,('SE','SW','NW','NE')+dirs8.NEWD).save(os.path.join(G,k+'.png'));return k
def karpo_portrait(G):
    portraits.F['karpo']=karpo;portraits.portrait('karpo')
    import shutil;shutil.copy(os.path.join(G,'p_karpo.png'),os.path.join(G,'p_tramp.png'));return 'p_karpo'
if __name__=='__main__':
    from multiprocessing import Pool
    G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets');only=sys.argv[1:];ok=lambda n:not only or n in only
    with Pool(6) as p:
        a=p.map_async(save_n,[(n,f,ar,G) for n,f,ar in ROOMS5 if ok(n)],1)
        c=p.map_async(npc_sheet,[(k,G) for k in NPC5 if ok(k) or (k.startswith('karpo') and 'karpo' in only)],1)
        d=p.map_async(karpo_portrait,[G] if ok('karpo') or 'portraits' in only else [],1)
        print(c.get(),d.get());J=dict(a.get())
    from scipy import ndimage
    for n in J:   # закрыть недостижимые карманы (клетки за решёткой тоже): оставить область, связанную с входом
        f=os.path.join(G,n+'_walk.png');w=np.array(Image.open(f))>127;lab,_=ndimage.label(w);q=np.argwhere(w);k=q[np.abs(q-[int(START5[n][1]*T/3),int(START5[n][0]*T/3)]).sum(1).argmin()]
        Image.fromarray(((lab==lab[tuple(k)])*255).astype(np.uint8)).save(f)
    if J:
        fn=os.path.join(G,'rooms.json');o=json.load(open(fn));o.update(J);json.dump(o,open(fn,'w'))
    print('ok',list(J))
