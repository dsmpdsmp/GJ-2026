# -*- coding: utf-8 -*-
"""Артефакты героев для аукциона: по 2 на класс, модели и значки.
python artifacts.py <папка assets>  -> it_<id>.png (48x48) и itb_<id>.png (96x96) для всех товаров, включая старые"""
from auction import *
mat('runeB','0a1830 123a6a 1e64b0 3c94e6 7cc4ff c8ecff',emit=1)
mat('runeG','0a2010 104a20 1c7a34 34b04c 7ee688 ccffd4',emit=1)
mat('runeP','1a0a2a 3a1460 6024a0 8c44d8 c08cff ecd8ff',emit=1)
mat('holy','3a2808 7a5810 c8941c f0c840 ffe890 fffbe0',emit=1)
mat('bonew','2a2420 54483c 8a7a66 b8a88e dcd0b8 f4ecdc')
# ---- воин
def a_oath_shield():
    """Щит присяги: каплевидный щит с гербом и латунным умбоном"""
    o=[sub(ell((0,0,10),(1.6,8,11),'steel'),box((0,0,-2),(3,9,2))),tor((.8,0,10),7.6,.7,'brass',(1,0,0)),ell((1.4,0,11),(.8,2.4,2.4),'brass')]
    return o+[box((1.6,0,15),(.3,5,.8),'red'),box((1.6,0,11),(.3,.8,5),'red')]
def a_ram_boots():
    """Сапоги таранщика: окованные сапоги с шипами на носке"""
    o=[]
    for s in(1,-1):o+=[cap((0,s*3,2),(0,s*3,9),2.4,2.2,'dleather'),ell((3,s*3,2),(4,2.4,2),'dleather'),ell((5.6,s*3,2.2),(1.6,2.4,1.6),'steel'),tor((0,s*3,8),2.4,.5,'steel'),cone((6.4,s*3,2.2),(8.4,s*3,2.2),1,.1,'steel')]
    return o
# ---- паладин
def a_dawn_hammer():
    """Молот рассвета: боевой молот с золотым солнцем на бойке"""
    o=[cap((0,0,0),(0,0,18),.8,.8,'wood'),box((0,0,19),(3.2,6,3.2),'steel',.4),ell((3.4,0,19),(.6,2.4,2.4),'holy'),tor((0,0,15),1,.4,'gold')]
    return o+[cone((3.6,2.6*math.cos(a),19+2.6*math.sin(a)),(3.6,3.8*math.cos(a),19+3.8*math.sin(a)),.5,.1,'holy') for a in np.arange(0,6.3,.8)]
def a_seal_locket():
    """Ладанка печати: золотой медальон с сияющим кругом на цепочке"""
    o=[ell((0,0,6),(1,5,5),'gold'),ell((.8,0,6),(.4,3.6,3.6),'holy'),tor((1.1,0,6),2.4,.3,'gold',(1,0,0))]
    return o+[tor((0,4.4*math.cos(a),11+3*math.sin(a)),.6,.25,'gold',(0,1,0)) for a in np.arange(.5,2.7,.45)]
# ---- варвар
def a_alpha_fang():
    """Клык вожака: огромный клык на кожаном шнурке с красными бусинами"""
    o=[cone((0,0,2),(0,1.4,15),2.2,.15,'bonew'),cap((0,0,1),(0,0,2.6),2.3,2.3,'gold')]
    return o+[tor((0,0,1.2),5,.35,'leather',(0,0,1))]+[ell((5*math.cos(a),5*math.sin(a),1.2),.9,'red') for a in(.6,1.4,2.2,4,4.8,5.6)]
def a_leap_belt():
    """Пояс прыгуна: широкий ремень с костяной пряжкой и меховой оторочкой"""
    o=[tor((0,0,3),7,1.5,'leather'),tor((0,0,4.6),7.4,.7,'fur'),box((7.6,0,3),(1,2.8,2.6),'bonew',.4),ell((8.5,0,3),(.5,1.2,1.2),'red')]
    return o
# ---- плут
def a_shadow_dagger():
    """Тень-кинжал: чёрный изогнутый клинок с фиолетовой дымкой"""
    o=[cap((0,0,0),(0,0,5),.8,.8,'dleather'),box((0,0,5.6),(1,3,.5),'dsteel',.1)]
    return o+[cone((0,0,6),(0,1.6,19),1.7,.1,'dsteel'),cap((.2,.2,7),(.2,1.5,17),.15,.1,'runeP'),ell((0,1,12),(1.6,2.6,6),'runeP')]
def a_dusk_cloak():
    """Плащ из сумерек: сложенный тёмный плащ с серебряной застёжкой-луной"""
    o=[box((0,0,2),(7,9,2),'void',1.),box((0,0,5),(6,8,1.4),'purple',1.),ell((5.6,0,6),(.6,2.4,2.4),'steel')]
    return o+[sub(ell((6,0,6.4),(.3,1.6,1.6),'white'),ell((6.2,.7,6.6),(.5,1.4,1.4),'white'))]
# ---- маг
def a_three_bolts():
    """Посох трёх молний: посох с развилкой и тремя голубыми кристаллами"""
    o=[cap((0,0,0),(0,0,22),1.1,1,'wood'),cap((0,0,22),(0,-3,27),.8,.6,'wood'),cap((0,0,22),(0,3,27),.8,.6,'wood'),cap((0,0,22),(0,0,28),.8,.6,'wood')]
    return o+[cone((0,y,z),(0,y,z+4.4),1.6,.1,'runeB') for y,z in((-3,27),(3,27),(0,28))]+[tor((0,0,20),.9,.3,'gold')]
def a_star_shard():
    """Осколок звезды: парящий многогранный кристалл в золотой оправе"""
    o=[cone((0,0,4),(0,0,10),2.8,.1,'runeB'),cone((0,0,4),(0,0,0),2.8,.1,'runeB'),tor((0,0,4),3,.35,'gold'),box((0,0,-1.6),(2.6,2.6,.5),'gold',.2)]
    return o
# ---- жрец
def a_mercy_beads():
    """Чётки милосердия: кольцо белых бусин с золотым символом"""
    o=[ell((5*math.cos(a),5*math.sin(a),1),.9,'white') for a in np.arange(0,6.28,.42)]
    return o+[cap((5,0,1),(8,0,1),.25,.25,'gold'),box((9,0,1.4),(1.4,.3,.3),'gold'),box((9,0,1.4),(.3,1,.3),'gold'),ell((9,0,1.6),(.4,.4,.4),'holy')]
def a_second_crown():
    """Венец второй жизни: тонкий золотой венец с листьями и сияющим камнем"""
    o=[tor((0,0,3),6,.6,'gold'),ell((6.2,0,3.4),(.8,1.3,1.3),'holy')]
    return o+[ell((6*math.cos(a),6*math.sin(a),4.4),(.9,.5,1.4),'gold',rz(a)) for a in np.arange(.5,6.2,.7)]
# ---- следопыт
def a_wind_string():
    """Тетива ветра: короткий изогнутый лук с зелёной светящейся тетивой"""
    o=[cap((1.6*math.sin(t),-8*math.cos(t),2+t*4.2),(1.6*math.sin(t+.45),-8*math.cos(t+.45),2+(t+.45)*4.2),.7,.7,'wood') for t in np.linspace(0,2.7,7)]
    return o+[cap((0,-8,2),(0,8,15.2),.2,.2,'runeG'),tor((1.6,0,8.6),.9,.4,'leather',(0,0,1))]
def a_storm_quiver():
    """Колчан бури: колчан с перьями-молниями"""
    o=[cap((0,0,0),(0,0,14),3,3.4,'leather'),tor((0,0,12),3.4,.5,'brass'),tor((0,0,3),3,.5,'brass')]
    return o+[cap((a,b,13),(a*1.4,b*1.4,20),.25,.25,'wood') for a,b in((1,1),(-1,1),(1,-1),(0,-1.4),(-1.2,-.4))]+[ell((a*1.4,b*1.4,20),(.5,.5,1.4),'runeB') for a,b in((1,1),(-1,1),(1,-1),(0,-1.4),(-1.2,-.4))]
# ---- некромант
def a_skull_lantern():
    """Череп-фонарь: череп с зелёным огнём внутри на цепи"""
    o=[ell((0,0,6),(4,3.6,4),'bonew'),ell((2.4,-1.4,6.6),(1.2,1,1.2),'runeG'),ell((2.4,1.4,6.6),(1.2,1,1.2),'runeG'),box((3,0,3),(1,2.2,1),'bonew',.2)]
    return o+[tor((0,0,10.6+k*1.6),.8,.3,'dsteel',(1,0,0) if k%2 else (0,1,0)) for k in range(4)]
def a_master_bone():
    """Кость хозяина: длинная кость с вырезанными рунами и фиолетовым сиянием"""
    o=[cap((-8,0,2),(8,0,2),1.1,1.1,'bonew'),ell((-8.6,-.8,2),(1.4,1.4,1.4),'bonew'),ell((-8.6,.8,2),(1.4,1.4,1.4),'bonew'),ell((8.6,-.8,2),(1.4,1.4,1.4),'bonew'),ell((8.6,.8,2),(1.4,1.4,1.4),'bonew')]
    return o+[box((x,0,3.1),(.3,.6,.1),'runeP') for x in(-4,-1,2,5)]
ARTS=[('a_shield',a_oath_shield),('a_boots',a_ram_boots),('a_hammer',a_dawn_hammer),('a_locket',a_seal_locket),('a_fang',a_alpha_fang),('a_belt',a_leap_belt),
      ('a_dagger',a_shadow_dagger),('a_cloak',a_dusk_cloak),('a_bolts',a_three_bolts),('a_shard',a_star_shard),('a_beads',a_mercy_beads),('a_crown',a_second_crown),
      ('a_bow',a_wind_string),('a_quiver',a_storm_quiver),('a_skull',a_skull_lantern),('a_bone',a_master_bone)]
TALL={'a_bolts':(2.4,78),'a_hammer':(2.8,72),'staff':(1.4,80),'a_shield':(2.4,62)}
def icon(f,k,n):
    sc,oy=TALL.get(k,(3.4,66))
    o=sprite(f(),n*2,n*2,n,oy*n*2/96,sc*n*2/96,3,YAW['SE']+.9,tilt=-.16);return Image.fromarray(o).resize((n,n),Image.NEAREST)
if __name__=='__main__':
    G=sys.argv[1]
    for k,f in ARTS+ITEMS:
        icon(f,k,48).save(os.path.join(G,'it_%s.png'%k));icon(f,k,96).save(os.path.join(G,'itb_%s.png'%k));print(k,flush=True)
