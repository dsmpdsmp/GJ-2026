# -*- coding: utf-8 -*-
"""Стартовая локация (лобби у доски заданий): новые дома, деревья, кусты, фонари, скамейки и мелочь.
Все объекты собраны из тех же примитивов и палитр, что и остальная графика глав."""
from lore3 import *
# ================= материалы
def halft(P,N):
    """фахверк: штукатурка, балки, раскосы. Окна и двери ставятся отдельными деталями."""
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0])+300;z=P[:,2];f=u%24;c=np.floor(u/24)
    m=.8+.28*fbm(u*.07,z*.07,5)
    beam=(f<2.6)|(np.abs(z-HF)<1.8)|(np.abs(z-HT)<1.8)|(z<4.6)
    br=((np.abs(f-2.6-(z-HF)*.9)<1.4)&(z>HF)&(z<HF+19)&(c%2>0))|((np.abs(21.4-f-(z-HF)*.9)<1.4)&(z>HF)&(z<HF+19)&(c%2<1))
    o=np.where(beam|br,MI['wood'],-1);m=np.where(beam|br,.72+.22*vn(u*.6,z*.25,4),m);o=np.where(z<4.6,MI['stone'],o)
    return m,o
HF,HT=34,66
mat('half','1c161e 3d3136 665450 94806c bda78a dccfae',tex=halft)
mat('halfY','1e1716 41322a 6d5640 9c8158 c4a978 e2d2a2',tex=halft)
def ashlart(P,N):
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0])+500;z=P[:,2];r=np.floor(z/6);uo=u+(r%2)*6;q=h2(np.floor(uo/12),r,3)
    m=.74+.36*q+.12*(fbm(u*.05,z*.05,8)-.5);m=np.where(((z%6)<1)|((uo%12)<1),.4,m);return m,None
mat('ashlar','0d0c14 1d1b26 34303a 524b50 776c68 a39686',tex=ashlart)
mat('shut','08100e 0f2219 1a3a28 2a5a38 3f7a46 64a05a',tex=plankt)
mat('shutR','140708 2c0f10 4e1a18 73291f 984030 bf6644',tex=plankt)
mat('fl_r','2a0712 5a0f1e 9a1f2e d33d3d f0705a ffb0a0')
mat('fl_y','2a1a07 5a3a0f 9a6a1f d3a03d f0d05a fff0a0')
mat('fl_w','2a2a3a 5a5a6a 9a9aaa d3d3e3 f0f0ff ffffff')
mat('leafB','0a160e 132a17 21471f 3a6d2a 649a38 a8cc54')
mat('pine','050d0e 0a1a18 112b22 1c4129 2c5a30 4a7a3a')
mat('birch','15131a 3a3640 726c70 b4aca4 dcd4c4 f4eee0')
def roofgable(L,w,h,rise,m,over=5):
    f=lambda p:np.maximum(np.maximum(np.abs(p[:,1])-L-over,h-3-p[:,2]),(p[:,2]-h)-rise*(1-np.abs(p[:,0])/(w+7)))*.6
    return Pr(f,m,(0,0,h+rise/2),math.hypot(L+over,w+rise))
def roofhip(L,w,h,rise,m):
    f=lambda p:np.maximum(h-3-p[:,2],(p[:,2]-h)-rise*np.minimum(1-np.abs(p[:,0])/(w+7),1-np.abs(p[:,1])/(L+7)))*.6
    return Pr(f,m,(0,0,h+rise/2),math.hypot(L+7,w+rise))
# ================= детали фасада (стена смотрит в +x, деталь стоит в точке (0,y,z) на стене)
def win(y,z,w=5.5,h=7.5,lit=True,shut='shut',box_=None,cross=True):
    g='e_yel' if lit else 'void'
    o=[box((.4,y,z),(.8,w,h),g),box((1.,y,z+h+.9),(1.6,w+1.6,1.),'wood',.2),box((1.4,y,z-h-1.),(2.,w+2.2,1.),'stone',.2)]
    o+=[box((1.,y+s*(w+.7),z),(1.2,.8,h+.6),'wood',.2) for s in(1,-1)]
    if cross:o+=[box((1.,y,z),(.9,.55,h),'wood'),box((1.,y,z+h*.15),(.9,w,.5),'wood')]
    if shut:o+=[box((1.6,y+s*(w*1.5+1.6),z),(.7,w*.5+.4,h+.2),shut,.2) for s in(1,-1)]+[box((2.2,y+s*(w*1.5+1.6),z+k*h*.55),(.4,w*.5,.5),'dsteel') for s in(1,-1) for k in(1,-1)]
    if box_:
        o+=[box((3.,y,z-h-3.4),(2.,w+1.6,1.9),'plank',.3)];rs=np.random.RandomState(abs(int(y*7+z)))
        for k in range(7):
            yy=y+(k-3)*w*.3;o+=[ell((3.4+rs.uniform(-.6,.6),yy,z-h-1.2),(1.8,1.8,1.6),'leafB'),ell((4.2,yy+rs.uniform(-.5,.5),z-h-.1+rs.uniform(0,1.2)),(1.1,1.1,1.),box_[k%len(box_)])]
    return o
def door(y,w=8,h=19,m='plank',arch=True,step=True,lamp=False):
    o=[box((.3,y,h/2),(1.,w,h/2),m,.2),box((1.2,y,h+1.2),(1.6,w+2.2,1.4),'wood',.2)]+[box((1.2,y+s*(w+1.),h/2),(1.4,1.2,h/2+.6),'wood',.2) for s in(1,-1)]
    o+=[ell((1.6,y+w*.5,h*.48),1.,'gold'),box((1.,y,h*.25),(.6,w,.5),'dsteel'),box((1.,y,h*.75),(.6,w,.5),'dsteel')]
    if arch:o+=[inter(cap((1.2,y-w-1,h+1.2),(1.2,y+w+1,h+1.2),1.6,1.6,'wood'),box((1.2,y,h+1.2),(2,w+2,1.8),'wood'))]
    if step:o+=[box((4.,y,1.2),(4.,w+3,1.2),'stone',.4),box((2.,y,3.4),(2.,w+2,1.),'stone',.3)]
    if lamp:o+=[cap((1.,y+w+5,h+2),(6,y+w+5,h+2),.6,.6,'dsteel'),cap((6,y+w+5,h+2),(6,y+w+5,h-1),.3,.3,'dsteel'),cone((6,y+w+5,h-6),(6,y+w+5,h-2),1.8,2.2,'e_yel'),cone((6,y+w+5,h-2),(6,y+w+5,h),2.8,.6,'dsteel')]
    return o
def onwall(parts,side,d):
    """side: 'x' - фасад +x на расстоянии d, 'y' - бок +y, '-x','-y'"""
    a={'x':0,'y':math.pi/2,'-x':math.pi,'-y':-math.pi/2}[side];return xf(parts,rz(a),(d*math.cos(a),d*math.sin(a),0))
def chimney(x,y,z0,h,m='brick'): return [box((x,y,z0+h/2),(5.5,5.5,h/2),m,.4),box((x,y,z0+h+1),(6.6,6.6,1.4),'stone',.3),box((x,y,z0+h+2.6),(3.2,3.2,1),'void')]
def beams_end(w,L,h,rise,m='wood'):
    """торцевые доски-ветровики на фронтоне +y и -y"""
    o=[]
    for s in(1,-1):
        for k in(1,-1):
            a=V(k*(w+7),s*(L+5.5),h-1);b=V(0,s*(L+5.5),h+rise+1);o.append(cap(a,b,1.2,1.2,m))
    return o
# ================= дома
def house_baker(roof='roofR'):
    """ДОМ ПЕКАРЯ: два этажа, второй нависает, вывеска-крендель, ящики с цветами"""
    w,L=34,44;w2,L2=38,48
    o=[box((0,0,HF/2),(w,L,HF/2),'half',.3),box((0,0,(HF+HT)/2+.5),(w2,L2,(HT-HF)/2),'half',.3)]
    o+=[cap((w+2,y,HF-1),(w2,y,HF+1.5),1.4,1.4,'wood') for y in(-36,-12,12,36)]+[box((w2-.2,0,HF+.6),(1.6,L2+1,1.4),'wood',.2)]
    o+=[roofgable(L2,w2,HT,42,roof),*beams_end(w2,L2,HT,42)]+chimney(-14,-30,HT+10,26,'brick')
    o+=onwall(door(-22,lamp=True)+win(10,18,box_=('fl_r','fl_y'))+win(30,18,lit=False,box_=('fl_r','fl_w')),'x',w)
    o+=onwall(win(-24,HF+16)+win(0,HF+16,box_=('fl_y','fl_r'))+win(24,HF+16,lit=False),'x',w2)
    o+=onwall(win(-16,18,lit=False)+win(16,18),'y',L)+onwall(win(-16,HF+16)+win(16,HF+16,lit=False)+win(0,HT+18,w=4,h=5,shut=None),'y',L2)
    # вывеска-крендель на кронштейне
    o+=[cap((w2,26,HF+4),(w2+13,26,HF+4),.8,.8,'dsteel'),cap((w2+4,26,HF+4),(w2+1,26,HF-2),.5,.5,'dsteel')]+[cap((w2+11,26,HF+4),(w2+11,26,HF+1),.3,.3,'dsteel')]
    o+=[tor((w2+11,26,HF-4.5),3.4,1.3,'tan',(0,1,0)),tor((w2+11,26,HF-2.),2.,1.1,'tan',(0,1,0))]
    return o
def house_shop(roof='roofB'):
    """ЛАВКА: каменный первый этаж с витриной и навесом, вальмовая крыша со слуховым окном"""
    w,L=36,46
    o=[box((0,0,HF/2),(w,L,HF/2),'ashlar',.3),box((0,0,(HF+HT)/2),(w,L,(HT-HF)/2),'halfY',.3),box((0,0,HF+.5),(w+1.6,L+1.6,1.8),'stone',.3)]
    o+=[roofhip(L,w,HT,34,roof)]+chimney(-12,24,HT+8,24,'ashlar')
    # слуховое окно
    o+=[box((w-6,0,HT+12),(6,9,8),'halfY',.2),Pr(lambda p:np.maximum(np.maximum(np.abs(p[:,0]-(w-8))-9,(HT+19)-p[:,2]),(p[:,2]-(HT+19))-9*(1-np.abs(p[:,1])/12))*.6,roof,(w-8,0,HT+22),16)]
    o+=onwall(win(0,HT+12,w=4,h=4.5,shut=None),'x',w)
    # витрина + навес
    sh=[box((.6,14,13),(1.,15,9),'e_yel')]
    sh+=[box((1.2,14,23),(1.6,17,1.2),'wood',.2),box((1.2,14,3.4),(1.6,17,1.2),'wood',.2)]+[box((1.2,14+k*10,13),(1.2,.8,9.5),'wood') for k in(-1.5,-.5,.5,1.5)]+[box((1.2,14,13),(1.2,15.5,.6),'wood')]
    sh+=[box((3.8,14,3.2),(2.8,16,1.2),'plank',.2)]+[ell((4.6,14+k*4.2,5.6),(1.7,1.7,1.5),('red','gold','green','red','hair','gold','green')[k+3]) for k in range(-3,4)]
    sh+=[box((7,14,27),(7.5,19,.8),'awn',.2,ry(.42))]+[cap((13.6,14+k*19,0),(13.6,14+k*19,24),.8,.8,'wood') for k in(1,-1)]
    sh+=door(-24,w=7,h=19,arch=False)+win(-24,HF+16)+win(0,HF+16,lit=False,shut='shutR')+win(24,HF+16,box_=('fl_w','fl_r'))
    o+=onwall(sh,'x',w)
    o+=onwall(win(-18,15,lit=False,shut=None)+win(18,15,shut=None)+win(-18,HF+16,shut='shutR')+win(18,HF+16,lit=False,shut='shutR'),'y',L)
    # вывеска-кувшин на цепи
    o+=[cap((w,-40,HF+8),(w+12,-40,HF+8),.8,.8,'dsteel'),box((w+9,-40,HF-1),(.6,6,5),'plank',.2),ell((w+9.8,-40,HF-1),(.6,2.4,3),'gold')]
    return o
def house_tower(roof='roofR'):
    """ДОМ С БАШЕНКОЙ: основной дом + круглая угловая башня с конусом и балкон"""
    w,L=32,40
    o=[box((0,0,HF/2),(w,L,HF/2),'ashlar',.3),box((0,0,(HF+HT)/2),(w,L,(HT-HF)/2),'half',.3),roofgable(L,w,HT,40,roof),*beams_end(w,L,HT,40)]+chimney(-12,-24,HT+10,24,'brick')
    tx,ty=w-2,L-2
    o+=[cone((tx,ty,0),(tx,ty,HT+14),15,14,'ashlar'),tor((tx,ty,HT+14),15,1.6,'stone'),cone((tx,ty,HT+14),(tx,ty,HT+50),18,.8,roof,0,12),cap((tx,ty,HT+49),(tx,ty,HT+60),.6,.4,'dsteel'),ell((tx,ty,HT+58),(1.6,.4,1.6),'gold')]
    for a,z,lit in((.45,18,True),(.45,HF+18,False),(1.15,HF+18,True),(1.1,HT+6,True)):
        c=V(tx+14.6*math.cos(a),ty+14.6*math.sin(a),z);n=V(math.cos(a),math.sin(a),0)
        o+=xf([box((0,0,0),(.8,3.6,6),'e_yel' if lit else 'void'),box((.8,0,6.8),(1.2,4.6,1),'stone',.2),box((1.2,0,-7),(1.6,5,1),'stone',.2),box((.8,0,0),(.8,.5,6),'wood')],rz(a),tuple(c))
    f=door(-14,lamp=True)+win(12,18,box_=('fl_r','fl_y'))+win(-26,HF+16)+win(2,HF+16,lit=False)
    o+=onwall(f,'x',w)
    # балкон второго этажа
    o+=onwall([box((6,0,HF+2),(6,20,1.4),'plank',.2)]+[cap((11.4,y,HF+2),(11.4,y,HF+11),.6,.6,'wood') for y in range(-18,20,4)]+[box((11.4,0,HF+11.5),(1.,20.6,.9),'wood',.2)]+[cap((1,y,HF-6),(11,y,HF+1),.9,.9,'wood') for y in(-16,16)],'-x',w)[:0]
    o+=onwall(win(-14,18,lit=False)+win(10,18,shut='shutR')+win(-12,HF+16)+win(12,HF+16,lit=False,shut='shutR'),'y',L)
    return o
HOUSES=[('дом пекаря',house_baker),('лавка',house_shop),('дом с башенкой',house_tower)]
mat('roofG','0b100f 16201c 243228 36483a 4f6450 72866a',tex=rooft)
def house_tavern(roof='roofG'):
    """ТАВЕРНА: широкий дом, два фронтона, крыльцо под навесом, вывеска-кружка, бочки"""
    w,L=36,58
    o=[box((0,0,HF/2),(w,L,HF/2),'ashlar',.3),box((0,0,(HF+HT)/2),(w,L,(HT-HF)/2),'half',.3),roofgable(L,w,HT,40,roof)]+chimney(-10,40,HT+8,30,'ashlar')
    # два слуховых окна
    for y in(-26,26):o+=[box((w-6,y,HT+12),(6,8,8),'half',.2),Pr(lambda p,y=y:np.maximum(np.maximum(np.abs(p[:,0]-(w-8))-9,(HT+19)-p[:,2]),(p[:,2]-(HT+19))-9*(1-np.abs(p[:,1]-y)/11))*.6,roof,(w-8,y,HT+22),16)]
    o+=onwall(win(-26,HT+12,w=4,h=4.5,shut=None)+win(26,HT+12,w=4,h=4.5,shut=None),'x',w)
    # крыльцо
    p=[box((7,0,1.6),(8,22,1.6),'plank',.2),box((9,0,26),(10,24,.9),roof,.2,ry(.32))]+[cap((15.6,y,3),(15.6,y,24),1.,1.,'wood') for y in(-21,21)]+[cap((15.6,y,22),(15.6,y*.6,25),.7,.7,'wood') for y in(-21,21)]
    p+=door(0,w=9,h=20,arch=True,step=False)+win(-38,18,box_=('fl_r','fl_y'))+win(38,18,lit=False,box_=('fl_w','fl_r'))+win(-38,HF+16)+win(-14,HF+16,lit=False)+win(14,HF+16)+win(38,HF+16,lit=False)
    p+=[cap((0,-28,HF+6),(13,-28,HF+6),.8,.8,'dsteel'),box((10,-28,HF-3),(.6,7,6),'plank',.2),cap((10.7,-29.4,HF-5),(10.7,-29.4,HF-.5),1.8,1.6,'gold'),tor((10.7,-26.6,HF-3),1.5,.5,'gold',(1,0,0))]
    o+=onwall(p,'x',w)
    o+=onwall(win(-16,18,shut='shutR')+win(16,18,lit=False,shut='shutR')+win(-16,HF+16)+win(16,HF+16,lit=False)+win(0,HT+16,w=4,h=5,shut=None),'y',L)
    for x,y,a in((w+8,-30,0),(w+8,31,1),(w+16,34,2)):o+=xf(barrel(),rz(a),(x,y,0),.8)
    return o
HOUSES=[('дом пекаря',house_baker),('лавка',house_shop),('дом с башенкой',house_tower),('таверна',house_tavern)]
# ================= деревья: (примитивы, облака листьев [(центр, радиусы, число, материал)])
def t_oak(s=1):
    o,tips=tree(76,9,s,6);L=[(V(*t)*1.+V(0,0,6),(24,24,17),300,'leafB') for t in tips];L.append((V(0,0,104),(28,28,20),360,'leafB'));return o,L
def t_maple(s=2):
    o,tips=tree(70,8,s,5);return o,[(V(*t)+V(0,0,5),(20,20,15),240,'leafA') for t in tips]+[(V(0,0,96),(22,22,16),260,'leafA')]
def t_fir(s=3):
    o=[cap((0,0,-2),(0,0,30),5.5,4.5,'bark')]+[cap(V(0,0,4),V(10*math.cos(a),10*math.sin(a),-1),3,1.4,'bark') for a in np.arange(4)*1.57+.4]
    for k,(z,r,h) in enumerate(((18,30,30),(36,25,28),(52,19,26),(66,13,24),(78,7,18))):o.append(cone((0,0,z),(0,0,z+h),r,1.5,'pine',2.2,10))
    return o,[]
def t_birch(s=4):
    rs=np.random.RandomState(s);o=[];L=[]
    for k,(dx,dy,h) in enumerate(((0,0,96),(10,-7,80),(-8,9,72))):
        b=V(dx*.15,dy*.15,-2);e=V(dx,dy,h);r=2.8-k*.5;o+=[cap(b,e,r,1.2,'birch')]
        for t in np.linspace(.08,.8,9):c=b+(e-b)*t;a=rs.uniform(0,6.28);o.append(ell(c+V(math.cos(a)*r*.8,math.sin(a)*r*.8,0),(r*.45,r*.45,.6),'black'))
        for j in range(3):c=b+(e-b)*(.62+j*.17)+V(rs.uniform(-8,8),rs.uniform(-8,8),5);L.append((c,(12,12,13),130,'leafB'))
    return o,L
mat('leafC','07120e 0d2218 173a22 27582c 3f7a38 6ea24a')
def t_linden(s=5):
    """ЛИПА: высокий ствол, крона-яйцо из ярусов, тёмная листва со светлыми краями"""
    rs=np.random.RandomState(s);o,tips=tree(88,8,s,5);L=[(V(0,0,118),(26,26,30),420,'leafC')]
    for t in tips[1:]:L.append((V(*t)*.8+V(0,0,22),(17,17,15),170,'leafC'))
    L.append((V(rs.uniform(-6,6),rs.uniform(-6,6),146),(14,14,12),120,'leafB'));return o,L
TREES=[('липа',t_linden),('дуб',t_oak),('клён',t_maple),('ель',t_fir),('берёза',t_birch)]
# ================= кусты
def b_round(s=1): return [cap((0,0,0),(0,0,6),2,1.5,'bark')],[(V(0,0,12),(17,17,12),220,'leafB')]
def b_flower(s=2):
    rs=np.random.RandomState(s);o=[];L=[(V(-3,2,10),(14,13,10),170,'leafB'),(V(8,-5,8),(11,11,8),120,'leafB')]
    for k in range(18):
        a=rs.uniform(0,6.28);q=rs.uniform(.6,1.05);c=L[k%2][0]+V(math.cos(a)*L[k%2][1][0]*q,math.sin(a)*L[k%2][1][1]*q,rs.uniform(1,9));o.append(ell(c,(1.6,1.6,1.4),('fl_r','fl_w','fl_y')[k%3 if s>2 else k%2*2]))
    return o,L
def b_hedge(s=3): return [box((0,0,10),(10,26,10),'leaf',3)],[(V(0,y,13),(12,10,10),110,'leafB') for y in(-18,-6,6,18)]
def b_fern(s=4):
    rs=np.random.RandomState(s);o=[]
    for k in range(11):
        a=k*.57+rs.uniform(-.2,.2);d=V(math.cos(a),math.sin(a),0);o+=[cap(V(0,0,1),d*9+V(0,0,9),1.6,.9,'leafB'),cap(d*9+V(0,0,9),d*17+V(0,0,4),.9,.4,'leafB')]
    return o,[]
BUSHES=[('куст круглый',b_round),('куст с цветами',b_flower),('живая изгородь',b_hedge),('папоротник',b_fern)]
# ================= фонари
def lantern(c,s=1.,glass='e_yel'):
    c=V(*c);return [cone(c+V(0,0,-3*s),c+V(0,0,4*s),3*s,3.4*s,glass),cone(c+V(0,0,4*s),c+V(0,0,8*s),4.6*s,.8*s,'dsteel'),cone(c+V(0,0,-5*s),c+V(0,0,-3*s),2*s,3.4*s,'dsteel'),ell(c+V(0,0,9*s),1*s,'dsteel')]+[cap(c+V(3.1*s*a,3.1*s*b,-3*s),c+V(3.3*s*a,3.3*s*b,4*s),.5*s,.5*s,'dsteel') for a in(1,-1) for b in(1,-1)]
def l_post():
    o=[box((0,0,2.5),(5.5,5.5,2.5),'stone',.6),cone((0,0,5),(0,0,12),3.2,2,'dsteel'),cap((0,0,10),(0,0,52),1.4,1.1,'dsteel'),tor((0,0,30),1.8,.6,'dsteel'),tor((0,0,44),1.6,.6,'dsteel')]
    return o+lantern((0,0,59),1.)+[cap((0,0,68),(0,0,72),.5,.2,'dsteel')]
def l_double():
    o=[box((0,0,3),(6,6,3),'ashlar',.6),cap((0,0,5),(0,0,58),1.6,1.2,'dsteel'),ell((0,0,60),1.8,'dsteel')]
    for s in(1,-1):o+=[cap((0,0,56),(0,s*12,58),.8,.8,'dsteel'),cap((0,s*5,50),(0,s*11,57),.5,.5,'dsteel'),cap((0,s*12,58),(0,s*12,55),.4,.4,'dsteel')]+lantern((0,s*12,48),.9)
    return o
def l_pillar(): return [box((0,0,9),(6,6,9),'ashlar',.5),box((0,0,19),(7,7,1.4),'stone',.3)]+lantern((0,0,26),1.15)
def l_hook():
    return [cap((0,0,0),(0,0,54),2,1.7,'wood'),cap((0,0,50),(13,0,52),1.3,1,'wood'),cap((2,0,40),(9,0,51),.9,.8,'wood'),cap((12,0,51),(12,0,46),.3,.3,'dsteel')]+lantern((12,0,39),.9)
LAMPS=[('фонарь кованый',l_post),('фонарь двойной',l_double),('фонарь на тумбе',l_pillar),('фонарь на столбе',l_hook)]
LAMP_LIGHT={'фонарь кованый':[(0,0,59)],'фонарь двойной':[(0,12,48),(0,-12,48)],'фонарь на тумбе':[(0,0,26)],'фонарь на столбе':[(12,0,39)]}
# ================= скамейки
def s_park():
    o=[box((0,0,10),(5,20,.9),'plank',.2),box((3.2,0,10.3),(1.6,20,.8),'plank',.2),box((-3.4,0,19),(.8,20,4),'plank',.2,ry(-.2))]
    for y in(-16,16):o+=[cap((4,y,0),(2,y,10),.8,.8,'dsteel'),cap((-4,y,0),(-2.4,y,10),.8,.8,'dsteel'),cap((-2.4,y,10),(-4.2,y,23),.8,.8,'dsteel'),cap((4,y,13),(-2,y,13),.7,.7,'dsteel')]
    return o
def s_stone(): return [box((0,0,9),(6,22,1.8),'ashlar',.6)]+[box((0,y,4),(4.5,3,4),'stone',.6) for y in(-15,15)]
def s_log(): return [inter(cap((0,-21,6),(0,21,6),6,6,'bark'),box((0,0,4),(8,24,6),'bark')),box((0,0,9.6),(5,21,.4),'plank')]+[box((0,y,2),(4,2.6,2),'bark',.5) for y in(-14,14)]
def s_planter():
    o=[box((0,0,9),(5,14,1),'plank',.2),box((0,0,5),(4,13,.6),'plank')]
    for y in(-22,22):o+=[box((0,y,7),(7,7,7),'ashlar',.5)]+[ell((0,y+a,15),(2,2,2),'leafB') for a in(-3,3)]+[ell((a,y,16),(1.4,1.4,1.4),'fl_r') for a in(-3,3)]
    return o
BENCHES=[('скамья парковая',s_park),('скамья каменная',s_stone),('скамья из бревна',s_log),('скамья с кадками',s_planter)]
# ================= мелочь
def m_flowerbed():
    rs=np.random.RandomState(5);o=[box((0,0,3.5),(12,12,3.5),'ashlar',.8),box((0,0,6.4),(10.4,10.4,.8),'dirt')]
    for k in range(26):x,y=rs.uniform(-9,9),rs.uniform(-9,9);o+=[cap((x,y,6),(x,y,9),.5,.5,'leafB'),ell((x,y,9.6),(1.5,1.5,1.3),('fl_r','fl_y','fl_w','fl_r')[k%4])]
    return o
def m_sign():
    o=[cap((0,0,0),(0,0,58),1.6,1.4,'wood'),cone((0,0,58),(0,0,61),1.8,.4,'wood')]
    for k,(z,a) in enumerate(((50,.0),(41,1.9),(32,-.9))):
        d=V(math.cos(a),math.sin(a),0);o+=xf([box((9,0,0),(9,.9,2.8),'plank',.3),Pr(lambda p:np.maximum(np.maximum(np.abs(p[:,1])-.9,np.abs(p[:,2])+(p[:,0]-18)*.9-2.8),17.6-p[:,0])*.7,'plank',(19,0,0),5)],rz(a),(0,0,z))
    return o
def m_goods(): return xf(barrel(),None,(0,0,0),.8)+xf(barrel(),None,(14,6,0),.8)+xf(crate(),rz(.3),(2,-15,0),.75)+xf(crate(),rz(.1),(3,-14,15),.6)+[ell((15,-8,4.5),(5,4,4.5),'tan'),ell((14,-8,9),(2.2,2,1.4),'tan'),cap((13,-8,9.5),(15,-8,9.5),.4,.4,'leather')]
def m_trough(): return [sub(box((0,0,6),(7,18,6),'plank',.5),box((0,0,9),(5.4,16.4,5),'plank')),box((0,0,8.6),(5.4,16.4,.4),'water')]+[box((0,y,1.5),(8,1.6,1.5),'wood',.3) for y in(-14,14)]
def m_tub(): return [cone((0,0,0),(0,0,12),9,10.5,'plank'),tor((0,0,3),9.4,.7,'dsteel'),tor((0,0,10),10.3,.7,'dsteel'),cone((0,0,11.6),(0,0,12.2),9.8,9.8,'dirt'),cap((0,0,12),(0,0,24),1.2,1,'bark')]
TUB_LEAF=[(V(0,0,30),(10,10,10),120,'leafB')]
def m_hay(): return [cap((0,-9,7),(0,9,7),7,7,'tan'),cap((12,-4,7),(12,10,7),7,7,'tan'),cap((6,0,19),(6,14,19),6.5,6.5,'tan')]+[tor((0,y,7),7.1,.4,'leather',(0,1,0)) for y in(-4,4)]
MISC=[('клумба',m_flowerbed),('указатель',m_sign),('бочки и мешки',m_goods),('поилка',m_trough),('кадка с деревцем',m_tub),('сено',m_hay)]
# ================= раскладки лобби (комната board 14x12 клеток)
# сюжет: доска (5,4), чтение (5.75,4.75), старт героев (10.5,9) (4.4,5.8) (6.8,4.2) (5.8,6.2),
# скаут (12.2,7.6)->(8.6,3.2), чиновник (3.4,9.4)->(8.2,8.2), стражник (12.8,3.4), выход на площадь (13,7.4)
BN,BM=14,12
def put(s,f,x,y,a=0.,seed=0,sc=1.):
    r=f();pr,L=(r if isinstance(r,tuple) else (r,[]));P=V(x*T,y*T,0);s.add(pr,tuple(P),a,sc=sc)
    for k,(c,rad,n,m) in enumerate(L):s.stampleaf(rz(a)@V(*c)*sc+P,tuple(np.array(rad)*sc),int(n*sc),m,seed*13+k)
def plamp(s,f,name,x,y,a=0.,k=1.):
    put(s,f,x,y,a)
    for c in LAMP_LIGHT[name]:s.light(tuple(rz(a)@V(*c)+V(x*T,y*T,0)),(255,186,104),170*k,.95*k,False,.06)
def tub(s,x,y,seed): put(s,m_tub,x,y);s.stampleaf(V(x*T,y*T,30),(10,10,10),120,'leafB',seed)
def winglow(s,x,y,a=0.,k=1.):
    """тёплый свет из окон дома на мостовую"""
    d=rz(a)@V(1,0,0);s.light(tuple(V(x*T,y*T,0)+d*60+V(0,0,22)),(255,176,96),120*k,.5*k,False,.03)
HL={house_baker:2.25,house_shop:2.2,house_tower:2.25,house_tavern:2.7}   # длина дома вдоль улицы, клеток
def backrows(s,left,top,y0=.15,x0=.25,gap=.12,far=True,fill=None):
    """дома сплошным рядом: left - вдоль левого верхнего края (фасадом в +x), top - вдоль правого верхнего (фасадом в +y).
    элемент списка: (функция, крыша) или ('gap', длина, что поставить: 'hedge'/'fir'/None)"""
    def run(lst,start,place):
        t=start
        for it in lst:
            if it[0]=='gap':
                n,what=it[1],it[2];c=t+n/2
                if what:place(None,c,what,n)
                t+=n+gap;continue
            f,roof=it;c=t+HL[f]/2;place(f,c,roof,0);t+=HL[f]+gap
    def pl(f,c,roof,n):
        if f:s.add(f(roof),(-30,c*T,0),0,sc=1.);winglow(s,-30/T,c)
        elif roof=='hedge':hedgeline(s,'x',-.3,c-n/2-.2,c+n/2+.2)
        elif roof=='fir':put(s,t_linden,-.4,c,c,int(c*7))
    def pt(f,c,roof,n):
        if f:s.add(f(roof),(c*T,-30,0),math.pi/2,sc=1.);winglow(s,c,-30/T,math.pi/2)
        elif roof=='hedge':hedgeline(s,'y',-.3,c-n/2-.2,c+n/2+.2)
        elif roof=='fir':put(s,t_linden,c,-.4,c,int(c*7))
    run(left,y0,pl);run(top,x0,pt)
    if far:
        F=[house_baker,house_shop,house_tavern,house_tower];R=['roofR','roofB','roofR','roofG','roofB']
        t=-1.8;k=0
        while t<BM+2:f=F[k%4];s.add(f(R[k%5]),(-150,(t+HL[f]/2)*T,0),0,sc=1.);t+=HL[f]+.1;k+=1
        t=.9;k=1
        while t<BN+2:f=F[k%4];s.add(f(R[(k+2)%5]),((t+HL[f]/2)*T,-150,0),math.pi/2,sc=1.);t+=HL[f]+.1;k+=1
def hedgeline(s,ax,v,a,b,skip=()):
    """изгородь по краю: ax='x' - линия x=v вдоль y от a до b"""
    t=a+26/T
    while t<b-10/T:
        if not any(p<t<q for p,q in skip):
            put(s,b_hedge,v,t,0 if ax=='x' else math.pi/2,int(t*10)) if ax=='x' else put(s,b_hedge,t,v,math.pi/2,int(t*10))
        t+=52/T
def outside_grass(s,pad=6):
    s.plane('z',.05,lambda x,y,z:(x>BN*T+pad)|(y>BM*T+pad),'grass')
def finish(s,amb=(96,84,104),grass=220):
    s.tufts(grass,lambda x,y:(x>BN*T)|(y>BM*T),'grass',3,4);s.outdoor=(.3,.24,.2);s.bake(amb,(.25,-1,.8),(170,112,74));return s,dict(bloom=.32,vig=0)
def board_core(s):
    s.add(board(),(5*T,4*T,0),math.pi/4,sc=1.);s.light((5*T+40,4*T+40,48),(255,202,144),190,.72,False,.04);litter(s,5.2,4.2)
    for k in(1,-1):s.light((5*T+8-k*28,4*T+8+k*28,60),(255,180,90),90,.45,False,.06)
def lobby_cozy():
    """1. УЮТНАЯ ПЛОЩАДЬ: сплошные ряды домов с двух сторон, изгородь по двум другим, проход к площади между двойными фонарями"""
    s=outdoor(BN,BM,'cob');outside_grass(s)
    backrows(s,[(house_tavern,'roofG'),(house_baker,'roofR'),(house_shop,'roofB'),(house_tower,'roofR'),(house_baker,'roofB')],
               [(house_shop,'roofR'),(house_baker,'roofB'),(house_tavern,'roofR'),(house_tower,'roofG'),(house_shop,'roofB'),(house_baker,'roofR')])
    board_core(s)
    hedgeline(s,'x',BN+.25,-.2,BM+.2,[(5.9,9.0)]);hedgeline(s,'y',BM+.25,-.2,BN+.2)
    plamp(s,l_double,'фонарь двойной',BN+.1,5.85,0);plamp(s,l_double,'фонарь двойной',BN+.1,9.05,0)
    put(s,s_park,3.0,5.9,0.6);put(s,s_park,6.9,6.8,math.pi/2+.9)
    put(s,m_flowerbed,2.0,2.6);put(s,m_flowerbed,9.8,1.9);put(s,m_flowerbed,8.4,10.6)
    put(s,t_oak,.9,BM+.9,1.,1,.9);put(s,t_maple,BN+.9,BM+.8,2.,2,.9);put(s,b_flower,2.4,BM-.45,0,3);put(s,b_flower,BN-.45,3.6,0,4)
    tub(s,3.6,1.0,5);tub(s,1.0,6.9,6);plamp(s,l_post,'фонарь кованый',4.2,8.6);plamp(s,l_post,'фонарь кованый',9.6,4.4)
    put(s,m_goods,12.4,1.1,.3);put(s,m_sign,12.4,5.4,.4)
    puddle(s,6.4,8.2,20,3);return finish(s)
def lobby_minimal():
    """2. МИНИМАЛИЗМ: открытая мостовая, ряды домов, низкий каменный бордюр, две берёзы и два фонаря"""
    s=outdoor(BN,BM,'cob');outside_grass(s)
    backrows(s,[(house_baker,'roofR'),(house_shop,'roofB'),(house_baker,'roofB'),(house_tower,'roofR'),(house_shop,'roofR')],
               [(house_tower,'roofB'),(house_baker,'roofR'),(house_shop,'roofB'),(house_tavern,'roofR'),(house_baker,'roofB'),(house_shop,'roofR')])
    board_core(s)
    for ax,v,a,b,sk in(('x',BN+.15,0,BM,[(6.0,8.9)]),('y',BM+.15,0,BN,[])):
        t=a+.25
        while t<b:
            if not any(p<t<q for p,q in sk):s.add([box((0,0,3.5),(7,10.5,3.5),'ashlar',.8)],((v*T,t*T,0) if ax=='x' else (t*T,v*T,0)),0 if ax=='x' else math.pi/2,sc=1.)
            t+=.5
    plamp(s,l_pillar,'фонарь на тумбе',BN-.15,5.75);plamp(s,l_pillar,'фонарь на тумбе',BN-.15,9.15)
    put(s,t_birch,1.0,BM-.9,0,1);put(s,t_birch,BN-.9,BM-.9,1.,2);put(s,s_stone,7.0,6.8,math.pi/2+.79)
    plamp(s,l_post,'фонарь кованый',3.2,8.2)
    return finish(s,grass=160)
def lobby_square():
    """3. СКВЕР: трава, мощёный круг у доски и дорожка к выходу, ели и изгородь между домами, скамейки у дорожки"""
    s=outdoor(BN,BM,'grass');Xe,Ye=BN*T,7.4*T;Bx,By=5.6*T,5.2*T
    path=lambda x,y:((np.abs((x-Bx)*(Ye-By)-(y-By)*(Xe-Bx))/np.hypot(Xe-Bx,Ye-By)<30+6*fbm(x*.03,y*.03,4))&(x>Bx))|(np.hypot(x-Bx,y-By)<118+8*fbm(x*.04,y*.04,6))
    s.plane('z',.06,lambda x,y,z:path(x,y),'cob')
    backrows(s,[(house_baker,'roofR'),(house_tavern,'roofG'),('gap',1.4,'fir'),(house_shop,'roofB'),('gap',2.6,'hedge')],
               [(house_tower,'roofB'),(house_shop,'roofR'),('gap',1.3,'fir'),(house_baker,'roofG'),('gap',1.3,'fir'),(house_tavern,'roofR'),('gap',2.,'hedge')])
    board_core(s)
    hedgeline(s,'x',BN+.25,-.2,BM+.2,[(6.3,8.6)]);hedgeline(s,'y',BM+.25,-.2,BN+.2)
    put(s,t_birch,1.6,BM-.8,0,6);put(s,t_oak,BN+.9,BM+.9,1.,7,.9);put(s,t_linden,-.9,BM+.6,2,8)
    put(s,s_planter,8.4,5.6,.25);put(s,s_park,11.8,9.9,math.pi+.25);put(s,s_log,2.6,7.6,1.2)
    for x,y in((8.0,8.2),(11.8,6.0)):plamp(s,l_hook,'фонарь на столбе',x,y,math.pi)
    plamp(s,l_post,'фонарь кованый',3.4,3.0)
    put(s,m_flowerbed,9.6,2.6);put(s,b_flower,1.6,4.4,0,8);put(s,b_flower,12.4,10.8,0,9);put(s,b_round,5.4,10.6,0,10);put(s,b_fern,8.4,11.0,0,11)
    s.tufts(900,lambda x,y:True,'grass',5,4);s.outdoor=(.3,.24,.2);s.bake((96,84,104),(.25,-1,.8),(170,112,74));return s,dict(bloom=.32,vig=0)
LOBBIES=[('уютная площадь',lobby_cozy),('минимализм',lobby_minimal),('сквер',lobby_square)]
START=(10.5,9)
def draw_texts(s,img):
    """надписи на вывесках: пиксельный шрифт, светлый текст с тёмной обводкой, по центру вывески"""
    from PIL import ImageDraw,ImageFont
    if not getattr(s,'texts',None):return img
    im=Image.fromarray(img);d=ImageDraw.Draw(im);d.fontmode='1';f=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pixel.ttf'),8)
    for P,t in s.texts:
        x,y=s.px(P);w=int(d.textlength(t,font=f));x0,y0=x-w//2,y-5
        d.text((x0+1,y0+1),t,fill=(24,14,10),font=f);d.text((x0,y0),t,fill=(255,214,120),font=f)
    return np.array(im)
def save_lobby(a):
    """как lore2.save, но проходимость считается только по основаниям предметов (высота 5..14), с запасом в 1 клетку"""
    name,fn,arg,D=a;s,k=fn(*arg);fr=[draw_texts(s,s.render(i,**k)) for i in range(6)];q,pal=quant(fr[0],150);w,h=s.w,s.h;strip=Image.new('RGB',(w,h*6))
    for i,f in enumerate(fr):strip.paste(quant(f,0,pal)[0].convert('RGB'),(0,i*h))
    strip.quantize(256,kmeans=0,dither=0).convert('RGB').save(os.path.join(D,name+'.png'),optimize=True)
    dep=np.where(s.D<-9e4,-400,s.D);d16=np.clip((dep+400)/2400*65535,0,65535).astype(np.uint16);im=np.zeros((h,w,3),np.uint8);im[...,0]=d16>>8;im[...,1]=d16&255;Image.fromarray(im).save(os.path.join(D,name+'_depth.png'))
    WX,WY=s.rn*T,s.rm*T;r=3.;nx,ny=int(WX/r),int(WY/r);occ=s.vg[40:40+nx,40:40+ny,3:6].any(2);occ[:1]=occ[-1:]=True;occ[:,:1]=occ[:,-1:]=True
    gx_,gy_=np.meshgrid((np.arange(nx)+.5)*r,(np.arange(ny)+.5)*r,indexing='ij')
    for d_,rr in getattr(s,'block',[]):occ|=d_(gx_,gy_)<rr
    o2=occ.copy()
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):o2|=np.roll(occ,(dx,dy),(0,1))
    wk=~o2;r_=np.zeros_like(wk);r_[int(START[0]*T/3),int(START[1]*T/3)]=True
    while 1:
        g=r_.copy();g[1:]|=r_[:-1];g[:-1]|=r_[1:];g[:,1:]|=r_[:,:-1];g[:,:-1]|=r_[:,1:];g&=wk
        if (g==r_).all():break
        r_=g
    Image.fromarray((r_*255).astype(np.uint8).T).save(os.path.join(D,name+'_walk.png'))
    gx,gy=np.meshgrid((np.arange(int(WX/12))+.5)*12,(np.arange(int(WY/12))+.5)*12);P=np.stack([gx.ravel(),gy.ravel(),np.full(gx.size,14)],-1).astype(F32);N=np.zeros_like(P);L=np.zeros((len(P),3),F32)+V(*s.ambc)/255*.85
    for Lp,col,rad,kk,sh,f in s.lights:
        d=Lp-P;rr=ln(d);att=np.clip(1-rr/rad,0,1)**1.5*kk*.85;L+=(att*(s.vis(P,N,Lp,rad,20) if sh else 1))[:,None]*col
    if getattr(s,'outdoor',None) is not None:L+=V(*s.outdoor)
    L=np.clip(.32+1.0*(1-np.exp(-1.5*L)),0,1);Image.fromarray((L.reshape(gx.shape+(3,))*255).astype(np.uint8)).save(os.path.join(D,name+'_light.png'))
    return name,dict(w=w,h=h,ox=s.ox,oy=s.oy,wx=float(WX),wy=float(WY),fires=[[float(c) for c in P_] for P_,_,_ in s.fl])
# ================= живой ландшафт: заборы, огороды, пруд, бельё, листва
def fence(L,h=13,gate=None):
    """штакетник вдоль y длиной L (от -L/2 до L/2), gate=(y0,y1) - проём"""
    o=[];y=-L/2
    ok=lambda y:gate is None or not(gate[0]<y<gate[1])
    for k in np.arange(-L/2,L/2+.1,3.2):
        if ok(k):o+=[box((0,k,h*.45),(.6,1.1,h*.45),'plank',.1),cone((0,k,h*.9),(0,k,h*.9+2.2),1.1,.2,'plank',0,4)]
    for k in np.arange(-L/2,L/2+.1,16):o.append(box((0,k,h*.5+.5),(1.2,1.2,h*.5+1),'wood',.2))
    segs=[(-L/2,L/2)] if gate is None else [(-L/2,gate[0]),(gate[1],L/2)]
    for a,b in segs:
        if b-a>1:o+=[box((-1.,(a+b)/2,z),(.6,(b-a)/2,.7),'wood') for z in(h*.3,h*.72)]
    return o
def laundry(L=40):
    o=[cap((0,s*L/2,0),(0,s*L/2,34),1.,1.,'wood') for s in(1,-1)]+[cap((0,-L/2,32),(0,L/2,32),.25,.25,'tan')]
    for k,(y,m,hh) in enumerate(((-12,'white',7),(-3,'blue',9),(6,'fl_r',6),(13,'white',8))):o.append(box((0,y,32-hh),(.4,3.4,hh),m,.2))
    return o
def garden(w=20,L=30,seed=1):
    rs=np.random.RandomState(seed);o=[box((0,0,1.2),(w,L,1.2),'dirt',.6)]
    for x in np.arange(-w+5,w-3,8):
        for y in np.arange(-L+5,L-3,6):
            k=rs.randint(4)
            if k<2:o.append(ell((x+rs.uniform(-1,1),y,4),(2.6,2.6,2.2),'leafB'))
            elif k==2:o.append(ell((x,y,3.6),(3,3,2.4),'gold'))
            else:o+=[cap((x,y,2),(x+rs.uniform(-1,1),y,8),.4,.3,'leafB'),ell((x,y,8.5),(1.2,1.2,1),'fl_y')]
    return o
def reeds(seed=1,n=9):
    rs=np.random.RandomState(seed);o=[]
    for _ in range(n):x,y=rs.uniform(-6,6),rs.uniform(-6,6);h=rs.uniform(8,15);o+=[cap((x,y,0),(x+rs.uniform(-2,2),y+rs.uniform(-2,2),h),.45,.3,'leafB'),ell((x,y,h-1.5),(.8,.8,2.4),'dleather')]
    return o
def pond(s,x,y,r=46,seed=3):
    X,Y=x*T,y*T;d=lambda a,b:np.hypot(a-X,(b-Y)*1.2)+14*(fbm(a*.05,b*.05,seed)-.5)
    s.plane('z',.07,lambda a,b,z:d(a,b)<r+10,'dirt');s.plane('z',.1,lambda a,b,z:d(a,b)<r,'water');s.block=getattr(s,'block',[])+[(d,r+4)]
    for k in range(14):a=k*.45+seed;s.add(rubble(k+seed,2,'mstone',4),(X+(r+6)*math.cos(a),Y+(r+6)/1.2*math.sin(a),0),a)
    for a in(.6,2.4,4.1):s.add(reeds(int(a*10)),(X+(r-4)*math.cos(a),Y+(r-4)/1.2*math.sin(a),0))
def leaves(s,cond,n=120,seed=4,m='leafA'):
    """опавшие листья мелкими пятнами прямо в рельеф"""
    rs=np.random.RandomState(seed);pts=[]
    while len(pts)<n:
        x,y=rs.uniform(-2*T,(BN+2)*T),rs.uniform(-2*T,(BM+2)*T)
        if cond(x,y):pts.append((x,y))
    for k in range(0,n,30):s.add([ell((x,y,.3),(1.6,1.1,.35),m,rz(rs.uniform(0,3))) for x,y in pts[k:k+30]],(0,0,0),shadow=False,sc=1.)
def stones(s,cond,n=40,seed=6):
    rs=np.random.RandomState(seed);k=0
    while k<n:
        x,y=rs.uniform(-2*T,(BN+2)*T),rs.uniform(-2*T,(BM+2)*T)
        if cond(x,y):s.add(rubble(k+seed,rs.randint(1,3),'mstone',3),(x,y,0),shadow=False,sc=1.);k+=1
def ground_life(s,square,seed=1):
    """square(x,y) - где мостовая. вокруг: земля по краю, мох, трава в щелях, лужи, листья"""
    edge=lambda x,y:square(x,y)&~square(x+40,y)|square(x,y)&~square(x,y+40)
    s.plane('z',.03,lambda x,y,z:square(x,y)&(fbm(x*.02+7,y*.02,seed+40)>.63),'dirt')
    s.plane('z',.04,lambda x,y,z:square(x,y)&(fbm(x*.05,y*.05,seed+41)>.72),'moss')
    s.plane('z',.05,lambda x,y,z:square(x,y)&((x<24+12*fbm(x*.05,y*.05,seed+42))|(y<24+12*fbm(x*.05,y*.07,seed+43))),'grass')
def gap_green(s,ax,c,w,what,seed):
    """просвет между домами: калитка поперёк и дерево или куст за ней"""
    walled_alley(s,ax,c,w)
    if what=='tree':
        (put(s,t_linden,-1.0,c,c,seed*11,.75) if ax=='x' else put(s,t_linden,c,-1.0,c,seed*11,.75))
    else:
        (put(s,b_flower,-.5,c,0,seed*11) if ax=='x' else put(s,b_flower,c,-.5,0,seed*11))
def walled_alley(s,ax,c,w=.7):
    """закрыть устье переулка штакетником с калиткой"""
    if ax=='x':s.add(fence(w*T,13),(-4,c*T,0),0,sc=1.)
    else:s.add(fence(w*T,13),(c*T,-4,0),math.pi/2,sc=1.)
def house_at(s,f,roof,ax,c,back=30,flip=False):
    if ax=='x':s.add(f(roof),(-back,c*T,0),0,sc=1.);winglow(s,-back/T,c)
    else:s.add(f(roof),(c*T,-back,0),math.pi/2,sc=1.);winglow(s,c,-back/T,math.pi/2)
def backdrop(s,seed=1):
    """дальний план за рядами: второй ряд домов уступами, деревья, огороды, бельё"""
    rs=np.random.RandomState(seed);F=[house_baker,house_shop,house_tavern,house_tower];R=['roofR','roofB','roofG','roofR','roofB']
    t=-2.2;k=0
    while t<BM+2.5:
        f=F[k%4];b=150+rs.randint(0,3)*14;s.add(f(R[(k*2)%5]),(-b,(t+HL[f]/2)*T,0),0,sc=1.);t+=HL[f]+.8+(.9 if k%3==1 else 0)
        if k%3==1:put(s,t_oak if k%2 else t_linden,-b/T+.3,t-.5,k,k*5+1,.9)
        k+=1
    t=-.8;k=1
    while t<BN+2.5:
        f=F[k%4];b=150+rs.randint(0,3)*14;s.add(f(R[(k*3)%5]),((t+HL[f]/2)*T,-b,0),math.pi/2,sc=1.);t+=HL[f]+.8+(.9 if k%3==2 else 0)
        if k%3==2:put(s,t_maple if k%2 else t_linden,t-.5,-b/T+.3,k,k*7+2,.9)
        k+=1
def meadow(s,exit_y=7.4,seed=2):
    """передний план справа за оградой: луг, тропа от выхода, огороды, пруд, сено, повозка; слева - ярмарка"""
    s.plane('z',.05,lambda x,y,z:(x>BN*T+8)|(y>BM*T+8),'grass')
    s.plane('z',.07,lambda x,y,z:(x>BN*T)&(np.abs(y-exit_y*T-(x-BN*T)*.35-10*np.sin(x*.04))<22+6*fbm(x*.05,y*.05,seed)),'dirt')
    s.plane('z',.06,lambda x,y,z:((x>BN*T+8)|(y>BM*T+8))&(fbm(x*.015,y*.015,seed+9)>.62),'dirt')
    s.add(garden(22,34,seed),((BN+1.4)*T,2.6*T,0),0,sc=1.);s.add(fence(78,12),((BN+.75)*T,2.6*T,0),0,sc=1.)
    pond(s,BN+2.6,10.6,34,seed+3);fair(s)
    put(s,t_linden,-.6,BM+1.4,.5,seed*3,.85);put(s,t_maple,BN+1.2,BM+1.6,1.,seed*3+1,.85);put(s,t_oak,BN+2.2,-.6,0,seed*3+3,.85)
    put(s,m_hay,BN+2.2,5.0,.4);put(s,b_round,BN+1.0,13.0,0,seed*5+1);put(s,t_oak,BN+3.4,13.4,0,seed*3+5,.9);put(s,t_linden,BN+4.6,11.2,0,seed*3+6,.9);put(s,t_maple,BN+2.6,15.6,0,seed*3+7,.85);put(s,b_fern,BN+1.0,10.0,0,seed*5+2)
    s.add(wagon(),((BN+2.6)*T,(exit_y+1.4)*T,0),.35,sc=.8);s.add(horse('dleather'),((BN+3.8)*T,(exit_y+1.8)*T,0),.35,sc=.8)
    s.tufts(1500,lambda x,y:(x>BN*T+8)|(y>BM*T+8),'grass',seed+11,5)
def barn(roof='roofR'):
    """амбар: дощатые стены, большие ворота, сеновал"""
    w,L,h=30,40,34
    o=[box((0,0,h/2),(w,L,h/2),'plank',.3),box((0,0,2.5),(w+1,L+1,2.5),'stone',.4),roofgable(L,w,h,30,roof),*beams_end(w,L,h,30)]
    o+=onwall([box((.4,0,12),(1.,12,12),'wood',.2),cap((1.2,-12,24),(1.2,12,0),.8,.8,'wood'),cap((1.2,12,24),(1.2,-12,0),.8,.8,'wood'),box((.6,0,h+12),(1.,6,5),'void'),box((5,0,h+5),(5,1,1),'wood')],'x',w)
    return o+[ell((w+5,-16,4),(6,8,4.5),'tan'),ell((w+4,-8,3),(4,5,3),'tan')]
def shed(roof='roofB'):
    return [box((0,0,11),(14,18,11),'plank',.3),Pr(lambda p:np.maximum(np.maximum(np.abs(p[:,0])-17,np.abs(p[:,1])-21),np.maximum(20-p[:,2],p[:,2]-(26-p[:,0]*.35)))*.6,roof,(0,0,25),26)]+onwall(door(0,6,15,'plank',False,False),'x',14)+xf(crate(),rz(.3),(20,-10,0),.6)
def windmill():
    o=[cone((0,0,0),(0,0,72),20,13,'ashlar'),tor((0,0,72),13.5,1.6,'stone'),cone((0,0,72),(0,0,92),15,1,'roofR',0,10)]
    o+=onwall(door(0,6,15,'plank',True,True),'x',19)+onwall(win(0,46,4,5,True,None),'x',16)
    hub=V(16,0,70);o+=[cap(V(10,0,70),hub,2,2,'wood')]
    for a in(.5,.5+math.pi/2,.5+math.pi,.5+3*math.pi/2):
        d=V(0,math.cos(a),math.sin(a));o+=[cap(hub,hub+d*42,1,.8,'wood'),box(tuple(hub+d*26+V(.5,0,0)),(.4,4.5,15),'white',.2,rx(-a+math.pi/2))]
    return o
def chapel():
    w,L=24,36;o=[box((0,0,20),(w,L,20),'ashlar',.3),roofgable(L,w,40,30,'roofB'),box((0,-L-8,36),(10,10,36),'ashlar',.3),cone((0,-L-8,72),(0,-L-8,104),14,.8,'roofB',0,4),cap((0,-L-8,103),(0,-L-8,112),.5,.5,'gold'),cap((0,-L-11.5,109),(0,-L-4.5,109),.5,.5,'gold')]
    o+=onwall(door(0,7,18,'plank',True,True)+[box((.4,0,30),(.8,4,6),'glassP')],'x',w)+onwall([box((.4,y,24),(.8,3,8),'glassP') for y in(-18,0,18)],'y',L)
    o+=onwall([box((.4,0,58),(.8,4,6),'void')],'x',10)
    return o
def cottage(roof='roofR'): return xf(house_baker(roof),None,(0,0,0),.75)
def cluster(s,cx,cy,kind,seed):
    """группа: постройка + деревья и мелочь вокруг"""
    rs=np.random.RandomState(seed);a=rs.choice([0,math.pi/2])
    f={'barn':lambda:barn(('roofR','roofG','roofB')[seed%3]),'shed':lambda:shed(('roofB','roofR')[seed%2]),'mill':windmill,'chapel':chapel,'cottage':lambda:cottage(('roofR','roofB','roofG')[seed%3])}[kind]
    s.add(f(),(cx*T,cy*T,0),a,sc=1.)
    for k in range(rs.randint(2,4)):
        q=rs.uniform(0,6.28);d=rs.uniform(1.5,2.3);put(s,(t_oak,t_linden,t_maple,t_birch)[rs.randint(4)],cx+d*math.cos(q),cy+d*math.sin(q),q,seed*9+k,rs.uniform(.75,.95))
    if kind in('barn','cottage'):s.add(fence(60,11),((cx+1.6)*T,(cy+.2)*T,0),a,sc=1.)
    if kind=='barn':put(s,m_hay,cx+1.3,cy-1.3,.3)
def forest(s,avoid,seed=1,step=1.05):
    """кучный лес по дальней полосе (x+y от -15.5 до -9.8 клеток): липы, дубы и клёны; обходит постройки и второй ряд домов"""
    rs=np.random.RandomState(seed+300);s.plane('z',.03,lambda x,y,z:(x+y<-9.4*T),'dirt')
    pts=[]
    for a in np.arange(-15.8,-9.6,step*.8):
        for b in np.arange(-14,16,step):
            x=(a+b)/2+rs.uniform(-.3,.3);y=(a-b)/2+rs.uniform(-.3,.3)
            if (x>-4.9 and y>-2.8) or (y>-4.9 and x>-1.4):continue
            if all(math.hypot(x-p,y-q)>1.9 for p,q in avoid):pts.append((x,y))
    pts.sort(key=lambda t:t[0]+t[1])
    for k,(x,y) in enumerate(pts):
        r=rs.rand();put(s,t_linden if r<.5 else t_oak if r<.8 else t_maple,x,y,rs.uniform(0,6),seed*500+k,rs.uniform(.82,1.02))
# ================= ярмарка
mat('awnB','050a1b 0d1a3c 152c6b 23489c 3a6ac8 6a98e8',tex=striped)
mat('awnG','061206 0d2410 17401a 26602a 3f8a3a 6cb456',tex=striped)
def stall_tent(m='awnB'):
    """шатёр: столбы, конусный верх в полоску, стол с товаром"""
    o=[cap((a*16,b*16,0),(a*16,b*16,30),1.1,1.1,'wood') for a in(1,-1) for b in(1,-1)]+[cone((0,0,29),(0,0,52),27,1,m,1.5,8),cap((0,0,52),(0,0,58),.5,.3,'wood'),box((0,0,58),(.3,4,2.5),'fl_r',.2)]
    o+=[box((8,0,12),(7,15,1.4),'plank',.3)]+[box((8,y,5),(6,1,5),'wood',.2) for y in(-13,13)]
    return o+[ell((9,y,14.5),(2.2,2.2,2),m2) for y,m2 in((-11,'red'),(-7,'gold'),(-3,'green'),(1,'red'),(5,'gold'),(9,'hair'),(12,'green'))]
def stall_cloth():
    """ткани: рама, свисают отрезы разных цветов"""
    o=[cap((0,y,0),(0,y,34),1.1,1.1,'wood') for y in(-20,20)]+[cap((0,-21,33),(0,21,33),1,1,'wood'),box((6,0,10),(6,18,1.4),'plank',.3),box((6,0,5),(5,17,5),'plank',.2)]
    for k,(y,m) in enumerate(((-16,'fl_r'),(-9,'blue'),(-2,'gold'),(5,'awnG'),(12,'purple'),(17,'white'))):o.append(box((.4,y,33-9-k%2*3),(.4,3,9+k%2*3),m,.2))
    return o+[box((7,y,13),(4,3,1.6),m,.4) for y,m in((-12,'fl_r'),(-4,'blue'),(4,'gold'),(12,'white'))]
def stall_beer():
    """пивная: прилавок, бочки на козлах, кружки, навес"""
    o=[box((4,0,9),(4,20,9),'plank',.3),box((5,0,18.6),(5.5,21,1),'wood',.2),box((-6,0,30),(14,24,.9),'awnG',.2,ry(-.25))]+[cap((a,y,0),(a,y,32 if a<0 else 28),1,1,'wood') for a in(-16,8) for y in(-22,22)]
    for y in(-11,11):o+=xf([inter(ell((0,0,0),(8,8,12),'plank'),box((0,0,0),(10,10,8.5),'plank'))],ry(math.pi/2)@rz(math.pi/2),(-9,y,10))+[box((-9,y,2),(5,1,2),'wood',.2)]
    return o+[cap((6,y,19.6),(6,y,23),1.3,1.2,'gold') for y in(-12,-4,5,13)]
def stall_cart():
    """торговая тележка с тыквами и зонтом"""
    o=xf(wagon()[:7],None,(0,0,-3),.9)+[ell((rs_x,rs_y,18),(3.4,3.4,3),'gold') for rs_x,rs_y in((-10,-5),(-4,4),(3,-4),(9,5),(-1,-9),(6,9))]
    return o+[cap((0,0,14),(0,0,42),.7,.7,'wood'),cone((0,0,38),(0,0,46),20,1,'awn',1.5,8)]
def bunting(L):
    o=[cap((0,s*L/2,0),(0,s*L/2,38),1,1,'wood') for s in(1,-1)]+[cap((0,-L/2,37),(0,L/2,37),.25,.25,'tan')]
    for k,y in enumerate(np.arange(-L/2+5,L/2-4,6)):o.append(box((0,y,34),(.3,2,2.4),('fl_r','gold','blue','awnG','white')[k%5],0,rx(.78)))
    return o
def fair(s,y0=BM+.7,x0=.4,x1=10.8,seed=4):
    """ярмарка за изгородью слева: два ряда лавок вдоль прохода, гирлянды флажков, фонари"""
    s.plane('z',.06,lambda x,y,z:(y>y0*T-10)&(y<(y0+3.8)*T)&(x>(x0-.8)*T)&(x<(x1+.6)*T)&(fbm(x*.03,y*.03,seed)>.28),'dirt')
    A=[stall_tent,stall_beer,stall,stall_cloth,lambda:stall_tent('awnG')];B=[stall_cart,stall_cloth,lambda:stall_tent('awn'),stall,stall_beer]
    xs=np.linspace(x0+.9,x1-.9,5)
    for k,x in enumerate(xs):
        s.add(A[k](),(x*T,(y0+.75)*T,0),math.pi/2,sc=1.);s.add(B[k](),((x+.5)*T,(y0+3.2)*T,0),-math.pi/2,sc=1.)
    for k,x in enumerate((xs[:-1]+xs[1:])/2):
        s.add(bunting(1.5*T),(x*T,(y0+1.9)*T,0),math.pi/2*0,sc=1.)
        s.add(lantern_post(),(x*T,(y0+1.9)*T,0),.6,sc=.8);s.light((x*T+6,(y0+1.9)*T+4,34),(255,180,96),130,.9,False,.06)
    for x,y,f in((x0+.2,y0+2.1,m_goods),(x1-.1,y0+2.0,m_hay),(4.0,y0+2.1,lambda:xf(barrel(),None,(0,0,0),.8)),(7.4,y0+2.3,lambda:xf(crate(),rz(.4),(0,0,0),.7))):s.add(f(),(x*T,y*T,0),.3,sc=1.)
BOTL=170   # запас холста снизу под ярмарку
def outdoor2(n,m,fl,hi=170,top=300,bot=BOTL):
    s=Scene(int((n+m)*32+64),int(top+(n+m)*16+30+bot),int(m*32+32),top);s.rn,s.rm=n,m;s.vhi=(n*T+60,m*T+60,hi);s.plane('z',0,lambda x,y,z:x>-9000,fl);return s
def tavern_tent(m='awn'):
    """ШАТЁР-ТАВЕРНА: большой полосатый навес на столбах, стойка, бочки, столы со скамьями, фонари под крышей"""
    w,L,h=40,64,36
    o=[cap((a*w,b*L*k/2,0),(a*w,b*L*k/2,h),1.6,1.4,'wood') for a in(1,-1) for b in(1,-1) for k in(1,2)]+[roofgable(L,w,h,26,m,2)]
    o+=[box((-w+8,0,9),(5,L-10,9),'plank',.3),box((-w+9,0,18.6),(6.5,L-9,1),'wood',.2)]
    for y in(-L+16,-L+34,L-34,L-16):o+=xf([inter(ell((0,0,0),(8,8,12),'plank'),box((0,0,0),(10,10,8.5),'plank'))],ry(math.pi/2)@rz(math.pi/2),(-w+2,y,28))
    for x,y in((4,-30),(4,0),(4,30),(24,-15),(24,15)):
        o+=xf(table(),None,(x,y,0),.9)+[box((x+s_*13,y,7),(2.2,13,1),'plank',.2) for s_ in(1,-1)]+[cap((x-2,y+k*6,16),(x-2,y+k*6,19.5),1.2,1.1,'gold') for k in(-1,1)]
    for y in(-36,0,36):o+=[cap((0,y,h+16),(0,y,h+8),.3,.3,'dsteel')]+lantern((0,y,h+4),.8)
    return o
def fair(s,seed=4,xc=8.6,small=False):
    """ЯРМАРКА за оградой снизу: шатёр-таверна в центре, три ряда лавок, проходы с гирляндами и фонарями"""
    y0=BM+.75;X0,X1=xc-6.2,xc+6.2
    ylim=6.2 if small else 10.6
    s.plane('z',.065,lambda x,y,z:(y>y0*T-6)&(y<(y0+ylim)*T)&(x>(X0-1)*T+(y-y0*T)*.45)&(x<(X1+(1.5 if small else 3.5))*T),'cob')
    s.plane('z',.068,lambda x,y,z:(y>y0*T-6)&(y<(y0+ylim)*T)&(x>(X0-1)*T)&(x<(X1+3.5)*T)&(fbm(x*.05,y*.05,seed+3)>.64),'moss')
    s.add(tavern_tent('awn'),(xc*T,(y0+2.9)*T,0),math.pi/2,sc=1.)
    for x in(xc-1.8,xc+1.8):s.light((x*T,(y0+2.9)*T,30),(255,180,96),170,1.,False,.06)
    rows=[(y0+.75,math.pi/2,[stall_tent,stall_beer,stall,stall_cloth,lambda:stall_tent('awnG'),stall_cart]),
          (y0+2.9,math.pi/2,[stall_cloth,lambda:stall_tent('awn'),None,None,stall,stall_beer]),
          (y0+5.1,-math.pi/2,[stall_cart,stall_tent,stall_beer,lambda:stall_tent('awnG'),stall_cloth,stall]),
          (y0+7.3,math.pi/2,[stall,lambda:stall_tent('awnG'),stall_cloth,stall_beer,stall_tent,stall_cart]),
          (y0+9.5,-math.pi/2,[stall_tent,stall_cart,lambda:stall_tent('awn'),stall_cloth,stall_beer,stall])][:3 if small else 5]
    for r,(y,a,F) in enumerate(rows):
        sh=max(0,r-2)*1.8
        for f,x in zip(F,np.linspace(X0+sh,X1+sh,6)[(1 if small else 0):(5 if small else 6)]):
            if f and abs(x-xc)>2.2:s.add(f(),(x*T,y*T,0),a,sc=1.)
    for r,y in enumerate((y0+1.85,y0+4.0,y0+6.2,y0+8.4)[:2 if small else 4]):
        sh=max(0,r-1)*1.8
        for x in np.arange(X0+.4+sh,X1+sh,2.2):
            if abs(x-xc)<2.6 and r<2:continue
            s.add(bunting(1.6*T),(x*T,y*T,0),0,sc=1.);s.add(lantern_post(),((x+.6)*T,y*T,0),.6,sc=.8);s.light(((x+.6)*T+6,y*T+4,34),(255,180,96),120,.85,False,.06)
    rs=np.random.RandomState(seed)
    for k in range(12 if small else 22):
        y=rs.uniform(y0+1.6,y0+(4.4 if small else 8.8));x=rs.uniform(X0,X1)+max(0,(y-y0-4.4))*.8
        if abs(x-xc)<2.8 and y<y0+4.6:continue
        s.add((m_goods,m_hay,lambda:xf(barrel(),None,(0,0,0),.8),lambda:xf(crate(),rz(.4),(0,0,0),.7))[k%4](),(x*T,y*T,0),rs.uniform(0,3),sc=1.)
RW=1.08     # полуширина реки, клеток
BRX=(BN+.05,BN+2.75)   # мост: от набережной до дальнего берега
def road_y(t): u=np.maximum(np.asarray(t,dtype=float)-2.9,0);return 7.4-.55*u+.045*u*u          # дорога от выхода: вправо и постепенно чуть вниз (t - клетки по x от края)
def road(x,y,w=30): t=x/T-BN;return (x>BN*T-6)&(np.abs(y-road_y(t)*T)<w+4*fbm(x*.05,y*.05,8))
RIV=np.array([(15.4,-5.0),(15.38,3.0),(15.42,12.4),(16.4,15.2),(18.2,17.6),(20.6,20.4),(22.5,23.0)])   # ось реки: вдоль набережной, у угла поворачивает вниз к середине экрана
def river_d(x,y):
    """расстояние до оси реки (в клетках) и длина вдоль оси"""
    px,py=np.asarray(x)/T,np.asarray(y)/T;best=np.full(np.shape(px),1e9);al=np.zeros(np.shape(px));acc=0.
    for (ax,ay),(bx,by) in zip(RIV[:-1],RIV[1:]):
        dx,dy=bx-ax,by-ay;L=math.hypot(dx,dy);t=np.clip(((px-ax)*dx+(py-ay)*dy)/(L*L),0,1);d=np.hypot(px-ax-t*dx,py-ay-t*dy)
        m=d<best;best=np.where(m,d,best);al=np.where(m,acc+t*L,al);acc+=L
    return best+.12*np.sin(al*1.1),al
def river_pt(a,side=0.):
    acc=0.
    for (ax,ay),(bx,by) in zip(RIV[:-1],RIV[1:]):
        L=math.hypot(bx-ax,by-ay)
        if a<=acc+L:t=(a-acc)/L;n=V(-(by-ay)/L,(bx-ax)/L,0);return V(ax+t*(bx-ax),ay+t*(by-ay),0)+n*side
        acc+=L
    return V(*RIV[-1],0)
def bridge(L=62,W=15,h=9):
    """деревянный мост: низкий настил на сваях, перила, по три ступени в начале и в конце"""
    o=[box((0,0,h),(L-12,W,1.3),'plank',.2)]+[box((0,y,h-1.6),(L-12,1.2,.8),'wood') for y in(-W+2,W-2)]
    for x in np.arange(-L+16,L-11,12):o+=[cap((x,y,-4),(x,y,h-1),1.5,1.5,'wood') for y in(-W+3,W-3)]+[cap((x,-W+3,h-2),(x,W-3,h-2),.8,.8,'wood')]
    for k in range(3):
        z=h-(k+1)*h/3.4;o+=[box((s_*(L-12+3+k*5),0,z/2+.5),(2.6,W-1,z/2+.5),'plank',.2) for s_ in(1,-1)]
    for x in np.arange(-L+12,L-11,10):o+=[cap((x,y,h),(x,y,h+12),.9,.9,'wood') for y in(-W,W)]
    o+=[cap((-L+12,y,h+11),(L-12,y,h+11),.9,.9,'wood') for y in(-W,W)]+[cap((-L+12,y,h+5),(L-12,y,h+5),.6,.6,'wood') for y in(-W,W)]
    for s_ in(1,-1):o+=[cap((s_*(L-12),y,h+12),(s_*(L-4),y,2),.9,.9,'wood') for y in(-W,W)]+[cap((s_*(L-12),y,0),(s_*(L-12),y,h+13),1.3,1.3,'wood') for y in(-W,W)]
    return o
def bridge_stone():
    """тот же мост, но из камня: плиты вместо досок, каменные опоры, перила и ступени"""
    o=bridge();mp={'plank':'ashlar','wood':'stone'}
    for q in o:
        n=MATS[q.m]['name']
        if n in mp:q.m=MI[mp[n]]
    return o
def railing(L,h=16):
    """кованая ограда вдоль y: каменный цоколь, прутья с навершиями, кольца между прутьями"""
    o=[box((0,0,2),(3.2,L/2,2),'ashlar',.4)]
    for y in np.arange(-L/2,L/2+.1,4):o+=[cap((0,y,4),(0,y,h),.5,.5,'dsteel'),cone((0,y,h),(0,y,h+2.4),.9,.1,'dsteel',0,4)]
    for y in np.arange(-L/2,L/2+.1,24):o+=[box((0,y,h/2+2),(1.6,1.6,h/2+2),'ashlar',.3),ell((0,y,h+5),1.6,'dsteel')]
    o+=[box((0,0,z),(.5,L/2,.5),'dsteel') for z in(6.5,h-2)]+[tor((0,y,10),2.2,.4,'dsteel',(1,0,0)) for y in np.arange(-L/2+2,L/2-1,4)]
    return o
def rivert(P,N):
    d,al=river_d(P[:,0],P[:,1]);f=fbm(P[:,0]*.04,P[:,1]*.04,71)
    m=.95-.42*np.clip(1-d/RW,0,1)**.6+.12*(f-.5)                       # к середине темнее и глубже
    r=np.sin(al*7.+f*5.+d*3.);m=np.where((r>.9)&(vn(al*2.,d*6.,4)>.45),1.65,m);m=np.where((r<-.85),m*.8,m)  # блики течения
    foam=(d>RW-.12)&(vn(al*3.,P[:,0]*.1,9)>.5);m=np.where(foam,1.9,m)
    return m,np.where(foam&(d>RW-.06),MI['fl_w'],-1)
mat('riverW','06101a 0a1a2a 0f2c3e 18465a 2f6a7c 7fb8c0',.8,tex=rivert)
def lily(seed):
    rs=np.random.RandomState(seed);o=[]
    for k in range(rs.randint(2,4)):x,y=rs.uniform(-4,4),rs.uniform(-4,4);o+=[sub(ell((x,y,.4),(2.6,2.6,.35),'leafB'),box((x+2,y,.4),(1.4,.4,1),'leafB'))]+([ell((x,y,1.),(1.,1.,.8),('fl_w','fl_r')[k%2])] if rs.rand()<.5 else [])
    return o
def riverside(s,seed=7):
    """река в правом нижнем углу: вода, берега, камни, камыш; поперёк дороги - мост"""
    d=lambda x,y:np.abs(river_d(x,y)[0]);al=lambda x,y:river_d(x,y)[1]
    s.plane('z',.083,lambda x,y,z:d(x,y)<RW+.42+.14*fbm(x*.05,y*.05,seed),'moss')
    s.plane('z',.086,lambda x,y,z:d(x,y)<RW+.28+.1*fbm(x*.07,y*.07,seed+1),'dirt')
    s.plane('z',.09,lambda x,y,z:d(x,y)<RW+.12+.05*fbm(x*.1,y*.1,seed+2),'mstone')
    s.plane('z',.095,lambda x,y,z:(x>BN*T-2)&(x<(BN+.45)*T)&(y<(BM+.3)*T),'ashlar')          # набережная: плиты вдоль воды
    s.plane('z',.1,lambda x,y,z:d(x,y)<RW,'riverW')
    rs=np.random.RandomState(seed)
    for k in range(30):
        a=rs.uniform(0,26);sd=1 if a<15.5 else rs.choice([-1,1]);P=river_pt(a,sd*(RW+.1+rs.uniform(0,.2)))
        if abs(P[1]-road_y(P[0]-BN))<1.1:continue
        s.add(rubble(k+seed,2,'mstone',4) if k%3 else reeds(k),(P[0]*T,P[1]*T,0),a,sc=1.)
    for k in range(12):
        a=rs.uniform(0,26);P=river_pt(a,rs.choice([-1,1])*rs.uniform(.5,.85))
        if abs(P[1]-road_y(P[0]-BN))<1.2:continue
        s.add(lily(k+40),(P[0]*T,P[1]*T,0),a,shadow=False,sc=1.)
    for k in range(8):
        a=rs.uniform(0,26);sd=1 if a<15.5 else rs.choice([-1,1]);P=river_pt(a,sd*rs.uniform(RW+.45,RW+.8))
        if abs(P[1]-road_y(P[0]-BN))<1.3:continue
        put(s,(b_fern,b_round,b_flower)[k%3],P[0],P[1],a,k+60,.8)
    # мост там, где дорога пересекает реку
    cx=(BRX[0]+BRX[1])/2;s.add(bridge_stone(),(cx*T,7.4*T,0),0,sc=1.);s.light((cx*T,7.4*T,30),(255,180,96),150,.8,False,.05)
    # набережная: кованая ограда по краю площади, проём у моста
    for a,b in((-.2,6.75),(8.05,BM+.25)):s.add(railing((b-a)*T),((BN+.14)*T,(a+b)/2*T,0),0,sc=1.)
def meadow_town(s,seed=2):
    """передний план для живого квартала: луг, дорога из брусчатки вправо, река с мостом, ярмарка слева внизу, рощи по бокам"""
    s.plane('z',.05,lambda x,y,z:(x>BN*T+8)|(y>BM*T+8),'grass')
    s.plane('z',.06,lambda x,y,z:((x>BN*T+8)|(y>BM*T+8))&(fbm(x*.015,y*.015,seed+9)>.62),'dirt')
    s.plane('z',.07,lambda x,y,z:road(x,y),'cob');s.plane('z',.075,lambda x,y,z:road(x,y)&(fbm(x*.06,y*.06,seed+20)>.66),'moss')
    riverside(s)
    for x,y,f,k in((2.2,BM+3.6,t_oak,11),(6.4,BM+4.4,t_linden,12),(10.6,BM+3.4,t_maple,13),(12.8,BM+5.6,t_oak,14),(8.2,BM+6.6,t_linden,15)):put(s,f,x,y,k,seed*40+k,.9)

    for x,y,f,k in((18.2,0.6,t_linden,1),(19.4,3.0,t_oak,2),(17.6,-1.6,t_maple,3),(-1.6,BM+1.4,t_oak,4),(-2.8,BM+2.8,t_linden,5),(-.6,BM+3.2,t_maple,6),(18.6,BM-.6,t_oak,7),(15.6,BM+4.6,t_linden,8),(21.4,6.8,t_maple,9)):put(s,f,x,y,k,seed*40+k,.9)
    
    s.tufts(1500,lambda x,y:((x>BN*T+8)|(y>BM*T+8))&~road(x,y),'grass',seed+11,5)
def fountain():
    """фонтан: каменная чаша, вода, колонна с верхней чашей, струйки"""
    o=[sub(cone((0,0,0),(0,0,9),26,25,'ashlar'),cone((0,0,3),(0,0,12),22,22,'ashlar')),tor((0,0,9),23.5,2.2,'stone'),cone((0,0,5.6),(0,0,6.4),22,22,'riverW')]
    o+=[cone((0,0,5),(0,0,22),5,3.4,'ashlar'),sub(cone((0,0,22),(0,0,27),10,11,'ashlar'),cone((0,0,24),(0,0,30),8.6,8.6,'ashlar')),cone((0,0,24.6),(0,0,25.2),8.6,8.6,'riverW'),cone((0,0,26),(0,0,33),2,1.2,'ashlar'),ell((0,0,34),(1.8,1.8,1.6),'gold')]
    for a in np.arange(0,6.28,1.05):o+=[cap((9.6*math.cos(a),9.6*math.sin(a),25),(15*math.cos(a),15*math.sin(a),8),.5,.5,'fl_w'),ell((15.5*math.cos(a),15.5*math.sin(a),7),(1.4,1.4,.6),'fl_w')]
    return o
def statue():
    """ПАМЯТНИК: воин из камня на ступенчатом постаменте, у подножия цветы"""
    o=[box((0,0,3),(17,17,3),'ashlar',.5),box((0,0,11),(12,12,5.4),'ashlar',.5),box((0,0,17.2),(13.4,13.4,1.2),'stone',.3),box((12.4,0,11),(.6,7,2.6),'gold',.2)]
    st=xf(fighter(pose()),None,(0,0,18.4),1.)
    for q in st:q.m=MI['mstone']
    rs=np.random.RandomState(3)
    for k in range(16):a=k*.39;o+=[ell((19*math.cos(a),19*math.sin(a),2.4),(2.2,2.2,2),'leafB'),ell((19*math.cos(a)+rs.uniform(-1,1),19*math.sin(a),4.2),(1.2,1.2,1),('fl_r','fl_y','fl_w')[k%3])]
    return o+st
def flower_cart():
    """тележка с цветами: короб, два колеса, вёдра и охапки цветов, зонтик"""
    o=[box((0,0,13),(14,9,4),'plank',.3)]+wheel(0,11)[:2]+wheel(0,-11)[:2]+[cap((14,s_*6,10),(30,s_*7,6),.8,.8,'wood') for s_ in(1,-1)]+[cap((-14,0,9),(-14,0,0),1,1,'wood')]
    rs=np.random.RandomState(9)
    for k in range(5):
        x=-10+k*5;o+=[cone((x,0,16),(x,0,22),3.2,3.8,'dsteel')]
        for j in range(5):o.append(ell((x+rs.uniform(-2,2),rs.uniform(-2.5,2.5),23+rs.uniform(0,3)),(1.6,1.6,1.4),('fl_r','fl_y','fl_w','fl_r','leafB')[(k+j)%5]))
    return o+[cap((-8,0,16),(-8,0,40),.6,.6,'wood'),cone((-8,0,36),(-8,0,43),17,1,'awnG',1.5,8)]
def garland(a,b,n=5,sag=8):
    """гирлянда фонариков между двумя точками с провисанием"""
    a,b=V(*a),V(*b);o=[];pts=[a+(b-a)*t+V(0,0,-sag*4*t*(1-t)) for t in np.linspace(0,1,9)]
    for p,q in zip(pts[:-1],pts[1:]):o.append(cap(p,q,.25,.25,'dsteel'))
    for t in np.linspace(.15,.85,n):p=a+(b-a)*t+V(0,0,-sag*4*t*(1-t));o+=[cap(p,p+V(0,0,-3),.2,.2,'dsteel'),ell(p+V(0,0,-4.4),(1.5,1.5,1.9),'e_yel')]
    return o
TOPL=300   # высота холста над площадью: место для дальнего плана
def corner_house(s,roof='roofR'):
    """угол площади: дом с башенкой, развёрнутый к площади по диагонали, перед ним крыльцо-площадка с фонарями"""
    a=math.pi/4;s.add(house_tower(roof),(-.75*T,-.75*T,0),a,sc=1.);winglow(s,-.75,-.75,a,1.2)
    # вывеска между этажами: тёмная доска в золотой раме на двух кронштейнах, надпись дорисовывается поверх кадра
    sg=[box((34.6,-7,33),(1.,31,6.6),'gold',.3),box((35.4,-7,33),(.8,29.6,5.4),'dleather',.2)]+[cap((32,y,41),(35,y,40),.5,.5,'dsteel') for y in(-33,19)]
    s.add(sg,(-.75*T,-.75*T,0),a,sc=1.);c=rz(a)@V(36.4,-7,32.6)+V(-.75*T,-.75*T,0)
    s.texts=getattr(s,'texts',[])+[(c,'АУКЦИОН')];s.light(tuple(c+rz(a)@V(14,0,6)),(255,196,120),70,.7,False)
    s.add([box((0,0,1),(16,30,1),'ashlar',.5)],(.45*T,.45*T,0),a,sc=1.)
    for d in(1,-1):plamp(s,l_pillar,'фонарь на тумбе',.55+d*.62,.55-d*.62)
FP=[]
def house_at2(s,f,roof,ax,c,back,fp=True):
    house_at(s,f,roof,ax,c,back)
    w=1.0;h=HL[f]/2
    if fp:FP.append(((-back/T,c,w,h) if ax=='x' else (c,-back/T,h,w)))
def second_row(s,seed=1):
    """второй ряд домов за спиной, с просветами под деревья"""
    rs=np.random.RandomState(seed);F=[house_baker,house_shop,house_tavern,house_tower,house_baker,house_shop,house_tavern];R=['roofB','roofR','roofG','roofR','roofB','roofG','roofR']
    for k,y in enumerate((1.6,4.9,8.2,11.5,14.8,18.1)[:4 if BM<13 else 5 if BM<15 else 6]):house_at2(s,F[k],R[k],'x',y+rs.uniform(-.3,.3),150+rs.randint(0,3)*14)
    for k,x in enumerate((1.8,5.2,8.6,12.0,15.2)):house_at2(s,F[(k+2)%5],R[(k+1)%5],'y',x+rs.uniform(-.3,.3),150+rs.randint(0,3)*14)
def far_green(s,seed=1):
    """задний план: лес обступает оба ряда домов со всех сторон (по сетке, кроме мест под домами)"""
    s.plane('z',.02,lambda x,y,z:(x<-60)|(y<-60),'grass');s.plane('z',.04,lambda x,y,z:((x<-60)|(y<-60))&(fbm(x*.02,y*.02,seed+50)>.58),'dirt')
    rs=np.random.RandomState(seed+300);pts=[]
    for a in np.arange(-21,-1.5,.85):
        for b in np.arange(-14.5,17,1.0):
            x=(a+b)/2+rs.uniform(-.3,.3);y=(a-b)/2+rs.uniform(-.3,.3)
            if not((x<-2.8 and y>-3.1) or (y<-2.8 and x>-3.1) or (x<-2.8 and y<-2.8)):continue
            if x-y<-14.5 or x-y>16.5 or x+y<-21:continue
            if math.hypot(x+.9,y+.9)<3.2:continue
            if any(abs(x-cx)<hx+1.25 and abs(y-cy)<hy+1.25 for cx,cy,hx,hy in FP):continue
            pts.append((x,y))
    pts.sort(key=lambda t:t[0]+t[1])
    for k,(x,y) in enumerate(pts):
        r=rs.rand();put(s,t_linden if r<.45 else t_oak if r<.78 else t_maple,x,y,rs.uniform(0,6),seed*500+k,rs.uniform(.82,1.02))
def lobby_town():
    global BM,RIV;BM=15.5   # таверны дальше от фонтана: площадь длиннее вниз-влево
    RIV=np.array([(15.4,-5.0),(15.38,3.0),(15.42,BM-1.6),(16.4,BM+1.2),(18.2,BM+3.6),(20.6,BM+6.4),(22.5,BM+9.0)])
    """4. ЖИВОЙ КВАРТАЛ: дома уступами, переулки за калитками, палисадники, бельё; луг и пруд за изгородью; второй ряд домов за спиной"""
    s=outdoor2(BN,BM,'cob');FP.clear()
    sq=lambda x,y:(x>-200)&(x<BN*T)&(y>-200)&(y<BM*T)
    ground_life(s,sq,1);meadow_town(s,2)
    corner_house(s,'roofR')
    # левый ряд: таверна, калитка, пекарь в глубине с палисадником, калитка, лавка, куст
    house_at2(s,house_tavern,'roofG','x',2.75,26);gap_green(s,'x',4.55,.85,'tree',1);s.add(laundry(30),(-40,4.55*T,0),0,sc=1.)
    house_at2(s,house_baker,'roofR','x',6.2,48);s.add(fence(2.0*T,11,gate=(-8,8)),(4,6.2*T,0),0,sc=1.);s.add(garden(7,38,4),(-10,6.2*T,0),0,sc=1.)
    gap_green(s,'x',7.85,.8,'bush',2);house_at2(s,house_shop,'roofB','x',9.45,24);gap_green(s,'x',11.2,.9,'tree',3);house_at2(s,house_tavern,'roofB','x',13.0,28);gap_green(s,'x',14.9,1.3,'tree',9)
    # правый ряд
    house_at2(s,house_shop,'roofR','y',2.5,24);gap_green(s,'y',4.25,.9,'tree',4);s.add(laundry(30),(4.25*T,-40,0),math.pi/2,sc=1.)
    house_at2(s,house_baker,'roofB','y',6.0,36);gap_green(s,'y',7.75,.8,'bush',5)
    house_at2(s,house_tavern,'roofR','y',9.55,28);gap_green(s,'y',11.5,1.0,'tree',6)
    s.add(fence(1.4*T,12),(13.3*T,4,0),math.pi/2,sc=1.);put(s,b_round,13.8,.5,0,8)
    second_row(s,1);far_green(s,1)
    board_core(s)
    # передняя граница: штакетник с калиткой к выходу, вдоль него цветы
    for y in(6.75,8.05):
        s.add([box((0,0,12),(4.5,4.5,12),'ashlar',.5),box((0,0,25),(5.5,5.5,1.4),'stone',.3)]+lantern((0,0,32),.9),((BN+.12)*T,y*T,0),0,sc=1.)
        s.light(((BN+.12)*T,y*T,34),(255,186,104),150,.9,False,.06)
    put(s,b_flower,BN-.4,2.2,0,31)
    put(s,m_flowerbed,9.4,1.9);put(s,m_trough,12.3,4.4,math.pi/2);put(s,m_goods,1.4,3.6,.3);put(s,m_sign,12.2,6.6,.4)
    # СЕРДЦЕ КВАРТАЛА: фонтан, вокруг четыре скамьи, у каждой фонарь, клумбы и кадки
    FX,FY=8.4,7.4;s.add(fountain(),(FX*T,FY*T,0),0,sc=1.);s.light((FX*T,FY*T,30),(150,190,255),90,.35,False,.04)
    s.plane('z',.04,lambda x,y,z:np.hypot(x-FX*T,y-FY*T)<88,'ashlar');s.plane('z',.045,lambda x,y,z:np.abs(np.hypot(x-FX*T,y-FY*T)-88)<5,'stone')
    LP=[]
    for k,(dx,dy,bench,lamp,nm) in enumerate(((-1.55,0,s_park,l_post,'фонарь кованый'),(1.55,0,s_planter,l_post,'фонарь кованый'),(0,1.55,s_park,l_post,'фонарь кованый'),(0,-1.55,s_stone,l_post,'фонарь кованый'))):
        a=math.atan2(-dy,-dx);put(s,bench,FX+dx,FY+dy,a)
        lx,ly=FX+dx*1.05-dy*.42,FY+dy*1.05+dx*.42;plamp(s,lamp,nm,lx,ly,a+math.pi);LP.append((lx,ly))
    for k,a in enumerate(np.arange(.785,6.28,1.571)):put(s,m_flowerbed,FX+1.5*math.cos(a),FY+1.5*math.sin(a),a)
    # гирлянды фонариков по кругу: от фонаря к соседнему фонарю вокруг фонтана
    LP.sort(key=lambda p:math.atan2(p[1]-FY,p[0]-FX))
    for i,(lx,ly) in enumerate(LP):nx,ny=LP[(i+1)%len(LP)];s.add(garland((lx*T,ly*T,50),(nx*T,ny*T,50),5,8),(0,0,0),shadow=False,sc=1.)
    # НОВЫЙ ДЕКОР между фонтаном и тавернами: колодец, тележка с цветами, памятник, кадки и цветы
    put(s,b_flower,4.4,10.8,0,61)
    s.add(flower_cart(),(6.8*T,10.35*T,0),.25,sc=1.);put(s,m_flowerbed,7.8,11.0)
    s.add(statue(),(10.9*T,3.5*T,0),math.pi/4,sc=1.);s.light((10.9*T,3.5*T,40),(255,196,130),110,.6,False)
    for x,y,k in((9.6,10.9,63),(2.4,10.0,65)):tub(s,x,y,k)
    s.add(wagon(),(13.2*T,10.15*T,0),-math.pi/2,sc=.8);s.add(horse('dleather'),(13.2*T,9.0*T,0),-math.pi/2,sc=.8)   # повозка у въезда на мост
    # левый край: кованый фонарь, скамья, клумба, скамья, кованый фонарь - в линию вдоль домов
    plamp(s,l_post,'фонарь кованый',1.0,4.95);put(s,s_park,1.05,5.95,0);put(s,m_flowerbed,1.15,7.15);put(s,s_park,1.05,8.3,0);plamp(s,l_post,'фонарь кованый',1.0,9.25)
    for x,y,k in((3.6,3.0,51),(6.4,2.6,52),(3.4,7.6,53)):tub(s,x,y,k)
    put(s,m_flowerbed,11.6,5.4);put(s,m_goods,12.0,11.25,.4);put(s,m_hay,13.2,11.45,.2)
    # больше деталей: фонари, второй указатель, скамьи, кадки, клумбы, бочки
    plamp(s,l_double,'фонарь двойной',12.4,1.4,.8)
    put(s,s_planter,6.0,1.0,math.pi/2)
    # ТРАКТИРНЫЙ РЯД: три ряда таверн в левом нижнем углу площади, между ними проходы с гирляндами
    R=[(BM-.75,-math.pi/2,(1.0,2.85,4.7,6.55,8.4,10.25,12.1,13.4)),(BM-2.05,math.pi/2,(1.9,3.9,5.9,7.9,9.9,11.9)),(BM-3.25,-math.pi/2,(2.0,4.0,6.0,8.0,9.95,11.9))]
    for r,(y,a,xs) in enumerate(R):
        for k,x in enumerate(xs):
            q=(r+k)%3
            if q==0:s.add(stall_beer(),(x*T,y*T,0),a,sc=1.)
            elif q==1:s.add(tavern_tent(('awnG','awnB','awn')[k%3]),(x*T,y*T,0),a+math.pi,sc=.5)
            else:s.add(stall_tent(('awn','awnG','awnB')[k%3]),(x*T,y*T,0),a,sc=.95)
            s.light((x*T,y*T,26),(255,180,96),100,.75,False,.06)
    for x in np.arange(.15,13.9,.93):s.add((lambda:xf(barrel(),None,(0,0,0),.75),lambda:xf(crate(),rz(.3),(0,0,0),.65))[int(x*3)%2](),(x*T,(BM-.15)*T,0),x,sc=1.)   # бочки и ящики закрывают щели за тавернами
    # весь трактирный ряд - сплошное препятствие: между шатрами и сквозь них не пройти, подойти можно только к фронту третьего ряда
    y3=BM-3.25-.5;s.block=getattr(s,'block',[])+[(lambda x,y,y3=y3:np.where(((y>y3*T)&(x>1.3*T)&(x<12.55*T))|((y>(BM-.75-.55)*T)&(x>.42*T)&(x<14*T)),0.,99.),1.)]
    for y in(BM-1.42,BM-2.65):
        for x in(2.9,4.9,6.9,8.9,10.9):s.add(bunting(.9*T),(x*T,y*T,0),0,sc=.85)
    tub(s,3.6,.9,31);put(s,b_flower,8.0,.7,0,33);put(s,m_goods,8.6,1.0,.6);put(s,m_hay,12.9,2.3,.2)
    puddle(s,6.0,9.6,18,3);puddle(s,11.0,10.2,14,5)
    leaves(s,lambda x,y:True,150,4);stones(s,lambda x,y:sq(x,y),20,6)
    s.tufts(260,lambda x,y:(x<30)|(y<30),'grass',3,4);s.outdoor=(.3,.24,.2);s.bake((96,84,104),(.25,-1,.8),(170,112,74));return s,dict(bloom=.32,vig=0)
def lobby_green():
    global BM;BM=12
    """5. ЗЕЛЁНЫЙ ДВОР: трава с мощёными дорожками, дома уступами с садиками, пруд у края, луг и огороды"""
    s=outdoor2(BN,BM,'grass');FP.clear()
    Bx,By=5.6*T,5.2*T;Xe,Ye=BN*T,7.4*T
    path=lambda x,y:((np.abs((x-Bx)*(Ye-By)-(y-By)*(Xe-Bx))/np.hypot(Xe-Bx,Ye-By)<28+6*fbm(x*.03,y*.03,4))&(x>Bx))|(np.hypot(x-Bx,y-By)<112+8*fbm(x*.04,y*.04,6))|((np.abs(x-y-6*np.sin((x+y)*.02))<22)&(x+y<9*T))
    s.plane('z',.03,lambda x,y,z:fbm(x*.02,y*.02,31)>.6,'dirt');s.plane('z',.06,lambda x,y,z:path(x,y),'cob');s.plane('z',.07,lambda x,y,z:path(x,y)&(fbm(x*.06,y*.06,32)>.68),'moss')
    meadow(s,7.4,3);corner_house(s,'roofB')
    house_at2(s,house_baker,'roofR','x',2.6,30);gap_green(s,'x',4.45,.9,'bush',21);house_at2(s,house_tavern,'roofG','x',6.35,40);gap_green(s,'x',8.4,.9,'tree',22)
    house_at2(s,house_shop,'roofR','x',10.25,30);gap_green(s,'x',11.8,.6,'bush',23)
    house_at2(s,house_shop,'roofG','y',2.45,46);s.add(fence(2.0*T,11,gate=(-8,8)),(2.45*T,4,0),math.pi/2,sc=1.);gap_green(s,'y',4.25,.85,'tree',24)
    house_at2(s,house_baker,'roofB','y',6.05,30);gap_green(s,'y',7.8,.85,'bush',25);house_at2(s,house_tavern,'roofR','y',9.75,30);gap_green(s,'y',11.7,.9,'tree',26)
    put(s,b_round,13.7,.5,0,14)
    second_row(s,2);far_green(s,2)
    board_core(s)
    hedgeline(s,'x',BN+.25,-.2,BM+.2,[(6.1,8.7)]);hedgeline(s,'y',BM+.25,-.2,BN+.2)
    plamp(s,l_hook,'фонарь на столбе',BN-.2,5.9,math.pi);plamp(s,l_hook,'фонарь на столбе',BN-.2,8.9,math.pi)
    put(s,s_planter,8.4,5.6,.25);put(s,s_park,11.8,9.9,math.pi+.25);put(s,s_log,2.8,8.2,1.2);plamp(s,l_post,'фонарь кованый',3.6,3.2)
    plamp(s,l_post,'фонарь кованый',7.4,7.2);plamp(s,l_post,'фонарь кованый',10.8,8.6);plamp(s,l_pillar,'фонарь на тумбе',1.0,6.2)
    put(s,m_sign,9.6,7.1,.4);put(s,s_stone,5.0,8.6,0);put(s,s_planter,7.6,1.0,math.pi/2);tub(s,.9,4.4,41);tub(s,4.3,.9,42);put(s,m_goods,12.9,1.2,.3);put(s,m_trough,12.6,4.2,math.pi/2)
    put(s,m_flowerbed,2.6,6.9);put(s,b_flower,11.2,11.4,0,43)
    pond(s,2.6,10.4,34,7);put(s,m_flowerbed,9.6,2.8);put(s,b_flower,12.6,3.0,0,15);put(s,b_flower,7.0,11.2,0,16);put(s,b_fern,4.8,11.4,0,17);put(s,t_maple,9.8,11.0,2.,18,.8)
    leaves(s,lambda x,y:True,110,5);stones(s,lambda x,y:True,24,8)
    s.tufts(1400,lambda x,y:True,'grass',5,4);s.outdoor=(.3,.24,.2);s.bake((96,84,104),(.25,-1,.8),(170,112,74));return s,dict(bloom=.32,vig=0)
LOBBIES+=[('живой квартал',lobby_town),('зелёный двор',lobby_green)]
# ================= запуск: python lobby.py [номер варианта, по умолчанию 4 - живой квартал]
if __name__=='__main__':
    G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets');k=int(sys.argv[1]) if len(sys.argv)>1 else 4
    n,J=save_lobby(('board',LOBBIES[k-1][1],(),G));fn=os.path.join(G,'rooms.json');o=json.load(open(fn));o['board']=J;json.dump(o,open(fn,'w'));print('ok',LOBBIES[k-1][0])
