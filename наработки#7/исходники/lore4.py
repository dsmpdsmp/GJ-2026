# -*- coding: utf-8 -*-
"""НАРАБОТКИ#7: глава 2 «Логово Чёрного Рога». ОГРОМНЫЙ лес у гор (96x80), логово культа, новые персонажи и портреты.
Алтарь и Бафомет рендерятся заранее для главы 3.
запуск: python lore4.py [ключи...]   ключи: forest lair_gate lair_dining lair_armory lair_hall lair_lab vent altar chars portraits crawl"""
from town_parts import *
import lore2,lore3,portraits,json,lore
from town_parts import FOLK
# ================= персонажи
def baphomet(p):
    """Бафомет: козья голова, рога, огонь между рогами, коса"""
    b=p['bob'];rh,rw,lh,_=hands(p,(9,-13,27),(.25,-.1,.95),(10,12,28))
    o=[cone((0,0,1),(0,0,40+b),12.5,6.4,'cult',1.9,9),torso(b,'cultb',(7.6,9.4,10.5),32),cone((0,0,24+b),(0,0,40+b),9,7.4,'cult',.7,7),tor((0,0,25+b),8,1.4,'gold'),box((7.6,0,16+b*.5),(1.6,3,12),'dred',.5,basis((-.2,0,1)))]
    for s in(1,-1):o+=[ell((0,s*9.6,40+b),(6,5.6,5),'dark'),ell((-1,s*8,42+b),(5.4,5,3.6),'fur')]+[cap((k,s*10.5,43+b),(k*1.3,s*14,49+b),1.5,.3,'bone') for k in(-3,2)]
    o+=arm((0,-9,37+b),rh,'cultb','dark',3.2,'dark',-1)+arm((0,9,37+b),lh,'cultb','dark',3.2,'dark')
    H=V(2.5,0,51+b)
    o+=[ell(H,(6.4,5.8,6.6),'dark'),cap(H+V(2,0,-1),H+V(9,0,-6),3.6,2.3,'dark'),ell(H+V(9.6,0,-6.4),(1.6,2,1.3),'black'),cap(H+V(6,0,-8),H+V(5,0,-16),2.4,.5,'fur')]
    for s in(1,-1):
        o+=[cap(H+V(-1,s*4.6,1),H+V(0,s*10,-1),1.7,.5,'dark'),ell(H+V(5.4,s*2.8,1.2),1.1,'e_red')]
        o+=[cap(H+V(-1,s*3.2,4.5),H+V(-4,s*7,11),2.4,1.9,'bone'),cap(H+V(-4,s*7,11),H+V(-10,s*10,13),1.9,1.3,'bone'),cap(H+V(-10,s*10,13),H+V(-14,s*10.5,8),1.3,.4,'bone')]
    o+=[cone(H+V(-1,0,6),H+V(-1,0,13+1.5*math.sin(p['t'])),2.2,.2,'e_red'),ell(H+V(-1,0,7),1.4,'lava'),ell((0,0,30+b),(3.4,3.4,3.4),'e_red')]
    d=V(*rw);d/=np.linalg.norm(d);B=basis(d,(0,1,0));t=V(*rh)+d*30
    o+=[cap(V(*rh)-d*14,t,1.3,1.2,'dleather'),cap(t,t+B[0]*16-d*4,2.2,.4,'dsteel'),cap(t+B[0]*2,t+B[0]*14-d*3,.6,.3,'e_red')]
    return o+[ell(V(*lh)+V(2,0,3),1.9*p['glow'],'e_red')]
def vodyanoy(p):
    """водяной: по пояс в воде, борода из тины, рыба в руке"""
    b=p['bob'];rh,rw,lh,_=hands(p,(8,-12,22),(0,0,1),(9,12,20))
    o=[tor((0,0,1.4),13,2,'water'),tor((0,0,1),17,1,'water'),ell((0,0,9+b),(11,12.5,13),'gob'),ell((6,0,8+b),(6,9,9),'tan')]
    o+=arm((0,-11,17+b),rh,'gob','gob',3,'gob',-1)+arm((0,11,17+b),lh,'gob','gob',3,'gob')
    H=V(2,0,26+b);o+=[ell(H,(8,9.4,7),'gob'),cap(H+V(6.4,-5.6,-3),H+V(6.4,5.6,-3),.9,.9,'dark')]
    for s in(1,-1):o+=[ell(H+V(4.6,s*3.6,3.4),(2.2,2.2,2.4),'white'),ell(H+V(6.4,s*3.8,3.4),1,'black'),cap(H+V(0,s*8,0),H+V(-1,s*12,3),1.6,.4,'gob')]
    for k in range(-4,5,2):o+=[cap(H+V(5.6,k,-4),H+V(4.6,k*1.5,-17-abs(k)),1.5,.5,'dgreen')]
    for k in range(-3,4,2):o+=[cap(H+V(-2,k*1.6,6),H+V(-7,k*2.6,-3),1.4,.5,'dgreen')]
    return o+[ell(V(*lh)+V(2,0,2),(4.4,1.6,2),'steel'),cone(V(*lh)+V(-2.6,0,2),V(*lh)+V(-5,0,2),.4,2,'steel')]
def owl(p):
    b=p['bob']*.3;o=[ell((0,0,7+b),(4.4,4.4,6.4),'fur'),ell((2.4,0,6+b),(2.6,3.4,4.4),'tan'),ell((3.4,0,10.4+b),(1.6,3.8,3.4),'tan')]
    for s in(1,-1):o+=[ell((4.2,s*1.7,10.8+b),1.15,'e_yel'),ell((4.9,s*1.7,10.8+b),.55,'black'),cap((.4,s*2.4,12.6+b),(-.2,s*3.2,16+b),.9,.3,'fur'),ell((-.6,s*4,6.6+b),(3,1.4,4.8),'leather'),cap((1.4,s*1.4,1),(2.6,s*1.6,0),.6,.4,'gold')]
    return o+[cone((4.6,0,10+b),(5.8,0,8.8+b),.8,.2,'gold')]
# ================= реквизит
def vsign(cx,cz,k=1.):
    """знак Чёрного Рога на отвесной скале (плоскость y)"""
    def f(x,y,z):
        u,v=(x-cx)/k,(z-cz)/k;r=np.hypot(u,v)
        h=(np.hypot(u+2,v-4)<60)&(np.hypot(u+30,v-18)>60)&(v>-40);h|=(np.abs(v+45)<4)&(np.abs(u-12)<30);h|=(np.abs(v+54)<3)&(np.abs(u-12)<22)
        return (np.abs(r-96)<5)|(np.abs(r-80)<3)|(h&(r<80))
    return f
def logs(): return [cap((-12,-4,3),(12,4,3),2.6,2.4,'charw'),cap((-10,8,3),(10,-6,3),2.4,2.2,'charw')]+[ell((14*math.cos(a),14*math.sin(a),2),(3.4,3,2.6),'stone') for a in np.arange(9)*math.pi*2/9]
def reeds(s,x,y,n,seed):
    rs=np.random.RandomState(seed)
    for k in range(n):
        a,r=rs.uniform(0,6.3),rs.uniform(0,1)*.9;q=V((x+r*math.cos(a))*T,(y+r*math.sin(a))*T,0);h=rs.uniform(14,26)
        s.add([cap(q,q+V(rs.uniform(-3,3),rs.uniform(-3,3),h),.7,.4,'dgreen'),ell(q+V(0,0,h*.8),(1.2,1.2,3),'leather')],(0,0,0),sc=1.,shadow=False)
def ftree(s,x,y,h,r,sd,m='leaf',dead=False):
    o,tips=tree(h,r,sd,6)
    if dead:
        for q in o:q.m=MI['charw']
    s.add(o,(x*T,y*T,0),sd*1.3,sc=.9)
    if not dead:
        for k,t in enumerate(tips):s.stampleaf(rz(sd*1.3)@t*.9+V(x*T,y*T,5),(r*1.7,r*1.7,r*1.3),int(r*r*1.6),m,sd*10+k)
    return tips
# ================= ОГРОМНЫЙ лес у гор (глава 2): 96 x 80 клеток, тропы ко всем подсказкам
NF,MF=96,80
ROAD=[(90,74),(84,67),(77,60),(70,52),(64,43),(60,33),(57,23),(55,14),(54,8.5)]   # дорога от опушки к хижине
HUT=(54,4.2);SEALX=54                       # хижина-маяк и печать на скале за ней
CAMP=(82,54.5)                               # стоянка у костра
SWAMP=(18,58)                                # болото с водяным
RAV=(80,33)                                  # овраг
OWLT=(28,17)                                 # самое высокое дерево, сова
RUINS=(41,41)                                # руины сторожевой башни
GRAVES=(53,69)                               # забытые могилы
START=(90,74.5)                              # опушка: сюда приезжают из города
TOWN=(93.4,77.4)                             # дорога обратно в город
def rav_y(x): return RAV[1]*T+30*np.sin(x*.02)+(x-RAV[0]*T)*.35   # середина оврага (в единицах)
SKX=76.2;SKY=float(rav_y(SKX*T))/T+1.15      # скелет на южном краю оврага
SKP=(SKX-.5,SKY+1.0)                         # где встать, чтобы его осмотреть
PATHS=[ROAD,[(77,60),(80.6,56.4)],[(70,52),(60,56),(48,58),(36,58),(27.5,58)],[(64,43),(70,39.5),SKP],
    [(60,33),(50,29),(40,24),(31,19.5)],[(60,33),(50,38),(43,41)],[(39,42),(36,48),(36,58)],[(77,60),(66,65),(56,68.4)],[START,TOWN]]
CLEAR=[(HUT,6.5),(CAMP,3.6),(SWAMP,9.5),(RAV,7.5),(OWLT,3.6),(RUINS,4.6),(GRAVES,4.2),(START,4.2),(TOWN,3.2)]
def _segd(x,y,a,b):
    ax,ay,bx,by=a[0]*T,a[1]*T,b[0]*T,b[1]*T;dx,dy=bx-ax,by-ay;t=np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy),0,1)
    return np.hypot(x-ax-t*dx,y-ay-t*dy)
def pathd(x,y):
    d=None
    for P in PATHS:
        for a,b in zip(P,P[1:]):
            q=_segd(x,y,a,b);d=q if d is None else np.minimum(d,q)
    return d
def swamp_d(x,y): return np.hypot((x-SWAMP[0]*T)*.8,y-SWAMP[1]*T)+40*(fbm(x*.02,y*.02,71)-.5)
def pine(h,r,sd):
    rs=np.random.RandomState(sd);o=[cap((0,0,-4),(0,0,h),r*.55,r*.18,'bark')]
    for k in range(4):
        z0=max(30,h*(.28+k*.17));o.append(cone((0,0,z0),(0,0,z0+h*.3),r*(2.5-k*.45),1.2,'leafG',2.2,9))
    for k in range(4):
        a=k*1.57+rs.uniform(-.3,.3);d=V(math.cos(a),math.sin(a),0);o.append(cap(V(0,0,r*.8),d*r*2.2+V(0,0,-1),r*.45,r*.14,'bark'))
    return o
def log_(L,r): return [cap((-L/2,0,r),(L/2,0,r),r,r*.9,'bark'),cone((L/2-1,0,r),(L/2+1,0,r),r*.85,r*.85,'plank')]
def forest():
    n,m=NF,MF;s=outdoor(n,m,'grass',hi=230,top=230)
    s.plane('z',.3,lambda x,y,z:(y<-2)|(x<-2),'void');s.plane('z',.06,lambda x,y,z:(fbm(x*.008+5,y*.008,41)>.6),'dirt')
    s.plane('z',.08,lambda x,y,z:(fbm(x*.006+2,y*.006,43)>.62),'moss')
    # тропы: широкая дорога и тропинки к подсказкам
    s.plane('z',.1,lambda x,y,z:pathd(x,y)<22+12*fbm(x*.04,y*.04,7),'dirt')
    s.plane('z',.1,lambda x,y,z:(np.hypot(x-HUT[0]*T,y-(HUT[1]+2.6)*T)<80)|(np.hypot(x-CAMP[0]*T,y-CAMP[1]*T)<70)|(np.hypot(x-RUINS[0]*T,y-RUINS[1]*T)<120+30*fbm(x*.03,y*.03,9)),'dirt')
    # горы: отвесные скалы на дальних краях
    Hy=lambda x:150+40*fbm(x*.01,0*x,61)+30*np.sin(x*.004);Hx=lambda y:140+40*fbm(y*.01,0*y,63)
    s.plane('y',0,lambda x,y,z:(x>-30)&(z>=-14)&(z<Hy(x)),'mstone');s.plane('x',0,lambda x,y,z:(y>-30)&(z>=-14)&(z<Hx(y)),'mstone')
    s.plane('y',-.3,lambda x,y,z:(x>-30)&(np.abs(z-Hy(x)+6)<6)&(fbm(x*.08,z*.08,3)>.42),'moss');s.plane('x',-.3,lambda x,y,z:(y>-30)&(np.abs(z-Hx(y)+6)<6)&(fbm(y*.08,z*.08,4)>.42),'moss')
    for k in range(9):
        s.plane('y',.2,lambda x,y,z,k=k:(x>-30)&(z<Hy(x)-4)&(np.abs(z-20-k*17-5*np.sin(x*.03+k))<1.2)&(fbm(x*.05,z*.1,k+20)>.5),'stone')
        s.plane('x',.2,lambda x,y,z,k=k:(y>-30)&(z<Hx(y)-4)&(np.abs(z-24-k*16-5*np.sin(y*.03+k))<1.2)&(fbm(y*.05,z*.1,k+40)>.5),'stone')
    s.occ.append(([box((n*T/2,-10,80),(n*T/2+60,10,80),'stone')],V(0,0,0)));s.occ.append(([box((-10,m*T/2,80),(10,m*T/2+60,80),'stone')],V(0,0,0)))
    rs=np.random.RandomState(5)
    for i in range(34):   # осыпи у подножия гор
        if i%2:x,y=rs.uniform(2,n-2),rs.uniform(.6,1.2)
        else:x,y=rs.uniform(.6,1.2),rs.uniform(2,m-2)
        if abs(x-SEALX)<4 and y<3:continue
        s.add(rubble(i+30,9,'mstone',26),(x*T,y*T,0),sc=1.)
    # печать на скале за хижиной
    s.plane('y',.6,vsign(SEALX*T,62,.42),'e_red');s.light((SEALX*T,24,60),(255,50,40),170,1.2,False,.12)
    for x in(SEALX-1.8,SEALX+1.8):s.add(rubble(int(x*3),10,'mstone',22),(x*T,.7*T,0),sc=1.)
    # хижина-маяк
    s.add(house(26,32,46,30,'roofB',1),(HUT[0]*T,HUT[1]*T,0),math.pi/2,sc=1.)
    s.add(lantern_post(),((HUT[0]+1.1)*T,(HUT[1]+1.4)*T,0),.2,sc=.8);s.flame(((HUT[0]+1.1)*T+6,(HUT[1]+1.4)*T+4,33),.4);s.light(((HUT[0]+1.1)*T+8,(HUT[1]+1.4)*T+6,36),(255,120,60),190,1.1,False,.1)
    s.add(crate(),((HUT[0]-1.6)*T,(HUT[1]+1.2)*T,0),.3,sc=.7);s.add(barrel(),((HUT[0]-1.3)*T,(HUT[1]+1.6)*T,0),sc=.7)
    # болото
    s.plane('z',.12,lambda x,y,z:swamp_d(x,y)<300,'moss');s.plane('z',.2,lambda x,y,z:swamp_d(x,y)<250,'water')
    for k in range(11):
        a=k*.57+.3;r=6.4 if k%2 else 5.6;reeds(s,SWAMP[0]+r*math.cos(a)*1.2,SWAMP[1]+r*math.sin(a),7,k+3)
    for k in range(4):reeds(s,SWAMP[0]+(-4+k*2.6),SWAMP[1]+(1.6 if k%2 else -2.2),5,k+20)
    for i,(x,y) in enumerate(((9.6,52),(26,63.6),(12,65.4),(22.4,50.6),(8.4,60))):ftree(s,x,y,70+i*6,8,i+40,dead=True)
    s.add([ell((0,0,2),(9,6,3),'mstone')],((SWAMP[0]-1)*T,(SWAMP[1]+1.2)*T,0),.3,sc=1.)
    # овраг
    rv=lambda x,y:np.abs(y-rav_y(x));inx=lambda x,w:np.abs(x-RAV[0]*T)<w*T
    s.plane('z',.14,lambda x,y,z:(rv(x,y)<38+10*fbm(x*.05,y*.05,5))&inx(x,7.4),'mstone');s.plane('z',.2,lambda x,y,z:(rv(x,y)<22+6*fbm(x*.07,y*.07,6))&inx(x,7.0),'void')
    for k in range(21):
        X=(RAV[0]-7+k*.7)*T;Y=float(rav_y(X));s.occ.append(([box((0,0,10),(20,18,10),'stone')],V(X,Y,0)))
        if k%2:s.add(rubble(k+60,6,'mstone',10),(X,Y+(30 if k%4==1 else -30),0),sc=1.)
    sx,sy=SKX*T,SKY*T;s.add(skel_sit(),(sx,sy,0),-.9,sc=1.);s.add(bones(5,6),(sx+18,sy+10,0),sc=1.);s.add([ell((0,0,2),(2.6,1.6,4),'e_pur')],(sx+10,sy+12,0),sc=1.);s.light((sx+10,sy+12,8),(170,80,255),60,.9,False,.12)
    # самое высокое дерево и сова
    tips=ftree(s,OWLT[0],OWLT[1],175,15,77,'leafA');top=max(tips,key=lambda t:t[2]);P=rz(77*1.3)@top*.9+V(OWLT[0]*T,OWLT[1]*T,5)
    s.add(owl(pose()),(P[0]+6,P[1]+6,P[2]+20),.8,sc=1.2);s.light((P[0]+14,P[1]+12,P[2]+30),(255,220,120),40,.9,False,.1)
    # стоянка у костра
    cx,cy=CAMP[0]*T,CAMP[1]*T;s.add(logs(),(cx,cy,0),sc=1.);s.flame((cx,cy,4),1.1);s.light((cx,cy,24),(255,130,50),210,1.2,False,.16)
    for a,d in((.6,30),(2.4,32),(4.3,30)):s.add([cap((-12,0,4),(12,0,4),3.4,3.4,'wood')],(cx+d*math.cos(a),cy+d*math.sin(a),0),a+1.6,sc=1.)
    s.add(crate(),(cx+1.6*T,cy-.8*T,0),.5,sc=.7)
    # руины сторожевой башни
    X,Y=RUINS[0]*T,RUINS[1]*T
    for i,(dx,dy,a,L) in enumerate(((-90,-60,0,150),(-30,-120,math.pi/2,120),(70,-40,0,90),(10,80,math.pi/2,70))):s.add(wallseg(L,70+i*12,8,'stone',i+3),(X+dx,Y+dy,0),a,sc=1.)
    for i,(dx,dy) in enumerate(((-60,40),(60,60),(80,-100))):s.add(pillar(90,'stone',True),(X+dx,Y+dy,0),i,sc=1.)
    for i in range(5):s.add(rubble(i+90,9,'stone',24),(X+rs.uniform(-110,110),Y+rs.uniform(-110,110),0),sc=1.)
    # забытые могилы
    X,Y=GRAVES[0]*T,GRAVES[1]*T
    for i,(dx,dy) in enumerate(((-50,-40),(-10,-55),(30,-45),(-45,10),(40,0))):s.add(grave(i%2),(X+dx,Y+dy,0),.0,sc=1.)
    s.add(dead_knight(),(X+5,Y+45,0),2.6,sc=.66)
    # лес: сотни деревьев, тропы и поляны свободны
    rs=np.random.RandomState(11);trees=[];st=2.55
    for gx in np.arange(2.2,n-.5,st):
        for gy in np.arange(2.2,m-.5,st):
            x,y=gx+rs.uniform(-.9,.9),gy+rs.uniform(-.9,.9)
            if pathd(np.float32(x*T),np.float32(y*T))<2.0*T:continue
            if any(math.hypot(x-c[0],y-c[1])<r for c,r in CLEAR):continue
            if x>n-1 or y>m-1:continue
            trees.append((x,y,rs.randint(1000)))
    print('trees',len(trees),flush=True)
    for x,y,sd in trees:
        k=sd%7
        if k<2:s.add(pine(int(70+sd%50),8+sd%4,sd),(x*T,y*T,0),sd*.7,sc=.9)
        elif k==6 and sd%3==0:ftree(s,x,y,60+sd%30,7,sd,dead=True)
        else:ftree(s,x,y,70+sd%60,8+sd%4,sd,('leaf','leafA','leafG')[sd%3])
    # кусты, грибы, камни, поваленные стволы
    for i in range(260):
        x,y=rs.uniform(3,n-1),rs.uniform(3,m-1)
        if pathd(np.float32(x*T),np.float32(y*T))<1.4*T or any(math.hypot(x-c[0],y-c[1])<r*.8 for c,r in CLEAR):continue
        q=i%6
        if q<3:s.stampleaf((x*T,y*T,8),(14,14,10),220,'leafG' if i%2 else 'leaf',300+i)
        elif q==3:s.add(mush(i),(x*T,y*T,0),sc=1.)
        elif q==4:s.add(rubble(i,6,'mstone',14),(x*T,y*T,0),sc=1.)
        else:s.add(log_(60+i%40,5+i%3),(x*T,y*T,0),rs.uniform(0,3),sc=1.)
    s.tufts(36000,lambda x,y:True,'grass',7,5)
    for _ in range(900):s.spark((rs.uniform(1,n-1)*T,rs.uniform(2,m-1)*T,rs.uniform(10,60)),(190,255,140))
    s.outdoor=(.14,.16,.2);s.bake((64,74,104),(.3,-.6,.8),(90,90,120));return s,dict(bloom=.35,vig=0)
def save_n(a):
    """как lore2.save, но кадров меньше: огромный лес в 4 кадра, чтобы влезть в 16384 по высоте"""
    name,fn,arg,D=a;NFR=4 if name=='forest' else 6;s,k=fn(*arg);fr=[s.render(i*6//NFR,**k) for i in range(NFR)];q,pal=quant(fr[0],150);w,h=s.w,s.h;strip=Image.new('RGB',(w,h*NFR))
    for i,f in enumerate(fr):strip.paste(quant(f,0,pal)[0].convert('RGB'),(0,i*h))
    del fr
    strip.quantize(256,kmeans=0,dither=0).convert('RGB').save(os.path.join(D,name+'.png'),optimize=True)
    dep=np.where(s.D<-9e4,-400,s.D);d16=np.clip((dep+400)/2400*65535,0,65535).astype(np.uint16);im=np.zeros((h,w,3),np.uint8);im[...,0]=d16>>8;im[...,1]=d16&255;Image.fromarray(im).save(os.path.join(D,name+'_depth.png'))
    WX,WY=s.rn*T,s.rm*T;r=3.;nx,ny=int(WX/r),int(WY/r);occ=s.vg[40:40+nx,40:40+ny,3:9].any(2);occ[:2]=occ[-2:]=True;occ[:,:2]=occ[:,-2:]=True;o2=occ.copy()
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):o2|=np.roll(occ,(dx,dy),(0,1))
    Image.fromarray(((~o2)*255).astype(np.uint8).T).save(os.path.join(D,name+'_walk.png'))
    gx,gy=np.meshgrid((np.arange(int(WX/12))+.5)*12,(np.arange(int(WY/12))+.5)*12);P=np.stack([gx.ravel(),gy.ravel(),np.full(gx.size,14)],-1).astype(F32);N=np.zeros_like(P);L=np.zeros((len(P),3),F32)+V(*s.ambc)/255*.85
    for Lp,col,rad,kk,sh,f in s.lights:
        d=Lp-P;rr=ln(d);att=np.clip(1-rr/rad,0,1)**1.5*kk*.85;L+=(att*(s.vis(P,N,Lp,rad,20) if sh else 1))[:,None]*col
    if getattr(s,'outdoor',None) is not None:L+=V(*s.outdoor)
    L=np.clip(.32+1.0*(1-np.exp(-1.5*L)),0,1);Image.fromarray((L.reshape(gx.shape+(3,))*255).astype(np.uint8)).save(os.path.join(D,name+'_light.png'))
    if name=='forest':   # поверхности для шагов: 1 трава, 3 вода болота
        X,Y=np.meshgrid((np.arange(nx)+.5)*3,(np.arange(ny)+.5)*3);Image.fromarray(np.where(swamp_d(X.astype(F32),Y.astype(F32))<244,3,1).astype(np.uint8)).save(os.path.join(D,name+'_surf.png'))
    print(name,flush=True)
    return name,dict(w=w,h=h,ox=s.ox,oy=s.oy,wx=float(WX),wy=float(WY),frames=NFR,fires=[[float(c) for c in P_] for P_,_,_ in s.fl])
def grate(s,x,y,w=22,red=True):
    s.plane('z',.3,lambda a,b,z:(np.abs(a-x*T)<w)&(np.abs(b-y*T)<w),'void')
    s.plane('z',.4,lambda a,b,z:(np.abs(a-x*T)<w)&(np.abs(b-y*T)<w)&(((a-x*T)%8<2.2)|(np.abs(np.abs(a-x*T)-w)<2.4)|(np.abs(np.abs(b-y*T)-w)<2.4)),'dsteel')
    if red:s.plane('z',.35,lambda a,b,z:(np.abs(a-x*T)<w-3)&(np.abs(b-y*T)<w-3)&((a-x*T)%8>=2.2)&(fbm(a*.2,b*.2,int(x))>.45),'e_red');s.light((x*T,y*T,6),(255,80,40),90,1.,False,.15)
from lair_props import *
BARRACKS_Y=5.9   # дверь казармы на стене x=0 комнаты lair_gate (main.gd: BARRACKS)
def door_bands(s,ax,c,zs=(10,26),w=16):
    for z in zs:
        if ax=='x':s.plane('x',1.1,lambda x,y,zz,z=z:(np.abs(y-c)<w)&(np.abs(zz-z)<2),'dsteel')
        else:s.plane('y',1.1,lambda x,y,zz,z=z:(np.abs(x-c)<w)&(np.abs(zz-z)<2),'dsteel')
def carpet(s,x,y,L,W=20,a=0.):s.add(lore._Lay([box((0,0,.4),(L,W,.5),'dred',.3)]),(x,y,0),a,sc=1.,ol=False)
# ---------------- второй проход декора: больше вещей в каждой комнате логова (реквизит в lair_props.py)
def _wall(s,o,ax,c,z,a=0.):   # вещь на стене: ax='x' - стена x=0 (c - y), 'y' - стена y=0 (c - x)
    s.add(o,(2,c*T,z) if ax=='x' else (c*T,2,z),0. if ax=='x' else math.pi/2,sc=1.)
def _fl(s,o,x,y,a=0.,sh=True): s.add(o,(x*T,y*T,0),a,sc=1.,shadow=sh)
def _candles_lit(s,x,y,c=(255,170,80),r=70): _fl(s,candelabra(),x,y);s.light((x*T,y*T,50),c,r,.8,False,.1)
def deco_gate(s):
    _wall(s,robe_pegs(),'x',1.0,0);_wall(s,goat_trophy(),'y',4.9,70);sigil_paint(s,'x',4.75*T,62,13)
    cobweb(s,(0,0),94);_candles_lit(s,4.0,6.55)
    _fl(s,firewood(),11.2,1.3,.2);_fl(s,bucket(),11.5,2.4);_fl(s,hay(),9.9,6.45,.4)
    _fl(s,plate_pile(),6.5,6.5,.7);_fl(s,skull_pile(5,3),11.4,5.2);_fl(s,rat(),7.2,6.6,2.4,False);_fl(s,rat(),2.3,4.9,.6,False)
    _fl(s,barrel(),6.9,0.8);_fl(s,barrel(),7.35,1.25);_fl(s,sacks(),2.4,1.1);_fl(s,table_clutter(),3.0,1.7,.3);sigil_rug(s,6.6*T,3.5*T,30)
    _fl(s,spear_barrel(),10.6,1.0);_fl(s,bucket(),9.3,6.6);_fl(s,skull(),4.6,6.6,.8)
def deco_dining(s):
    _wall(s,robe_pegs(),'x',8.2,0);_wall(s,goat_trophy(),'y',8.55,68);sigil_paint(s,'y',5.1*T,70,11);s.add(banner('bannerR'),(2,5.55*T,40),sc=.9)
    cobweb(s,(0,0),94);_fl(s,firewood(),1.1,2.3);_fl(s,bucket(),2.3,1.6);_fl(s,plate_pile(),2.5,2.4,.4);_fl(s,plate_pile(),10.6,8.3,1.9)
    _candles_lit(s,12.4,2.2);_candles_lit(s,12.4,6.6);_fl(s,rat(),9.6,8.4,.3,False);_fl(s,rat(),4.0,8.5,3.0,False);_fl(s,hay(),7.4,8.4,.2)
    big_rug(s,6.4*T,4.65*T,4.6*T,3.1*T,1.25*T);_fl(s,barrel(),12.4,5.5);_fl(s,crate(),11.4,8.5,.5);_fl(s,bucket(),3.0,8.5)
def deco_armory(s):
    _fl(s,dummy(),1.5,6.6,.3);_fl(s,anvil(),10.1,5.4,.4);_fl(s,grindstone(),10.2,4.4,1.2);_fl(s,spear_barrel(),1.0,2.6);_fl(s,spear_barrel(),1.0,8.3)
    sigil_paint(s,'y',6.1*T,82,12);_wall(s,goat_trophy(),'x',3.0,70);cobweb(s,(0,0),102)
    _fl(s,bookstack(4,2),8.4,5.4,.3);_candles_lit(s,2.6,1.4);_candles_lit(s,8.2,1.3);_fl(s,rat(),6.6,8.5,1.0,False)
def deco_hall(s):
    for k in range(4):
        a=math.pi/4+k*math.pi/2;_candles_lit(s,7.4+3.0*math.cos(a),6.2+3.0*math.sin(a),(255,90,50),80)
    _fl(s,skull_pile(8,1),12.8,8.0);_fl(s,skull_pile(6,2),1.2,4.4);_wall(s,chains_w(3),'x',1.2,0);_wall(s,goat_trophy(),'x',7.4,80)
    sigil_paint(s,'y',11.0*T,64,14);cobweb(s,(0,0),110);_fl(s,bookstack(5,4),5.9,2.9,.5);_fl(s,rat(),9.0,10.8,.8,False);_fl(s,shrine(),13.4,4.4,math.pi)
def deco_lab(s):
    _wall(s,chains_w(4),'x',10.0,0);_fl(s,shrine(),0.3,3.2);_fl(s,skull_pile(7,5),10.4,11.2);_fl(s,bucket(),4.0,9.3);_fl(s,bucket(),8.4,11.2)
    sigil_paint(s,'y',12.2*T,70,12);cobweb(s,(0,0),94);_candles_lit(s,11.0,3.4,(200,120,255));_fl(s,table_clutter(),9.6,2.2,.2)
    _fl(s,rat(),6.6,11.2,1.4,False);_fl(s,rat(),2.6,7.2,4.0,False);_fl(s,hay(),12.0,11.4,0)
    _candles_lit(s,4.2,1.6,(200,120,255));_candles_lit(s,6.6,1.6,(200,120,255));_fl(s,barrel(),11.8,3.0);_fl(s,barrel(),12.3,3.6);_fl(s,crate(),12.2,2.2,.3)
    _fl(s,table_clutter(),2.6,10.8,.4);_fl(s,bookstack(4,9),8.8,1.4);_fl(s,cage(),11.0,11.4);_fl(s,bones(31,5),9.8,9.6,0,False);_fl(s,sacks(),0.9,11.0)
def deco_altar(s):
    for x,y in((2.6,1.6),(12.8,1.4),(2.6,12.6),(12.8,12.4)):_fl(s,skull_pile(9,int(x*y)),x,y)
    for k in range(5):
        a=k*2*math.pi/5+math.pi/5;_candles_lit(s,7.6+5.4*math.cos(a),7.4+5.4*math.sin(a),(255,70,40),90)
    for y in(5.0,9.0):_wall(s,chains_w(3),'x',y,0)
    _wall(s,goat_trophy(),'y',10.3,82);sigil_paint(s,'y',4.5*T,96,14);cobweb(s,(0,0),122);_fl(s,shrine(),13.4,7.4,math.pi)
    _fl(s,statue(),6.4,1.3,math.pi/2);blood(s,4.2,7.6,14,11);blood(s,11.0,7.2,14,12);blood(s,7.6,10.4,18,9);blood(s,5.0,4.6,12,10)
    for x,y in((12.6,4.0),(12.6,10.8),(4.0,13.0)):_fl(s,cage(),x,y)
    for i,(x,y) in enumerate(((9.4,12.0),(3.4,5.6),(12.0,7.4))):_fl(s,bones(i+21,6),x,y,0,False)
    _fl(s,candles(9,77),2.8,5.4);_fl(s,candles(9,78),2.8,8.6);_wall(s,robe_pegs(),'y',5.0,0)
def lair_gate():
    """КАРАУЛЬНАЯ: первая комната за печатью. Стол стражи с костями и кружками, табуреты, гонг тревоги, лежанка часового,
    доска с ключами, сундук, стойка с оружием, заперта дверь казармы, постеры и плакат культа"""
    s=mk(12,7,96,'floor','brick');archx(s,3.5*T,24,40,'void');s.light((30,3.5*T,40),(140,160,255),140,.7,False)
    archy(s,9.4*T,18,34,'plank');door_bands(s,'y',9.4*T,(14,30),17)
    s.plane('y',.6,lambda x,y,z:(np.abs(x-5.6*T)<18)&(np.abs(z-60)<12),'void');s.plane('y',.9,lambda x,y,z:(np.abs(x-5.6*T)<18)&(np.abs(z-60)<12)&(((x-5.6*T)%7<2)|(np.abs(np.abs(x-5.6*T)-18)<2)|(np.abs(np.abs(z-60)-12)<2)),'dsteel')
    tx(s,1.4);tx(s,4.2);ty(s,3.0);ty(s,7.6)
    s.add(banner('bannerR'),(2,2.2*T,40),sc=.9)
    # дверь казармы (заперта): доски, железные полосы, висячий замок, табличка
    archx(s,BARRACKS_Y*T,17,34,'plank');door_bands(s,'x',BARRACKS_Y*T)
    s.add([box((0,0,0),(1.6,3,3.4),'dsteel',.4),tor((0,0,4),2.4,.6,'dsteel',(1,0,0))],(2.4,BARRACKS_Y*T-10,19),sc=1.)
    s.add([box((0,0,0),(1,9,4),'plank',.3)],(1.6,BARRACKS_Y*T,44),sc=1.)
    s.add(weapon_rack(),(1.4*T,6,0),math.pi/2,sc=1.)
    # стол стражи: кости, кружки, огарок; табуреты вокруг
    s.add(table(),(5.2*T,5.6*T,0),.3);s.add(xf(meal(21,12),None,(0,0,0)),(5.2*T,5.6*T,0),.3,sc=1.)
    s.add([box((0,0,1),(1.8,1.8,1.8),'white',.6),box((4,2,1),(1.8,1.8,1.8),'white',.6,rz(.5))],(5.2*T-6,5.6*T+2,18.6),sc=1.)
    for dx,dy in((-.6,-.45),(.6,-.45),(-.55,.55),(.65,.5)):s.add(stool(),((5.2+dx)*T,(5.6+dy)*T,0),sc=1.)
    s.light((5.2*T,5.6*T,30),(255,170,80),120,.8,False,.1)
    s.add(gong(),(11.1*T,3.6*T,0),0.,sc=1.)
    s.add(cot(),(8.7*T,6.2*T,0),math.pi/2,sc=1.)
    s.add(keyboard_w(),(8.3*T,0,42),math.pi/2,sc=1.)
    s.add(chest(),(3.1*T,6.3*T,0),.1,sc=1.)
    poster(s,'y',2.6*T,58,1);poster(s,'y',6.75*T,58,2,'seal',w=26,h=17)
    stuff(s,11,1.0);s.add(cage(),(10.8*T,6.3*T,0));s.add(bones(3,6),(10.2*T,6.0*T,0));blood(s,10.0,5.4,16,4)
    for x,y in((3.4,.6),(8,.6)):s.add(pillar(110),(x*T,y*T,0))
    carpet(s,(9.4*T+20)/2,3.5*T,(9.4*T+20)/2);carpet(s,9.4*T,(3.5*T-20)/2,(3.5*T-20)/2,a=math.pi/2)
    deco_gate(s)
    s.tufts(80,lambda x,y:x<30,'moss',3,3);s.bake((60,62,96));return s,dict(bloom=.45,vig=0)
def lair_dining():
    """СТОЛОВАЯ: два длинных стола со скамьями и объедками, очаг с котлом, раздаточная стойка, полки-кладовые,
    окорока на перекладине, бочки и мешки, постеры и плакаты"""
    s=mk(13,9,96,'wfloor','brick');archx(s,4.5*T,22,40,'void');s.light((30,4.5*T,40),(140,160,255),120,.6,False)
    archy(s,11*T,18,34,'plank');door_bands(s,'y',11*T,(14,30),17)
    tx(s,1.4);tx(s,8.2);ty(s,4.6);ty(s,8.6)
    TX,TL=6.4,118
    for k,TY in enumerate((3.0,6.3)):
        s.add(long_table(TL),(TX*T,TY*T,0),0.,sc=1.);s.add(meal(3+k*7,TL),(TX*T,TY*T,0),0.,sc=1.)
        s.add(long_bench(TL-8),(TX*T,(TY-.66)*T,0),0.,sc=1.);s.add(long_bench(TL-8,k==1),(TX*T,(TY+.72)*T,0),0.,sc=1.)
        s.light((TX*T,TY*T,32),(255,170,80),170,.85,False,.1)
    s.add(hearth(),(1.0*T,1.0*T,0),sc=1.);s.flame((1.0*T,1.0*T,10),.9);s.light((1.0*T+14,1.0*T+14,24),(255,120,50),170,1.0,True,.14)
    s.add(counter(42),(3.6*T,.5*T,0),math.pi/2,sc=1.);s.add(xf(meal(15,34),None,(0,0,14.6)),(3.6*T,.5*T,0),0.,sc=1.);s.add(ham(),(3.0*T,.5*T,33.2),.3,sc=1.)
    for x in(6.2,7.6):s.add(pantry(),(x*T,6,0),math.pi/2,sc=1.)
    s.add(ham_rack(),(0,6.6*T,0),0.,sc=1.)
    s.add(sacks(),(2.0*T,8.2*T,0),sc=1.);s.add(barrel(),(1.0*T,7.8*T,0),sc=1.);s.add(barrel(),(1.0*T,8.4*T,0),sc=1.)
    for y in(3.0,3.8):s.add(barrel(),(12.3*T,y*T,0),sc=1.)
    s.add(crate(),(12.3*T,4.7*T,0),.3,sc=1.);s.add(sacks(),(12.2*T,7.6*T,0),sc=1.)
    poster(s,'x',2.6*T,58,11);poster(s,'y',9.6*T,58,12,'seal',w=26,h=17);poster(s,'y',12.2*T,58,13)
    blood(s,9.6,4.7,10,8);s.add(bones(12,5),(10.4*T,7.8*T,0),shadow=False)
    carpet(s,1.6*T,4.5*T,T*1.3)
    deco_dining(s)
    s.tufts(60,lambda x,y:x>12*T,'moss',3,3);s.bake((66,58,92));return s,dict(bloom=.45,vig=0)
def lair_armory():
    """ОРУЖЕЙНАЯ: стойки с оружием, щиты на стене, доспехи на манекенах; посередине постаменты с артефактами культа:
    хрустальный череп, рогатый шлем, чёрный кинжал, светящаяся сфера, гримуар на цепях. Сундуки, один с золотом"""
    s=mk(11,9,104,'floor','brick');archx(s,4.5*T,22,40,'void');s.light((30,4.5*T,40),(140,160,255),120,.6,False)
    archy(s,9.2*T,18,34,'void')
    tx(s,3.2);tx(s,5.9);ty(s,2.8);ty(s,6.2)
    for y in(1.6,7.2):s.add(weapon_rack(),(6,y*T,0),0.,sc=1.)
    for x in(1.2,2.1,3.6,4.5):s.add(shield_w(int(x*10)),(x*T,0,46),math.pi/2,sc=1.)
    s.add(armor_stand(),(5.4*T,.9*T,0),math.pi/2,sc=1.);s.add(armor_stand(True),(6.8*T,.9*T,0),math.pi/2,sc=1.)
    for (x,y),art,c in(((3.6,3.2),art_skull,(190,110,255)),((3.6,5.8),art_dagger,(255,70,50)),((5.6,4.5),art_orb,(90,160,255)),((7.6,3.2),art_helm,(255,170,80)),((7.6,5.8),art_tome,(255,70,50))):
        s.add(pedestal(),(x*T,y*T,0),.0,sc=1.);s.add(art(),(x*T,y*T,28.6),.6,sc=1.);s.light((x*T,y*T,46),c,110,.9,False,.08)
    s.add(cage(),(5.6*T,4.5*T,0))   # сфера под решётчатым колпаком
    s.add(chest(True),(9.8*T,7.4*T,0),-.3,sc=1.);s.add(chest(),(8.8*T,8.2*T,0),.2,sc=1.);s.light((9.8*T,7.4*T,24),(255,210,120),90,.7,False,.06)
    s.add(crate(),(10.2*T,2.6*T,0),.2,sc=1.);s.add(crate(),(10.3*T,3.4*T,0),.9,sc=1.)
    poster(s,'y',7.9*T,60,21,'seal',w=26,h=17);poster(s,'x',8.3*T,60,22)
    carpet(s,1.2*T,4.5*T,T*1.0);big_rug(s,5.7*T,4.5*T,3.5*T,2.75*T,1.45*T)
    deco_armory(s)
    s.tufts(60,lambda x,y:y>8*T,'moss',3,3);s.bake((62,60,94));return s,dict(bloom=.5,vig=0)
def lair_hall():
    s=mk(14,12,112,'floor','brick');archx(s,6*T,26,46,'void');archy(s,11*T,18,34,'void')
    sigil_floor(s,7.4*T,6.2*T,100);s.light((7.4*T,6.2*T,30),(255,90,40),260,1.1,False,.12)   # знак культа - только печать со скалы
    for y in(2.4,9.6):winx(s,y*T,10,44,100,'glassP');s.light((30,y*T,66),(200,80,140),150,.6,False)
    for x in(3,6.5):winy(s,x*T,10,44,100,'glassP');s.light((x*T,30,66),(200,80,140),150,.6,False)
    for x in(3.2,11.6):
        for y in(3.0,9.4):s.add(pillar(130),(x*T,y*T,0))
    for x,y in((5,3.6),(9.8,3.6),(5,8.8),(9.8,8.8),(1.6,1.6),(12.4,10.8)):br(s,x,y)
    for y in(4,8.4):s.add(banner('bannerR'),(2,y*T,44),sc=.9)
    for x in(8.6,13):s.add(banner('bannerR'),(x*T,2,44),np.pi/2,sc=.9)
    for x,y in((12.6,1.4),(12.6,2.6),(1.2,10.8)):s.add(cage(),(x*T,y*T,0))
    s.add(sarco(),(7.4*T,1.2*T,0),np.pi/2);s.add(candles(6,3),(6.2*T,1.6*T,0));s.add(candles(5,6),(8.6*T,1.6*T,0));s.light((7.4*T,1.6*T,14),(255,170,80),80,.8,False,.1)
    for i,(x,y) in enumerate(((4.4,10.6),(10.6,6.2),(2.4,6.6))):s.add(bones(i+4,6),(x*T,y*T,0),shadow=False)
    stuff(s,13.2,6.8);stuff(s,.7,1.0,2);blood(s,7.4,6.2,26,7)
    # каменный Бафомет у стены между окнами, перед ним черепа, свечи и кафедра; скамьи для молящихся
    s.add(statue(),(4.8*T,1.3*T,0),math.pi/2,sc=1.);s.light((4.8*T,1.3*T+30,70),(255,80,50),140,.8,False,.1)
    for k,(dx,dy) in enumerate(((-1,.5),(1,.5),(-.6,1.1),(.6,1.1))):s.add(skull(),((4.8+dx)*T,(1.3+dy)*T,0),.3*k,sc=1.);s.add(candles(3,k+40),((4.8+dx*1.3)*T,(1.6+dy*.6)*T,0))
    s.add(lectern(),(4.8*T,2.9*T,0),-math.pi/2,sc=1.)
    for x in(10.4,11.4):s.add(long_bench(40),(x*T,6.2*T,0),math.pi/2,sc=1.)
    poster(s,'y',9.75*T,56,3);poster(s,'y',12.2*T,56,4);poster(s,'x',6.2*T,92,5,'seal',w=24,h=15);poster(s,'x',11.0*T,62,9,'seal',w=24,h=15)
    deco_hall(s)
    s.tufts(100,lambda x,y:x>13*T or y>11*T,'moss',3,3);s.bake((70,58,96));return s,dict(bloom=.5,vig=0)
def lair_lab():
    s=mk(13,12,96,'wfloor','brick');archx(s,5*T,18,34);archy(s,10.6*T,18,34,'void')
    for x in(3,5.4,7.8):
        for y in(3.2,8.4):s.add(optable(),(x*T,y*T,0),np.pi/2)
    s.add(machine(),(1.5*T,1.3*T,0),.3,sc=1.1);s.light((1.5*T+14,1.3*T+14,60),(180,90,255),260,1.2,True,.06)
    for x,y,c in((1.0,8.0,(90,255,120)),(7.4,.9,(255,80,60)),(11.9,5.8,(180,90,255))):s.add(flasks(),(x*T,y*T,0),np.pi/2 if x<7 else 0);s.light((x*T,y*T,28),c,120,.9,False,.06)
    for x in(4.4,6.0):s.add(shelf(24),(x*T,6,0),np.pi/2)
    for i,(x,y,a) in enumerate(((4.2,4.4,.4),(2.6,9.6,-.6),(6.6,9.8,1.4))):body(s,doctor,x,y,a,i+14)
    for y in(7.2,8.4,9.6,10.8):s.add(cage(),(12.2*T,y*T,0))
    s.add(paper(),(5.8*T,5.2*T,0));s.add(cauldron(),(9.4*T,6.4*T,0));s.light((9.4*T,6.4*T,24),(255,90,60),110,.9,False,.08);stuff(s,.6,11.0);puddle(s,8.8,10.8,36,5);blood(s,5.4,6,22,3)
    tx(s,3.0);tx(s,9.8);ty(s,3.2);ty(s,8.4);br(s,12.2,1.2)
    poster(s,'y',2.2*T,52,6);poster(s,'y',9.4*T,52,7);poster(s,'x',6.6*T,52,8,'seal',w=24,h=15)
    s.add(shelf(22),(6,7.6*T,0),0.,sc=1.);s.add(skull(),(6,7.6*T,50),0.,sc=1.);s.add(skull(),(6,7.6*T-12,50),.4,sc=1.)
    s.add(lectern(),(2.2*T,5.4*T,0),.6,sc=1.);s.add(sacks(),(11.6*T,1.4*T,0),sc=1.)
    deco_lab(s)
    s.bake((74,60,100));return s,dict(bloom=.45,vig=0)
VENT_N,VENT_M,VENT_H=26,.8,22   # узкий короб: ползком, гуськом
VENT_G=(3.5,7.0,10.5,14.0,17.5,21.0)   # решётки-остановки (как VENT_G в main.gd)
def vent(party=()):
    n,m,H=VENT_N,VENT_M,VENT_H;s=Scene(int((n+m)*32+64),int(H+(n+m)*16+54),int(m*32+32),H+8);room(s,n,m,H,'dsteel','dsteel');s.rn,s.rm=n,m;s.vhi=(n*T+40,m*T+40,150);W=m*T
    IN=lambda x,y:(x>0)&(x<n*T)&(y>0)&(y<W)
    for k in np.arange(.75,n,1.5):   # шпангоуты: пол, задняя стенка, потолок
        X=k*T
        s.plane('y',.4,lambda x,y,z,X=X:(np.abs(x-X)<2.2)&(z>=0)&(z<H),'rust');s.plane('z',.25,lambda x,y,z,X=X:(np.abs(x-X)<2.2)&IN(x,y),'rust')
        s.plane('z',H+.4,lambda x,y,z,X=X:(np.abs(x-X)<2.2)&(y>-16)&(y<W*.28),'rust')
    s.plane('z',H,lambda x,y,z:(x>-16)&(x<n*T)&(y>-16)&(y<W*.28),'dsteel');s.plane('z',H+.3,lambda x,y,z:(x>0)&(x<n*T)&(np.abs(y-W*.28)<1.6),'rust')
    s.plane('y',W,lambda x,y,z:(x>0)&(x<n*T)&(z<0)&(z>-14),'dsteel');s.plane('z',.5,lambda x,y,z:(x>0)&(x<n*T)&(np.abs(y-W+2.5)<2.5),'rust')
    for k in np.arange(.75,n,.375):s.plane('y',.6,lambda x,y,z,X=k*T:(np.hypot(x-X,z-H*.5)<1.3),'steel')
    for x in VENT_G:grate(s,x,m/2,w=W*.32)
    s.plane('x',.5,lambda x,y,z:(np.abs(y-W/2)<W*.36)&(z<H*.8),'void');s.light((24,W/2,18),(120,140,200),70,.5,False)
    s.plane('x',n*T-.5,lambda x,y,z:(np.abs(y-W/2)<W*.36)&(z<H*.8),'void')
    s.plane('z',.2,lambda x,y,z:(fbm(x*.02,y*.05,9)>.62)&IN(x,y),'slime')
    s.plane('z',.18,lambda x,y,z:(fbm(x*.09,y*.09,4)>.74)&IN(x,y),'rust')   # ржавые подтёки вместо костей: в узком коробе предметы перегородили бы проход
    for x in(n*.08,n*.3,n*.52,n*.74,n*.96):s.light((x*T,W*.5,H-4),(150,170,230),130,.7,False)
    for x,key,fr in party:s.add(crawler(key,fr),(x*T,W/2,0),0.,sc=CS)
    s.bake((62,66,96));return s,dict(bloom=.5,vig=0)
# ---- ползущий герой: модель из игры кладётся на живот, руки поочерёдно тянутся вперёд
CRAWL_PITCH=1.32;_CM=ry(CRAWL_PITCH);_CT=V(-20,0,4.2)
def _to_model(w,bob=0.): return tuple(_CM.T@(V(*w)-_CT)-V(0,0,bob))
def crawler(key,i,n=6):
    from chars import pose
    a=i*2*math.pi/n;b=abs(math.sin(a))*.6
    p=pose(bob=b,t=a,ph=None,rh=_to_model((18+10*math.sin(a),-9,2.2+1.5*max(0,math.cos(a))),b),lh=_to_model((18-10*math.sin(a),9,2.2+1.5*max(0,-math.cos(a))),b),
        rw=tuple(_CM.T@V(-.9,-.35,.12)),lw=tuple(_CM.T@V(-.9,.35,.12)))   # оружие тащится вдоль тела
    return xf(lore2.SM[key][0](p),_CM,_CT+V(0,math.sin(a)*.8,0))
CRAWLERS=['fighter','paladin','barbarian','rogue','mage','cleric','ranger','necro']
def crawl_sheet(a):
    """лист crawl_<герой>.png: 6 кадров x 4 направления (SE SW NW NE), клетка 72, ноги в (36,58) как у обычных листов"""
    key,D=a;n,cell=6,72;im=Image.new('RGBA',(cell*n,cell*4))
    for j,d in enumerate(('SE','SW','NW','NE')):
        for i in range(n):im.paste(Image.fromarray(sprite(crawler(key,i,n),cell,cell,36,58,CS,3,YAW[d],tilt=.1 if d[0]=='N' else -.16)),(i*cell,j*cell))
    if D:im.save(os.path.join(D,'crawl_'+key+'.png'))
    return key,im
def altar():
    s=mk(14,14,124,'floor','brick');archy(s,10.5*T,22,40,'void')
    sigil_floor(s,7.6*T,7.4*T,140);s.light((7.6*T,7.4*T,40),(255,50,30),340,1.3,False,.14)
    s.add(throne(),(1.4*T,7*T,0),0,sc=1.2);s.add(lore._Lay([box((0,0,.4),(40,26,.5),'dred',.3)]),(1.6*T,7*T,0),sc=1.,ol=False)
    for s_ in(1,-1):
        for k in range(4):s.add([box((0,0,4+k*4),(30-k*6,30-k*6,4),'stone',.6)],(1.4*T,(7+s_*4.6)*T,0),sc=1.)
        s.add(brazier(),(1.4*T,(7+s_*4.6)*T,16),sc=1.2);s.flame((1.4*T,(7+s_*4.6)*T,44),1.6);s.light((1.4*T,(7+s_*4.6)*T,60),(255,90,40),260,1.2,True,.14)
    for x in(4,8,12):
        for y in(1.4,12.6):s.add(pillar(140),(x*T,y*T,0))
    for x,y in((5,4),(10,4),(5,10.8),(10,10.8)):br(s,x,y)
    for x in(3,6,8.4,12.6):s.add(banner('bannerR'),(x*T,2,52),np.pi/2,sc=1.)
    for y in(3,11):s.add(banner('bannerR'),(2,y*T,52),sc=1.)
    for i,(x,y) in enumerate(((3,3),(3,11.4),(12.8,2.6),(12.8,11.6),(6.4,13.2))):s.add(candles(6,i+2),(x*T,y*T,0));s.light((x*T,y*T,12),(255,170,80),60,.7,False,.1)
    for k in range(5):
        a=k*2*math.pi/5;s.add(candles(3,k+9),((7.6+3.9*math.cos(a))*T,(7.4+3.9*math.sin(a))*T,0))
    for i,(x,y) in enumerate(((10.4,7.4),(5.2,6.2),(12.2,9.4))):s.add(bones(i+7,7),(x*T,y*T,0),shadow=False)
    deco_altar(s)
    s.tufts(80,lambda x,y:x>13*T,'moss',3,3);s.bake((70,52,88));return s,dict(bloom=.55,vig=0)
# ================= запуск
NEW4=dict(baphomet=(baphomet,'melee'),vodyanoy=(vodyanoy,'none'))
lore2.SM.update(NEW4);lore2.SM['wraith']=(wraith,'cast');lore2.BIG['baphomet']=.85
portraits.F.update(baphomet=baphomet,vodyanoy=vodyanoy,owl=owl,wraith=wraith,merchant=FOLK['merchant'][0],skeleton=skel)
portraits.WAIST.update(baphomet=(32,.62),vodyanoy=(4,1.0),owl=(2,2.4),wraith=(24,.9))
ROOMS4=[('forest',forest,()),('lair_gate',lair_gate,()),('lair_dining',lair_dining,()),('lair_armory',lair_armory,()),('lair_hall',lair_hall,()),('lair_lab',lair_lab,()),('vent',vent,()),('altar',altar,())]
START4=dict(forest=START,lair_gate=(1.2,3.5),lair_dining=(1.2,4.5),lair_armory=(1.2,4.5),lair_hall=(1.2,6),lair_lab=(1.2,5),vent=(1.2,.4),altar=(10.5,1.2))
def _p(k): return portraits.portrait(k)
if __name__=='__main__':
    from multiprocessing import Pool
    from export import sheet
    G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets');only=sys.argv[1:];ok=lambda n:not only or n in only
    CH=['baphomet','vodyanoy','wraith']
    with Pool(12) as p:
        a=p.map_async(save_n,[(n,f,ar,G) for n,f,ar in ROOMS4 if ok(n)],1)
        c=p.map_async(lore2.sh,[(k,G) for k in CH if ok(k) or 'chars' in only],1)
        d=p.map_async(_p,[k for k in ('baphomet','vodyanoy','owl','wraith','merchant','skeleton') if ok(k) or 'portraits' in only],1)
        g=p.map_async(crawl_sheet,[(k,G) for k in CRAWLERS if 'crawl' in only or not only],1)
        e=p.map_async(sheet,[(k,lore2.SM[k][0],lore2.SM[k][1]) for k in CH if ok(k) or 'chars' in only],1)
        c.get();d.get();e.get();g.get();J=dict(a.get())
    from scipy import ndimage
    for n in J:   # закрыть недостижимые карманы: оставить только область, связанную с точкой входа
        f=os.path.join(G,n+'_walk.png');w=np.array(Image.open(f))>127;lab,_=ndimage.label(w);q=np.argwhere(w);k=q[np.abs(q-[int(START4[n][1]*T/3),int(START4[n][0]*T/3)]).sum(1).argmin()]
        Image.fromarray(((lab==lab[tuple(k)])*255).astype(np.uint8)).save(f)
    if J:
        fn=os.path.join(G,'rooms.json');o=json.load(open(fn));o.update(J);json.dump(o,open(fn,'w'))
    print('ok',list(J))
