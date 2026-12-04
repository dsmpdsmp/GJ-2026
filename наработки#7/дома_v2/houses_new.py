# -*- coding: utf-8 -*-
"""Дома v2: горящий дом -> догорающий полуразрушенный дом -> тлеющие руины.
Анимированные спрайты (6 кадров, как фон: bg.frame = int(tm*8)%6) + пересобранная деревня.
Пишет в отдельную папку, игру не трогает:  python houses_new.py [папка]"""
from lore3 import *
import lore3
NF=6
# ---------- материалы
mat('e_fire','8a1a12 d8401c f58a2a ffc84a fff0b0',emit=1,pri=1)
mat('emb','2a0605 5a0d0a 8e1a10 c8381a f07a28 ffc060',emit=1,pri=1)
def _cracks(P,s,thr):
    x,y,z=P[:,0],P[:,1],P[:,2];n=fbm(x*.11+z*.07,y*.11-z*.05,s);return np.abs(n-.5)<thr
def chare(P,N):
    m,_=plankt(P,N);c=_cracks(P,61,.035)&(vn(P[:,0]*.05,P[:,1]*.05+P[:,2]*.05,62)>.38);return m,np.where(c,MI['emb'],-1)
mat('charE','050407 0c0a0d 151216 221d20 332c2c 4a403c',tex=chare)
def chars_(P,N):
    m,_=plankt(P,N);c=_cracks(P,63,.022)&(vn(P[:,0]*.05,P[:,1]*.05+P[:,2]*.05,64)>.6);return m,np.where(c,MI['emb'],-1)
mat('charS','050407 0c0a0d 151216 221d20 332c2c 4a403c',tex=chars_)
def asheT(P,N):
    m,_=asht(P,N);x,y=P[:,0],P[:,1];c=(vn(x*.16,y*.16,71)>.74)&(vn(x*.6,y*.6,72)>.4);return m,np.where(c,MI['emb'],-1)
mat('ashE','0a090c 151316 221f21 343031 4c4745 6b645d',tex=asheT)
mat('sootst','0a080d 17131a 27212a 3a3138 534846 6e6254',tex=stonet)
def sootplast(P,N,burn=1.):
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0])+390;z=P[:,2];f=u%26;c=np.floor(u/26)
    m=.78+.3*fbm(u*.06,z*.06,3);b=(f<3)|(np.abs(z-33)<2)|(z>63)|((np.abs(f-3-(z-4)*.8)<1.5)&(z<33)&(c%2>0))
    st=z<9;w=(f>9)&(f<21)&(z>41)&(z<57);fr=(f>7)&(f<23)&(z>39)&(z<59)&~w;bar=(np.abs(f-15)<1)|(np.abs(z-49)<1)
    hot=h2(c,0,9)<.8*burn
    # копоть: языки над окнами и снизу вверх по стене
    soot=((f>6)&(f<24)&(z>55)&(z<57+22*fbm(u*.2,z*.03,5)+6))|(fbm(u*.05,z*.04,8)+z*.004*burn>.62)
    o=np.where(b|fr,MI['wood'],-1);m=np.where(b|fr,.75+.2*vn(u*.5,z*.2,4),m)
    o=np.where(soot&hot&~w,MI['charw'],o);m=np.where(soot&~w,m*.8,m)
    o=np.where(w,np.where(bar&(h2(c,1,4)>.5),MI['charw'],np.where(hot&(burn<1.2),MI['e_fire'],MI['void'])),o)
    if burn>1.2:o=np.where(fr&(vn(u*.4,z*.4,12)>.62),MI['emb'],o)
    m=np.where(w&hot,.55+.5*np.clip((57-z)/16,0,1)+.15*vn(u*.6,z*.6,4),m);o=np.where(st,MI['sootst'],o)
    return m,o
mat('plastF','140f15 2c2228 4c3c3a 6e5a4c 8e765c ad9374',tex=sootplast)
mat('plastC','0c090d 1d161b 342829 4c3c36 685243 846b52',tex=lambda P,N:sootplast(P,N,1.6))
def rooftS(P,N):
    m,_=rooft(P,N);s=fbm(P[:,0]*.05,P[:,1]*.05,31)>.5
    return np.where(s,m*.7,m),np.where(s&(vn(P[:,0]*.3,P[:,1]*.3,32)>.6),MI['charw'],-1)
mat('roofRS','120a10 291318 48201f 6d3327 93502f b87848',tex=rooftS)
mat('roofBS','0a0c16 161b2b 252f44 384862 526684 7a8ea4',tex=rooftS)
FIRE=[(120,22,20),(226,74,28),(247,150,42),(255,214,96),(255,248,200)]
EMB=[(70,10,10),(150,30,18),(214,70,26),(245,130,40),(255,200,110)]
# ---------- модели
def _roof(w,L,h,rise,m):
    return Pr(lambda p:np.maximum(np.maximum(np.abs(p[:,1])-L-5,h-3-p[:,2]),(p[:,2]-h)-rise*(1-np.abs(p[:,0])/(w+7)))*.6,m,(0,0,h+rise/2),math.hypot(L+5,w+rise))
def holes(pr,H):
    for c,r in H:pr=sub(pr,ell(c,r,'void'))
    return pr
def burning(w=38,L=50,h=66,rise=44,roof='roofR',seed=0):
    """целый ещё дом, крыша прогорела в двух местах, огонь из окон"""
    H=[((w*.25,-L*.35,h+rise*.6),(26,20,22)),((-w*.4,L*.3,h+rise*.45),(22,17,20))]
    o=[box((0,0,h/2),(w,L,h/2),'plastF',.4),holes(_roof(w,L,h,rise,roof+'S'),H),box((-w*.4,L*.5,h+rise*.8),(6,6,16),'sootst',.4)]
    o+=[box((0,0,h-2),(w-2,L-2,2),'lava')]   # горящий чердак, видно сквозь дыры
    for k,y in enumerate((-L*.55,-L*.2,L*.15,L*.45)):o+=[cap((-w-4,y,h-1),(0,y+2,h+rise-4-(k%2)*6),2.2,1.6,'charE'),cap((w+4,y,h-1),(0,y+2,h+rise-4),2.2,1.6,'charE')]
    o+=[cap((-2,-L-4,h+rise-6),(1,L+4,h+rise-3),2.4,2.4,'charE')]
    o+=[box((w+.3,0,14),(1,10,14),'charE',.3),box((w+.5,0,29),(1.4,12,1.6),'charw',.2)]+[box((w+.5,s*11,14),(1.4,1.6,15),'charw',.2) for s in(1,-1)]
    o+=[box((w+6,-14,1.2),(6,4,1.2),'charE',.4,rz(.6)),cap((w+3,16,1),(w+14,26,2),1.6,1.2,'charE')]
    fl=[((w*.25,-L*.35,h+rise*.5),4.2),((w*.1,-L*.15,h+rise*.7),3.2),((w*.45,-L*.6,h+rise*.3),2.8),((w*.3,-L*.5,h+rise*.45),3.0),((-w*.35,L*.3,h+rise*.45),3.6),((-w*.55,L*.45,h+rise*.2),2.4),((-w*.2,L*.15,h+rise*.6),2.6),
        ((0,-L*.05,h+rise-2),1.8),((0,L*.05,h+rise*.9),1.4),((-w*.4,L*.5,h+rise*.8+16),1.0)]
    for j,u in enumerate(-L+13+26*np.arange(4)):fl+=[((w+2,u+4,57),1.5 if j%2 else 1.2)]+([((-w-2,u+4,57),1.3)] if j%2==0 else [])
    for u in(-w+13,w-13):fl+=[((u,-L-2,57),1.6)]
    fl+=[((w+2,0,30),1.6),((w+9,-14,4),.8),((w+10,22,4),.7)]
    sm=[((w*.25,-L*.35,h+rise*.9),1.25),((-w*.35,L*.3,h+rise*.85),1.1),((0,0,h+rise+4),.9)]
    lt=[((w+40,0,40),(255,120,50),220,1.7,.28),((0,-L-40,40),(255,120,50),210,1.5,.3),((w*.2,-L*.3,h+rise+20),(255,150,60),200,1.,.3)]
    return o,fl,sm,lt
def collapsing(w=38,L=50,h=60,seed=1):
    """стены рухнули на треть, крыши нет, внутри догорает завал"""
    def wall(p):
        top=h-fbm(np.floor(p[:,1]/6)*.33+np.floor(p[:,0]/6)*.29,1.7,seed+7)*38-np.where((p[:,0]>w-8)&(p[:,1]<-L*.1)&(p[:,1]>-L*.8),44,0)-np.where((p[:,1]>L-8)&(p[:,0]>-w*.55)&(p[:,0]<w*.25),40+8*vn(p[:,0]*.2,p[:,2]*.1,3),0)
        q=np.maximum(np.abs(p[:,0])-w,np.abs(p[:,1])-L);return np.maximum(np.maximum(np.abs(q+3)-3,-p[:,2]),p[:,2]-top)*.6
    o=[Pr(wall,'plastC',(0,0,h/2),math.hypot(w,L)+h/2),box((0,0,4),(w+1.5,L+1.5,4),'sootst',.6)]
    o+=[box((0,0,9),(w-3,L-3,1),'charf',.2)]
    o+=[box((-w*.4,L*.5,h*.75),(6.5,6.5,h*.75),'sootst',.4)]            # уцелевшая труба
    o+=[cap((-w+2,-L*.55,h-8),(w*.3,-L*.3,10),2.6,1.8,'charE'),cap((-w+2,L*.1,h-14),(w*.5,L*.2,10),2.6,1.8,'charE'),
        cap((w-3,-L*.9,h-18),(-w*.2,-L*.1,10),2.4,1.6,'charE'),cap((-w*.2,L*.85,h-10),(-w*.1,0,12),2.2,1.6,'charS'),
        cap((-w+2,-L*.9,h-22),(-w+5,-L*.85,h+8),2.4,1.8,'charw'),
        cap((w-2,L*.9,h-12),(w-2,L*.9,h+6),2.4,2,'charw')]
    o+=[box((w*.1,L*.45,22),(16,20,1.6),'roofRS',.3,rx(-.55)@ry(.25))]    # обрушенный скат
    o+=[ell((w*.05,-L*.1,11),(w*.7,L*.55,9),'charE')]+rubble(seed+5,10,'sootst',18)
    o+=[box((w+8,-L*.45,3),(5,14,3),'plastC',.5,rz(.3)),cap((w+4,-L*.2,2),(w+22,-L*.35,3),2,1.6,'charS')]
    fl=[((w*.05,-L*.1,20),2.8),((-w*.25,L*.15,18),2.2),((w*.3,-L*.35,16),1.8),((w*.25,-L*.6,12),1.4),((w*.2,L*.2,18),1.5),((-w*.1,L*.6,14),1.2),((w*.45,-L*.05,12),1.1),((-w*.5,-L*.4,14),1.2)]
    sm=[((w*.05,-L*.1,30),.9),((-w*.25,L*.2,26),.7),((-w*.4,L*.5,h*1.5+4),.5)]
    lt=[((w*.1,-L*.1,40),(255,110,45),180,1.25,.25),((w+30,0,30),(255,120,50),150,.8,.2)]
    return o,fl,sm,lt
def burnt(w=44,d=48,h=62,seed=3):
    """сгоревший остов: стены стоят, крыши нет, дверь цела (дом карлика), всё тлеет"""
    tp=lambda p:h-fbm(np.floor(p[:,1]/6)*.31+np.floor(p[:,0]/6)*.27,.3+0*p[:,0],seed+11)*26
    def f(p):
        q=np.maximum(np.abs(p[:,0])-w,np.abs(p[:,1])-d)
        return np.maximum(np.maximum(np.abs(q+3)-3,-p[:,2]),p[:,2]-tp(p))*.6
    def rim(P,N):
        m,_=plankt(P,N);t=tp(P)-P[:,2];c=(t<1.4+1.8*vn(P[:,0]*.3+P[:,1]*.3,P[:,2]*.2,5))&(vn(P[:,0]*.15,P[:,1]*.15,6)>.3)
        c|=_cracks(P,66,.012)&(P[:,2]<14)
        return m,np.where(c,MI['emb'],-1)
    nm='charT%d'%seed
    if nm not in MI:mat(nm,'050407 0c0a0d 151216 221d20 332c2c 4a403c',tex=rim)
    o=[Pr(f,nm,(0,0,h/2),math.hypot(w,d)+h/2),box((0,0,5),(w+1.5,d+1.5,5),'sootst',.6),box((w+.6,0,19),(1.6,12,19),'void'),box((w+2,-5,16),(1.4,6,15),'charw',.2,rz(.5)),box((w+2,0,39),(2,14,1.8),'wood',.2)]+[box((w+2,s*13,19),(2,1.8,20),'wood',.2) for s in(1,-1)]
    o+=[box((0,0,10.5),(w-3,d-3,1),'ashE',.2)]
    for k,y in enumerate((-36,-16,6,28)):o+=[cap((-w,y,50),(w*(.9 if k%2 else .2),y+4,44+k*3),2.4,1.6,'charE' if k%2 else 'charS'),cap((-w+6,y,52),(0,y+6,76-k*4),2.2,1.4,'charS')]
    o+=[cap((w*.6,-d+3,12),(-w*.2,d*.2,12),2.6,1.8,'charE'),ell((w*.1,-d*.2,12),(w*.45,d*.35,6),'charE')]
    fl=[((w*.1,-d*.2,16),1.3),((-w*.3,d*.3,14),.9)]
    sm=[((w*.1,-d*.2,24),.8),((-w*.3,d*.3,22),.55),((w*.5,d*.6,40),.4)]
    lt=[((w*.1,-d*.2,40),(255,100,45),150,1.,.25),((w+30,0,30),(255,110,50),120,.6,.2)]
    return o,fl,sm,lt
def smoldering(w=38,L=50,seed=2):
    """стоят только камень и труба, угли под пеплом"""
    o=found(w,L,seed)
    for q in o:q.m=MI['sootst']
    o+=[box((0,0,1.5),(w-2,L-2,1.5),'ashE',.2),box((-w*.4,L*.5,22),(6.5,6.5,22),'sootst',.4),box((-w*.4,L*.5,41),(5,7,3),'sootst',.6,rz(.2))]
    o+=[cap((-w*.6,-L*.4,3),(w*.5,-L*.1,6),2.6,1.8,'charS'),cap((-w*.1,L*.1,3),(w*.6,L*.5,4),2.4,1.8,'charS'),cap((w*.2,-L*.7,2),(-w*.3,L*.3,5),2.2,1.6,'charS'),
        cap((w-2,-L+2,0),(w-4,-L+4,34),2.6,1.6,'charw'),cap((-w+3,-L+3,0),(-w+8,-L+3,26),2.4,1.4,'charw'),cap((w-2,L-2,0),(w*.3,L-4,18),2.4,1.4,'charS')]
    o+=[ell((w*.15,-L*.05,4),(w*.5,L*.4,5),'ashE'),ell((-w*.3,-L*.5,3),(10,12,4),'ashE')]+xf(rubble(seed+3,9,'sootst',16),None,(-w*.1,L*.1,0))
    fl=[((w*.15,-L*.15,6),.7),((-w*.35,-L*.5,5),.5)]
    sm=[((w*.15,-L*.05,8),.55),((-w*.3,-L*.5,6),.4),((w*.1,L*.3,6),.35),((-w*.4,L*.5,48),.3)]
    lt=[((w*.15,-L*.05,20),(255,90,40),120,.9,.25)]
    return o,fl,sm,lt

def _ln(x,fr,a,b,c):
    """петлевой шум по кадрам: целые частоты по времени"""
    T_=2*math.pi*fr/NF
    return .5+.25*np.sin(x*a+T_+c)+.15*np.sin(x*b-2*T_+c*1.7)+.1*np.sin(x*(a+b)*1.3+3*T_+c*.3)
def fire_patch(img,al,D,cx,cy,dep,sz,fr,seed):
    """языки пламени: столбцы разной высоты + отрывающиеся клочья"""
    h,w=al.shape;W=max(int(7*sz),3);Hm=13*sz;xs=np.arange(-W,W+1);e=np.clip(1-(xs/(W+.5))**2,0,1)**.7
    n=_ln(xs.astype(F32),fr,.45,1.05,seed*1.9);n2=_ln(xs.astype(F32)*.5,fr,1.9,2.6,seed*.7+3);hc=Hm*e*(.32+.75*n+.15*(n2>.75))
    for i,dx in enumerate(xs):
        X=cx+dx
        if not 0<=X<w:continue
        H=hc[i];c=e[i]
        for j in range(int(H)+1):
            Y=cy-j
            if not 0<=Y<h or D[Y,X]>dep+8:continue
            t=j/max(H,1);q=(1-t)**.8*(.35+.75*c)
            img[Y,X]=FIRE[int(np.clip(q*5.2,0,4))];al[Y,X]=255
    for k in range(3):
        t=((fr/NF)+k/3+seed*.13)%1;X=int(cx+math.sin(seed*3+k*2.1)*W*.5);Y=int(cy-Hm*(.75+.6*t));r=max(1,int(round(sz*.9*(1-t))))
        for yy in range(Y-r,Y+r+1):
            for xx in range(X-r+1,X+r):
                if 0<=yy<h and 0<=xx<w and (xx-X)**2+(yy-Y)**2*1.4<=r*r and D[yy,xx]<=dep+8:img[yy,xx]=FIRE[3 if t<.25 else 2 if t<.6 else 1];al[yy,xx]=255
# ---------- дым, искры, тление
def _disc(acc,cx,cy,r,a):
    h,w=acc.shape;x0,x1=max(int(cx-r-1),0),min(int(cx+r+2),w);y0,y1=max(int(cy-r*.85-1),0),min(int(cy+r*.85+2),h)
    if x1<=x0 or y1<=y0:return
    Y,X=np.mgrid[y0:y1,x0:x1];d=np.hypot((X+.5-cx)/r,(Y+.5-cy)/(r*.85));acc[y0:y1,x0:x1]+=a*np.clip(1.25-d,0,1)
def smoke_layer(h,w,srcs,fr,sz_px):
    """дым: 12 клубов на источник, жизнь = 3 цикла -> бесшовная петля из 6 кадров"""
    acc=np.zeros((h,w),F32);heat=np.zeros((h,w),F32);K,C=12,3
    for si,((x,y),k) in enumerate(srcs):
        Hh=sz_px*k
        for i in range(K):
            t=((i+fr*K/(NF*C))/K)%1;v=i%(K//C)
            r=(4+12*t**.8)*k*(1+.2*((v*5+si)%3))
            cx=x+(t*Hh*.55)+math.sin(t*5+v*1.7+si)*4*k*t;cy=y-t*Hh
            a=1.25*(min(t/.12,1))*(1-t)**1.1*(.95 if v%2 else .8)
            _disc(acc,cx,cy,r,a)
            if t<.3:_disc(heat,cx,cy,r*.8,(.3-t)/.3)
    return acc,heat
def sparks(img,al,srcs,fr,sz_px):
    h,w=al.shape
    for si,((x,y),k) in enumerate(srcs):
        for i in range(10):
            t=((i+fr*10/(NF*2))/10)%1;v=i%5
            X=int(round(x+math.sin(t*7+v*2.3+si)*7*k+(v-2)*3*k+t*10*k));Y=int(round(y-t*sz_px*k*.8))
            if 0<=X<w and 0<=Y<h and t<.9:img[Y,X]=EMB[4 if t<.3 else 3 if t<.6 else 2];al[Y,X]=255
def compose(s,fr,fl,sm,sp,smk=60,dark=1.,fires=()):
    """кадр: рендер сцены + дым + искры + пульс углей; возвращает RGBA"""
    img=s.render(fr,bloom=.3,vig=0).astype(F32);h,w=s.h,s.w
    obj=s.D>-9e4;fire=(img.max(-1)>150)&(img[...,0]>img[...,2]*1.6);al=(obj|fire).astype(F32)
    # свечение (bloom) за пределами модели оставляем полупрозрачным
    glow=(~obj)&(img.sum(-1)>40);al=np.where(glow&~fire,np.clip(img.sum(-1)/300,0,.6),al)
    # пульс углей
    e=np.isin(s.mat,[MI['emb'],MI['lava']])&obj
    if e.any():
        ys,xs=np.where(e);ph=fbm(xs*.09,ys*.09,77)*6.3;k=.78+.32*np.sin(fr*2*math.pi/NF+ph)
        img[ys,xs]=np.clip(img[ys,xs]*k[:,None],0,255)
    by=bayer(h,w)
    acc,heat=smoke_layer(h,w,[(s.px(P),k) for P,k in sm],fr,smk)
    d=np.clip(acc,0,1.4);step=np.floor(d*4+by*.99)/4;step=np.clip(step,0,1)
    lift=np.clip(1-(np.arange(h)[:,None]/h),0,1)[...,None]
    col=np.array([46,40,48],F32)+np.array([34,30,32],F32)*np.clip(d,0,1)[...,None]*lift
    col=np.where((by>.5)[...,None],col,col+6)
    col=col+np.clip(heat*1.4,0,1)[...,None]*np.array([130,52,24],F32)
    a=np.clip(step*.95*dark,0,.92)
    img=img*(1-a[...,None])+col*a[...,None];al=al+a*(1-al)
    img=img.astype(np.uint8);al8=(np.clip(al,0,1)*255).astype(np.uint8)
    al8=np.where(al8>235,255,(al8//32)*32).astype(np.uint8)
    for k,(P,z) in enumerate(fires):
        x,y=s.px(P);fire_patch(img,al8,s.D,x,y,P@F,z,fr,k)
    sparks(img,al8,[(s.px(P),k) for P,k in sp],fr,smk)
    return np.dstack([img,al8])
def scene_for(o,fl,sm,lt,W=300,H=340,ox=150,oy=250,yaw=0.,amb=(78,74,108)):
    s=Scene(W,H,ox,oy);s.vhi=(200,200,220);M=rz(yaw)
    s.add(o,(0,0,0),yaw,sc=1.)
    for P,c,r,k,f in lt:s.light(M@V(*P),c,r,k,False,f)
    s.bake(amb,(.2,-1,.7),(120,78,70));sm=[(M@V(*P),k) for P,k in sm];s.fires=sorted([(M@V(*P),z) for P,z in fl],key=lambda q:q[0]@F);return s,sm
VARIANTS=[('дом_горит',lambda:burning(),0.,'roofR',dict(smk=95)),('дом_горит_2',lambda:burning(34,44,60,40,'roofB',1),math.pi/2,'',dict(smk=90)),
          ('дом_догорает',lambda:collapsing(),0.,'',dict(smk=75)),('дом_догорает_2',lambda:collapsing(34,44,54,4),math.pi/2,'',dict(smk=70)),
          ('дом_сгорел',lambda:burnt(),0.,'',dict(smk=70)),
          ('руины_тлеют',lambda:smoldering(),0.,'',dict(smk=60,dark=.75)),('руины_тлеют_2',lambda:smoldering(34,44,5),math.pi/2,'',dict(smk=55,dark=.75))]

# ---------- деревня целиком (формат игры: village.png 6 кадров по вертикали + depth/light/walk + fires)
def village_v2():
    n,m=22,18;s=outdoor(n,m,'ash');s.plane('z',.05,lambda x,y,z:(fbm(x*.012+3,y*.012,23)+.12*(np.hypot(x-11*T,y-9*T)>9*T)>.55),'grass');s.plane('z',.08,lambda x,y,z:np.abs(y-9.6*T-30*np.sin(x*.007))<30+16*fbm(x*.03,y*.03,3),'dirt')
    B=[(burnt(),3,6,0.),(burning(36,44,62,42,'roofR'),12,2,math.pi/2),
       (collapsing(44,42,56,1),17,5.2,0.),(smoldering(56,44,2),6.6,13.4,0.),(smoldering(48,50,4),15.4,14.4,0.),(collapsing(36,34,50,4),6.8,2.2,0.),(smoldering(40,40,6),1.8,15.2,0.)]
    s.fires=[];s.smk=[];s.spk=[];s.gfires=[]
    for k,((o,fl,sm,lt),x,y,yaw) in enumerate(B):
        pos=V(x*T,y*T,0);M=rz(yaw)
        s.plane('z',.12,lambda a,b,z,x=x,y=y:(np.abs(a-x*T)<62)&(np.abs(b-y*T)<58)&(fbm(a*.05,b*.05,k+40)>.42),'charf')
        s.add(o,(x*T,y*T,0),yaw,sc=1.)
        s.fires+=[(M@V(*P)+pos,z) for P,z in fl];sm=[(M@V(*P)+pos,kk) for P,kk in sm];s.smk+=sm;s.spk+=sm[:2]
        for P,c,r,kk,f in lt:s.light(M@V(*P)+pos,c,r,kk,False,f)
        P,z=max(fl,key=lambda q:q[1]);s.gfires.append([float(c) for c in (M@V(*P)+pos)[:2]]+[float(min(P[2],40))])
    s.fires.sort(key=lambda q:q[0]@F)
    s.add(wellp(True),(11*T,9*T,0),.3,sc=1.)
    for x,y,sd in((5,.2,2),(9,-.4,3),(17,-.2,5),(20.6,1,6),(8,17.4,8),(12,17.6,9),(19.5,17,10),(21.4,11,11),(.4,10.5,12),(.2,1.6,13)):
        o,_=tree(80,9,sd,6)
        for q in o:q.m=MI['charw'] if sd%3 else q.m
        s.add(o,(x*T,y*T,0),sd*1.3,sc=.9)
    for k,(x,y,z,h) in enumerate(((18.2,12.2,10,15),(19.0,11.8,7,9),(17.7,12.9,8,7),(18.9,12.9,6,6))):s.add([ell((0,0,h*.35),(z*1.3,z*1.1,h*.75),'mstone')],(x*T,y*T,0),k,sc=1.)
    for i,(x,y) in enumerate(((8.4,7),(13.6,11.6),(9.6,11.8),(16,9.2),(5.6,9.6))):s.add(lay(goblin) if i%2 else bones(i+3,8),(x*T,y*T,0),i*1.3);blood(s,x,y,20,i)
    for x,y in((14,7.4),(8,10.6),(5.4,3.8)):s.add(rubble(int(x),8,'mstone',12),(x*T,y*T,0));s.add(crate(),((x+.5)*T,y*T,0),.4)
    s.add(wagon(),(20*T,9.4*T,0),math.pi-.1,sc=.8)
    s.tufts(1600,lambda x,y:fbm(x*.02,y*.02,3)>.45,'grass',7,4);s.outdoor=(.16,.13,.16);s.bake((78,74,108),(.2,-1,.7),(120,78,70));return s
def save_village(D,name='village'):
    import lore2 as L2
    s=village_v2();fr=[compose(s,i,None,s.smk,s.spk,smk=80,fires=s.fires)[...,:3] for i in range(NF)]
    q,pal=quant(fr[0],150);w,h=s.w,s.h;strip=Image.new('RGB',(w,h*NF))
    for i,f in enumerate(fr):strip.paste(quant(f,0,pal)[0].convert('RGB'),(0,i*h))
    strip.quantize(256,kmeans=0,dither=0).convert('RGB').save(os.path.join(D,name+'.png'),optimize=True)
    dep=np.where(s.D<-9e4,-400,s.D);d16=np.clip((dep+400)/2400*65535,0,65535).astype(np.uint16);im=np.zeros((h,w,3),np.uint8);im[...,0]=d16>>8;im[...,1]=d16&255;Image.fromarray(im).save(os.path.join(D,name+'_depth.png'))
    WX,WY=s.rn*T,s.rm*T;r=3.;nx,ny=int(WX/r),int(WY/r);occ=s.vg[40:40+nx,40:40+ny,3:9].any(2);occ[:2]=occ[-2:]=True;occ[:,:2]=occ[:,-2:]=True;o2=occ.copy()
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):o2|=np.roll(occ,(dx,dy),(0,1))
    wk=(~o2).T;st=(18.4,9.4);rr=np.zeros_like(wk);qq=np.argwhere(wk);k=qq[np.abs(qq-[int(st[1]*T/3),int(st[0]*T/3)]).sum(1).argmin()];rr[tuple(k)]=1
    while 1:
        g=rr.copy();g[1:]|=rr[:-1];g[:-1]|=rr[1:];g[:,1:]|=rr[:,:-1];g[:,:-1]|=rr[:,1:];g&=wk
        if (g==rr).all():break
        rr=g
    Image.fromarray((rr*255).astype(np.uint8)).save(os.path.join(D,name+'_walk.png'))
    gx,gy=np.meshgrid((np.arange(int(WX/12))+.5)*12,(np.arange(int(WY/12))+.5)*12);P=np.stack([gx.ravel(),gy.ravel(),np.full(gx.size,14)],-1).astype(F32);N=np.zeros_like(P);Lc=np.zeros((len(P),3),F32)+V(*s.ambc)/255*.85
    for Lp,col,rad,kk,sh,f in s.lights:
        d=Lp-P;rd=ln(d);att=np.clip(1-rd/rad,0,1)**1.5*kk*.85;Lc+=(att*(s.vis(P,N,Lp,rad,20) if sh else 1))[:,None]*col
    Lc+=V(*s.outdoor);Lc=np.clip(.32+1.0*(1-np.exp(-1.5*Lc)),0,1);Image.fromarray((Lc.reshape(gx.shape+(3,))*255).astype(np.uint8)).save(os.path.join(D,name+'_light.png'))
    J={name:dict(w=w,h=h,ox=s.ox,oy=s.oy,wx=float(WX),wy=float(WY),fires=s.gfires)}
    json.dump(J,open(os.path.join(D,'rooms_'+name+'.json'),'w'),ensure_ascii=False);return J
CW,CH,AX,AY=300,340,150,250
def render_variant(i):
    name,fn,yaw,_,kw=VARIANTS[i];o,fl,sm,lt=fn();s,smw=scene_for(o,fl,sm,lt,CW,CH,AX,AY,yaw)
    sp=smw[:2];return name,[compose(s,f,fl,smw,sp,fires=s.fires,**kw) for f in range(NF)]
if __name__=='__main__':
    from multiprocessing import Pool
    out=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','дома_v2');os.makedirs(out,exist_ok=True)
    only=sys.argv[2:]
    with Pool(4) as p:R=p.map(render_variant,[i for i,v in enumerate(VARIANTS) if not only or v[0] in only])
    if not only or 'village' in only:print(save_village(out))
    for name,frs in R:
        st=np.concatenate(frs,1);Image.fromarray(st,'RGBA').save(os.path.join(out,name+'.png'),optimize=True);print(name,st.shape)
