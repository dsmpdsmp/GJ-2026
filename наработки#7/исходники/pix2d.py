# -*- coding: utf-8 -*-
"""Рисованные 2D-спрайты в стиле игры: фигуры на сетке, объём по сферическим нормалям (4 тона), тёмная обводка.
Знаки для доски объявлений (колокол, сапог, батон, общество забывчивых) и лодка с гоблином для реки на площади.
python pix2d.py <папка исходников для png>"""
import sys,os,math,numpy as np
from PIL import Image,ImageDraw
PAL=dict(
 gold=[(120,64,22),(196,124,36),(238,184,64),(255,234,150)],
 iron=[(26,26,40),(52,54,74),(88,94,116),(140,150,166)],
 red=[(96,18,26),(150,32,36),(200,58,52),(238,112,92)],
 lea=[(56,30,20),(96,54,32),(140,84,48),(184,124,76)],
 dlea=[(36,20,14),(62,36,24),(92,56,34),(124,80,50)],
 crust=[(110,48,18),(172,84,28),(220,132,52),(246,186,98)],
 crumb=[(196,150,90),(232,196,132),(248,226,170),(255,246,214)],
 skin=[(44,82,40),(72,124,52),(110,164,70),(160,204,104)],
 eyew=[(170,170,160),(220,220,206),(248,248,236),(255,255,255)],
 dark=[(20,16,20),(34,28,32),(50,42,46),(70,60,62)],
 wood=[(70,40,22),(116,72,38),(162,108,58),(206,152,92)],
 cloth=[(70,30,50),(112,48,70),(156,72,92),(196,108,120)],
 ink=[(54,26,28),(84,34,38),(122,40,44),(160,56,58)],
 steel=[(52,56,72),(98,106,124),(150,160,174),(214,222,228)],
 rope=[(90,62,34),(140,100,56),(190,150,90),(226,196,136)],
)
OUT=(24,16,18)
class Cv:
    def __init__(s,W,H):
        s.W,s.H=W,H;s.yy,s.xx=np.mgrid[0:H,0:W]+.5;s.lab=np.full((H,W),'',object);s.tone=np.zeros((H,W),int);s.z=np.full((H,W),-1e9)
    def put(s,m,name,zi,t):
        m=m&(zi>=s.z);s.lab[m]=name;s.tone[m]=t[m] if isinstance(t,np.ndarray) else t;s.z[m]=zi
    def shade(s,nx,ny,nz,bias=0.):
        l=-.55*nx-.62*ny+.56*nz+bias;return np.digitize(l,[-.12,.36,.76])
    def ell(s,cx,cy,rx,ry,name,zi,light=True,clip=None,bias=0.):
        nx=(s.xx-cx)/rx;ny=(s.yy-cy)/ry;d=nx*nx+ny*ny;m=d<=1
        if clip is not None:m&=clip
        nz=np.sqrt(np.clip(1-d,0,1));t=s.shade(nx,ny,nz,bias) if light else np.full(m.shape,light if isinstance(light,int) and light is not True else 1)
        s.put(m,name,zi,t);return m
    def polym(s,pts):
        im=Image.new('L',(s.W,s.H),0);ImageDraw.Draw(im).polygon(pts,fill=255);return np.array(im)>0
    def poly(s,pts,name,zi,t=1):m=s.polym(pts);s.put(m,name,zi,t);return m
    def seg(s,a,b,r,name,zi,light=True,bias=0.):
        """толстый отрезок-цилиндр: объём поперёк оси"""
        ax,ay=a;bx,by=b;dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy;t=np.clip(((s.xx-ax)*dx+(s.yy-ay)*dy)/L,0,1)
        px,py=s.xx-ax-t*dx,s.yy-ay-t*dy;d=np.hypot(px,py);m=d<=r;nx,ny=px/r,py/r;nz=np.sqrt(np.clip(1-nx*nx-ny*ny,0,1))
        s.put(m,name,zi,s.shade(nx,ny,nz,bias) if light else 1);return m
    def rect(s,x0,y0,x1,y1,name,zi,t=1):m=(s.xx>=x0)&(s.xx<x1)&(s.yy>=y0)&(s.yy<y1);s.put(m,name,zi,t);return m
    def img(s,outline=True):
        o=np.zeros((s.H,s.W,4),np.uint8)
        for n in set(s.lab[s.lab!=''].ravel()):
            g=s.lab==n;p=np.array(PAL[n]);o[g,:3]=p[np.clip(s.tone[g],0,len(p)-1)];o[g,3]=255
        if outline:
            a=o[...,3]>0;e=np.zeros_like(a)
            for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):e|=np.roll(a,(dy,dx),(0,1))
            e&=~a;o[e]=OUT+(255,)
            # внутренние контуры там, где соседствуют разные материалы с разной глубиной
            zz=s.z;l=s.lab
            for dy,dx in((1,0),(0,1)):
                l2=np.roll(l,(dy,dx),(0,1));z2=np.roll(zz,(dy,dx),(0,1));b=a&np.roll(a,(dy,dx),(0,1))&(l!=l2)&(zz<z2-1.5)
                o[b,:3]=(o[b,:3]*.45).astype(np.uint8)
        return Image.fromarray(o)

# ---------------- знаки для доски объявлений
def bell():
    c=Cv(56,58)
    c.seg((28,7),(28,7),5.2,'iron',1);c.ell(28,7,2.6,2.2,'iron',2,False);c.put(((c.xx-28)**2/5.5+(c.yy-7)**2/3.2)<1,'',3,0)   # ушко
    c.lab[((c.xx-28)**2/5.5+(c.yy-7)**2/3.2)<1]='';c.z[c.lab=='']=-1e9
    body=c.polym([(28,10),(21,13),(18,22),(17,34),(12,42),(10,46),(46,46),(44,42),(39,34),(38,22),(35,13)])
    nx=(c.xx-28)/((c.yy-8)*.42+6);nz=np.sqrt(np.clip(1-nx*nx,0,1));c.put(body,'gold',4,c.shade(nx,np.full(nx.shape,-.15),nz))
    c.ell(28,46,18,3.6,'gold',5,True,bias=-.2);c.ell(28,47,4,3,'iron',3,True)
    c.seg((10,18),(46,50),3.3,'red',8);c.seg((46,18),(10,50),3.3,'red',9)
    return c.img()
def boot():
    c=Cv(50,56)
    sh=c.polym([(12,6),(30,6),(30,34),(42,38),(46,44),(46,50),(10,50),(11,30)])
    nx=(c.xx-21)/12;nz=np.sqrt(np.clip(1-nx*nx,0,1));c.put(sh,'lea',2,c.shade(nx,np.full(nx.shape,-.1),nz))
    toe=c.ell(36,44,11,7,'lea',3);c.put(toe&(c.yy<46)|sh&(c.yy>40)&(c.xx>24),'lea',3,c.shade((c.xx-36)/11,(c.yy-44)/7,np.sqrt(np.clip(1-((c.xx-36)/11)**2-((c.yy-44)/7)**2,0,1))))
    c.ell(21,7,10,3.4,'dlea',4,True,bias=.1);c.ell(21,7,7,2,'dark',5,1)
    c.rect(10,49,47,53,'dlea',4,1);c.rect(10,52,47,53,'dlea',4,0)
    c.rect(11,22,31,25,'dlea',5,1);c.rect(26,22,30,25,'gold',6,2)
    return c.img()
def loaf():
    c=Cv(72,40)
    m=c.ell(36,22,31,13,'crust',2,True,bias=.05)
    c.ell(36,30,29,6,'crust',1,True,bias=-.5)
    for i,x in enumerate((16,28,40,52)):   # надрезы: светлый мякиш в косых прорезях
        cut=c.polym([(x-5,18+2),(x-1,10),(x+4,10),(x,20)])&m
        c.put(cut,'crumb',4,2);c.put(cut&(c.xx<x-1+(c.yy-10)*-.35+3),'crumb',4,3)
        c.put(c.polym([(x-5,21),(x,21),(x+1,20),(x-4,20)])&m,'crust',5,0)
    return c.img()
def forgetful():
    """вопросительный знак сверху, снизу гоблин из игры: с молотком в руке и доской, прибитой гвоздём к голове"""
    c=Cv(70,104)
    # вопросительный знак
    pts=[(35+math.cos(a)*9,14-math.sin(a)*8) for a in np.linspace(math.pi*1.08,-math.pi*.45,14)]
    for p,q in zip(pts,pts[1:]):c.seg(p,q,3.3,'ink',2)
    c.seg(pts[-1],(35,29),3.3,'ink',2);c.ell(35,37,3.4,3.2,'ink',2)
    G=54   # верх фигуры гоблина
    # тело и шорты
    c.ell(36,G+33,15,13,'skin',3);c.ell(36,G+40,15,7,'cloth',4,True,clip=c.yy>G+37)
    for k,(x,y) in enumerate(((27,G+43),(31,G+40),(42,G+42),(46,G+39))):c.ell(x,y,2.2,1.6,'cloth',5,3)
    c.ell(22,G+46,7,3.6,'skin',2);c.ell(50,G+46,7,3.6,'skin',2)    # ступни
    # голова с ушами
    c.ell(36,G+14,11,10,'skin',6)
    c.poly([(26,G+12),(11,G+6),(25,G+18)],'skin',5,1);c.poly([(46,G+12),(61,G+6),(47,G+18)],'skin',5,2);c.poly([(24,G+13),(15,G+8),(24,G+16)],'cloth',5,1)
    for x in(32,40):c.ell(x,G+14,3.4,3.8,'eyew',7,True);c.ell(x+.6,G+14.6,1.2,1.4,'dark',8,1)
    c.seg((28,G+9),(34,G+10),.8,'dark',8,False);c.seg((38,G+10),(44,G+8),.8,'dark',8,False)   # растерянные брови
    c.seg((33,G+21),(39,G+21),.7,'dark',8,False)
    # доска на макушке и гвоздь
    c.put(c.polym([(20,G+2),(55,G-1),(56,G+5),(21,G+8)]),'wood',9,2);c.seg((22,G+6),(54,G+3),.4,'wood',10,False)
    c.seg((39,G+3),(41,G-6),1,'steel',11);c.ell(41,G-6,4,1.5,'steel',12)
    # рука с молотком
    c.seg((24,G+28),(15,G+30),3.6,'skin',8);c.ell(13,G+29,3.6,3.4,'skin',9)
    c.seg((13,G+36),(14,G+20),1.6,'wood',10);c.put(c.polym([(6,G+17),(21,G+16),(22,G+21),(8,G+22)]),'iron',11,2)
    c.seg((48,G+28),(53,G+38),3.4,'skin',7)
    return c.img()
# ---------------- лодка и гоблин для реки
def boat():
    c=Cv(64,30)
    hull=c.polym([(2,8),(62,8),(55,22),(9,22)]);nx=(c.yy-8)/14;c.put(hull,'wood',2,np.where(c.yy<11,3,np.where(c.yy<16,2,1)))
    c.rect(3,7,62,10,'wood',3,3)
    for x in(16,32,48):c.rect(x,10,x+1,21,'wood',3,0)
    c.rect(4,14,60,15,'wood',3,1);c.ell(52,6,2.2,1.6,'rope',4)
    return c.img()
def goblin():
    c=Cv(30,40)
    c.ell(15,27,7,8,'cloth',2);c.rect(9,32,13,39,'skin',1,1);c.rect(17,32,21,39,'skin',1,1)
    c.seg((9,24),(4,18),2,'skin',3);c.seg((21,24),(26,30),2,'skin',3)   # машет рукой
    c.ell(15,13,7,6.5,'skin',4);c.poly([(9,11),(1,7),(9,15)],'skin',3,1);c.poly([(21,11),(29,7),(21,15)],'skin',3,2)
    for x in(12,18):c.ell(x,12,1.8,2,'eyew',5,2);c.ell(x+.4,12.4,.8,.9,'dark',6,1)
    c.seg((12,17),(18,17),.6,'dark',6,False)
    return c.img()
if __name__=='__main__':
    D=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__))
    for n,f in(('bell2d',bell),('boot2d',boot),('loaf2d',loaf),('forget2d',forgetful),('boat2d',boat),('goblin2d',goblin)):
        f().save(os.path.join(D,n+'.png'))
    print('ok')
