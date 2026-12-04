# -*- coding: utf-8 -*-
"""Единая локация square: город, рынок, парк, кратер, набережная. Запуск: python town.py"""
from town_parts import *
NX,NY=30,24
FX,FY=20.,13.      # кратер
BR=17.6            # мост (по y)
CW=150             # ширина канала
AUC=7              # индекс углового дома-аукциона в списке hs (левый угол площади)
AUC_SKIP=(6,7)     # на месте двух угловых домов стоит большое здание аукциона
AUC_Y=21.9         # середина здания аукциона по y (клетки); дверь игры: AUCTION_DOOR в main.gd
mat('iron6','08080c 141418 22222a 34343e 4c4c58 6c6c7a',.5)
def gate6(w=32):
    """кованые ворота под аркой arch6: прутья с золочёными пиками по дуге, перекладины, завитки, замок"""
    R=w-6;o=[]
    for y in np.arange(-w+6,w-5,4.):
        top=48+math.sqrt(max(0.,R*R-y*y))-6
        o+=[cap((0,y,0),(0,y,top),.75,.75,'iron6'),cone((0,y,top),(0,y,top+3.6),1.3,.1,'gold')]
    for z in(5,30,46):o.append(cap((0,-w+5,z),(0,w-5,z),.9,.9,'iron6'))
    for y in np.arange(-w+10,w-8,8.):o+=[tor((0,y,38),3.2,.55,'iron6',(1,0,0)),tor((0,y,17),3.2,.55,'iron6',(1,0,0))]
    o+=[cap((0,0,0),(0,0,62),1.4,1.4,'iron6'),box((.8,0,30),(1.4,3.4,4.4),'gold',.3),ell((1.6,0,29),(.8,1,1.4),'dark')]
    o+=[box((0,s*(w-5),34),(1.6,1.6,34),'iron6',.3) for s in(1,-1)]
    return o
def auction_hall(s,front,cy):
    """большое здание аукциона в левом углу площади: три этажа с золотым карнизом, угловые башенки с куполами,
    портик на четырёх колоннах, широкое крыльцо, арочная дверь, знамёна и вывеска АУКЦИОН на фризе (надпись по плоскости фасада)"""
    w,L,h=46,86,112;pos=(front-w,cy,0);F=w;o=[hbox(0,0,w,L,0,h,'w_cream_quoin'),box((F+.5,0,h-2),(2.2,L+2,2.4),'gold',.3),box((F+.5,0,38),(1.6,L+1,1.4),'mstone',.3),box((F+.5,0,74),(1.6,L+1,1.4),'mstone',.3)]
    o.append(gable(0,0,h,w,L,40,rmat('red','cream',1),1));o+=[box((-w*.2,q*L*.55,h+34),(6,6,16),'wbrick',.4) for q in(1,-1)]
    for q in(1,-1):   # башенки с куполами на углах фасада
        c=(F-6,q*(L-6));o+=[cap((c[0],c[1],0),(c[0],c[1],h+26),13,13,'w_cream_quoin'),tor((c[0],c[1],h+26),13.6,1.6,'gold'),ell((c[0],c[1],h+30),(13,13,15),'towR'),cap((c[0],c[1],h+42),(c[0],c[1],h+58),1.2,.8,'gold'),ell((c[0],c[1],h+59),2.4,'gold')]
        o+=[box((c[0]+12.6,c[1],z),(.8,4,7),'wglass') for z in(48,84)]+[box((c[0]+13,c[1],z),(.8,5.4,8.4),'timD') for z in(48,84)]
        o+=[box((F+1.2,q*44,86),(.8,8,22),'cloR',.1),box((F+1.6,q*44,86),(.5,2,20),'gold'),box((F+1.2,q*44,108),(1.6,9,1.2),'gold')]   # знамёна
    D=F+24   # портик
    o+=[box((F+16,0,1.2),(18,74,1.2),'mstone',.3),box((F+26,0,.6),(12,64,.6),'mstone',.3),box((F+33,0,.3),(6,52,.3),'cloR')]
    for y in(-56,-20,20,56):o+=[cone((D,y,2.4),(D,y,6),5.4,4.6,'mstone'),cap((D,y,6),(D,y,62),3.6,3.2,'flW'),cone((D,y,62),(D,y,66),3.6,5.4,'mstone'),box((D,y,67),(5.6,5.6,1.2),'gold')]
    o+=[box((F+12,0,73),(14,78,11),'mstone',.3),box((D+1.6,0,73),(.6,72,9),'dleather',.2),box((D+1.2,0,73),(.6,74.5,10.4),'gold'),box((F+12,0,85.2),(15,80,1.2),'gold',.3)]   # фриз с вывеской
    o+=[box((F+12,0,87+k*3.4),(13-k*3.6,62-k*18,1.7),'mstone',.3) for k in range(3)]   # ступенчатый фронтон
    o+=[box((F+.5,0,22),(1.6,15,22),'timD',.3),box((F+.9,0,22),(.6,.6,21),'dark')]+[ell((F+2.4,q*3.2,22),1.3,'gold') for q in(1,-1)]
    o+=[tor((F+.6,0,44),15,2.2,'mstone',(1,0,0)),box((F+.8,0,44),(.6,13,1.2),'gold')]+[box((F+.6,q*17,22),(2.2,2.6,23),'mstone',.3) for q in(1,-1)]
    o+=[box((F+1,0,44+6),(.5,10,5),'wglass')]
    s.add(o,pos,0,sc=1.);x,y=pos[0],pos[1]
    s.texts=getattr(s,'texts',[])+[(V(x+D+2.4,y,73),'АУКЦИОН','x')];s.light((x+D+22,y,82),(255,200,130),90,.8,False)
    for q in(1,-1):
        s.add(lantern_post(),(x+F+44,y+q*48,0),math.pi,sc=1.);s.light((x+F+36,y+q*48,42),(255,180,90),120,.5,False,.06)
        s.add(planter(),(x+F+40,y+q*72,0),0,sc=.9);s.stampleaf((x+F+40,y+q*72,15),(8,8,6),90,'leafG',q+3);s.stampleaf((x+F+40,y+q*72,17),(8,8,6),24,'flR',q+3)
        s.light((x+D+6,y+q*30,52),(255,170,90),60,.5,False,.08)   # без огней-столпов: только мягкий свет
def draw_texts(s,img):
    """надписи на вывесках: пиксельный шрифт, светлый текст с тёмной обводкой, по центру вывески"""
    from PIL import ImageDraw,ImageFont
    if not getattr(s,'texts',None):return img
    im=Image.fromarray(img);d=ImageDraw.Draw(im);d.fontmode='1';f=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pixel.ttf'),8)
    for e in s.texts:
        P,t=e[0],e[1];x,y=s.px(P)
        if len(e)>2:   # надпись по фасаду (нормаль +x): строка идёт вдоль -y мира, на экране поднимается вправо на 1 px через 2
            g=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pixel.ttf'),16);w=int(d.textlength(t,font=g))+2;tm=Image.new('RGBA',(w,20),(0,0,0,0));td=ImageDraw.Draw(tm);td.fontmode='1'
            td.text((1,1),t,fill=(30,16,8,255),font=g);td.text((0,0),t,fill=(255,222,130,255),font=g)
            for cx in range(w):
                col=tm.crop((cx,0,cx+1,20));im.paste(col,(x-w//2+cx,y-8-int(round((cx-w/2)*.5))),col)
            continue
        w=int(d.textlength(t,font=f));x0,y0=x-w//2,y-5
        d.text((x0+1,y0+1),t,fill=(24,14,10),font=f);d.text((x0,y0),t,fill=(255,214,120),font=f)
    return np.array(im)
def town():
    n,m=NX,NY;top=190;s=Scene((n+m)*32+64,top+(n+m)*16+70,m*32+32,top);s.rn,s.rm=n,m;s.vhi=(n*T+60,m*T+60,120);E,Fy=n*T,m*T;by=BR*T
    s.plane('z',0,lambda x,y,z:(x<E)&(y<Fy)&(x>-9000),'cobW')
    s.plane('z',0,lambda x,y,z:(x>E+CW)|(y>Fy+CW),'grassL');s.plane('z',-13,lambda x,y,z:(x>E)|(y>Fy),'wat2')
    s.plane('x',E,lambda x,y,z:(z<=0)&(z>=-13)&(y<Fy),'brick');s.plane('y',Fy,lambda x,y,z:(z<=0)&(z>=-13)&(x<E),'brick')
    # мощение: светлые дорожки, круги, газоны
    ds=lambda x,y,cx,cy:np.hypot(x-cx*T,y-cy*T);IN=lambda x,y:(x<E)&(y<Fy)
    path=lambda x,y:((np.abs(y-13.2*T-14*np.sin(x*.006))<36)&(x>2*T)&(x<FX*T))|((np.abs(x-12.6*T)<34)&(y<13*T))|((np.abs(y-by)<40)&(x>20*T))|((np.abs((x-FX*T)-(y-FY*T))<30)&(x>FX*T)&(y<by))
    s.plane('z',.03,lambda x,y,z:path(x,y)&IN(x,y),'slab')
    s.plane('z',.05,lambda x,y,z:(ds(x,y,12.6,7)<2.1*T)|((ds(x,y,FX,FY)<5.2*T)&(ds(x,y,FX,FY)>4.5*T)),'slab')
    lawn=lambda x,y:(ds(x,y,7,18.6)+20*(fbm(x*.03,y*.03,5)-.5)<3.5*T)|(ds(x,y,13.6,20.6)+18*(fbm(x*.03,y*.03,8)-.5)<2.3*T)|(ds(x,y,26.5,5)+18*(fbm(x*.03,y*.03,9)-.5)<2.0*T)
    s.plane('z',.07,lambda x,y,z:lawn(x,y)&IN(x,y),'grassL')
    s.plane('z',.09,lambda x,y,z:(np.abs(y-18.6*T-10*np.sin(x*.03))<11)&(x>3.4*T)&(x<10.6*T)&lawn(x,y),'dirt')
    s.plane('z',.03,lambda x,y,z:((x<10)|(y<10))&IN(x,y),'grassL')
    s.plane('z',.06,lambda x,y,z:(((np.abs(y-8.6*T)<26)|(np.abs(y-17*T)<26))&(x<14))|(((np.abs(x-9.4*T)<26)|(np.abs(x-19.4*T)<26))&(y<14)),'cobW')
    s.plane('z',.06,lambda x,y,z:(x>E+CW)&(np.abs(y-by-16*np.sin(x*.02))<34),'dirt')
    # дальние ряды крыш
    def vis_(x,y,hh=200):
        a,b=s.px(V(x,y,0));return -140<a<s.w+140 and -30<b<s.h+hh
    sd=100
    for r in range(1,8):
        for j in np.arange(-22,NX+2,2.7):
            x=(2-r*3.4)*T-40;y=j*T+((r*37)%50)
            for px,py,yw in((x,y,0.),(y*1.18,x,math.pi/2)):
                sd+=1;al=py if yw==0 else px
                if al<-.2*T or not vis_(px,py) or (yw==0 and py>Fy-40) or (yw and px>E-40):continue
                if r<3 and any(abs(al-g*T)<74 for g in ((8.6,17.) if yw==0 else (9.4,19.4))):continue
                if sd%7==0:tree6(s,px/T,py/T,('leafG','leafP','leafY','leaf')[sd%4],70,sd%9+1,20);continue
                s.add(house6(sd,36,48,(64,84,96)[sd%3],extra=False),(px,py,0),yw,sc=1.)
    for k,(x,y) in enumerate(((-3.2,8.6),(-3.0,17),(9.4,-3.1),(19.4,-3.0))):tree6(s,x,y,('leafP','leafG','leafY','leafG')[k],66,k+2,18)
    s.add(tower(),(.95*T,.95*T,0),0,sc=1.)
    # ряд слева (фасад по x) и справа (фасад по y)
    K=lambda h,wall,roof,kind,ridge:dict(h=h,wall=wall,roof=roof,kind=kind,ridge=ridge)
    hs=[('L',3.35,52,K(96,'ochre','red','timber',1)),('L',5.75,46,K(68,'sky','brown','plain',0)),('L',10.9,44,K(68,'white','blue','timber',0)),('L',13.05,50,K(44,'terra','thatch','plain',1)),('L',15.2,40,K(96,'sage','violet','quoin',1)),('L',18.95,42,K(68,'rose','slate','timber',0)),('L',21.0,46,K(68,'lilac','green','plank',1)),('L',22.95,38,K(96,'terra','red','brick',0)),
        ('R',3.2,50,K(68,'rose','teal','plain',1)),('R',5.3,42,K(96,'cream','violet','timber',0)),('R',7.4,44,K(44,'sage','thatch','plank',1)),('R',11.4,46,K(96,'sky','red','quoin',1)),('R',13.4,42,K(68,'ochre','green','timber',0)),('R',15.45,48,K(68,'white','brown','brick',1)),('R',17.4,34,K(96,'lilac','blue','plain',0)),('R',21.4,46,K(68,'terra','slate','timber',1)),('R',23.5,46,K(96,'cream','teal','plain',0)),('R',25.6,44,K(44,'sky','red','plank',1)),('R',27.6,42,K(68,'rose','green','timber',1)),('R',29.3,30,K(68,'white','violet','brick',0)),('L',7.25,18,K(44,'cream','green','plank',0))]
    IV={1,2,4,6,8,11,13,14,16,19}
    for i,(sd_,c,L,k) in enumerate(hs):
        w=40;front=2*T-(i%3)*3;pos=(front-w,c*T,0) if sd_=='L' else (c*T,front-w,0);yw=0. if sd_=='L' else math.pi/2
        if sd_=='L' and i in AUC_SKIP:
            if i==AUC:auction_hall(s,2*T-3,AUC_Y*T)
            continue
        s.add(house6(i*13+5,w,L,**k),pos,yw,sc=1.)
        if i in IV:
            h=k['h'];ivy(s,pos,yw,w+.5,-L+3,-L*.25 if i%2 else L-3,h,i+1,6 if i%2 else 9,1.1);ivy(s,pos,yw,w+.5,L*.45,L-2,h*.8,i+31,3)
    # арки над переулками
    for x,y,yw,w in((2*T-14,8.6*T,0,32),(2*T-14,17*T,0,32),(9.4*T,2*T-14,math.pi/2,32),(19.4*T,2*T-14,math.pi/2,32)):
        s.add(arch6(w),(x,y,0),yw,sc=1.);s.add(gate6(w),(x,y,0),yw,sc=1.)
        for q in range(9):
            c=rz(yw)@V(6,-w+q*w/4,78)+V(x,y,0);s.stampleaf(c,(6,6,5),40,'ivy',q);s.stampleaf(c+V(0,0,2),(6,6,5),5,('flV','flW','leafP')[q%3],q)
            for j in range(R_(q+int(x)).randint(1,6)):s.stampleaf(c+rz(yw)@V(1,0,-5-j*4.6),(2.4,2.6,3),11,('ivy','leafG')[j%2],q+j)
    # набережная
    def rail(a,b):
        a,b=V(*a,0),V(*b,0);d=b-a;Ln=np.linalg.norm(d);yw=math.atan2(d[1],d[0]);k=int(Ln/64)+1
        for i in range(k):s.add([box((0,0,6),(Ln/k/2,4,6),'mstone',.5),box((0,0,12.6),(Ln/k/2+1,5.4,1.6),'mstone',.4)],a+d*(i+.5)/k,yw,sc=1.)
        for i in range(k+1):s.add([box((0,0,10),(6,6,10),'mstone',.5),ell((0,0,23),4.4,'mstone')],a+d*i/k,yw,sc=1.)
    rail((E-7,60),(E-7,(BR-1.15)*T));rail((E-7,(BR+1.15)*T),(E-7,Fy-7));rail((E-7,Fy-7),(60,Fy-7))
    # мост с закрытым шлагбаумом
    s.add([sub(box((0,0,-7),(CW/2+6,1.1*T,7),'brick',.4),Pr(lambda p:np.hypot(p[:,0],p[:,2]+26)-34,'brick',(0,0,-10),60)),box((0,0,.2),(CW/2+6,1.1*T,.6),'slab')]+[box((0,q*1.08*T,7),(CW/2+6,4,7),'mstone',.4) for q in(1,-1)]+[box((e*(CW/2),q*1.08*T,11),(6,6,11),'mstone',.4) for q in(1,-1) for e in(1,0,-1)],(E+CW/2,by,0),0,sc=1.)
    s.add([cap((0,q*46,0),(0,q*46,24),2.6,2.4,'wood') for q in(1,-1)]+[cap((0,-48,19),(0,48,19),2,2,'red'),cap((0,-48,10),(0,48,10),2,2,'white')]+[cap((0,y,19),(0,y+6,19),2.2,2.2,'white') for y in(-36,-16,4,24)],(E-12,by,0),0,sc=1.)
    # кратер и оцепление
    crater(s,FX,FY,70);NF=20;RF=4.1
    for i in range(NF):
        a,b=2*math.pi*(i+.08)/NF,2*math.pi*(i+.92)/NF;s.add(barrier(((FX+RF*math.cos(a))*T,(FY+RF*math.sin(a))*T),((FX+RF*math.cos(b))*T,(FY+RF*math.sin(b))*T)),(0,0,0),sc=1.)
    rs=R_(4)
    for i in range(14):
        a=i*.63+rs.uniform(-.2,.2);q=rs.uniform(2.3,3.6);x,y=FX+q*math.cos(a),FY+q*math.sin(a);blood(s,x,y,17,i);s.add(lore._Lay(xf(cloth(),None)),(x*T,y*T,0),rs.uniform(0,6))
    flowers(s,FX-4.8,FY+.6,20,('flR','flW'),34,3);flowers(s,FX-1.2,FY+4.8,18,('flW','flV'),30,5);s.add(candles(5,2),((FX-4.7)*T,(FY-.5)*T,0))
    # доска
    s.add(board(),(6.6*T,10.6*T,0),math.pi/4,sc=1.);s.light((6.6*T+40,10.6*T+40,48),(255,202,144),150,.3,False,.04);litter(s,6.8,10.8)
    # фонтан и рынок
    s.add(fountain(),(12.6*T,7*T,0),.2,sc=1.);rs=R_(9)
    for k in range(26):
        a=rs.uniform(0,6.28);q=rs.uniform(16,36);s.spark((12.6*T+q*math.cos(a),7*T+q*math.sin(a),9+rs.uniform(0,26)),(220,250,250))
    H_=math.pi/2;Q_=math.pi/4
    for i,(x,y,a,aw,g) in enumerate(((4.6,4.3,Q_,'R','fruit'),(7.4,3.6,H_,'B','fish'),(11.6,3.6,H_,'G','cloth'),(14.2,3.6,H_,'Y','bread'),(16.6,3.6,H_,'V','potion'),(3.8,6.6,0,'O','pots'),(3.8,13.0,0,'Y','flower'),(3.8,15.2,0,'B','cheese'),(16.8,7.2,Q_,'O','flower'),(8.8,7.4,Q_,'G','fruit'),(22.4,3.8,H_,'R','pots'),(12.2,10.8,Q_,'R','bread'))):s.add(stall6(aw,g,i+1),(x*T,y*T,0),a,sc=.92)
    for x,y,a in((14.4,17.0,.6),(18.4,5.6,1.9),(6.2,6.8,2.4)):s.add(cart6(),(x*T,y*T,0),a,sc=1.)
    for x,y in((5.8,3.0),(13.0,2.8),(18.0,2.9),(3.0,11.4),(24.6,3.0),(3.0,20.6),(28.8,9.2),(22,22.8)):stuff(s,x,y,x)
    # гирлянды
    PL=[(8.6,11.0),(17.6,9.2),(9.4,5.4),(15.8,5.4),(5.6,15.0),(12.4,16.4)]
    for x,y in PL:s.add(pole(),(x*T,y*T,0),0,sc=1.)
    for i,(a,b,za,zb) in enumerate((((2,6.0),PL[0],72,76),(PL[0],PL[2],76,76),(PL[2],PL[3],76,76),(PL[3],PL[1],76,76),((7.4,2),PL[2],62,76),((15.4,2),PL[3],70,76),((2,14.8),PL[4],84,76),(PL[4],PL[0],76,76),(PL[4],PL[5],76,76))):bunting(s,a,b,za,zb,13,i)
    # парк
    TR=[(5.0,16.8,'leafG'),(9.2,17.0,'leafP'),(4.6,20.2,'leafY'),(8.6,20.6,'leafG'),(6.6,22.2,'leafP'),(12.4,20.0,'leafG'),(14.8,21.4,'leafA'),(26.4,4.2,'leafP'),(27.6,6.2,'leafG'),(25.0,6.0,'leafY'),(17.6,21.8,'leafG'),(20.8,20.8,'leafP'),(27.6,21.8,'leafG'),(23.6,22.0,'leafY'),(27.8,12.4,'leafG'),(13.4,12.6,'leafP'),(25.6,9.2,'leafG')]
    for i,(x,y,k) in enumerate(TR):
        if i>9:s.plane('z',.1,lambda a,b,z,x=x,y=y:ds(a,b,x,y)<19,'dirt');s.add([tor((0,0,2),20,2.4,'mstone')],(x*T,y*T,0),0,sc=1.)
        tree6(s,x,y,k,60+(i*7)%18,i+2,16+i%3*2)
    for i,(x,y) in enumerate(((6.4,16.2),(10.2,18.0),(3.7,18.2),(6.2,21.4),(9.8,20.0),(12.0,21.6),(14.8,20.0),(25.6,3.4),(27.9,4.8),(26.2,6.8),(3.4,19.4),(7.8,19.8))):bush(s,x,y,8+i%3*2,('leafG','ivy','leaf')[i%3],('flR','flW','flY','flV',None)[i%5],i)
    for x,y,r,c in((6.4,17.6,26,('flR','flY')),(8.2,19.6,22,('flB','flW')),(5.4,19.8,22,('flV','leafP')),(13.6,21.0,24,('flY','flR')),(26.2,5.3,24,('flV','flW')),(13.2,19.4,18,('flB','flY'))):flowers(s,x,y,r,c,46,int(x*7))
    for x,y,a in((7.4,17.3,H_),(5.6,17.8,H_),(11.0,9.2,-2.2),(14.6,9.0,-.6),(26.2,11.2,Q_),(28.8,14.2,math.pi),(16,23.0,-H_),(11.4,23.0,-H_)):s.add(bench(),(x*T,y*T,0),a,sc=1.)
    FL5=('flR','flY','flV','flW','flB')
    for i,(x,y) in enumerate(((29.0,3.4),(29.0,7.0),(29.0,11.0),(29.0,15.6),(29.0,20.4),(24.6,23.2),(19.6,23.2),(14,23.2),(9,23.2),(4,23.2),(2.9,9.9),(2.9,18.2),(8.2,2.8),(20.8,2.9),(10.7,2.9))):
        s.add(planter(),(x*T,y*T,0),0,sc=.85);s.stampleaf((x*T,y*T,15),(8,8,6),90,'leafG',i);s.stampleaf((x*T,y*T,17),(8,8,6),24,FL5[i%5],i)
    for x,y in((5.0,12.4),(10.2,12.0),(15.4,12.2),(8.2,14.8),(16.2,16.2),(22.2,18.6),(26.2,15.6),(25.6,12.8),(18.4,19.6),(11,18.6),(22.6,7.2),(19.6,6.8),(28.6,19.2),(6.2,8.6)):
        s.add(lantern_post(),(x*T,y*T,0),.6,sc=.85);s.flame((x*T+6,y*T+4,35),.35);s.light((x*T+8,y*T+6,36),(255,180,90),110,.4,False,.06)
    s.add(table(),(15.6*T,14.8*T,0),.3);s.add(paper(),(16.2*T,15.2*T,0))
    for x,y in((15.0,13.9),(22.4,17.8),(24.8,14.6)):s.add(banner('bannerR'),(x*T,y*T,0),.5,sc=.75)
    s.add(wagon(),(25.6*T,17.2*T,0),0,sc=.85);s.add(horse(),(27.2*T,17.2*T,0),0,sc=.85);s.add(wagon(),(24.6*T,20.4*T,0),.1,sc=.85);s.add(horse('dleather'),(26.2*T,20.55*T,0),.1,sc=.85)
    # канал: лодки, утки, кувшинки; дальний берег
    for x,y,a in((E+58,8*T,H_+.1),(E+44,22*T,H_-.2),(15*T,Fy+50,.1),(6*T,Fy+62,-.1)):s.add(boat(),(x,y,-11),a,sc=1.)
    for i,(x,y) in enumerate(((E+80,11*T),(E+92,11.4*T),(E+74,11.9*T),(20*T,Fy+70),(20.6*T,Fy+80),(9.6*T,Fy+90),(E+60,3*T))):s.add(duck(('flW','fur')[i%2]),(x,y,-12),i*1.1,sc=1.)
    rs=R_(21)
    for k in range(70):
        e=k%2;x,y=(E+rs.uniform(90,140),rs.uniform(-4*T,Fy+100)) if e else (rs.uniform(-4*T,E+100),Fy+rs.uniform(90,140))
        if e and abs(y-by)<70:continue
        s.add(lore._Lay([ell((0,0,.4),(4.4,4.4,.7),'cloG')]+([ell((0,0,1.8),(1.8,1.8,1.5),('leafP','flW')[k%2])] if k%3==0 else [])),(x,y,-12.6),0,sc=1.)
    for k in range(120):
        e=k%2;x,y=(E+CW+rs.uniform(26,420),rs.uniform(-6*T,Fy+400)) if e else (rs.uniform(-6*T,E+400),Fy+CW+rs.uniform(26,420))
        if not vis_(x,y,60) or (x>E+CW and abs(y-by)<62) or not(x>E+CW+20 or y>Fy+CW+20):continue
        if k%3==0:tree6(s,x/T,y/T,('leafG','leaf','leafY','leafG','leafP')[k%5],58,k%9+1,17)
        elif k%3==1:bush(s,x/T,y/T,8+k%4*2,('leafG','leaf')[k%2],('flR','flY',None,'flW')[k%4],k)
        else:flowers(s,x/T,y/T,24,(('flR','flY'),('flV','flW'),('flB','flW'))[k%3],30,k)
    s.outdoor=(.42,.36,.28);s.bake((106,102,128),(.95,.28,.95),(186,144,98));return s,dict(bloom=.22,vig=0)
def save6(D):
    s,k=town();Im=[draw_texts(s,s.render(i,**k)) for i in range(6)];w,h=s.w,s.h;Image.fromarray(np.concatenate([(f.astype(int)//6*6+2).clip(0,255).astype(np.uint8) for f in Im],0)).save(os.path.join(D,'square.png'))
    dep=np.where(s.D<-9e4,-400,s.D);d16=np.clip((dep+400)/2400*65535,0,65535).astype(np.uint16);im=np.zeros((h,w,3),np.uint8);im[...,0]=d16>>8;im[...,1]=d16&255;Image.fromarray(im).save(os.path.join(D,'square_depth.png'))
    WX,WY=NX*T,NY*T;r=3.;nx,ny=int(WX/r),int(WY/r);occ=s.vg[40:40+nx,40:40+ny,3:9].any(2);occ[:1]=occ[-1:]=True;occ[:,:1]=occ[:,-1:]=True;o2=occ.copy()
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):o2|=np.roll(occ,(dx,dy),(0,1))
    ax=(np.arange(nx)+.5)*r/T;ay=(np.arange(ny)+.5)*r/T;al=lambda c,g:np.any([np.abs(c-k)<.75 for k in g],0)
    o2|=(ax<1.75)[:,None];o2|=(ay<1.75)[None]   # переулки под арками закрыты коваными воротами
    w_=(~o2).T;q=np.argwhere(w_);g=np.zeros_like(w_);g[tuple(q[np.abs(q-[int(16.5*T/3),int(13.5*T/3)]).sum(1).argmin()])]=1
    while 1:
        n=g.copy();n[1:]|=g[:-1];n[:-1]|=g[1:];n[:,1:]|=g[:,:-1];n[:,:-1]|=g[:,1:];n&=w_
        if (n==g).all():break
        g=n
    Image.fromarray((g*255).astype(np.uint8)).save(os.path.join(D,'square_walk.png'));print('walk %.2f depth %.0f..%.0f'%(g.mean(),dep.min(),dep.max()))
    gx,gy=np.meshgrid((np.arange(int(WX/12))+.5)*12,(np.arange(int(WY/12))+.5)*12);P=np.stack([gx.ravel(),gy.ravel(),np.full(gx.size,14)],-1).astype(F32);L=np.zeros((len(P),3),F32)+V(*s.ambc)/255*.85+V(*s.outdoor)
    Image.fromarray((np.clip(.32+1.0*(1-np.exp(-1.5*L)),0,1).reshape(gx.shape+(3,))*255).astype(np.uint8)).save(os.path.join(D,'square_light.png'))
    fn=os.path.join(D,'rooms.json');J=json.load(open(fn));J.pop('board',None);J['square']=dict(w=w,h=h,ox=s.ox,oy=s.oy,wx=float(WX),wy=float(WY),fires=[[float(c) for c in P_] for P_,_,_ in s.fl]);json.dump(J,open(fn,'w'))
if __name__=='__main__':
    import time;t0=time.time();save6(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets'));print('ok %.0f'%(time.time()-t0))
