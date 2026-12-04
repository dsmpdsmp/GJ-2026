# -*- coding: utf-8 -*-
"""Дома v3: славянская сожжённая деревня. Мазанки (хаты) и кирпичные дома, объёмный огонь,
наполнение деревни (куры, заборы, огороды, разграбленное добро) и декорации культистов.
Пишет в отдельную папку, игру не трогает:  python slav_new.py [папка] [имена...]"""
from lore3 import *
import cult_new as CN
from cult_new import rune
NF=6
# ================= материалы
def _mazt(P,N,soot=0.):
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0])+400;z=P[:,2]
    m=.88+.22*(fbm(u*.09,z*.09,3)-.5)+.1*(vn(u*.7,z*.7,4)-.5)
    crack=np.abs(fbm(u*.05+2,z*.05,5)-.5)<.012;m=np.where(crack,.55,m)
    clay=(fbm(u*.06+9,z*.07,6)>.66)|(z<6.5)              # отвалившаяся побелка и завалинка
    o=np.where(clay,MI['clay'],-1);m=np.where(z<6.5,.7+.2*vn(u*.3,z,7),m)
    if soot>0:   # плавная копоть: затемнение градиентом снизу вверх и шлейфы над окнами
        g=np.clip((fbm(u*.03,z*.035,8)*.6+z/52*.55)*soot-.35,0,1)
        st=np.clip(1-np.abs(((u+6)%32)-16)/(5+z*.12),0,1)*np.clip((z-18)/16,0,1)*soot*.7
        a=np.clip(g+st,0,1.2);m=m*(1-.72*np.clip(a,0,1));o=np.where(a>1.15,MI['soot'],o)
    return m,o
mat('clay','1a0f0c 37211a 5a3826 7f553a a2744f c39a6e')
mat('soot','07060a 0f0c11 19141a 251e23 342a2d 463a38')
mat('mazan','2a2328 4f4548 7d7370 a9a097 cfc8b8 ebe6d6',tex=_mazt)
mat('mazanS','2a2328 4f4548 7d7370 a9a097 cfc8b8 ebe6d6',tex=lambda P,N:_mazt(P,N,1.))
mat('mazanB','2a2328 4f4548 7d7370 a9a097 cfc8b8 ebe6d6',tex=lambda P,N:_mazt(P,N,1.75))
def _tht(P,N,burn=0.):
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0])*1.+P[:,0]*.3;z=P[:,2]
    m=.84+.62*(vn(u*1.6,z*.09,11)-.5)+.22*(fbm(u*.08,z*.08,12)-.5);m=np.where((z%9)<1.,m*.82,m)
    o=np.where(fbm(u*.05,z*.06,13)>.64,MI['thatchO'],-1)
    if burn>0:
        g=np.clip((fbm(P[:,0]*.04+3,P[:,1]*.04,14)-.62+.1*burn)*4,0,1);m=m*(1-.8*g);o=np.where(g>.97,MI['thatchO'],o)
        e=(g>.9)&(np.abs(fbm(P[:,0]*.15,P[:,1]*.15,15)-.5)<.015*(burn-1));o=np.where(e,MI['emb'],o)
    return m,o
mat('thatchO','100d0c 211c17 352d23 4b4130 625540 7a6c52')
mat('thatch','1a130c 3a2a16 5e4524 846634 a8884a cbb06a',tex=_tht)
mat('thatchS','1a130c 3a2a16 5e4524 846634 a8884a cbb06a',tex=lambda P,N:_tht(P,N,1.))
mat('thatchB','1a130c 3a2a16 5e4524 846634 a8884a cbb06a',tex=lambda P,N:_tht(P,N,2.))
def _rbt(P,N,soot=0.):
    m,o=brickt(P,N,7.,15.);o=np.where(o==MI['moss'],-1,o);z=P[:,2]
    if soot>0:
        u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0])
        s=(fbm(u*.04,z*.05,8)+z*.006*soot>.8-.25*soot)|((np.abs(((u+400+6)%30)-15)<6+z*.08)&(z>28)&(fbm(u*.2,z*.05,9)>.5-.2*soot))
        o=np.where(s,MI['soot'],o)
    return m,o
mat('rbrick','1a0b0b 3a1713 5e2619 863a22 a8552e c87a48',tex=_rbt)
mat('rbrickS','1a0b0b 3a1713 5e2619 863a22 a8552e c87a48',tex=lambda P,N:_rbt(P,N,.7))
mat('shut','0b1020 15213a 223560 2f4c84 4a6ca4 7a98c4',tex=plankt)
mat('shutS','08080f 101522 1a2338 26334e 344462 4a5a78',tex=plankt)
mat('e_fire','8a1a12 d8401c f58a2a ffc84a fff0b0',emit=1,pri=1)
mat('emb','1c0504 34080a 4e0f0c 6e1a10 943018 b4501f',emit=1,pri=1)
def _cr(P,s,thr): x,y,z=P[:,0],P[:,1],P[:,2];return np.abs(fbm(x*.11+z*.07,y*.11-z*.05,s)-.5)<thr
mat('charE','050407 0c0a0d 151216 221d20 332c2c 4a403c',tex=lambda P,N:(plankt(P,N)[0],np.where(_cr(P,61,.035)&(vn(P[:,0]*.05,P[:,1]*.05+P[:,2]*.05,62)>.5),MI['emb'],-1)))
mat('charS','050407 0c0a0d 151216 221d20 332c2c 4a403c',tex=lambda P,N:(plankt(P,N)[0],np.where(_cr(P,63,.02)&(vn(P[:,0]*.05,P[:,1]*.05+P[:,2]*.05,64)>.62),MI['emb'],-1)))
def _ashE(P,N):
    m,_=asht(P,N);x,y=P[:,0],P[:,1];c=(vn(x*.16,y*.16,71)>.78)&(vn(x*.6,y*.6,72)>.5);return m,np.where(c,MI['emb'],-1)
mat('ashE','0a090c 151316 221f21 343031 4c4745 6b645d',tex=_ashE)
mat('sootst','0a080d 17131a 27212a 3a3138 534846 6e6254',tex=stonet)
def _wattle(P,N):
    u=np.where(np.abs(N[:,0])>np.abs(N[:,1]),P[:,1],P[:,0])+300;z=P[:,2];k=np.floor(z/3.2)
    w=np.sin((u/7+k)*math.pi);m=.75+.35*w*np.where(k%2,1,-1)+.15*vn(u*.5,z*.5,3);m=np.where((z%3.2)<.7,.35,m)
    return m,None
mat('wattle','140d0b 2b1d16 47321f 654a2c 87683c a88a52',tex=_wattle)
mat('wattleC','0a0709 151012 211a1a 302624 433530 584840',tex=_wattle)
def _beds(P,N):
    x,y=P[:,0],P[:,1];r=np.sin(x*.42+fbm(x*.02,y*.02,3)*2)            # грядки
    tr=fbm(x*.05+9,y*.05,81)>.5                                          # вытоптано
    m=np.where(tr,.7+.3*(fbm(x*.2,y*.2,82)-.5),.85+.35*r);return m,np.where((r<-.6)&~tr,MI['soilD'],-1)
mat('soilD','08060a 120d10 1e1716 2b221d 3b2f26 4e3f31')
mat('beds','0d0a0c 1a1416 2d2320 43352a 5c4a36 776146',tex=_beds)
mat('feath','2c2630 5a525a 8c8484 b8b0a8 dcd6c8 f4f0e6')
mat('chickB','170d0a 34190f 5a2c16 82451f a8652c c88a44')
mat('comb','3a0608 6e0b10 a3141a d02a24 ee5038 ff8a5a')
mat('beak','2a1a06 5a3a0a 8f6212 c49222 e8bc3a fae070')
mat('potc','1c0e0a 3c1d12 63321c 8c4c28 b06a38 cf8c50')
mat('cloth','12080e 2a0f18 4a1622 6e2028 92322e b45038',tex=lambda P,N:(np.ones(len(P)),np.where((np.floor((P[:,0]+99)/4)+np.floor((P[:,1]+99)/4))%2>0,MI['white'],-1)))
mat('sack','1a1410 352a1f 54442f 766040 98804f b8a06a')
mat('grain','2a1c08 54380e 80581a a8802c cca448 ecd078')
mat('cbanner','09070a 141015 211a20 2f262c 41353a 574849',tex=lambda P,N:(.92+.1*np.sin(P[:,1]*.6+P[:,2]*.05),np.where(rune(P[:,1],P[:,2],P[:,2].max() if False else 0,1.6,1.1)&(np.abs(P[:,0])<9),MI['e_or'],-1)))
FIRE=[(70,12,14),(150,28,18),(214,62,22),(244,118,32),(255,178,58),(255,226,120),(255,250,214)]
EMB=[(70,10,10),(150,30,18),(214,70,26),(245,130,40),(255,200,110)]
# ================= крыша, окна, двери
def hiproof(w,L,h,rise,m,ov=8,th=7):
    W=w+ov;Lr=L+ov
    def f(p):
        t=np.minimum((W-np.abs(p[:,0]))/W,(Lr-np.abs(p[:,1]))/W);top=h-3+(rise+3)*np.clip(t,-1,1)
        return np.maximum(np.maximum(p[:,2]-top,h-3-p[:,2]),top-th-p[:,2])*.5
    return Pr(f,m,(0,0,h+rise/2),math.hypot(Lr,W)+rise)
def hiptop(w,L,h,rise,x,y,ov=8):
    W=w+ov;Lr=L+ov;t=min((W-abs(x))/W,(Lr-abs(y))/W);return h-3+(rise+3)*t
def gable(w,L,h,rise,m,ov=6,th=4):
    def f(p):
        top=h+rise*(1-np.abs(p[:,0])/(w+ov+1))
        return np.maximum(np.maximum(np.maximum(np.abs(p[:,1])-L-ov,p[:,2]-top),top-th-p[:,2]),h-4-p[:,2])*.6
    return Pr(f,m,(0,0,h+rise/2),math.hypot(L+ov,w+rise+ov))
def gablewall(w,L,h,rise,m):
    def f(p):
        top=h+rise*(1-np.abs(p[:,0])/w);return np.maximum(np.maximum(np.abs(p[:,0])-w,np.abs(np.abs(p[:,1])-L+2.5)-2.5),np.maximum(p[:,2]-top,h-1-p[:,2]))*.7
    return Pr(f,m,(0,0,h+rise/2),math.hypot(L,w+rise))
def windows(w,L,ys,xs,z0,ww=5,wh=6):
    """окна: (центр, нормаль) по стенам +x/-x (ys) и +y/-y (xs)"""
    o=[]
    for y in ys:
        for s in(1,-1):o.append((V(s*w,y,z0),V(s,0,0)))
    for x in xs:
        for s in(1,-1):o.append((V(x,s*L,z0),V(0,s,0)))
    return o
def winmesh(W,state,ww=5,wh=6):
    o=[]
    for c,n in W:
        t=V(-n[1],n[0],0);fill='e_fire' if state in('burning',) else ('void' if state!='intact' else 'e_yel')
        if state=='intact' and h2(int(c[0]+c[1]),3,2)>.5:fill='void'
        o+=[box(c-n*.6,(abs(n[0])*1.2+abs(t[0])*ww,abs(n[1])*1.2+abs(t[1])*ww,wh),fill,.2)]
        fr='wood' if state in('intact','scorched') else 'charw'
        o+=[box(c+n*.6+V(0,0,wh+.8),(abs(n[0])*1.4+abs(t[0])*(ww+1.6),abs(n[1])*1.4+abs(t[1])*(ww+1.6),1.),fr,.2),box(c+n*.6-V(0,0,wh+.8),(abs(n[0])*1.6+abs(t[0])*(ww+1.6),abs(n[1])*1.6+abs(t[1])*(ww+1.6),1.),fr,.2)]
        if state in('intact','scorched','burning'):
            sm='shut' if state=='intact' else 'shutS'
            for s in(1,-1):
                if state=='burning' and s<0:continue
                o+=[box(c+n*.8+t*s*(ww+ww*.55+1),(abs(n[0])*.7+abs(t[0])*ww*.5,abs(n[1])*.7+abs(t[1])*ww*.5,wh),sm,.2)]
    return o
def door(c,n,state,dw=7,dh=17):
    t=V(-n[1],n[0],0);m={'intact':'plank','scorched':'plank'}.get(state,'charw');o=[box(c+n*.4+V(0,0,dh),(abs(n[0])*1+abs(t[0])*dw,abs(n[1])*1+abs(t[1])*dw,dh),m if state!='burning' else 'void',.3)]
    o+=[box(c+n*.9+V(0,0,2*dh+1),(abs(n[0])*1.3+abs(t[0])*(dw+2),abs(n[1])*1.3+abs(t[1])*(dw+2),1.2),'wood' if state in('intact','scorched') else 'charw',.2)]
    o+=[box(c+n*.9+t*s*(dw+1)+V(0,0,dh),(abs(n[0])*1.3+abs(t[0])*1.1,abs(n[1])*1.3+abs(t[1])*1.1,dh+1),'wood' if state in('intact','scorched') else 'charw',.2) for s in(1,-1)]
    return o
# ================= дома
class Fire:
    """описание огня для объёмного рендера"""
    def __init__(s):s.floor=[];s.win=[];s.roof=[];s.pts=[];s.smoke=[];s.lights=[]
def stove(x,y,soot=True):
    m='mazanB' if soot else 'mazan'
    return [box((x,y,12),(9,8,12),m,.8),box((x+6,y,18),(3.5,4,4),'void',.3),box((x-3,y-2,34),(3.5,3.5,12),m,.5),box((x-3,y-2,46.5),(4.6,4.6,1.4),m,.4)]
def hata(w=30,L=40,h=34,rise=40,state='intact',door_side=1,seed=0):
    """мазанка: белёные глиняные стены, четырёхскатная соломенная крыша"""
    st=state;F=Fire();o=[]
    wm={'intact':'mazan','scorched':'mazanS','burning':'mazanS','collapsing':'mazanB','ruin':'mazanB','burnt':'mazanB'}[st]
    W=windows(w,L,(-L*.45,L*.45),(-w*.35,w*.35),h*.55)
    dc=V(door_side*w,0,0);dn=V(door_side,0,0)
    if st in('intact','scorched','burning','burnt'):
        def wall(p):
            q=np.maximum(np.abs(p[:,0])-w,np.abs(p[:,1])-L);d=np.maximum(np.maximum(np.abs(q+3)-3,-p[:,2]),p[:,2]-h)
            return d*.7
        o+=[Pr(wall,wm,(0,0,h/2),math.hypot(w,L)+h/2)]
    else:
        cut=np.array([1,0,0,1,0,1,1,0])[seed%8]
        def wall(p,k=(.45 if st=='collapsing' else .8)):
            top=h-fbm(np.floor(p[:,1]/5)*.37+np.floor(p[:,0]/5)*.33,.7+0*p[:,0],seed+21)*h*k*1.6+np.where(np.abs(p[:,0])+np.abs(p[:,1])>w+L-10,8,0)
            top=top-np.where((p[:,0]>w-6)&(np.abs(p[:,1]+L*.2)<L*.45),h*.7,0)-np.where((p[:,1]>L-6)&(np.abs(p[:,0])<w*.5),h*.6,0)
            q=np.maximum(np.abs(p[:,0])-w,np.abs(p[:,1])-L);return np.maximum(np.maximum(np.abs(q+3)-3,-p[:,2]),p[:,2]-np.maximum(top,3))*.6
        o+=[Pr(wall,wm,(0,0,h/2),math.hypot(w,L)+h/2)]
    o+=[box((0,0,3.2),(w+2.5,L+2.5,3.2),'clay',.8)]   # завалинка
    floorm={'intact':'plank','scorched':'plank','burning':'charE','collapsing':'charE','burnt':'ashE','ruin':'ashE'}[st]
    o+=[box((0,0,6.8),(w-3,L-3,.6),floorm,.1)]
    if st in('intact','scorched','burning','burnt'):o+=winmesh(W,st)+door(dc,dn,'burning' if st=='burning' else st)
    # крыша
    if st in('intact','scorched'):o+=[cap((0,-(L-w)+2,h+rise-1),(0,(L-w)-2,h+rise-1),3.4,3.4,'thatchO')]
    if st=='intact':o+=[hiproof(w,L,h,rise,'thatch'),box((-w*.3,L*.35,h+rise*.7),(3.6,3.6,10),'clay',.6)]
    elif st=='scorched':o+=[sub(hiproof(w,L,h,rise,'thatchS'),ell((w*.3,-L*.5,h+rise*.5),(12,10,12),'void')),box((-w*.3,L*.35,h+rise*.7),(3.6,3.6,10),'clay',.6)]
    elif st=='burning':
        H=[((w*.15,-L*.3,h+rise*.6),(22,22,22)),((-w*.3,L*.35,h+rise*.5),(18,16,18)),((w*.4,L*.2,h+rise*.3),(12,12,10))]
        r=hiproof(w,L,h,rise,'thatchB')
        for c,rr in H:r=sub(r,ell(c,rr,'void'))
        o+=[r,box((-w*.3,L*.35,h+rise*.7),(3.6,3.6,10),'clay',.6)]
        for k,y in enumerate(np.linspace(-L+6,L-6,6)):o+=[cap((-w-4,y,h-2),(0,y*.85,h+rise-3),1.8,1.3,'charE'),cap((w+4,y,h-2),(0,y*.85,h+rise-3),1.8,1.3,'charE')]
        F.floor+=[((0,0,7),(w-4,L-4),1.)];F.win+=[(c,n,1.) for c,n in W]+[(dc+V(0,0,4),dn,1.4)]
        F.smoke+=[(tuple(c+n*4+V(0,0,14)),.6) for c,n in W]
        for c,rr in H:F.roof+=[(c,rr[0]*1.5,1.3)]
        F.roof+=[((0,0,h+rise-6),24,.9),((w*.5,-L*.6,h+rise*.25),16,.8)]
        F.smoke+=[((w*.15,-L*.3,h+rise),1.7),((-w*.3,L*.35,h+rise),1.5),((0,0,h+rise+6),1.2)]
        F.lights=[((w+40,0,30),(255,120,50),230,1.7,.3),((0,L+40,30),(255,120,50),220,1.5,.3),((0,0,h+rise+20),(255,150,60),220,1.1,.3)]
    elif st=='burnt':
        for k,y in enumerate(np.linspace(-L+8,L-8,5)):
            if k%2==0:o+=[cap((-w-2,y,h-1),(w*.3*(k%3-1),y*.9,h+rise*.55-k*3),1.8,1.2,'charS')]
        o+=[ell((0,0,8),(w*.6,L*.6,5),'ashE')]+stove(-w*.35,L*.4)
        F.pts=[((w*.2,-L*.2,8),.7)];F.smoke=[((0,0,14),.7),((-w*.35+-3,L*.4-2,50),.4)];F.lights=[((0,0,30),(255,100,45),130,.8,.25)]
    elif st=='collapsing':
        o+=stove(-w*.35,L*.4)
        o+=[cap((-w,-L*.6,h*.7),(w*.4,-L*.1,9),2,1.5,'charE'),cap((-w+2,L*.2,h*.6),(w*.5,L*.5,9),2,1.5,'charE'),cap((w-2,-L+2,h*.8),(-w*.3,0,10),1.8,1.4,'charE'),
            cap((-w+3,-L+3,h*.9),(-w+5,-L+5,h+rise*.5),2,1.4,'charw'),cap((-w+5,-L+5,h+rise*.5),(-w*.2,-L*.5,h+rise*.6),1.6,1.1,'charw')]
        o+=[ell((w*.1,-L*.1,9),(w*.6,L*.55,6),'thatchB'),ell((w*.1,-L*.1,10),(w*.4,L*.4,5),'charE')]+xf(rubble(seed+5,8,'clay',14),None,(w*.2,L*.2,6))
        F.floor+=[((w*.05,-L*.05,9),(w-6,L-6),1.15)];F.pts=[((w*.1,-L*.1,14),2.6),((w*.3,L*.2,12),1.8)]
        F.smoke=[((w*.1,-L*.1,26),1.2),((-w*.25,L*.3,22),.9),((-w*.38,L*.38,50),.5)];F.lights=[((0,0,40),(255,110,45),190,1.3,.28),((w+30,0,30),(255,120,50),150,.9,.2)]
    elif st=='ruin':
        o+=stove(-w*.35,L*.4)
        o+=[cap((-w*.5,-L*.4,8),(w*.5,-L*.1,9),2,1.5,'charS'),cap((w*.2,-L*.7,8),(-w*.3,L*.2,9),2,1.5,'charS'),ell((w*.1,-L*.1,7),(w*.6,L*.5,4),'ashE')]+xf(rubble(seed+3,9,'clay',16),None,(w*.1,-L*.4,6))
        F.pts=[((w*.15,-L*.2,9),.8),((-w*.2,-L*.5,8),.6)]
        F.smoke=[((w*.1,-L*.1,10),.7),((-w*.2,-L*.5,9),.5),((-w*.38,L*.38,50),.35)];F.lights=[((0,0,24),(255,90,40),130,.9,.25)]
    if st=='scorched':F.smoke=[((w*.3,-L*.5,h+rise*.4),.5)];F.pts=[((w*.3,-L*.5,h+rise*.35),.5)]
    return o,F
def brickhouse(w=30,L=38,h=40,rise=30,state='intact',door_side=1,seed=0):
    """кирпичный дом: красный кирпич, белые наличники, двускатная тесовая крыша"""
    st=state;F=Fire();o=[]
    wm='rbrick' if st=='intact' else 'rbrickS'
    W=windows(w,L,(-L*.5,0,L*.5),(),h*.55,5,7)
    dc=V(0,door_side*L,0);dn=V(0,door_side,0)
    if st in('collapsing','ruin'):
        def wall(p,k=(.5 if st=='collapsing' else .85)):
            top=h-fbm(np.floor(p[:,1]/5)*.37+np.floor(p[:,0]/5)*.33,.2+0*p[:,0],seed+31)*h*k*1.5+np.where(np.abs(p[:,0])+np.abs(p[:,1])>w+L-8,10,0)
            top=top-np.where((p[:,0]>w-6)&(np.abs(p[:,1])<L*.5),h*.7,0)
            q=np.maximum(np.abs(p[:,0])-w,np.abs(p[:,1])-L);return np.maximum(np.maximum(np.abs(q+3.5)-3.5,-p[:,2]),p[:,2]-np.maximum(top,3))*.6
        o+=[Pr(wall,wm,(0,0,h/2),math.hypot(w,L)+h/2)]
    else:
        o+=[box((0,0,h/2),(w,L,h/2),wm,.3),gablewall(w,L,h,rise,wm)]
        o+=[box((0,0,h-1.5),(w+1.6,L+1.6,1.5),wm,.3),box((0,0,h-4.5),(w+.9,L+.9,1.),wm,.2),box((0,0,5),(w+1.2,L+1.2,3),'sootst',.4)]+[box((sx_*(w-2),sy_*(L-2),h/2),(2.8,2.8,h/2),wm,.2) for sx_ in(1,-1) for sy_ in(1,-1)]
        o+=winmesh(W,st,5,7)+door(dc,dn,'burning' if st=='burning' else st,7,18)
        for c,n in W:
            t=V(-n[1],n[0],0);o+=[box(c+n*.8+V(0,0,9),(abs(n[0])*1.3+abs(t[0])*8,abs(n[1])*1.3+abs(t[1])*8,1.5),'white' if st=='intact' else 'mazanS',.3)]
    o+=[box((0,0,2),(w+2,L+2,2),'sootst',.4),box((0,0,4.6),(w-4,L-4,.6),'charE' if st in('burning','collapsing') else ('plank' if st=='intact' else 'ashE'),.1)]
    if st=='intact':o+=[gable(w,L,h,rise,'plank'),box((-w*.3,-L*.4,h+rise*.8),(4,4,12),'rbrick',.4)]
    elif st=='burning':
        r=gable(w,L,h,rise,'charE')
        for c,rr in(((w*.4,-L*.3,h+rise*.6),(20,18,18)),((-w*.5,L*.3,h+rise*.5),(16,16,16))):r=sub(r,ell(c,rr,'void'))
        o+=[r,box((-w*.3,-L*.4,h+rise*.8),(4,4,12),'rbrickS',.4)]
        for y in np.linspace(-L+4,L-4,6):o+=[cap((-w-3,y,h-1),(0,y,h+rise-2),1.6,1.2,'charE'),cap((w+3,y,h-1),(0,y,h+rise-2),1.6,1.2,'charE')]
        F.floor+=[((0,0,5),(w-5,L-5),1.)];F.win+=[(c,n,1.) for c,n in W]+[(dc+V(0,0,4),dn,1.4)]
        F.smoke+=[(tuple(c+n*4+V(0,0,14)),.6) for c,n in W]
        F.roof+=[((w*.4,-L*.3,h+rise*.55),28,1.3),((-w*.5,L*.3,h+rise*.45),24,1.2),((0,0,h+rise-4),22,1.)]
        F.smoke+=[((w*.4,-L*.3,h+rise),1.6),((-w*.5,L*.3,h+rise),1.4),((-w*.3,-L*.4,h+rise+22),.7)]
        F.lights=[((w+40,0,30),(255,120,50),230,1.7,.3),((0,L+40,30),(255,120,50),220,1.5,.3),((0,0,h+rise+20),(255,150,60),220,1.1,.3)]
    elif st=='burnt':
        for y in np.linspace(-L+6,L-6,4):o+=[cap((-w-2,y,h-1),(w*.1,y+3,h+rise*.6),1.6,1.1,'charS')]
        o+=[box((-w*.3,-L*.4,h+rise*.5),(4,4,rise*.5+8),'rbrickS',.4),ell((0,0,6),(w*.6,L*.5,4),'ashE')]
        F.pts=[((w*.2,-L*.1,7),.7)];F.smoke=[((0,0,12),.7),((-w*.3,-L*.4,h+rise+12),.45)];F.lights=[((0,0,30),(255,100,45),130,.8,.25)]
    elif st=='collapsing':
        o+=[box((-w*.3,-L*.4,(h+rise)/2+4),(4,4,(h+rise)/2+4),'rbrickS',.4)]
        o+=[cap((-w,-L*.6,h*.8),(w*.4,-L*.1,6),2,1.5,'charE'),cap((-w+2,L*.4,h*.7),(w*.5,L*.6,6),2,1.5,'charE'),cap((w-2,L-2,h*.9),(-w*.2,0,7),1.8,1.4,'charE'),
            box((w*.1,L*.2,14),(14,18,1.4),'charE',.3,rx(-.5)@ry(.3)),ell((0,0,6),(w*.6,L*.55,6),'charE')]+xf(rubble(seed+5,10,'rbrickS',14),None,(w*.3,-L*.1,4))
        F.floor+=[((0,0,6),(w-6,L-6),1.1)];F.pts=[((0,-L*.1,12),2.4),((w*.2,L*.3,10),1.8)]
        F.smoke=[((0,-L*.1,24),1.2),((w*.2,L*.3,20),.9),((-w*.3,-L*.4,h+rise+10),.5)];F.lights=[((0,0,40),(255,110,45),190,1.3,.28),((w+30,0,30),(255,120,50),150,.9,.2)]
    elif st=='ruin':
        o+=[box((-w*.3,-L*.4,(h+rise)/2),(4,4,(h+rise)/2),'rbrickS',.4),ell((0,0,5),(w*.6,L*.5,4),'ashE')]+xf(rubble(seed+3,10,'rbrickS',16),None,(w*.1,L*.2,3))
        F.pts=[((w*.1,-L*.1,7),.8)];F.smoke=[((w*.1,-L*.1,9),.7),((-w*.3,L*.2,8),.5)];F.lights=[((0,0,24),(255,90,40),130,.9,.25)]
    return o,F
# ================= объёмный огонь
def _loop(x,fr,a,b,c):
    T_=2*math.pi*fr/NF;return .5+.25*np.sin(x*a+T_+c)+.15*np.sin(x*b-2*T_+c*1.7)+.1*np.sin(x*(a+b)*1.3+3*T_+c*.3)
class Tongue:
    __slots__=('x','y','d','H','W','lean','ph','k','P')
def tongues(s,F,M,pos,rs):
    """разложить огонь на языки: пол, окна, крыша, точки"""
    L=[];px=lambda P:s.px(P)
    def add(P,H,Wd,lean,k=1.):
        t=Tongue();t.P=V(*P);t.x,t.y=px(P);t.d=float(P@F_);t.H=H;t.W=Wd;t.lean=lean;t.ph=rs.uniform(0,6.28);t.k=k;L.append(t)
    F_=F_glob
    for c,(hx,hy),k in F.floor:
        c=V(*c);n=int(hx*hy/70*k)+3
        for i in range(n):
            q=c+V(rs.uniform(-hx,hx),rs.uniform(-hy,hy),0);P=M@q+pos;e=1-.5*max(abs(q[0]-c[0])/hx,abs(q[1]-c[1])/hy)
            add(P,rs.uniform(12,24)*k*e,rs.uniform(4,7),WIND*rs.uniform(.7,1.1))
    for c,n,k in F.win:
        c=V(*c);n=V(*n);Pn=M@n;sx=(Pn@R)                # выход наружу в экранной проекции
        for i in range(3):
            t=V(-n[1],n[0],0)*rs.uniform(-2.5,2.5);P=M@(c+t+n*4.5+V(0,0,rs.uniform(-1,2)))+pos;add(P,rs.uniform(18,30)*k,rs.uniform(3.6,5.2),sx*rs.uniform(.25,.45)+WIND*rs.uniform(.6,.9),1.1)
        P=M@(c+n*4.5+V(0,0,5))+pos;add(P,rs.uniform(26,36)*k,rs.uniform(3.,4.),sx*.15+WIND*.8,1.05)   # язык, лижущий стену над окном
    for c,r,k in F.roof:
        c=V(*c);n=int(r*r/75*k)+3
        for i in range(n):
            a=rs.uniform(0,6.28);d=r*math.sqrt(rs.uniform(0,1));q=c+V(math.cos(a)*d,math.sin(a)*d,0)
            P=M@q+pos;e=1-d/r*.6;add(P,rs.uniform(22,42)*k*e,rs.uniform(6,10)*e,WIND*rs.uniform(.75,1.15),1.15)
    for c,k in F.pts:
        c=V(*c)
        for i in range(max(2,int(k*4))):
            P=M@(c+V(rs.uniform(-4,4)*k,rs.uniform(-4,4)*k,0))+pos;add(P,rs.uniform(9,16)*k,rs.uniform(3,5)*min(k,1.6),WIND*rs.uniform(.7,1.1))
    return L
F_glob=F
WIND=.42   # ветер: экранный сдвиг по x на пиксель высоты (вправо, туда же, куда тянет дым)
def draw_tongues(img,al,D,L,fr,heat,VG=None):
    """языки пламени: мягкое основание-эллипс по поверхности, изгиб по ветру, вложенные слои цвета"""
    h,w=al.shape;Ls=sorted(L,key=lambda t:t.d);T_=2*math.pi*fr/NF
    if VG is not None:
        vg,vlo,vr=VG;shp=np.array(vg.shape)
        def solid(P):
            ix=((P-vlo)/vr).astype(int)
            return bool((ix>=0).all() and (ix<shp).all() and vg[ix[0],ix[1],ix[2]])
    by=bayer(h,w);pal=np.array(FIRE,np.uint8)
    # 1) отсвет на поверхности вокруг основания (смешивание с материалом)
    gl=np.zeros((h,w),F32)
    for t in Ls:
        R_=t.W*2.4;x0,x1=max(int(t.x-R_-1),0),min(int(t.x+R_+2),w);y0,y1=max(int(t.y-R_*.5-1),0),min(int(t.y+R_*.5+2),h)
        if x1<=x0 or y1<=y0:continue
        Y,X=np.mgrid[y0:y1,x0:x1].astype(F32);e=np.hypot((X+.5-t.x)/R_,(Y+.5-t.y)/(R_*.5));a=np.clip(1-e,0,1)*(D[y0:y1,x0:x1]<=t.d+12)
        gl[y0:y1,x0:x1]=np.maximum(gl[y0:y1,x0:x1],a)
    g=np.floor(np.clip(gl*1.3,0,1)*4+by*.95)/4;gi=np.clip((g*3.2).astype(int),0,3)
    m=g>0;base=img[m].astype(F32);tgt=pal[[2,3,3,4]][gi[m]].astype(F32)
    img[m]=np.clip(base+(tgt-base)*(g[m,None]*.55),0,255).astype(np.uint8)
    # 2) языки
    for t in Ls:
        fl=1+.22*math.sin(T_+t.ph)+.1*math.sin(2*T_+t.ph*1.7);H=t.H*fl*t.k;Wd=t.W;ln_=t.lean
        Wb=Wd*1.15;x0,x1=int(t.x-Wb*2-3-max(-ln_,0)*H*1.1-Wd*3-30),int(t.x+Wb*2+4+max(ln_,0)*H*1.1+Wd*3+30);y0,y1=int(t.y-H-3),int(t.y+Wb*.6+3)
        x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,w),min(y1,h)
        if x1<=x0 or y1<=y0:continue
        Y,X=np.mgrid[y0:y1,x0:x1].astype(F32);j=(t.y-Y)+.5;tt=np.clip(j/H,0,1.2)
        sway=math.sin(T_+t.ph)*.9+.5*math.sin(2*T_+t.ph*2.3)
        cfun=lambda jj,tq:t.x+ln_*jj*(.1+.75*tq**1.4)+sway*tq**1.6*Wd*.6+np.sin(tq*5-T_*2+t.ph)*tq*1.3
        # обтекание в 3D: ведём ось языка вверх по воксельной сетке сцены; упёрлись в стену/крышу -> обходим по горизонтали
        nr=int(H)+2;off=np.zeros(nr,F32);dr=np.full(nr,t.d,F32);cut=nr;o3=V(0,0,0);seen=False
        pref=R if ln_>=0 else -R;Fh=V(F[0],F[1],0);Fh/=np.linalg.norm(Fh)
        dirs=[pref,(pref-Fh)/1.414,-Fh,-pref,(-pref-Fh)/1.414]   # к зрителю не уводим: упёрся под свес -> растекается
        for r_ in range(nr):
            dz=r_/.866;sx=float(cfun(r_,min(r_/H,1.2)))-t.x;Pw=t.P+R*sx+V(0,0,dz)+o3
            if VG is not None and dz>3:
                if not solid(Pw):seen=True
                elif seen:
                    got=None
                    for rr in(2.,4.,6.,8.,11.,14.):
                        for dv in dirs:
                            if not solid(Pw+dv*rr):got=dv*rr;break
                        if got is not None:break
                    if got is None:cut=r_;break
                    o3=o3+got;Pw=Pw+got
            off[r_]=float((Pw-t.P)@R)-sx;dr[r_]=float(Pw@F)
        if cut<nr:off[cut:]=off[cut-1] if cut>0 else 0;dr[cut:]=dr[cut-1] if cut>0 else t.d
        if nr>6:off=np.convolve(np.pad(off,3,mode='edge'),np.ones(5)/5,mode='same')[3:-3]
        if cut<nr:   # упёрлось: язык сплющивается под преградой и расширяется
            H=max(cut+1.5,3.);Wd=Wd*1.3;tt=np.clip(j/H,0,1.2)
        offj=off[np.clip(j.astype(int),0,nr-1)]
        c=cfun(j,tt)+offj
        hw=Wd*(np.clip(1-tt,0,1)**.55)*(.85+.5*np.exp(-((tt-.2)/.22)**2))
        dx=(X+.5-c)/np.maximum(hw,.3)
        body=(np.abs(dx)<1)&(j>=0)&(tt<1)&(j<cut+Wd*.5)
        eb=np.hypot((X+.5-t.x)/Wb,np.minimum(j,0)/(Wb*.5))                    # основание: плоский эллипс
        cap=(j<0)&(eb<1)
        q=np.where(j>=0,(1-np.clip(np.abs(dx),0,1)**1.6)*(1-np.clip(tt,0,1)**1.25)-.1*dx,(1-eb)*.95)
        q=np.where((j>=0)&(j<Wb*.6),np.maximum(q,(1-np.clip(eb,0,1))*.9),q)
        keep=(body|cap)&(D[y0:y1,x0:x1]<=dr[np.clip(j.astype(int),0,nr-1)]+8)
        soft=np.clip((np.minimum(j,4)+Wb*.5)/(Wb*.5+4),0,1)                 # мягкий вход снизу: дизеринг
        keep&=(soft>by[y0:y1,x0:x1]*.9)|(j>=1)
        if not keep.any():continue
        k=np.select([q>.78,q>.6,q>.42,q>.26,q>.12],[6,5,4,3,2],1);edge=(np.abs(dx)>.86)&(j>Wb*.4);k=np.where(edge,np.minimum(k,1),k)
        sub_=img[y0:y1,x0:x1];sub_[keep]=pal[k[keep]];al[y0:y1,x0:x1][keep]=255;heat[y0:y1,x0:x1][keep]+=1
    return img
# ================= дым, искры, угли
def _disc(acc,cx,cy,r,a):
    h,w=acc.shape;x0,x1=max(int(cx-r-1),0),min(int(cx+r+2),w);y0,y1=max(int(cy-r*.85-1),0),min(int(cy+r*.85+2),h)
    if x1<=x0 or y1<=y0:return
    Y,X=np.mgrid[y0:y1,x0:x1];d=np.hypot((X+.5-cx)/r,(Y+.5-cy)/(r*.85));acc[y0:y1,x0:x1]+=a*np.clip(1.25-d,0,1)
def smoke_layer(h,w,srcs,fr,sz):
    """дым: 16 клубов на источник, жизнь 4 цикла; сносит ветром и закручивает; бесшовная петля"""
    acc=np.zeros((h,w),F32);ht=np.zeros((h,w),F32);lt=np.zeros((h,w),F32);K,C=16,4
    for si,((x,y),k) in enumerate(srcs):
        Hh=sz*k*1.35
        for i in range(K):
            t=((i+fr*K/(NF*C))/K)%1;v=i%(K//C);r=(4+20*t**.75)*k*(1+.18*((v*5+si)%3))
            up=t*Hh;cx=x+WIND*1.25*up*(1+1.1*t)+math.sin(t*6+v*1.9+si)*5*k*t;cy=y-up*(1-.25*t)
            a=1.35*min(t/.22,1)**1.5*(1-t)**1.05*(1. if v%2 else .85)
            _disc(acc,cx,cy,r,a);_disc(lt,cx-r*.25,cy-r*.3,r*.7,a*.6*t)     # верхний светлый край клуба
            if t<.25:_disc(ht,cx,cy,r*.85,(.25-t)/.25)
    return acc,ht,lt
def sparks(img,al,srcs,fr,sz):
    h,w=al.shape
    for si,((x,y),k) in enumerate(srcs):
        for i in range(int(8+6*k)):
            t=((i+fr*10/(NF*2))/10)%1;v=i%5;X=int(round(x+math.sin(t*7+v*2.3+si)*7*k+(v-2)*3*k+t*12*k));Y=int(round(y-t*sz*k*.9))
            if 0<=X<w and 0<=Y<h and t<.9:img[Y,X]=EMB[4 if t<.3 else 3 if t<.6 else 2];al[Y,X]=255
def compose(s,fr,tg,sm,sp,smk=80,dark=1.,glowg=True):
    img=apply_stamps(s,s.render(fr,bloom=.3,vig=0).astype(F32));h,w=s.h,s.w;obj=s.D>-9e4;al=obj.astype(F32)
    e=np.isin(s.mat,[MI['emb'],MI['lava'],MI['e_fire']])&obj
    if e.any():
        ys,xs=np.where(e);ph=fbm(xs*.09,ys*.09,77)*6.3;k=.62+.22*np.sin(fr*2*math.pi/NF+ph);img[ys,xs]=np.clip(img[ys,xs]*k[:,None],0,255)
    by=bayer(h,w);img8=np.clip(img,0,255).astype(np.uint8);al8=(al*255).astype(np.uint8);heat=np.zeros((h,w),F32)
    draw_tongues(img8.copy(),al8.copy(),s.D,tg,fr,heat,(s.vg,s.vlo,s.vr))   # пробный проход: маска огня для отсвета
    img=img8.astype(F32);al=al8.astype(F32)/255
    if glowg and heat.any():   # отсвет вокруг огня, ступенчато
        from PIL import ImageFilter
        g=np.asarray(Image.fromarray((np.clip(heat,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)),F32)/255
        g=np.floor(np.clip(g*2.2,0,1)*4+by*.9)/4*(heat==0);gc=np.array([255,120,40],F32)
        img=np.where(obj[...,None],img+(gc-img)*(g*.38)[...,None],img);al=np.where(obj,al,np.maximum(al,g*.45))
        img=np.where((~obj&(g>0))[...,None],gc*.9,img)
    acc,ht,lt=smoke_layer(h,w,[(s.px(P),k) for P,k in sm],fr,smk)
    d=np.clip(acc,0,1.4);step=np.clip(np.floor(d*4+by*.99)/4,0,1)
    col=np.array([38,33,40],F32)+np.array([44,40,42],F32)*np.clip(lt,0,1)[...,None];col=np.where((by>.5)[...,None],col,col+5)
    col=col+np.clip(ht,0,1)[...,None]*np.array([70,26,10],F32);a=np.clip(step*.95*dark,0,.92)
    img=img*(1-a[...,None])+col*a[...,None];al=al+a*(1-al)
    img=np.clip(img,0,255).astype(np.uint8);al8=(np.clip(al,0,1)*255).astype(np.uint8);al8=np.where(al8>235,255,(al8//32)*32).astype(np.uint8)
    draw_tongues(img,al8,s.D,tg,fr,np.zeros((h,w),F32),(s.vg,s.vlo,s.vr))
    sparks(img,al8,[(s.px(P),k) for P,k in sp],fr,smk)
    return np.dstack([img,al8])
# ================= кровь: лужа с тёмным краем и бликом, засохшая кайма, брызги и мазок
def _bloodt(P,N):
    x,y=P[:,0],P[:,1];n=fbm(x*.18,y*.18,401);m=.55+.5*n
    gl=(vn(x*.5+3,y*.5,402)>.78)&(n>.55)                       # влажный блик
    return np.where(gl,1.25,m),None
mat('bloodW','080204 160407 26060a 3a090d 520f12 6e1a18',tex=_bloodt)
mat('bloodD','0a0507 160a0c 22100f 301712 3e1e15 4c2618')   # засохшая, буро-коричневая
def blood(s,x,y,r,sd=1):
    X,Y=x*T,y*T;rs=np.random.RandomState(sd+500);a0=rs.uniform(0,6.28);dx,dy=math.cos(a0),math.sin(a0)
    d=lambda a,b:np.hypot(a-X,(b-Y)*1.08)+r*.55*(fbm(a*.09+sd,b*.09,sd+7)-.5)
    s.plane('z',.14,lambda a,b,z:d(a,b)<r*.95,'bloodD')                             # засохший край
    s.plane('z',.16,lambda a,b,z:d(a,b)<r*.72,'bloodW')                             # свежая лужа
    L=r*rs.uniform(1.2,2.)                                                           # мазок (тащили)
    s.plane('z',.15,lambda a,b,z:(np.abs((a-X)*-dy+(b-Y)*dx)<r*.18*(1-np.clip(((a-X)*dx+(b-Y)*dy)/L,0,1))+1.2*(fbm(a*.3,b*.3,sd)-.5))&(((a-X)*dx+(b-Y)*dy)>0)&(((a-X)*dx+(b-Y)*dy)<L),'bloodD')
    for k in range(int(5+r*.4)):                                                     # брызги
        a=a0+math.pi+rs.uniform(-1.3,1.3);q=r*rs.uniform(.9,1.9);cx,cy=X+math.cos(a)*q,Y+math.sin(a)*q;rr=rs.uniform(.8,2.2)
        s.plane('z',.17,lambda u,v,z,cx=cx,cy=cy,rr=rr:np.hypot(u-cx,v-cy)<rr,'bloodW')
# ================= спрайты-штампы (2D из листа)
CSD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cult_sprites')
STB=dict(altar=.2,ritual_site=.3,ritual_frame=.14,runestone=.16,banner_stand=.03,banner_pole=.03,banner_skull=.03)   # высота основания от низа, доля
STR=dict(altar=26,ritual_site=0,ritual_frame=12,runestone=18,banner_stand=5,banner_pole=4,banner_skull=4)                 # радиус непроходимости, мир
_SC={}
SCL=dict(ritual_frame=.55,ritual_site=.6,banner_pole=.68)
def stamp_img(nm,fl):
    k=(nm,fl)
    if k not in _SC:
        im=Image.open(os.path.join(CSD,nm+'.png')).convert('RGBA')
        if fl:im=im.transpose(Image.FLIP_LEFT_RIGHT)
        sc=SCL.get(nm,1.)   # под масштаб героев (герой ~35-40 px)
        if sc!=1.:
            a=np.array(im).astype(F32);al=a[...,3:]/255;pm=Image.fromarray(np.clip(np.dstack([a[...,:3]*al,a[...,3:]]),0,255).astype(np.uint8))
            W_,H_=max(1,round(im.width*sc)),max(1,round(im.height*sc));q=np.array(pm.resize((W_,H_),Image.BOX)).astype(F32)
            A=q[...,3:];rgb=q[...,:3]/np.maximum(A/255,1e-3);im=Image.fromarray(np.dstack([np.clip(rgb,0,255),np.where(A>110,255,0)]).astype(np.uint8))
        _SC[k]=np.array(im)
    return _SC[k]
def apply_stamps(s,img):
    for nm,P,fl in sorted(getattr(s,'stamps',[]),key=lambda q:q[1]@F):
        a=stamp_img(nm,fl);hh,ww=a.shape[:2];ax,ay=s.px(P);d=float(P@F);oy=int(round(hh*(1-STB[nm])));x0,y0=ax-ww//2,ay-oy
        for yy in range(hh):
            Y=y0+yy
            if not 0<=Y<s.h:continue
            lim=d+max(0,Y-ay)*1.73+8
            for xx in np.where(a[yy,:,3]>0)[0]:
                X=x0+xx
                if 0<=X<s.w and s.D[Y,X]<=lim:img[Y,X]=a[yy,xx,:3]*.88
    return img
# ================= реквизит деревни
def chicken(dead=True,m='feath'):
    o=[ell((0,0,4),(6,4.2,3.8),m),ell((-5.5,0,6),(3,2.4,4),m),ell((6.4,0,4.5),(2.4,2.2,2.4),m),ell((7.4,0,6.6),(1.4,.6,1.2),'comb'),cone((8.4,0,4.6),(10,0,4.4),.8,.2,'beak')]
    o+=[cap((s*.6,s*1.6,5),(s*.4-1,s*2.4,10),.45,.4,'beak') for s in(1,-1)]
    return xf(o,rx(1.4),(0,0,3)) if dead else o
def feathers(s,x,y,n=14,sd=0,m='feath'):
    rs=np.random.RandomState(sd)
    for i in range(n):s.add([ell((0,0,.4),(1.6,.6,.3),m)],((x+rs.uniform(-.35,.35))*T,(y+rs.uniform(-.35,.35))*T,0),rs.uniform(0,6),sc=1.,ol=False,shadow=False)
def deadchick(s,x,y,sd=0):
    rs=np.random.RandomState(sd);m='feath' if sd%3 else 'chickB'
    blood(s,x,y,9,sd);s.add(chicken(True,m),(x*T,y*T,0),rs.uniform(0,6),sc=1.);feathers(s,x,y,10,sd,m)
def pot(broken=False):
    o=[sub(ell((0,0,7),(6,6,7),'potc'),ell((0,0,14),(3,3,3),'potc')),cone((0,0,12),(0,0,16),3.4,3.6,'potc')]
    if broken:o=[sub(o[0],box((4,0,10),(5,8,8),'potc'))]+[box((8+k*3,k*2-2,.8),(2,1.4,.6),'potc',.2,rz(k)) for k in range(3)]
    return o
def sack(open_=True): return [ell((0,0,6),(7,6,6),'sack'),cap((0,0,10),(0,0,13),2,1.4,'sack')]+([ell((9,2,.6),(8,6,1.2),'grain')] if open_ else [])
FH=.4   # заборы совсем низкие
def fence_wattle(L,broken=0,sd=0,m='wattle'):
    """плетень длиной L по оси x; broken: 0 цел, 1 повален кусок, 2 обгорел"""
    rs=np.random.RandomState(sd);o=[];n=int(L/7)+1;H=22*FH
    for i in range(n):
        x=-L/2+i*L/(n-1);ht=H if broken!=2 else rs.uniform(.3,.9)*H;o+=[cap((x,0,0),(x,0,ht+1.2),.55,.45,'wood' if m=='wattle' else 'charw')]
    if broken==1:o+=[box((-L/4,0,H*.5),(L/4,.6,H*.4),m,.2),box((L/4+2,H*.4,.6),(L/4,.6,H*.4),m,.2,rx(1.4))]
    elif broken==2:o+=[box((x0,0,H*.3+rs.uniform(0,1.5)),(L/n*.5,.6,H*.25+rs.uniform(0,1.5)),m,.2) for x0 in np.linspace(-L/2+4,L/2-4,n-1)]
    else:o+=[box((0,0,H*.5),(L/2,.6,H*.42),m,.2)]
    return o
def fence_picket(L,broken=0,sd=0):
    rs=np.random.RandomState(sd);H=20*FH;o=[cap((-L/2,0,0),(-L/2,0,H),.6,.5,'wood'),cap((L/2,0,0),(L/2,0,H),.6,.5,'wood')]
    if broken:o+=[cap((-L/2,0,H*.75),(L/5,3,0),.4,.4,'plank')]
    else:o+=[cap((-L/2,0,H*.75),(L/2,0,H*.75),.4,.4,'plank'),cap((-L/2,0,H*.35),(L/2,0,H*.35),.4,.4,'plank')]
    for x in np.arange(-L/2+2,L/2,2.4):
        if broken and rs.rand()<.45:o+=[box((x,2+rs.uniform(0,3),.4),(.5,.3,H*.45),'plank',.1,rz(rs.uniform(-1,1))@ry(1.5))];continue
        o+=[box((x,.5,H*.45),(.55,.25,H*.45),'plank',.1)]
    return o
def cabbage(crushed=False):
    if crushed:return [ell((0,0,1.2),(4.5,3.5,1.2),'dgreen'),ell((3,2,.5),(2,1.4,.5),'leaf')]
    return [ell((0,0,3),(3.4,3.4,3),'leaf'),ell((0,0,3.4),(2.4,2.4,2.4),'green')]
def sunflower(broken=False):
    if broken:return [cap((0,0,0),(0,0,10),.8,.6,'dgreen'),cap((0,0,10),(10,2,4),.6,.5,'dgreen'),ell((12,2,3),(1.2,3.6,3.6),'dleather'),tor((12,2,3),3.6,.8,'gold',(1,0,0))]
    return [cap((0,0,0),(0,0,26),.8,.6,'dgreen'),ell((1,0,27),(1.2,3.6,3.6),'dleather'),tor((1.2,0,27),3.8,.9,'gold',(1,0,0))]
def garden(s,x0,y0,x1,y1,sd=0):
    s.plane('z',.09,lambda x,y,z:(x>x0*T)&(x<x1*T)&(y>y0*T)&(y<y1*T),'beds');rs=np.random.RandomState(sd)
    for i in range(int((x1-x0)*(y1-y0)*5)):
        x,y=rs.uniform(x0+.1,x1-.1),rs.uniform(y0+.1,y1-.1);cr=fbm(x*T*.05+9,y*T*.05,81)>.5 or rs.rand()<.3
        s.add(cabbage(cr),(x*T,y*T,0),rs.uniform(0,6),sc=1.,shadow=not cr)
    for i in range(int((x1-x0)*2)):
        x=rs.uniform(x0,x1);s.add(sunflower(rs.rand()<.6),(x*T,y0*T+4,0),rs.uniform(-1,1),sc=1.)
def loot(s,x,y,sd=0):
    rs=np.random.RandomState(sd);X,Y=x*T,y*T;k=sd%4
    if k==0:s.add(chest(True),(X,Y,0),rs.uniform(0,6),sc=.8);s.add(pot(True),(X+18,Y+6,0),rs.uniform(0,6))
    elif k==1:s.add(sack(True),(X,Y,0),rs.uniform(0,6));s.add([box((0,0,.4),(12,8,.4),'cloth',.2)],(X+14,Y-8,0),rs.uniform(0,6),sc=1.,shadow=False)
    elif k==2:s.add(barrel(),(X,Y,0),0,tilt=1.45,sc=.9);s.add(pot(True),(X-14,Y+8,0),rs.uniform(0,6));s.add(pot(False),(X-6,Y+16,0),0)
    else:s.add([box((0,0,.4),(10,14,.4),'cloth',.2)],(X,Y,0),rs.uniform(0,6),sc=1.,shadow=False);s.add(crate(),(X+12,Y+10,0),rs.uniform(0,6),tilt=.4,sc=.8);s.add(sack(True),(X-8,Y+12,0),rs.uniform(0,6))
# ================= декорации культистов (по приложенному листу)
def _bcloth(W_=8,H_=22,z0=30,m='cbanner'):
    def f(p):
        y=p[:,1];z=p[:,2];bot=z0-H_+2.5*np.abs(np.sin(y*1.3))+(np.abs(y)>W_*.5)*2
        return np.maximum(np.maximum(np.abs(p[:,0])-.7-.4*np.sin(y*.5+z*.1),np.abs(y)-W_),np.maximum(z-z0,bot-z))*.8
    def tex(P,N):return (.9+.12*np.sin(P[:,1]*.5+P[:,2]*.06),np.where(rune(P[:,1],P[:,2],z0-H_*.45,min(1.1,W_/5),.55)|(np.abs(P[:,2]-z0+2.5)<.6),MI['e_or'],-1))
    nm='cbn%d_%d_%d'%(W_,H_,z0)
    if nm not in MI:mat(nm,'09070a 141015 211a20 2f262c 41353a 574849',tex=tex)
    return Pr(f,nm,(0,0,z0-H_/2),math.hypot(W_,H_/2)+1)
def _skull(c):
    c=V(*c);return [ell(c,(2.6,2.4,2.4),'bone'),ell(c+V(1.2,0,-1.8),(1.6,1.8,1.2),'bone'),ell(c+V(2.2,.9,.2),.6,'void'),ell(c+V(2.2,-.9,.2),.6,'void')]+[cap(c+V(0,s*2,1),c+V(-1,s*6,4),.5,.3,'antler') for s in(1,-1)]
def _candles(pts):
    o=[]
    for x,y,hh in pts:o+=[cap((x,y,0),(x,y,hh),.9,.8,'white'),ell((x,y,hh+1.2),(.6,.6,1.2),'e_yel')]
    return o
def _rocks(r,n,sd,m='mstone'):
    rs=np.random.RandomState(sd);return [ell((r*math.cos(a)+rs.uniform(-2,2),r*math.sin(a)+rs.uniform(-2,2),2),(rs.uniform(2.5,4.5),rs.uniform(2.5,4),rs.uniform(2,3.4)),m) for a in np.linspace(0,6.28,n,endpoint=False)]
def c_altar():
    o=[box((0,0,.6),(20,16,.6),'dirt',.5),box((0,0,4),(13,10,4),'stone',.6),box((0,0,10),(10,8,2.5),'stone',.6),box((-3,0,22),(2.4,7,10),'runest',1.)]+[cap((0,s*3,12.6),(1,s*3.4,10),.6,.4,'dred') for s in(1,-1)]
    o+=[cap((-8,s*11,4),(-9,s*13,26),1.1,.6,'charw') for s in(1,-1)]+[cap((-9,s*12.5,20),(-7,s*16,28),.6,.3,'charw') for s in(1,-1)]
    o+=_candles([(7,6,5),(8,-5,6),(-6,9,4),(9,1,4),(-7,-9,5)])+_rocks(17,9,3,'stone');return o
def c_banner_stand():
    return [cap((0,0,0),(0,0,44),1.2,1,'cwood'),cap((0,-10,44),(0,10,44),1,1,'cwood'),_bcloth(9,24,43),box((0,0,.8),(4,4,.8),'cwood',.3)]
def c_banner_pole():
    return [cap((0,0,0),(0,0,52),1,.8,'cwood'),_bcloth(4,14,44)]+[cap((0,0,50),(0,s*3,56),.6,.4,'antler') for s in(1,-1)]+[cap((0,s*2,53),(0,s*5,54),.4,.3,'antler') for s in(1,-1)]
def c_skull_pole():
    return [cap((0,0,0),(0,0,54),1,.8,'cwood'),cap((0,-6,46),(0,6,46),.8,.8,'cwood'),_bcloth(6,20,45)]+_skull((0,0,49))
def c_frame():
    o=[box((0,0,.6),(24,14,.6),'dirt',.5)]+[cap((x,0,0),(x,0,40),1.6,1.4,'cwood') for x in(-18,18)]+[cap((-22,0,40),(22,0,40),1.5,1.5,'cwood')]+[cap((x,0,40),(x+s*3,0,46),.8,.4,'cwood') for x,s in((-18,-1),(18,1))]
    o+=[xf([_bcloth(6,22,38)],rz(math.pi/2))[0]]+xf(_skull((0,0,44)),rz(math.pi/2))
    for x,L_ in((-12,14),(-8,10),(8,12),(12,16)):o+=[cap((x,0,40),(x,0,40-L_),.25,.25,'cbelt'),box((x,0,39-L_),(1.4,.6,1.4),'ctrim',.2)]
    o+=_candles([(-20,6,5),(20,-6,6),(-14,-8,4),(15,8,5)])+_rocks(19,7,5,'stone');return o
def c_site():
    o=[box((0,0,.6),(38,34,.6),'dirt',.5)];r=31
    for i,a in enumerate(np.linspace(0,6.28,8,endpoint=False)):
        x,y=r*math.cos(a),r*math.sin(a)
        if i%2==0:o+=[cap((x,y,0),(x,y,30+(i%3)*4),1.4,1.1,'cwood')]+([cap((x,y,30),(x*.6,y*.6,32),.6,.5,'cwood')] if i%4==0 else [])
        o+=[box((x*1.1,y*1.1,2),(3,3,2.4),'stone',.8,rz(a))]
    o+=_candles([(r*.8*math.cos(a+.4),r*.8*math.sin(a+.4),5) for a in np.linspace(0,6.28,8,endpoint=False)])
    return o
def site_circle(s,x,y,r=24):
    X,Y=x*T,y*T;s.plane('z',1.3,lambda a,b,z:np.abs(np.hypot(a-X,b-Y)-r)<1.3,'dred');s.plane('z',1.35,lambda a,b,z:np.abs(np.hypot(a-X,b-Y)-r*.8)<.9,'dred')
    s.plane('z',1.4,lambda a,b,z:rune((b-Y),-(a-X),0,2.2,.9),'e_r2')
mat('runest','0c0d16 1b1d2a 31343f 4e5057 72726f a09a8b',tex=lambda P,N:(stonet(P,N)[0],np.where(rune(P[:,1],P[:,2],15,1.4,.6)&(P[:,0]>3.),MI['e_or'],np.where(fbm(P[:,0]*.09+2,P[:,1]*.09+P[:,2]*.05,35)>.64,MI['moss'],-1))))
def c_runestone():
    return [box((0,0,.6),(13,11,.6),'dirt',.5),Pr(lambda p:(ln(np.stack([p[:,0]/5,p[:,1]/9,np.maximum(p[:,2]-14,0)/14+0*p[:,0]],-1))-1)*4,'runest',(0,0,14),28)]+_rocks(11,6,8,'stone')
CULT=dict(c_altar=c_altar,c_banner_stand=c_banner_stand,c_banner_pole=c_banner_pole,c_skull_pole=c_skull_pole,c_frame=c_frame,c_site=c_site,c_runestone=c_runestone)
# ================= спрайты
def scene_obj(o,F,yaw=0.,W=300,H=340,ox=150,oy=250,amb=(78,74,108)):
    s=Scene(W,H,ox,oy);s.vhi=(200,200,220);M=rz(yaw);s.add(o,(0,0,0),yaw,sc=1.)
    for P,c,r,k,f in F.lights:s.light(M@V(*P),c,r,k,False,f)
    s.bake(amb,(.2,-1,.7),(120,78,70));rs=np.random.RandomState(7)
    tg=tongues(s,F,M,V(0,0,0),rs);sm=[(M@V(*P),k) for P,k in F.smoke];return s,tg,sm
SPR=[('хата_горит',lambda:hata(state='burning'),0.),('хата_догорает',lambda:hata(state='collapsing',seed=1),0.),('хата_сгорела',lambda:hata(state='burnt'),0.),('хата_руины',lambda:hata(state='ruin',seed=2),0.),
     ('хата_целая',lambda:hata(state='scorched'),0.),
     ('кирпичный_горит',lambda:brickhouse(state='burning'),0.),('кирпичный_догорает',lambda:brickhouse(state='collapsing',seed=1),0.),('кирпичный_сгорел',lambda:brickhouse(state='burnt'),0.),('кирпичный_руины',lambda:brickhouse(state='ruin',seed=2),0.)]
def render_spr(i):
    n,fn,yaw=SPR[i];o,F=fn();s,tg,sm=scene_obj(o,F,yaw);return n,[compose(s,f,tg,sm,sm[:2],smk=80) for f in range(NF)]
def render_cult(k):
    s=Scene(160,160,80,120);s.vhi=(120,120,120);s.add(CULT[k](),(0,0,0),.15,sc=1.)
    if k=='c_site':site_circle(s,0,0)
    s.bake((90,84,110),(.2,-1,.7),(120,78,70));return k,s.render(0,bloom=.4,vig=0),s.D>-9e4

# ================= лес
def _pinet(P,N):
    a=np.arctan2(N[:,1],N[:,0]);m=.85+.45*(vn(a*4+P[:,2]*.05,P[:,2]*.35,91)-.5)+.25*(vn(P[:,0]*.4,P[:,1]*.4+P[:,2]*.4,92)-.5)
    return np.where(N[:,2]>.35,m*1.1,m*.85),None
mat('needles','07090a 0d1312 151d19 1f2a21 2c3a2a 3d4c33',tex=dirtt)
mat('pine','05090a 0a1414 112220 1a3329 284836 3a5e40',tex=_pinet)
def pine(hh=110,r=22,sd=0,burnt=False):
    rs=np.random.RandomState(sd);m='charw' if burnt else 'pine';o=[cap((0,0,0),(0,0,hh*.3),2.6,2,'bark' if not burnt else 'charw')]
    n=5
    for i in range(n):
        z0=hh*(.16+.15*i);rr=r*(1-.17*i)*rs.uniform(.9,1.08)
        if burnt:o+=[cap((0,0,z0),(rr*.6*math.cos(k*2.1+i),rr*.6*math.sin(k*2.1+i),z0-4),.8,.4,m) for k in range(3)];continue
        o+=[cone((0,0,z0),(0,0,z0+hh*.26),rr,1.2,m)]
    o+=[cap((0,0,hh*.3),(0,0,hh),1.6 if burnt else 1.4,.4,'charw' if burnt else 'bark')]
    return o
def inside(x,y):   # x,y в тайлах; >1 снаружи деревни (скруглённый прямоугольник)
    return (np.abs(x-11.)/10.)**4+(np.abs(y-9.2)/8.4)**4
# ================= деревня
def village3():
    n,m=22,18;s=outdoor(n,m,'ash');s.vhi=(n*T+60,m*T+60,200)
    s.plane('z',.05,lambda x,y,z:(fbm(x*.012+3,y*.012,23)+.12*(np.hypot(x-11*T,y-9*T)>9*T)>.55),'grass')
    s.plane('z',.06,lambda x,y,z:inside(x/T,y/T)+.25*(fbm(x*.03,y*.03,5)-.5)>.82,'needles')
    s.plane('z',.08,lambda x,y,z:np.abs(y-9.6*T-30*np.sin(x*.007))<30+16*fbm(x*.03,y*.03,3),'dirt')
    B=[(hata(30,40,34,40,'scorched',1,0),3,6,0.),(brickhouse(30,38,40,30,'burnt',1,0),12,2,0.),
       (hata(30,38,34,40,'burning',1,3),17,5.2,0.),(brickhouse(28,34,38,28,'burning',1,4),6.8,2.2,0.),
       (hata(32,38,34,40,'collapsing',1,5),6.6,13.4,0.),(hata(30,40,34,40,'ruin',1,6),15.4,14.4,math.pi/2),(brickhouse(28,32,38,28,'collapsing',1,7),2.8,13.8,math.pi/2)]
    tg=[];sm=[];sp=[];s.gfires=[];rs=np.random.RandomState(11)
    for k,((o,Fi),x,y,yaw) in enumerate(B):
        pos=V(x*T,y*T,0);M=rz(yaw)
        if k>1:s.plane('z',.12,lambda a,b,z,x=x,y=y,k=k:(np.abs(a-x*T)<58)&(np.abs(b-y*T)<62)&(fbm(a*.05,b*.05,k+40)>.4),'charf')
        s.add(o,(x*T,y*T,0),yaw,sc=1.)
        for P,c,r,kk,f in Fi.lights:s.light(M@V(*P)+pos,c,r,kk,False,f)
        tg+=tongues(s,Fi,M,pos,rs);q=[(M@V(*P)+pos,kk) for P,kk in Fi.smoke];sm+=q;sp+=q[:2]
        if Fi.floor or Fi.roof:s.gfires.append([float(pos[0]),float(pos[1]),40.])
        elif Fi.pts:s.gfires.append([float(pos[0]),float(pos[1]),8.])
    # огороды и заборы
    garden(s,8.6,3.0,10.6,4.6,1);garden(s,4.4,10.9,6.0,12.2,2);garden(s,17.6,7.0,19.6,8.2,3);garden(s,12.6,15.2,14.0,16.6,4)
    F_=[((1.6,4.0),(1.6,8.2),0,0),((1.6,8.2),(4.6,8.2),1,1),((8.4,2.8),(10.8,2.8),0,2),((10.8,2.8),(10.8,4.8),2,3),((8.4,4.8),(10.2,4.8),1,4),
        ((15.2,3.4),(19.0,3.4),2,5),((19.0,3.4),(19.0,7.0),0,6),((17.4,8.4),(19.8,8.4),1,7),((4.2,10.7),(6.2,10.7),0,8),((6.2,10.7),(6.2,12.4),2,9),
        ((12.4,15.0),(14.2,15.0),1,10),((14.2,15.0),(14.2,16.8),0,11),((4.6,11.8),(4.6,15.6),2,12),((13.6,12.8),(17.4,12.8),1,13)]
    for (a,b,br,sd) in F_:
        a=V(*a)*T;b=V(*b)*T;d=b-a;L=float(np.linalg.norm(d));c=(a+b)/2
        f=fence_picket(L,br==1,sd) if sd%3==1 else fence_wattle(L,br,sd,'wattleC' if br==2 else 'wattle')
        s.add(xf(f,None,(0,0,0),1.),(c[0],c[1],0),math.atan2(d[1],d[0]),sc=1.)
    # культисты: спрайты прямо из присланного листа (cult_sprites/), вставляются в кадр с учётом глубины
    s.stamps=[]
    for nm,x,y,fl in (('ritual_site',11.2,13.4,0),('ritual_frame',9.2,6.0,1),('banner_pole',5.6,7.6,0),('banner_pole',10.0,11.6,1),('banner_pole',15.6,10.8,0)):s.stamps.append((nm,V(x*T,y*T,0),fl))
    s.light((11.2*T,13.4*T,20),(255,70,40),90,.7,False,.15)
    # прочее
    s.add(wellp(True),(11*T,9*T,0),.3,sc=1.)
    for i,(x,y) in enumerate(((8.4,7),(13.6,11.6),(9.6,11.8),(16,9.2),(5.6,9.6))):s.add(lay(goblin) if i%2 else bones(i+3,8),(x*T,y*T,0),i*1.3);blood(s,x,y,20,i)
    for i,(x,y) in enumerate(((7.4,6.2),(9.8,7.6),(12.4,7.2),(14.6,6.8),(15.8,10.4),(10.2,12.2),(8.6,13.4),(5.2,12.8),(3.6,9.6),(18.4,11.6),(13.2,14.2),(16.6,13.4),(9.6,4.0),(18.2,7.6),(5.2,4.6))):deadchick(s,x,y,i)
    for i,(x,y) in enumerate(((5.2,7.4),(14.8,4.4),(8.2,12.4),(16.6,7.4),(12.8,10.8),(4.4,4.6),(9.4,14.6),(18.8,12.4),(10.4,6.8),(3.6,11.4))):loot(s,x,y,i)
    s.add(wagon(),(20*T,9.4*T,0),math.pi-.1,sc=.8)
    # лес по краю
    k=0
    for gy in np.arange(-16,34,1.0):
        for gx in np.arange(-12,38,1.0):
            x=gx+rs.uniform(-.38,.38)+(.5 if int(gy)%2 else 0);y=gy+rs.uniform(-.38,.38);v=inside(x,y)
            sx=s.ox+(x-y)*T*.70711;sy=s.oy+(x+y)*T*.35355
            if not(-30<sx<s.w+30 and -10<sy<s.h+120):continue
            if v<1.05+rs.uniform(0,.25):continue
            if abs(y*T-9.6*T-30*math.sin(x*T*.007))<34 and v<3.5:continue   # просека для дороги
            k+=1;hh=rs.uniform(95,140)*(1.12 if v>1.6 else .95);bt=v<1.35 and rs.rand()<.25
            s.add(pine(hh,rs.uniform(17,24),k,bt),(x*T,y*T,0),rs.uniform(0,6),sc=1.)
    s.tufts(1600,lambda x,y:fbm(x*.02,y*.02,3)>.45,'grass',7,4);s.outdoor=(.16,.13,.16);s.bake((78,74,108),(.2,-1,.7),(120,78,70))
    return s,tg,sm,sp
def save_village(D,name='village'):
    s,tg,sm,sp=village3();fr=[compose(s,i,tg,sm,sp,smk=90)[...,:3] for i in range(NF)]
    q,pal=quant(fr[0],160);w,h=s.w,s.h;strip=Image.new('RGB',(w,h*NF))
    for i,f in enumerate(fr):strip.paste(quant(f,0,pal)[0].convert('RGB'),(0,i*h))
    strip.quantize(256,kmeans=0,dither=0).convert('RGB').save(os.path.join(D,name+'.png'),optimize=True)
    dep=np.where(s.D<-9e4,-400,s.D);d16=np.clip((dep+400)/2400*65535,0,65535).astype(np.uint16);im=np.zeros((h,w,3),np.uint8);im[...,0]=d16>>8;im[...,1]=d16&255;Image.fromarray(im).save(os.path.join(D,name+'_depth.png'))
    WX,WY=s.rn*T,s.rm*T;r=3.;nx,ny=int(WX/r),int(WY/r);occ=s.vg[40:40+nx,40:40+ny,3:9].any(2);occ[:2]=occ[-2:]=True;occ[:,:2]=occ[:,-2:]=True
    gx,gy=np.meshgrid((np.arange(nx)+.5)*r/T,(np.arange(ny)+.5)*r/T,indexing='ij');occ|=inside(gx,gy)>.97   # лес непроходим
    for nm,P,fl in s.stamps:
        if STR[nm]:occ|=np.hypot(gx*T-P[0],gy*T-P[1])<STR[nm]
    o2=occ.copy()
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
if __name__=='__main__':
    from multiprocessing import Pool
    out=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','дома_v3');os.makedirs(out,exist_ok=True);only=sys.argv[2:]
    if not only or 'village' in only:print(save_village(out))
    idx=[i for i,v in enumerate(SPR) if not only or v[0] in only]
    if idx:
        with Pool(4) as p:R=p.map(render_spr,idx)
        for n_,frs in R:Image.fromarray(np.concatenate(frs,1),'RGBA').save(os.path.join(out,n_+'.png'),optimize=True);print(n_)
