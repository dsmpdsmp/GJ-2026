# -*- coding: utf-8 -*-
"""Большая доска объявлений: атлас бумажек для модели."""
from lore2 import *
from PIL import ImageDraw
BW,BZ0,BZ1=38,12,58;AW,AH=BW*2,int((BZ1-BZ0)*.866)
# код -> (материал, яркость)
CODE={0:(None,1),1:(None,.42),2:('white',.92),3:('bone',.86),4:('tan',.95),5:('white',.7),6:('dleather',.5),7:('dred',.9),8:('red',1.2),9:('gold',1.1),10:('skin',1.),11:('black',.9),12:('blue',1.1),13:('green',1.),14:('paleskin',1.),15:('leather',.9),16:('tan',.62)}
def atlas():
    im=Image.new('L',(AW,AH),0);d=ImageDraw.Draw(im);rs=np.random.RandomState(12)
    def paper(cx,cy,w,h,c,a,kind):
        ca,sa=math.cos(a),math.sin(a);q=lambda x,y:(cx+x*ca-y*sa,cy+x*sa+y*ca);P=[q(-w/2,-h/2),q(w/2,-h/2),q(w/2,h/2),q(-w/2,h/2)]
        if rs.rand()<.35:P[2:3]=[q(w/2,h/2-3),q(w/2-3,h/2)]
        d.polygon([(x+1,y+1) for x,y in P],fill=1);d.polygon(P,fill=c,outline=6 if rs.rand()<.3 else 16);ln_=lambda x0,x1,y,f=6:d.line([q(x0,y),q(x1,y)],fill=f)
        y=-h/2+2.5;hc=[6,7,7,12,13][rs.randint(5)];ln_(-w/2+2.5,w/2-2.5,y,hc);y+=2
        if kind and h>13:
            x,yy=int(cx),int(cy-h/2+8);f=[7,8,12,13,15,11,9][rs.randint(7)]
            if kind==1:d.ellipse((x-2,yy-2,x+2,yy+2),fill=f);d.point((x-1,yy-3),fill=f);d.point((x+1,yy-3),fill=f)
            elif kind==2:d.line((x,yy-3,x,yy+3),fill=f);d.line((x-2,yy+1,x+2,yy+1),fill=f)
            elif kind==3:d.rectangle((x-3,yy-2,x+3,yy+2),outline=f);d.point((x,yy),fill=f)
            elif kind==4:d.polygon([(x,yy-3),(x+3,yy+3),(x-3,yy+3)],fill=f)
            else:d.line((x-2,yy-2,x+2,yy+2),fill=f);d.line((x-2,yy+2,x+2,yy-2),fill=f)
            y=-h/2+13
        while y<h/2-1.5:ln_(-w/2+2,w/2-2-rs.randint(0,max(1,int(w/3))),y);y+=2
        d.point(q(0,-h/2+1),fill=[8,9,11][rs.randint(3)])
    pts=[(x,y) for y in range(4,AH,8) for x in range(5,AW,9)];rs.shuffle(pts)
    for x,y in pts:paper(x+rs.randint(-3,4),y+rs.randint(-3,4),rs.randint(8,13),rs.randint(9,14),[2,2,3,3,4,5,14][rs.randint(7)],rs.uniform(-.22,.22),rs.randint(0,6))
    for x,y in((10,10),(66,11),(11,30),(65,30)):paper(x,y,rs.randint(13,16),rs.randint(15,18),[2,3,4][rs.randint(3)],rs.uniform(-.12,.12),rs.randint(1,6))
    X,Y=AW//2-13,1;d.rectangle((X+1,Y+1,X+27,Y+37),fill=1);d.rectangle((X,Y,X+26,Y+36),fill=2);d.rectangle((X,Y,X+26,Y+36),outline=15)
    G={'П':('###','#.#','#.#','#.#','#.#'),'Р':('##.','#.#','##.','#..','#..'),'О':('###','#.#','#.#','#.#','###'),'А':('.#.','#.#','###','#.#','#.#'),'Л':('.##','#.#','#.#','#.#','#.#')}
    for i,ch in enumerate('ПРОПАЛ'):
        for j,r in enumerate(G[ch]):
            for k,v in enumerate(r):
                if v=='#':d.point((X+2+i*4+k,Y+3+j),fill=7)
    cx=X+13;d.rectangle((cx-7,Y+10,cx+7,Y+25),fill=12,outline=11);d.rectangle((cx-6,Y+22,cx+6,Y+24),fill=14);d.ellipse((cx-4,Y+12,cx+4,Y+22),fill=10);d.rectangle((cx-4,Y+12,cx+4,Y+13),fill=11);d.line((cx-4,Y+14,cx+4,Y+14),fill=9);d.rectangle((cx-3,Y+20,cx+3,Y+22),fill=11);d.point((cx-2,Y+17),fill=11);d.point((cx+2,Y+17),fill=11)
    d.line((X+5,Y+28,X+21,Y+28),fill=6);d.rectangle((X+5,Y+31,X+19,Y+33),fill=7);d.rectangle((X+21,Y+31,X+23,Y+33),fill=8)
    return np.array(im)[:,::-1]
AT=atlas()
def bbt(P,N):
    m,o=plankt(P,N);m=np.asarray(m,F32)*.8;x=np.clip((P[:,1]+BW).astype(int),0,AW-1);y=np.clip(((BZ1-P[:,2])*.866).astype(int),0,AH-1);c=np.where(N[:,0]>.7,AT[y,x],0);o=np.full(len(P),-1)
    for k,(mt,v) in CODE.items():
        s=c==k
        if k==0:continue
        if mt:m[s]=v;o[s]=MI[mt]
        else:m[s]=v
    return m*np.where(c>0,.9+.2*vn(P[:,1]*.35,P[:,2]*.35,9),1),o
mat('bboard','130b0d 271617 43291f 653e29 8a5b38 b0804f',tex=bbt)
def notet(P,N): return np.where((np.floor(P[:,2])%3==0)&(N[:,0]>.5),.45,1.),None
for n,r in(('noteA','231f2e 4b4654 7f7a7c b5ad9f ddd3b8 f7efd5'),('noteB','21161c 4a332f 7d6049 b3976b dcc795 f5ebc4')):mat(n,r,tex=notet)
def board():
    W=BW;o=[cap((-1,s*(W+2),0),(-1,s*(W+2),72),2.8,2.5,'wood') for s in(1,-1)]
    o+=[box((-1,0,(BZ0+BZ1)/2),(2,W,(BZ1-BZ0)/2),'bboard'),box((0,0,BZ1+1.5),(3,W+4,1.7),'wood',.4),box((0,0,BZ0-1.5),(3,W+3,1.7),'wood',.4)]
    o+=[box((5,0,72),(8,W+7,1.3),'plank',.3,ry(.5)),box((-8,0,72),(8,W+7,1.3),'plank',.3,ry(-.5)),cap((-1.5,-W-8,76),(-1.5,W+8,76),1.5,1.5,'wood')]
    rs=np.random.RandomState(3);N=lambda y,z,w,h,a,x=3.6:box((x,y,z),(.5,w,h),('noteA','noteB')[rs.randint(2)],.1,rx(a))
    o+=[N(y,BZ0-3-k%2,3+k%2,4.5+k%2*1.5,rs.uniform(-.2,.2)) for k,y in enumerate((-31,-21,-9,4,16,29))]          # свисают снизу
    o+=[N(y,BZ1,3+k%2,4,rs.uniform(-.2,.2)) for k,y in enumerate((-29,-19,20,31))]                           # на верхней раме
    o+=[N(s*(W+2),z,2.8,4,rs.uniform(-.25,.25),2.6) for s in(1,-1) for z in(22,36,50)]                              # на столбах
    for s in(1,-1):o+=[cap((3,s*(W+2),67),(8,s*(W+2),67),.9,.9,'dsteel'),box((8,s*(W+2),62),(1.8,1.8,2.6),'e_yel'),cone((8,s*(W+2),64),(8,s*(W+2),67),2.8,.8,'dsteel')]
    return o
def litter(s,x,y):
    """опавшие листки у подножия"""
    rs=np.random.RandomState(8)
    for k in range(6):s.add(lore._Lay([box((0,0,.8),(3.2,2.3,.4),('white','bone','tan')[k%3],0,rz(rs.uniform(0,3)))]),((x+rs.uniform(-.4,1.0))*T,(y+rs.uniform(-.4,1.0))*T,0),sc=1.)
