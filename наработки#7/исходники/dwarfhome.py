# -*- coding: utf-8 -*-
"""Дом карлика (комната house / house_open): новые декорации и шахматная плитка в центре.
python dwarfhome.py sheet <out.png>   - лист ассетов на апрув
python dwarfhome.py room <out.png>    - превью комнаты с плиткой"""
from lobby import *
from lore3 import house_in,body,charbeam
import lore3,lore2
from lore3 import *
from export import text
mat('brass','2a160c 5a3417 8f5a22 c98a33 efc659 fff2b4',.5)
mat('glass','1c2c44 2e4a6a 4c7898 7eaec4 b4dce6 e6fafc',.6)
mat('cork','2a160c 4a2a16 6a4224 8a5c34 aa7a48 c89a64')
mat('tileW','1e1b18 3a3530 5c554c 7e766a a0978a beb4a4',.3)
mat('tileB','05050a 0c0b12 16141c 221f28 302c36 433d48',.3)
mat('iron','0a0a10 17171f 272732 3c3c48 585866 7e7e8c',.4)
mat('clay','2a1208 4c2410 74381c 9a5230 bc7448 d89a6e')
mat('hide','1c120c 34221a 4e3626 6a4a34 8a6446 aa8460')
mat('beerf','3a1c06 6a3a0c 9a5a14 c88424 eab048 fae2a0')
# ---------------- шахматная плитка: 6x6 квадратов, край из тёмного камня
mat('tl1','2a1c12 4a3220 6e4c30 92683f b28a56 cead74',.2)
mat('tl2','22160e 3e2818 5c3e24 7c5630 9a7040 b68a56',.2)
mat('tl3','140c08 261810 3a2618 503522 68462c 7e5838',.2)
mat('tl4','0c0806 18100a 26190f 342216 442d1c 563a24',.2)
def checker(s,cx,cy,n=6,a=.62):
    """плитка в центре: n x n клеток по a ячейки, светлые и тёмные тона дерева через одну (в каждой группе по два тона), тёмная кайма"""
    h=n*a*T/2;sz=a*T;x0,y0=cx*T-h,cy*T-h
    s.plane('z',.25,lambda x,y,z:(np.abs(x-cx*T)<h+3)&(np.abs(y-cy*T)<h+3),'tl4')
    def tile(m):
        def f(x,y,z):
            i=np.floor((x-x0)/sz);j=np.floor((y-y0)/sz);ins=(np.abs(x-cx*T)<h-.6)&(np.abs(y-cy*T)<h-.6)&((x-x0)%sz>.7)&((y-y0)%sz>.7)
            par=(i+j)%2;alt=((i*7+j*13)%3)<1
            k=np.where(par<1,np.where(alt,0,1),np.where(alt,3,2))
            return ins&(k==m)
        return f
    for m,nm in enumerate(('tl1','tl2','tl3','tl4')):s.plane('z',.35,tile(m),nm)
# ---------------- декорации
def hearth():
    """каменный очаг у стены: кладка, огонь, вытяжной колпак, котелок на крюке"""
    o=[box((0,0,3),(9,18,3),'stone',.8),box((0,-14,16),(8,4,13),'stone',.8),box((0,14,16),(8,4,13),'stone',.8),box((0,0,31),(10,19,3),'stone',.8)]
    o+=[cone((-2,0,34),(-4,0,58),9,5,'stone'),box((-3,0,60),(6,6,4),'stone',.4),box((2,0,6.4),(6,10,.5),'ash')]
    o+=[cap((0,-6,7),(1,6,7.6),1.4,1.4,'wood'),cap((-1,5,7),(1,-6,8.4),1.3,1.3,'wood'),ell((1,0,9),(4,6,2.5),'lava')]
    o+=[cap((0,0,30),(0,0,22),.3,.3,'iron'),sub(ell((0,0,18),(4,4,4),'iron'),box((0,0,23),(5,5,2.4),'iron'))]
    return o,(1,0,12)
def anvil():
    """наковальня на пне, молот и клещи"""
    o=[cap((0,0,0),(0,0,10),7,6.4,'bark'),ell((0,0,10),(6.4,6.4,.6),'wood'),box((0,0,12),(4,2.6,2),'iron',.2),box((0,0,15.6),(4.2,6,1.6),'iron',.2)]
    o+=[cone((0,6,15.6),(0,11,16),1.6,.1,'iron'),box((0,0,13.6),(2.4,2,.4),'iron')]
    o+=[cap((2,-2,17.4),(6,-7,17.6),.5,.5,'wood'),box((2,-2,18),(1.6,3,1.6),'iron',.1)]
    o+=[cap((-2,2,17.4),(-6,9,17.4),.3,.3,'iron'),cap((-2,1,17.4),(-6.6,8,17.2),.3,.3,'iron')]
    return o
def axe_rack():
    """стойка с двумя секирами и киркой"""
    o=[box((0,0,1),(5,14,1),'wood',.3),box((0,0,30),(1.5,13,1.2),'wood',.2),cap((0,-13,0),(0,-13,32),1,1,'wood'),cap((0,13,0),(0,13,32),1,1,'wood')]
    for y,k in((-7,0),(0,1),(7,2)):
        o.append(cap((1.5,y,2),(1.5,y,36),.6,.6,'wood'))
        if k<2:o+=[Pr(lambda p,y=y:np.maximum(np.maximum(np.abs(p[:,0]-1.5)-.4,np.hypot(p[:,1]-y-2,p[:,2]-31)-5),y+.6-p[:,1]),'steel',(1.5,y+3,31),6)]
        else:o+=[cap((1.5,y-6,35),(1.5,y+6,35),.9,.3,'iron')]
    return o
def ale_keg():
    """бочонок эля на козлах с краником, две кружки"""
    o=[box((0,a*8,5),(1,1,5),'wood',.1) for a in(1,-1)]+[box((0,0,9),(9,1,1),'wood',.1)]
    o+=[cap((-9,0,15),(9,0,15),7,7,'plank'),tor((-6,0,15),7.2,.6,'rust',(1,0,0)),tor((6,0,15),7.2,.6,'rust',(1,0,0)),ell((-9.4,0,15),(.5,6.4,6.4),'wood')]
    o+=[cap((-9.6,0,11),(-12,0,11),.6,.6,'brass'),cap((-12,0,11),(-12,0,9.4),.4,.4,'brass')]
    o+=[cap((-12,y,0),(-12,y,5),1.8,1.8,'wood') for y in(-6,6)]+[ell((-12,y,5.2),(1.6,1.6,.6),'beerf') for y in(-6,6)]+[tor((-12+2,y,2.6),1.2,.35,'wood',(0,1,0)) for y in(-6,6)]
    return o
def iron_chest():
    """окованный сундук карлика с рунами"""
    o=[box((0,0,6),(7,11,6),'wood',.5),sub(cap((0,-11,12),(0,11,12),7,7,'wood'),box((0,0,6),(9,13,6),'wood'))]
    o+=[box((0,y,6),(7.3,.9,6.1),'iron',.1) for y in(-8,0,8)]+[sub(tor((0,y,12),7.1,.8,'iron',(0,1,0)),box((0,y,6),(9,2,6),'iron')) for y in(-8,0,8)]+[box((-7.2,0,10),(.6,2,2.4),'gold',.2),ell((-7.4,0,9.4),(.4,.8,.8),'void')]
    o+=[box((-7.3,y,5),(.3,.5,2),'e_blu') for y in(-4.5,4.5)]
    return o
def bear_rug():
    """шкура медведя на полу"""
    o=[ell((0,0,.6),(16,11,.7),'hide'),ell((17,0,2.4),(4.6,4.2,2.6),'hide'),ell((20.6,0,1.8),(2.4,2,1.6),'hide'),ell((22.6,0,1.8),(.8,.9,.8),'black')]
    o+=[ell((16,s*3.6,4.4),(1.2,1.2,1),'hide') for s in(1,-1)]+[ell((19.6,s*1.6,3.4),.5,'white') for s in(1,-1)]
    o+=[ell((a*10,s*13,.6),(4,4,.7),'hide') for a in(1,-1) for s in(1,-1)]
    return o
def antler_lamp():
    """люстра из колеса и рогов со свечами (висит под потолком)"""
    o=[cap((0,0,80),(0,0,50),.3,.3,'iron'),tor((0,0,46),11,1.1,'wood'),ell((0,0,46),(2,2,2),'iron')]
    for k in range(6):
        a=k*math.pi/3;c=V(11*math.cos(a),11*math.sin(a),46)
        o+=[cap(tuple(c),tuple(c+V(0,0,3)),.6,.6,'white'),cap(tuple(c),tuple(V(15*math.cos(a+.25),15*math.sin(a+.25),52)),.7,.3,'bone')]
    return o,[]
def tapestry():
    """гобелен на стене: бордовый с золотыми рунами и молотом (лицом в комнату, +x)"""
    o=[cap((1,-12,60),(1,12,60),.7,.7,'wood'),box((.6,0,40),(.6,10,19),'bannerR',.2),box((1.1,0,40),(.2,8,17),'dred',.1)]
    o+=[box((1.4,0,44),(.2,1,8),'gold'),box((1.4,0,52),(.2,4,2.2),'gold')]
    o+=[box((1.4,y,30),(.2,.6,2.4),'gold') for y in(-6,-2,2,6)]+[cone((.6,y,21),(.6,y,17),1.6,.1,'gold') for y in(-8,0,8)]
    return o
def map_table():
    """стол с картой подземелий, двумя кружками и трубкой"""
    o=[box((0,0,15),(14,10,1.4),'plank',.3)]+[cap((a*11,c*7,0),(a*11,c*7,14),1.6,1.6,'wood') for a in(1,-1) for c in(1,-1)]
    o+=[box((1,0,16.6),(8,6,.2),'tan',.1),box((1,0,16.8),(1,4,.1),'dred'),box((-2,2,16.8),(2,.4,.1),'dred'),cap((-6,-4,16.8),(-6,-4,17.4),1,1,'tan')]
    o+=[cap((-10,6,16.4),(-10,6,20.6),1.8,1.8,'wood'),ell((-10,6,20.8),(1.6,1.6,.4),'beerf'),cap((9,-6,16.4),(9,-6,20),1.8,1.8,'iron')]
    o+=[cap((6,5,17),(10,7,17.6),.3,.3,'wood'),ell((5.4,4.6,17.4),(.8,.8,.8),'wood')]
    return o
def portrait():
    """портрет бородатого карлика в золотой раме (лицом в комнату, +x)"""
    return [box((0,0,50),(.6,9,11),'gold',.3),box((.5,0,50),(.3,7.6,9.6),'dgreen',.1),ell((.8,0,52.4),(.3,3,3.2),'skin'),ell((.9,0,47.4),(.3,3.6,4.4),'hair'),
       ell((.9,0,56),(.3,3.4,1.4),'red'),ell((1.1,-1.2,53),(.15,.45,.45),'black'),ell((1.1,1.2,53),(.15,.45,.45),'black'),ell((1.1,0,51.6),(.2,.8,.6),'skin')]
def pot_shelf():
    """настенная полка с глиняными горшками, банками и свёртком"""
    o=[box((0,0,36),(4,16,.8),'wood',.2),cap((0,-12,35),(0,-12,30),.5,.5,'iron'),cap((0,12,35),(0,12,30),.5,.5,'iron'),box((0,0,48),(4,16,.8),'wood',.2)]
    o+=[ell((0,-10,39.6),(2.8,2.8,3),'clay'),cap((0,-10,42),(0,-10,43.4),1.4,1.4,'clay'),ell((0,-3,39),(2.2,2.2,2.4),'clay'),cap((0,4,37),(0,4,42),2.2,2.2,'glass'),cap((0,4,42),(0,4,43),1.6,1.6,'cork'),
        ell((0,11,39.4),(2.6,2.6,2.8),'clay'),cap((0,-8,50.6),(0,-1,50.6),1.6,1.6,'tan'),cap((0,6,49),(0,6,54),1.8,1.8,'clay')]
    return o
mat('dsheet','161414 262322 383432 4a4542 5c5650 6e665e')
mat('dust','3a3634 5a5450 7a726a 968c82 aea398 c4b8ac')
mat('web','4a4a52 6c6c76 8e8e98 b0b0b8 cccad0 e6e4ea',.2)
mat('sheet','1c1a1a 302d2c 46423e 5c5650 726a62 867c72')
mat('wax','3a3226 6a5c44 9a8a6a c4b690 e0d4b0 f4ecd4')
def strand(a,b,sag=0,r=.16,n=6):
    a=V(*a);b=V(*b);pts=[a+(b-a)*t-V(0,0,sag*math.sin(math.pi*t)) for t in np.linspace(0,1,n+1)]
    return [cap(tuple(pts[i]),tuple(pts[i+1]),r,r,'web') for i in range(n)]
def corner_web():
    """паутина в углу между двумя стенами: радиальные нити и провисающие дуги"""
    o=[];C=V(0,0,64);R=[V(0,22,64),V(0,18,48),V(0,8,40),V(8,0,40),V(18,0,48),V(22,0,64)]
    for p in R:o+=strand(C,p,0,.18,2)
    for k in(.35,.6,.85):
        for i in range(len(R)-1):o+=strand(C+(R[i]-C)*k,C+(R[i+1]-C)*k,1.2*k,.14,3)
    o+=[ell((5,5,60),(1.2,1.2,1.4),'black'),cap((5,5,61),(5,5,64),.1,.1,'web')]+[cap((5,5,60),(5+2*math.cos(a),5+2*math.sin(a),58.6),.12,.1,'black') for a in np.arange(0,6.3,.8)]
    return o
def hanging_webs():
    """свисающие клочья паутины с потолочной балки"""
    o=[box((0,0,70),(3,22,2.4),'charw',.3)]
    for y,L in((-16,14),(-7,22),(2,10),(9,18),(17,12)):o+=strand((0,y,68),(0,y+1.5,68-L),0,.22,4)+[ell((0,y+1.5,68-L),(.6,.8,1.6),'web')]
    o+=strand((0,-7,58),(0,9,60),2.4,.14,5)+strand((0,2,64),(0,17,62),1.6,.14,5)
    return o
def covered_chair():
    """кресло под пыльной простынёй"""
    o=[box((0,0,8),(9,10,8),'dsheet',1.),box((-7,0,22),(3,10,10),'dsheet',1.2),box((0,9.6,14),(8,1.6,5),'dsheet',1.),box((0,-9.6,14),(8,1.6,5),'dsheet',1.)]
    o+=[ell((0,0,16.4),(8,9,.5),'dust'),ell((-7,0,32.4),(2.6,9,.6),'dust')]+[cone((8.6,y,2),(9.6,y+1,0),1.4,.3,'dsheet') for y in(-8,-2,4,9)]
    return o
def broken_chair():
    """опрокинутый табурет со сломанной ножкой"""
    o=[box((0,0,3),(7,7,1.2),'wood',.3)]
    o=list(xf(o,rx(1.4),(0,0,7)))+[cap((-5,5,7),(-5,12,3),1,1,'wood'),cap((5,5,7),(5,12,1),1,1,'wood'),cap((-5,-5,7),(-5,-12,9),1,1,'wood'),cap((3,8,.8),(9,10,.8),1,1,'wood')]
    return o+[ell((0,0,.4),(9,9,.3),'dust')]
def cracked_mirror():
    """треснувшее зеркало в почерневшей раме (на стену)"""
    o=[box((0,0,44),(.8,8,13),'charw',.3),box((.7,0,44),(.2,6.6,11.4),'glass',.1)]
    o+=[cap((1,0,48),(1,-5,55),.18,.18,'black'),cap((1,0,48),(1,4,40),.18,.18,'black'),cap((1,0,48),(1,6,52),.18,.18,'black'),cap((1,0,48),(1,-4,36),.18,.18,'black')]
    return o+strand((1.2,-7,57),(1.2,7,56),2,.12,4)
def candle_stubs():
    """огарки свечей в лужах застывшего воска"""
    o=[ell((0,0,.3),(8,6,.5),'wax'),ell((4,3,.3),(4,3,.4),'wax')]
    for x,y,h in((-3,-1,4),(2,1,2.4),(4.6,3.4,1.4),(-1,3,1.2)):o+=[cap((x,y,0),(x,y,h),1.3,1.1,'wax'),cap((x,y,h),(x,y,h+.8),.12,.12,'black')]
    return o
def chains():
    """ржавые цепи с крюком, свисающие со стены"""
    o=[box((0,0,62),(1.2,3,3),'iron',.2)]
    for k in range(9):o.append(tor((1.6,0,58-k*2.6),1.2,.4,'rust',(1,0,0) if k%2 else (0,1,0)))
    o+=[cap((1.6,0,34),(1.6,0,31),.5,.5,'rust'),tor((1.6,1.2,30),1.6,.5,'rust',(1,0,0))]
    for k in range(6):o.append(tor((1.6,6,60-k*2.6+0),1.1,.38,'rust',(1,0,0) if k%2 else (0,1,0)))
    return o
def dead_flowers():
    """засохшие цветы в треснувшем горшке"""
    o=[sub(cone((0,0,0),(0,0,9),3.4,4.4,'clay'),cone((0,0,7),(0,0,9.4),2.6,3.8,'clay')),cap((4.2,1,6),(3.6,2,2),.2,.2,'black'),ell((0,0,7.6),(3.6,3.6,.6),'dirt')]
    for a,h,c in((.4,14,'tan'),(2.2,12,'rag'),(3.8,15,'tan'),(5.2,10,'rag')):
        e=V(3*math.cos(a),3*math.sin(a),h);o+=[cap((0,0,7),tuple(e),.25,.2,'rag'),ell(tuple(e+V(0,0,-1.6)),(1.4,1.4,.9),c,rx(1.2))]
    return o+[ell((5,-3,.3),(1.2,.6,.2),'tan'),ell((-4,4,.3),(1,.5,.2),'rag')]
def dusty_books():
    """груда пыльных книг и рассыпанных бумаг"""
    o=[];cs=['red','blue','dgreen','dleather','purple']
    for k,(x,y,a) in enumerate(((0,0,.2),(0,.4,-.3),(-.4,0,.5),(.2,-.2,.1),(4,6,1.2))):
        o+=list(xf([box((0,0,1.2),(5,3.6,1.1),cs[k%5],.2)],rz(a),(x,y,k*2.3 if k<4 else 0)))
    o+=[ell((0,0,9.6),(4.6,3.2,.3),'dust')]+[box((x,y,.2),(3,2.2,.1),'tan',.05) for x,y in((-7,3),(6,-4),(-3,-7))]
    return o+strand((-4,-3,9.4),(-8,-6,0),1,.12,3)
def broken_pick():
    """сломанная кирка и ржавый шлем карлика в пыли"""
    o=[cap((-6,-6,1),(4,2,1.4),.9,.9,'wood'),cap((4,2,1.4),(6,3,1.4),.8,.5,'charw'),cap((-8,-2,1),(-4,-10,1.2),.9,.3,'rust')]
    o+=[sub(ell((5,-5,3),(4,4,3.6),'rust'),box((5,-5,-1),(5,5,2))),tor((5,-5,.8),4,.6,'rust'),cap((5,-9,2),(6,-11,5),.6,.2,'bone')]
    return o+[ell((0,-2,.3),(10,8,.3),'dust')]
PROPS_G=[('паутина в углу',corner_web),('клочья паутины',hanging_webs),('кресло в простыне',covered_chair),('сломанный табурет',broken_chair),
       ('треснувшее зеркало',cracked_mirror),('огарки свечей',candle_stubs),('ржавые цепи',chains),('засохшие цветы',dead_flowers),
       ('пыльные книги',dusty_books),('кирка и шлем',broken_pick)]
PROPS=[('очаг',hearth),('наковальня',anvil),('стойка с секирами',axe_rack),('бочонок эля',ale_keg),('окованный сундук',iron_chest),('шкура медведя',bear_rug),
       ('люстра из рогов',antler_lamp),('гобелен с рунами',tapestry),('стол с картой',map_table),('портрет карлика',portrait),('полка с горшками',pot_shelf)]
WALL={'очаг (одобрен)','паутина в углу','треснувшее зеркало','ржавые цепи','очаг','гобелен с рунами','портрет карлика','полка с горшками','стойка с секирами'}
def one(args):
    name,f=args;r=f();pr,fl=(r if isinstance(r,tuple) else (r,None))
    s=lore3.outdoor(3,3,'charf',170,160);P=V(1.5*T,1.5*T,0)
    if name in WALL:s.plane('x',P[0]-30,lambda x,y,z:(np.abs(y-P[1])<40),'charw')
    if name=='паутина в углу':s.plane('y',P[1]-1,lambda x,y,z:(x>P[0]-30)&(x<P[0]+20),'charw')
    SC=1.7;BK={'очаг':10,'очаг (одобрен)':10,'паутина в углу':.1,'треснувшее зеркало':.8,'ржавые цепи':1.2,'стойка с секирами':5,'полка с горшками':4.2,'гобелен с рунами':.1,'портрет карлика':.7}
    ox=-30+BK.get(name,0)*SC if name in WALL else 0
    s.add(pr,tuple(P+V(ox,0,0)),0. if name in WALL else -.5,sc=SC)
    if name=='люстра из рогов':
        for k in range(6):a=k*math.pi/3;s.flame((P[0]+11*SC*math.cos(a),P[1]+11*SC*math.sin(a),49.6*SC),.5)
        s.light((P[0],P[1],70),(255,180,96),160,1.,False,.05)
    if fl and name.startswith('очаг'):s.flame(tuple(P+V(ox+fl[0]*SC,fl[1]*SC,fl[2]*SC)),1.2);s.light(tuple(P+V(0,0,24)),(255,150,70),150,1.2,False,.1)
    s.outdoor=(.22,.2,.24);s.bake((90,84,110),(.25,-1,.8),(150,110,80));img=Image.fromarray(s.render(0,bloom=.35,vig=0));x,y=s.px(P)
    return name,img.crop((x-60,y-118,x+48,y+26))
def sheet(out,props=None,title='ДОМ КАРЛИКА: ДЕКОРАЦИИ НА АПРУВ'):
    from multiprocessing import Pool
    with Pool(2) as p:R=p.map(one,props or PROPS,1)
    BG=(18,15,25);GO=(239,198,89);GR=(170,160,166);z=2;cw,ch=108*z,144*z;cols=4;rows=(len(R)+cols-1)//cols
    im=Image.new('RGB',(16+cols*(cw+16),70+rows*(ch+44)),BG);text(im,(16,14),title,GO,32)
    for k,(nm,q) in enumerate(R):
        x=16+(k%cols)*(cw+16);y=70+(k//cols)*(ch+44);im.paste(q.resize((cw,ch),0),(x,y));text(im,(x+cw//2,y+ch+8),'%d. %s'%(k+1,nm),GR,16,'ma')
    im.save(out);print(out,im.size)
# ---------------- новая комната: пол с плиткой 9x9 и лунным пятном от окна, все 11 декораций
TC=(4.5,4.1);TN=15;TA=.46          # центр плитки (клетки), число клеток, размер клетки плитки
WX=6.6*T;WZ=(40,66);WW=9;SL=(-.4,1.5)   # окно на стене y=0: середина по x, низ/верх, полуширина; наклон луча (dx/dz, dy/dz)
mat('moonf','0e0c16 1a1828 282840 383a56 4a4e6c 5e6482',tex=plankt)
def hfloort(P,N):
    """пол дома: обычные обугленные доски; в центре 9x9 квадратов того же дерева, отличаются только оттенком (светлее/темнее через один);
    лунное пятно от окна с тенями от переплёта"""
    m,_=plankt(P,N);x=P[:,0];y=P[:,1];h=TN*TA*T/2;sz=TA*T;x0,y0=TC[0]*T-h,TC[1]*T-h
    ins=(np.abs(x-TC[0]*T)<h)&(np.abs(y-TC[1]*T)<h);i=np.floor((x-x0)/sz);j=np.floor((y-y0)/sz)
    par=(i+j)%2;var=h2(i,j,77)-.5
    m=np.where(ins,np.where(par<1,m*1.0+.32+.12*var,m*.78-.06+.1*var),m)
    m=np.where(ins&(((x-x0)%sz<.8)|((y-y0)%sz<.8)),.3,m)                      # швы между квадратами
    edge=(np.abs(x-TC[0]*T)<h+2.4)&(np.abs(y-TC[1]*T)<h+2.4)&~ins;m=np.where(edge,.22,m)   # тёмная рамка
    z=y/SL[1];xw=x-SL[0]*z                                                  # обратная проекция пола на окно
    win=(np.abs(xw-WX)<WW)&(z>WZ[0])&(z<WZ[1])&((z<WZ[1]-WW)|(np.hypot(xw-WX,z-(WZ[1]-WW))<WW))
    bars=(np.abs(xw-WX)<.9)|(np.abs(z-(WZ[0]+WZ[1])/2+4)<.9)
    soft=(np.abs(xw-WX)<WW+3)&(z>WZ[0]-3)&(z<WZ[1]+2)&~win
    o=np.where(win&~bars,MI['moonf'],-1);m=np.where(win&~bars,m*.9+.25,m);m=np.where(soft,m*.85,m)
    return m,o
mat('hfloor','08060a 110e12 1e1a1c 2e2827 423935 5c5048',tex=hfloort)
BODY=False
def house2(op):
    s=lore2.mk(9,8,84,'hfloor','charw');archx(s,4*T,15,32,'sky' if op else 'plank')
    if not op:
        for z in(12,30):s.plane('x',1.1,lambda x,y,zz,z=z:(np.abs(y-4*T)<15)&(np.abs(zz-z)<2),'dsteel')
    # доска 15x15: напольные предметы стоят ровно на клетках доски (будущие препятствия), но расставлены как в жилой комнате
    G=lambda i,j:((TC[0]-TN*TA/2+(i+.5)*TA)*T,(TC[1]-TN*TA/2+(j+.5)*TA)*T)
    def at(f,i,j,a=0.,sc=1.,dz=0):x,y=G(i,j);s.add(f,(x,y,dz),a,sc=sc);return x,y
    x,y=at(table(),7,2,.3);s.add(xf(candles(3,2),None,(0,0,18)),(x,y,0));s.light((x,y,28),(255,170,80),110,.8,False,.18)
    s.add(shelf(24),(6,1.4*T,0));s.add(shelf(24),(6,6.6*T,0))
    bx,by=G(14,0);s.add([box((0,0,6),(11,20,6),'charw',.6),box((0,0,12.6),(10,19,1.4),'rag',.6)],(bx,by+TA*T/2,0))   # кровать на двух клетках
    at(barrel(),0,14);at(crate(),14,13,.3);at(crate(),13,14,-.2,.8);at(cauldron(),3,1,0.,.5)
    at(bones(4,6),4,12)
    bx_,by_=G(4,7)
    if BODY:body(s,cultist,bx_/T,by_/T,.8,5)   # тело культиста: в 3 клетках от центра в сторону двери
    else:blood(s,bx_/T,by_/T,16,5)   # тело теперь отдельный спрайт в игре (cultist_dead.png), на полу только кровь
    for (i,j,k) in((12,8,3),(9,14,5),(5,11,8)):at(rubble(k,9,'stone',15),i,j)
    for x,y,a in((6.4,.6,1),(.8,2.6,2),(8.6,5.2,4)):s.add(charbeam(60),(x*T,y*T,0),a,sc=.9)
    winy(s,6.6*T,9,40,66,'glassP');s.light((6.6*T,34,50),(110,140,220),130,.8,False)
    s.light((6.6*T-18,60,8),(120,140,230),70,.55,False)
    # декорации
    s.add(hearth()[0],(3.3*T,10,0),np.pi/2,sc=1.);s.flame((3.3*T,12,12),.7);s.light((3.3*T,16,14),(255,120,50),120,1.0,False,.25)
    s.add(corner_web(),(1.5,1.5,0),sc=1.);s.add(hanging_webs(),(5.6*T,3,0),np.pi/2,sc=1.)
    s.add(cracked_mirror(),(1,G(0,10)[1],0),0,sc=1.);at(covered_chair(),0,10)
    at(broken_chair(),13,6,.7)
    x,y=at(candle_stubs(),9,11,.4);s.light((x,y,10),(255,170,90),55,.7,False,.25)
    s.add(chains(),(8.5*T,1,0),np.pi/2,sc=1.)
    at(dead_flowers(),13,2,.3);at(dusty_books(),0,0,.5);at(broken_pick(),2,12,2.2)
    if op:s.light((30,4*T,30),(255,180,110),160,1.,False)
    s.outdoor=(.05,.06,.1);s.bake((78,78,116));return s,dict(bloom=.4,vig=0)
def room(out,op=False):
    s,k=house2(op);fr=s.render(0,**k);Image.fromarray(fr).save(out);print(out)
def to_game(G=None):
    """комнаты house и house_open для игры (кадры, глубина, проходимость, свет) + запись в rooms.json"""
    import json
    from multiprocessing import Pool
    G=G or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
    with Pool(2) as p:J=dict(p.map(lore2.save,[('house',house2,(False,),G),('house_open',house2,(True,),G)]))
    fn=os.path.join(G,'rooms.json');o=json.load(open(fn));o.update(J);json.dump(o,open(fn,'w'));print('ok',list(J))

if __name__=='__main__':
    if sys.argv[1]=='gloom':sheet(sys.argv[2],PROPS_G+[('очаг (одобрен)',hearth)],'ДОМ КАРЛИКА: МРАЧНЫЕ ДЕКОРАЦИИ')
    elif sys.argv[1]=='game':to_game(sys.argv[2] if len(sys.argv)>2 else None)
    else:{'sheet':sheet,'room':room}[sys.argv[1]](sys.argv[2])
