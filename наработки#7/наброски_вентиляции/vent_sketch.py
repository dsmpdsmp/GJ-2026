# -*- coding: utf-8 -*-
"""НАБРОСКИ: маленькая вентиляция главы 2 + герои, ползущие по ней.
В игру ничего не пишет: только PNG в эту папку.
запуск (из этой папки):  <python с numpy> vent_sketch.py [vent] [crawl]"""
import os,sys,math
HERE=os.path.dirname(os.path.abspath(__file__));SRC=os.path.join(HERE,'..','исходники')
sys.path.insert(0,SRC);os.chdir(SRC)
from lore4 import *
import lore2
from chars import pose
from PIL import Image,ImageDraw,ImageFont
FN=ImageFont.truetype(os.path.join(SRC,'pixel.ttf'),16);FN8=ImageFont.truetype(os.path.join(SRC,'pixel.ttf'),8)
HEROES=['fighter','paladin','barbarian','rogue','mage','cleric','ranger','necro']
NAMES=dict(fighter='ВОИН',paladin='ПАЛАДИН',barbarian='ВАРВАР',rogue='ПЛУТ',mage='МАГ',cleric='ЖРЕЦ',ranger='СЛЕДОПЫТ',necro='НЕКРОМАНТ')
# ---------------- ползущий герой
PITCH=1.32   # наклон тела вперёд (pi/2 = плашмя)
M=ry(PITCH);TT=V(-20,0,4.2)
def to_model(w,bob=0.):   # мировая точка -> координаты модели (hands() сам добавляет bob)
    return tuple(M.T@(V(*w)-TT)-V(0,0,bob))
def crawl_pose(i,n=6):
    a=i*2*math.pi/n;b=abs(math.sin(a))*.6
    rh=to_model((18+10*math.sin(a),-9,2.2+1.5*max(0,math.cos(a))),b)
    lh=to_model((18-10*math.sin(a),9,2.2+1.5*max(0,-math.cos(a))),b)
    dw=tuple(M.T@V(-.9,-.35,.12))   # оружие тащится вдоль тела назад
    return pose(bob=b,rh=rh,rw=dw,lh=lh,lw=tuple(M.T@V(-.9,.35,.12)),t=a,ph=None),a
def crawler(key,i,n=6):
    f=lore2.SM[key][0];p,a=crawl_pose(i,n);o=f(p)
    # ноги: колени поочерёдно подтягиваются (сдвиг по полу)
    return xf(o,M,TT+V(0,math.sin(a)*.8,0))
def crawl_sheet(key,n=6,cell=72,sc=CS):
    im=Image.new('RGBA',(cell*n,cell*4))
    for j,d in enumerate(('SE','SW','NW','NE')):
        for i in range(n):im.paste(Image.fromarray(sprite(crawler(key,i,n),cell,cell,cell//2,int(cell*.62),sc,3,YAW[d],tilt=.1 if d[0]=='N' else -.16)),(i*cell,j*cell))
    return key,im
# ---------------- маленькая вентиляция
def vent_small(n=18,m=1.2,H=24,party=()):
    s=Scene(int((n+m)*32+64),int(H+(n+m)*16+54),int(m*32+32),H+8);room(s,n,m,H,'dsteel','dsteel');s.rn,s.rm=n,m;s.vhi=(n*T+40,m*T+40,150);W=m*T
    IN=lambda x,y:(x>0)&(x<n*T)&(y>0)&(y<W)
    # рёбра-шпангоуты каждые 1.5 клетки: по полу, задней стене, потолку и передней кромке
    for k in np.arange(.75,n,1.5):
        X=k*T
        s.plane('y',.4,lambda x,y,z,X=X:(np.abs(x-X)<2.2)&(z>=0)&(z<H),'rust')
        s.plane('z',.25,lambda x,y,z,X=X:(np.abs(x-X)<2.2)&IN(x,y),'rust')
    # потолок: только узкая полоса у задней стены (передняя часть «срезана», чтобы видеть героев)
    s.plane('z',H,lambda x,y,z:(x>-16)&(x<n*T)&(y>-16)&(y<W*.28),'dsteel')
    s.plane('z',H+.3,lambda x,y,z:(x>0)&(x<n*T)&(np.abs(y-W*.28)<1.6),'rust')
    for k in np.arange(.75,n,1.5):s.plane('z',H+.4,lambda x,y,z,X=k*T:(np.abs(x-X)<2.2)&(y>-16)&(y<W*.28),'rust')
    # передняя низкая стенка-бортик (край трубы)
    s.plane('y',W,lambda x,y,z:(x>0)&(x<n*T)&(z<0)&(z>-14),'dsteel')
    s.plane('z',.5,lambda x,y,z:(x>0)&(x<n*T)&(np.abs(y-W+2.5)<2.5),'rust')
    # болты на задней стене
    for k in np.arange(.75,n,.375):s.plane('y',.6,lambda x,y,z,X=k*T:(np.hypot(x-X,z-H*.5)<1.3),'gold' if False else 'steel')
    # решётки в полу (через них видно красный свет зала внизу)
    G=[n*.22,n*.45,n*.68,n*.88]
    for x in G:grate(s,x,m/2,w=min(16,W*.32))
    # тёмный вход слева
    s.plane('x',.5,lambda x,y,z:(np.abs(y-W/2)<W*.36)&(z<H*.8),'void');s.light((24,W/2,18),(120,140,200),70,.5,False)
    for i,x in enumerate((n*.12,n*.36,n*.58,n*.8)):
        s.add(bones(i+3,3) if i%2 else rubble(i,5,'rust',6),(x*T,(.25 if i%2 else .78)*W,0),shadow=False)
    s.plane('z',.2,lambda x,y,z:(fbm(x*.02,y*.05,9)>.62)&IN(x,y),'slime')
    for x,key,fr in party:s.add(crawler(key,fr),(x*T,W/2,0),0.,sc=CS)
    for x in(n*.12,n*.56,n*.95):s.light((x*T,W*.5,H-4),(150,170,230),130,.7,False)
    s.bake((62,66,96));return s,dict(bloom=.5,vig=0)
def job_vent(a):
    tag,kw=a;s,k=vent_small(**kw);r=s.render(0,**k)
    im=r if isinstance(r,Image.Image) else Image.fromarray(r)
    im.convert('RGB').save(os.path.join(HERE,'_'+tag+'.png'));return tag
def lbl(d,xy,t,c=(230,214,170),f=None):d.fontmode='1';d.text(xy,t,fill=c,font=f or FN)
def make_sheet():
    BG=(14,11,20);old=Image.open(os.path.join(SRC,'..','игра','assets','vent.png')).convert('RGB');old=old.crop((0,0,old.width,old.height//6))
    A=Image.open(os.path.join(HERE,'_A.png'));B=Image.open(os.path.join(HERE,'_B.png'))
    W=max(old.width,A.width)+40;rows=[('БЫЛО: 26x3 клетки, высота 46',old),('ВАРИАНТ А: 18x0.8 клетки, высота 22 (впритык, только ползком)',A),('ВАРИАНТ Б: 18x1.0 клетки, высота 24',B)]
    k=2;cell=72;H=sum(im.height for _,im in rows)+40*len(rows)+60
    cr=[Image.open(os.path.join(HERE,'ползание_'+h+'.png')) for h in HEROES]
    ch=cell*k*2+12;H+=60+ch*len(HEROES)
    sh=Image.new('RGB',(W*k,H*k//k+ch*0),BG);sh=Image.new('RGB',(max(W*k,220+cell*12*k+20),(H-ch*len(HEROES)-60)*k+2000+ch*len(HEROES)),BG);d=ImageDraw.Draw(sh)
    lbl(d,(20,14),'ВЕНТИЛЯЦИЯ ГЛАВЫ 2: НАБРОСКИ',(255,190,90),FN);y=50
    for t,im in rows:
        lbl(d,(20,y),t);y+=26;sh.paste(im.resize((im.width*k//2*2//2*1,im.height),0) if False else im.resize((im.width*k,im.height*k),0),(20,y));y+=im.height*k+14
    for t,im in(('А',A),('Б',B)):
        lbl(d,(20,y),'КРУПНО: ОТРЯД В ВАРИАНТЕ '+t+' (x6)',(255,190,90));y+=30
        z=im.crop((20,10,300,160)).resize((280*6,150*6),0);z.save(os.path.join(HERE,'крупно_'+('A' if t=='А' else 'B')+'.png'))
        sh.paste(z,(20,y));y+=z.height+20
    lbl(d,(20,y+10),'ПОЛЗАНИЕ: 6 КАДРОВ x 4 НАПРАВЛЕНИЯ, ИГРОВОЙ МАСШТАБ x2',(255,190,90));y+=50
    for h,im in zip(HEROES,cr):
        lbl(d,(20,y+cell-8),NAMES[h])
        for r in range(2):
            row=Image.new('RGBA',(cell*12,cell),(30,26,40,255))
            for q in range(2):j=r*2+q;row.alpha_composite(im.crop((0,j*cell,cell*6,(j+1)*cell)),(q*cell*6,0))
            sh.paste(row.convert('RGB').resize((row.width*k,row.height*k),0),(220,y));y+=cell*k
        y+=12
    sh=sh.crop((0,0,sh.width,y+20));sh.save(os.path.join(HERE,'вентиляция_наброски.png'))
if __name__=='__main__':
    from multiprocessing import Pool
    only=sys.argv[1:] or ['vent','crawl']
    with Pool(8) as P:
        if 'crawl' in only:
            S=dict(P.map(crawl_sheet,HEROES))
            for k,im in S.items():im.save(os.path.join(HERE,'ползание_'+k+'.png'))
        if 'vent' in only:
            party=[(1.3,'fighter',0),(2.2,'mage',2),(3.1,'barbarian',4)]
            P.map(job_vent,[('A',dict(n=18,m=.8,H=22,party=party)),('B',dict(n=18,m=1.0,H=24,party=party))])
        if 'sheet' in only:make_sheet()
    print('ok')
