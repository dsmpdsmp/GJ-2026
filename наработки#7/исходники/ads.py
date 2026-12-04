# -*- coding: utf-8 -*-
"""Листы объявлений (ad_0..) и крупный план доски (board_close)."""
from lore3 import *
from export import FN
from PIL import ImageDraw
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
def cat_():
    m='hair';return [ell((0,0,12),(9,8,12),m),ell((3,0,27),(8,8.4,7.4),m)]+[cone((2,s*5,31),(2,s*7,39),3,.4,m) for s in(1,-1)]+[ell((9.6,s*3.4,28.5),(1.2,1.7,2),'e_y2') for s in(1,-1)]+[ell((10.6,0,25),(1.2,1.4,1),'dark')]+[cap((10,s*3,24.6),(11,s*11,25+k),.4,.2,'white') for s in(1,-1) for k in(-2,0,2)]+[ell((6,s*4.5,3),(5,3,3),m) for s in(1,-1)]+[cap((-6,8,3),(0,15,5),2.4,2.2,m),cap((0,15,5),(2,16,14),2.2,1.4,m)]
def ladder(): return [cap((-s*.0,s*9,0),(-8,s*7,52),1.8,1.6,'wood') for s in(1,-1)]+[cap((-z*.15,-8.6,z),(-z*.15,8.6,z),1.3,1.3,'plank') for z in range(6,50,9)]
def boot(): return [cone((0,0,6),(0,0,32),6.4,7.4,'leather'),tor((0,0,31),7,1.6,'dleather'),ell((5,0,5),(12,6,5.4),'leather'),ell((5,0,1.5),(12.6,6.6,2),'dleather'),box((-5,0,2),(3.5,4.5,2.4),'dleather',.5),tor((0,0,14),7,1,'dleather'),box((6.4,0,14),(1.2,2.2,2.2),'gold')]
def bell(): return [cone((0,0,8),(0,0,26),12,5,'gold'),ell((0,0,27),(5.4,5.4,5),'gold'),tor((0,0,8),12,1.6,'gold'),tor((0,0,34),3.4,1.1,'dsteel',(1,0,0)),ell((0,0,5),(3,3,3),'dsteel'),box((0,0,20),(1.2,17,2),'red',0,rx(.7)),box((12,0,18),(1.2,20,2),'red',0,rx(.7)),box((12,0,18),(1.2,20,2),'red',0,rx(-.7))]
def drag(): return [ell((0,0,10),(13,7,8),'green'),cap((9,0,13),(14,0,25),4.4,3.4,'green'),ell((17,0,27),(7,4.6,4.4),'green'),cap((-10,0,9),(-22,5,5),4.4,.8,'green')]+[ell((19,s*3.6,29.5),1.3,'e_y2') for s in(1,-1)]+[cone((13,s*2.4,30),(8,s*4,37),1.6,.3,'bone') for s in(1,-1)]+[box((-3,s*13,18),(6,8,.8),'dgreen',.2,rx(s*.6)) for s in(1,-1)]+[cap((a,s*6,8),(a+3,s*8,1),2.6,2,'green') for a in(7,-7) for s in(1,-1)]+[cone((x,0,17),(x-1,0,21),1.6,.3,'dred') for x in(-6,-1,4)]
def bucket(): return [sub(cone((0,0,0),(0,0,24),9,13,'plank'),cone((0,0,3),(0,0,27),8,13,'plank')),tor((0,0,6),10.4,1,'dsteel'),tor((0,0,19),12.4,1,'dsteel'),tor((0,0,25),12,.9,'dsteel',(1,0,.35))]
def loaf(): return [ell((0,0,8),(9,20,8),'hair')]+[box((0,y,15),(6,1,1.6),'bone',.4,rz(.5)) for y in(-10,-3,4,11)]
def ball(): return [ell((0,0,24),13,'e_pur'),cone((0,0,0),(0,0,11),11,7,'gold'),tor((0,0,12),8,1.8,'gold'),ell((8,-4,30),2.6,'white')]
def bottle(): return [ell((0,0,12),(12,12,12),'green'),cone((0,0,20),(0,0,34),5,4,'green'),cone((0,0,33),(0,0,40),3.6,4.4,'wood'),box((11,0,12),(1.6,6,5),'white'),ell((13,0,13.5),(1,3,3),'dark'),box((13,0,9.6),(1,1.8,1.4),'dark')]
def eye(): return [ell((0,0,18),(6,20,11),'white'),ell((5,0,18),(3,8,8),'blue'),ell((8,0,18),(1.6,3.6,3.6),'dark'),box((10,0,18),(1.4,26,2.2),'red',0,rx(.75)),box((10,0,18),(1.4,26,2.2),'red',0,rx(-.75))]
def knot(): return [ell((0,0,12),(7,18,10),'skin'),cap((0,14,12),(0,14,38),4.6,3.8,'skin'),tor((0,14,28),5,1.4,'red',(0,0,1)),ell((2,19,32),(2,3,2.4),'red'),ell((2,12,32),(2,1.6,2.4),'red')]+[cap((0,y,14),(2,y,24-abs(y)*.2),4,3.4,'skin') for y in(-12,-4,5)]+[cap((2,-16,8),(2,-24,16),4,3,'skin')]
def goat():
    m='white';return [ell((0,0,20),(13,7,7.6),m),cap((10,0,24),(16,0,33),4.6,3.6,m),ell((20,0,34),(7,4,4.4),m),cone((21,0,30),(20,0,23),2,.4,'bone')]+[cap((15,s*2,38),(8,s*5,44),1.8,.6,'dleather') for s in(1,-1)]+[ell((21,s*3.6,36),1.2,'e_y2') for s in(1,-1)]+[cap((x,s*4,18),(x,s*4,1),2.4,1.8,m) for x in(8,-8) for s in(1,-1)]+[cap((-12,0,24),(-17,0,28),2,1,m),cap((14,s:=3,36),(13,9,33),1.6,1,m)]
def nob(): return [cap((0,s*18,0),(0,s*18,36),2,1.8,'wood') for s in(1,-1)]+[cap((0,-18,30),(0,18,30),1.2,1.2,'wood'),cap((0,-18,10),(0,18,10),1.2,1.2,'wood'),tor((2,0,20),8,1.5,'red',(1,0,0)),box((2,0,20),(1,8,1.3),'red',0,rx(.8))]
def gavel():   # аукционный молоток: бочонок-боёк с золотыми кольцами, тонкая рукоять, круглая подставка и монеты
    hx,hz=4,16
    return [cone((2,0,0),(2,0,3.5),11,10.4,'wood'),tor((2,0,3.5),10.4,.7,'gold'),
        cap((hx,-8.5,hz),(hx,8.5,hz),4.6,4.6,'wood'),tor((hx,-5.6,hz),4.8,.7,'gold',(0,1,0)),tor((hx,5.6,hz),4.8,.7,'gold',(0,1,0)),
        cone((hx,-9.6,hz),(hx,-8.4,hz),3.6,4.4,'dleather'),cone((hx,9.6,hz),(hx,8.4,hz),3.6,4.4,'dleather'),
        cap((hx,0,hz),(hx-16,-16,hz+6),1.3,1.,'dleather'),ell((hx-16.4,-16.4,hz+6.2),(1.8,1.8,1.8),'gold')]+[cone((x,y,0),(x,y,2.4),4.4,4.4,'gold') for x,y in((-12,-12),(-6,-15))]+[cone((-12,-12,2.6),(-12,-12,5),4.4,4.4,'gold')]
def purse(): return [ell((0,0,10),(11,11,10),'leather'),cone((0,0,17),(0,0,24),5,7.4,'leather'),tor((0,0,19),5.4,1.2,'dleather'),cap((0,5,20),(4,12,8),.8,.8,'dleather')]
def nail(): return [cone((0,0,4),(0,0,36),.6,2.6,'steel'),cone((0,0,36),(0,0,39),7,7,'steel')]
ADS=[('ПРОПАЛ ГЕРЦОГ АРИОН',None),('АУКЦИОН ХИТРОВАНА',gavel),('ПРОПАЛ КОТ',cat_),('ПРОДАМ ЛЕСТНИЦУ',ladder),('КУПЛЮ ЛЕВЫЙ САПОГ',boot),('УРОКИ ТИШИНЫ',bell),('ТРЕБУЕТСЯ ГЕРОЙ',drag),('НАЙДЕНО ВЕДРО',bucket),('ИЩУ ЖЕНУ',loaf),('ГАДАЛКА',ball),('ЭЛИКСИР БЕССМЕРТИЯ',bottle),('НЕ ЧИТАТЬ',eye),('ОБЩЕСТВО ЗАБЫВЧИВЫХ',knot),('МЕНЯЮ КОЗУ',goat),('КТО УКРАЛ ДОСКУ?',nob),('ХИТРОВАН КРОХОБОР!',purse),('МЕСТА НЕТ',nail)]
RED=('ПРОПАЛ ГЕРЦОГ АРИОН','ТРЕБУЕТСЯ ГЕРОЙ','НЕ ЧИТАТЬ','ХИТРОВАН КРОХОБОР!')
TINT=[(224,208,164),(214,196,150),(230,220,190),(204,180,128),(222,214,196),(212,186,150)]
SPR2D={'drag':'dragon2d.png','bell':'bell2d.png','boot':'boot2d.png','loaf':'loaf2d.png','knot':'forget2d.png',
       'cat_':'maxwell_ad.png'}   # вместо 3D-моделей - рисованные 2D-знаки (dragon2d.py, pix2d.py) и Максвелл из таверны
def pic(f,sc,box=None):
    if f.__name__ in SPR2D:
        p=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),SPR2D[f.__name__])).convert('RGBA');p=p.crop(p.getbbox());k=max(1,int(round(sc)))
        if f.__name__=='cat_':k=1   # Максвелл: кадр из maxwell_spin.py, уже крупный
        if box:k=max(1,min(k,box[0]//p.width,box[1]//p.height))
        return p.resize((p.width*k,p.height*k),0)
    o=sprite(f(),260,260,130,200,sc,3,-.25 if f in(drag,goat,boot) else .75 if f not in(eye,nob,knot,bell,gavel,purse) else math.pi/4,tilt=0);y,x=np.where(o[...,3]>0);return Image.fromarray(o[y.min():y.max()+1,x.min():x.max()+1])
def wrap(d,t,f,w):
    L=['']
    for q in t.split():
        n=(L[-1]+' '+q).strip()
        if d.textlength(n,font=f)<=w:L[-1]=n
        else:L.append(q)
    return [l for l in L if l]
def sheet_(i,W,H,fs,sc):
    t,f=ADS[i];rs=np.random.RandomState(i*7+W);c=np.array(TINT[i%6])if i else np.array((232,218,178));yy,xx=np.mgrid[0:H,0:W]
    n=fbm(xx.ravel()*.05+i*9,yy.ravel()*.05,i).reshape(H,W);k=.93+.16*np.floor(n*4)/4;e=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy));k=np.where(e<3,k*.9,k);k=np.where(e<1,k*.7,k)
    a=np.zeros((H,W,4),np.uint8);a[...,:3]=np.clip(c*k[...,None],0,255);a[...,3]=255
    tb=(vn(xx[0]*.35,xx[0]*0+i,4)*3).astype(int)
    for x in range(W):a[H-1-tb[x]:,x,3]=0
    if i%3==1:a[(xx+yy)<7,3]=0
    if i%4==2:a[(W-1-xx+H-1-yy)<12,3]=0
    if i%3==2:
        r=np.hypot(xx-W*.75,yy-H*.72);s=np.abs(r-W*.11)<1.3;a[s,:3]=a[s,:3]*.8
    im=Image.fromarray(a);d=ImageDraw.Draw(im);d.fontmode='1';ink=(44,24,24);red=(122,28,36);F_=FN[fs];y=5+fs//4
    for j,l in enumerate(['ПРОПАЛ','ГЕРЦОГ АРИОН'] if i==0 else wrap(d,t,F_,W-12)):
        w=d.textlength(l,font=F_);d.text((int((W-w)/2),y),l,font=F_,fill=red if t in RED else ink);y+=fs+1
    y+=3;d.line((8,y,W-9,y),fill=tuple((c*.6).astype(int)));y+=4
    bot=H-(26 if fs>8 else 14);ph=bot-y
    if i==0:
        s=min(74 if fs>8 else 37,ph);p=Image.open(os.path.join(A,'p_arion.png')).convert('RGB').resize((s,s),0);x=(W-s)//2;d.rectangle((x-2,y-1,x+s+1,y+s),fill=ink);im.paste(p,(x,y))
        s2='10 000 ЗОЛОТЫХ' if fs<16 else '10 000 ЗОЛ.';w=d.textlength(s2,font=F_)
        if w<W-6:d.text((int((W-w)/2),bot+2),s2,font=F_,fill=red)
    else:
        p=pic(f,sc,(W-16,ph));p.thumbnail((W-16,ph),0) if p.height>ph or p.width>W-16 else None;im.paste(p,((W-p.width)//2,y+(ph-p.height)//2),p)
        for q in range(2):
            x=10
            while x<W-16:
                w=rs.randint(4,13);d.line((x,bot+6+q*6,min(x+w,W-12),bot+6+q*6),fill=tuple((c*.5).astype(int)));x+=w+3
    for x in([W//2] if i else [5,W-7]):d.rectangle((x-1,2,x+2,5),fill=(150,32,36));d.point((x,3),fill=(240,120,100));d.line((x-1,6,x+2,6),fill=tuple((c*.5).astype(int)))
    return im
def close():
    P,o=None,np.zeros((270,480,3),np.uint8);yy,xx=np.mgrid[0:270,0:480];r=np.floor(yy/30);g=vn(xx*.03+r*31,yy*.5,3);k=(.35+.5*g+.15*h2(r,r*0,5));k=np.where(yy%30<2,.12,k);ra=np.array([[19,11,13],[39,22,23],[67,41,31],[101,62,41],[138,91,56]]);o=ra[np.clip((k*4.2).astype(int),0,4)].astype(np.uint8)
    im=Image.fromarray(o).convert('RGB');rs=np.random.RandomState(4);sp=[(x,y) for y in range(28,270,48) for x in range(26,480,52)];rs.shuffle(sp);k=0
    def put_(s,cx,cy,a):
        s=s.rotate(a,0,expand=True);sh=Image.new('RGBA',s.size,(8,5,10,255));al=s.getchannel('A');im.paste(sh.convert('RGB'),(cx-s.width//2+3,cy-s.height//2+3),al.point(lambda v:150 if v else 0));im.paste(s,(cx-s.width//2,cy-s.height//2),s)
    ms=[sheet_(i,74,88,8,1.0) for i in range(1,len(ADS))]
    for q in range(2):
        for x,y in sp[q::2]:
            put_(ms[k%len(ms)],int(x+rs.randint(-8,9)),int(y+rs.randint(-8,9)),rs.uniform(-9,9));k+=1
    im.save(os.path.join(A,'board_close.png'))
if __name__=='__main__':
    for i in range(len(ADS)):sheet_(i,148,180,16,2.).save(os.path.join(A,f'ad_{i}.png'))
    close()
    print('ok')
