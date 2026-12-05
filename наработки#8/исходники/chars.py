# -*- coding: utf-8 -*-
from engine import *
import math
BASE=dict(ph=None,bob=0.,lean=0.,rh=None,rw=None,lh=None,lw=None,glow=1.,t=0.)
# ---- материалы новых героев
def _scalet(P,N):   # чешуя: ряды полукругов
    r=np.floor(P[:,2]/1.5);u=(P[:,0]*.55+P[:,1]*.55+r*.5)%1.;v=P[:,2]/1.5-r
    return np.where((v<.22)|(np.abs(u-.5)>.42),.82,1.),None
mat('scale','0b1424 172c46 26486e 3a6c98 5b98c0 92c8de',.1,tex=_scalet)
mat('belly','2a1e1c 5a463a 8f7860 bfa888 e2d0ac f6ecd0')
def _stripet(P,N): return np.ones(len(P)),np.where(((P[:,0]+P[:,1])*.62)%2<.75,MI['dred'],-1)
mat('stripe','1a0a0c 3c1514 6a2a1c 9a4a26 c06c34 de9a52',tex=_stripet)
def _quiltt(P,N):   # стёганая бригантина ромбами
    a=(P[:,2]+P[:,1])*.55;c=(P[:,2]-P[:,1])*.55;return np.where((a%1<.16)|(c%1<.16),.7,1.),None
mat('quilt','150c10 2c1818 4a2a20 6f432c 966240 bd8c5c',tex=_quiltt)
mat('linen','1e1a1c 3e3836 66605a 8f877c b5ad9c d6cfbd')
mat('hairb','1a100c 33201a 5a3a26 82583a a87a52 c89e70')
mat('tunic','140f12 2a2022 453730 64523f 857059 a38f74')
mat('rangd','0a0c0e 15191a 232a28 343d38 4a544b 66705f')
mat('rleaf','07120f 0f2418 1c4022 2f6229 4f8a34 86b84a')
mat('rleaf2','06100c 0c1c14 15301b 22491f 386628 5c8a36')
mat('beard','17141c 302b34 52494f 7a6e6c a49786 cbbfa8')
mat('skinl','3a1e22 6e3a34 a8664c d0946c ecbc92 fbe0c0')
mat('beardk','060507 0f0b0d 1a1416 272022 382e2e 4c403c')
mat('skullw','2a2016 54432c 86704e b29b72 d6c296 eedfb8',.1)
mat('plum','07101a 0e1e2a 17303e 224656 336470 4c8686',.1)   # тёмно-бирюзовый камзол Никса
mat('ashc','0d0c10 1c1a20 2e2b32 444048 5e5960 7c7680')
mat('beardb','0c0808 1c1210 2e1e18 432c22 5a3c2c 744e38')
mat('hairk','08060a 120e14 1e1820 2c2430 3e3442 544858')
EYES['nyx']=(['o','d'],['ooo','...','wdw','.d.'])   # симметричные: зрачок по центру, взгляд прямо
EYES['deer']=(['ddd','ddd'],['.ddd.','ddddd','ddddd','.ddd.'])   # чисто чёрные глаза в глазницах маски
EYES['old']=(['oo','.d'],['oooo.','.oooo','..dd.','..dd.'])
EYES['s_nyx']=EYES['s_old']=EYES['s_deer']=(['d'],['d'])   # для мелкого игрового масштаба   # для мелкого игрового масштаба
mat('lining','1a1012 35221c 5a3c2a 85603f b08a5c d8ba86')
def arm(sh,hand,m1,m2,r=2.6,hm='skin',out=1,cuff=None):
    sh=V(*sh);hand=V(*hand);mid=(sh+hand)/2;d=np.linalg.norm(hand-sh);b=max(0,11**2-d*d)**.5*.35
    el=mid+V(-.5,out*.5,-.7)*b
    o=[cap(sh,el,r,r*.9,m1),cap(el,hand,r*.95,r*.85,m2),ell(hand,r*.95,hm)]
    if cuff:o.append(cap(el+(hand-el)*.35,el+(hand-el)*.8,r*1.12,r*1.02,cuff))
    return o
def legs(p,m1='dleather',m2='leather',r=3.2,hip=17,sp=4,mf=None,knee=None,claws=None):
    o=[]
    for s in(1,-1):
        x=z=0.
        if p['ph'] is not None:
            a=p['ph']+(0 if s>0 else math.pi);x=math.sin(a)*6;z=max(0,math.cos(a))*3.5
        o+=[cap((0,s*sp*.8,hip+p['bob']),(x*.5+1,s*sp,9+z*.6),r,r*.85,m1),cap((x*.5+1,s*sp,9+z*.6),(x,s*sp,3+z),r*.95,r*.9,m2),
            box((x+1.4,s*sp,1.9+z),(4,2.5,1.9),mf or m2,1.2)]
        if knee:o.append(ell((x*.5+1.3,s*sp,9.4+z*.6),(r*1.15,r*1.15,r*.8),knee))
        if claws:o+=[cap((x+4,s*sp+k,1.6+z),(x+6.4,s*sp+k*1.3,.5+z),.75,.25,claws) for k in(-1.5,0,1.5)]+[cap((x-2,s*sp,1.6+z),(x-3.6,s*sp,.5+z),.7,.25,claws)]
    return o
def skull(c,k=1.,m='bone'):
    """маленький череп-украшение, смотрит вперёд (+x)"""
    c=V(*c);return [ell(c,(2.3*k,2.3*k,2.4*k),m),box(c+V(1.3,0,-2)*k,(1*k,1.3*k,.8*k),m,.3*k),ell(c+V(2*k,.95*k,.1*k),.75*k,'dark'),ell(c+V(2*k,-.95*k,.1*k),.75*k,'dark'),ell(c+V(2.25*k,0,-1*k),.4*k,'dark')]
def blade(h,d,L,w=1.9,m='steel',guard='gold',th=.9):
    h=V(*h);d=V(*d);d/=np.linalg.norm(d);B=basis(d,(0,1,0));c=h+d*(L/2+3)
    side=B[0]
    return [cap(h-d*3.5,h+d*2,1.1,1.1,'leather'),ell(h-d*4.2,1.6,guard),cap(h+d*2.6-side*4,h+d*2.6+side*4,1.1,1.1,guard),
            box(c,(w,th,L/2),m,.3,B),cap(h+d*(L+2.5),h+d*(L+5.5),w*.8,.3,m)]
def axe(h,d,L,two=True,back=9):
    h=V(*h);d=V(*d);d/=np.linalg.norm(d);B=basis(d,(0,1,0));t=h+d*L;o=[cap(h-d*back,t+d*2,1.2,1.2,'wood')]
    for s in((1,-1) if two else(1,)):
        o.append(inter(box(t-d*1+B[0]*s*5,(5,1.1,6),'steel',.2,B),ell(t-d*1+B[0]*s*2.5,(7.5,3,7.5),'steel',B)))
    return o+[box(t-d,(2,1.7,2.4),'rust',.3,B)]
def shield(c,m='steel',rim='gold',boss='gold',r=8,kite=True,d=(1,0,0)):
    c=V(*c);B=basis(d)  # B[0]~верх, B[1]~бок, B[2]=наружу
    if kite:
        k=inter(box(c,(r*1.25,r*.85,1.3),m,.8,B),ell(c+B[0]*r*.35,(r*1.6,r*.98,9),m,B))
        kr=inter(box(c-B[2]*.4,(r*1.25+1.2,r*.85+1.2,1.2),rim,.8,B),ell(c+B[0]*r*.35-B[2]*.4,(r*1.6+1.3,r*.98+1.2,9),rim,B))
        return [kr,k,box(c+B[2]*1.2+B[0]*1,(r*.8,1,.8),boss,.2,B),box(c+B[2]*1.2+B[0]*3,(1,r*.5,.8),boss,.2,B)]
    return [cone(c-B[2],c+B[2]*.8,r,r,m),tor(c+B[2]*.6,r-.3,1.1,rim,d),ell(c+B[2]*1.2,2.6,boss)]
def eyes(hc,m='e_yel',r=1.5,sep=3.2,x=7.6,z=0.):
    return [ell((hc[0]+x,hc[1]+s*sep,hc[2]+z),r,m) for s in(1,-1)]
def eyepair(H,y,x,z,kind,col='white'):
    """невидимая метка: рендер ставит на её место пиксельный штамп глаз"""
    p=Pr(lambda q:np.full(len(q),1e3,F32),col,(H[0]+x,0,H[2]+z),.5);c=p.c
    p.eye=[c+V(0,y,0),c-V(0,y,0),c+V(1,0,0),kind,col];return [p]
def cape(m,top=35,bot=5,w=9,x=-6.5,flare=5,sway=0.):
    def f(p):
        t=np.clip((top-p[:,2])/(top-bot),0,1);xc=x-flare*t+np.sin(p[:,1]*.75+sway)*1.1*t-sway*1.5*t
        ww=w*(.72+.4*t);ed=bot+2.5*np.abs(np.sin(p[:,1]*1.1))
        return np.maximum(np.maximum(np.abs(p[:,0]-xc+.06*p[:,1]**2*(1-t)*-.6)-1.1,np.abs(p[:,1])-ww),np.maximum(ed-p[:,2],p[:,2]-top))*.6
    return Pr(f,m,(x-flare/2,0,(top+bot)/2),(top-bot)/2+w)
def hands(p,rh,rw,lh,lw=(1,0,0)):
    b=V(0,0,p['bob']);g=lambda k,d:V(*(p[k] if p[k] is not None else d))
    sw=0 if p['ph'] is None else math.sin(p['ph'])*3
    R_=g('rh',rh)+b+(V(sw,0,0) if p['rh'] is None else 0);L_=g('lh',lh)+b+(V(-sw,0,0) if p['lh'] is None else 0)
    return R_,g('rw',rw),L_,g('lw',lw)
def torso(b,m,r=(6.2,7.6,9.5),z=27): return ell((0,0,z+b),r,m)
# ============ КЛАССЫ
def fighter(p):
    b=p['bob'];H=(1,0,45+b);rh,rw,lh,_=hands(p,(6,-11,21),(.55,-.15,.85),(6,11,24))
    o=legs(p,'dsteel','steel')+[torso(b,'bsteel'),cone((0,0,10+b*.5),(0,0,23+b),8,6,'red',1.2,5),tor((0,0,21.5+b),6.4,1.5,'leather'),box((6,0,21.5+b),(1.2,2,1.8),'gold',.3)]
    for s in(1,-1):o+=[ell((0,s*8.6,34.5+b),(5,4.6,4.4),'steel'),tor((0,s*9.6,32.2+b),3.9,1,'rust')]
    o+=arm((0,-8,32+b),rh,'dsteel','steel',hm='leather',out=-1)+arm((0,8,32+b),lh,'dsteel','steel',hm='leather')
    o+=[ell(H,(8.2,7.8,8.6),'steel'),cone((1,0,36.5+b),(1,0,43+b),6.6,8.2,'steel'),inter(box((6,0,45.6+b),(5,5.6,1.1),'dark'),ell(H,(8.6,8.2,9),'dark')),inter(box((6,0,41.5+b),(5,.8,3.4),'dark'),cone((1,0,36+b),(1,0,46+b),7.2,8.7,'dark')),
        box((1,0,52.6+b),(7.6,.8,1.8),'steel',.5),cap((1,0,54+b),(-9,0,55+b+math.sin(p['t'])),2.4,1.6,'red'),cap((-9,0,55+b),(-14,0,48+b),1.8,.5,'red')]
    o+=[cape('red',36+b,7,8.5,sway=math.sin(p['t'])*.8)]+blade(rh,rw,24)+shield(V(*lh)+V(3,2,-1),'dred','steel','gold',8.5,True,(1,.25,.1))
    return o
def paladin(p):
    b=p['bob'];H=(1,0,46+b);rh,rw,lh,_=hands(p,(7,-12,22),(.35,-.1,.95),(7,11,25))
    o=legs(p,'steel','steel',3.6)+[torso(b,'steel',(6.8,8.4,10)),cone((0,0,7+b*.5),(0,0,33+b),8.6,6.9,'crosstab',1.,5),tor((0,0,21+b),7.5,1.4,'gold')]
    for s in(1,-1):o+=[ell((0,s*9.6,35+b),(5.8,5.2,5.2),'steel'),tor((0,s*10.5,32.4+b),4.6,1.1,'gold'),cap((0,s*10.5,39+b),(0,s*12.5,42+b),1.4,.5,'gold')]
    o+=arm((0,-9,32+b),rh,'steel','steel',3,'steel',-1)+arm((0,9,32+b),lh,'steel','steel',3,'steel')
    o+=[cone((1,0,37.5+b),(1,0,54+b),7.4,8,'steel'),ell((1,0,53.5+b),(8,8,2.6),'steel'),inter(box((6,0,47.8+b),(4,6,1),'dark'),cone((1,0,38+b),(1,0,55+b),8.1,8.6,'dark')),inter(box((6,0,46+b),(4,.9,7.5),'gold'),cone((1,0,37+b),(1,0,55+b),8.2,8.8,'gold')),tor((1,0,50.8+b),8.1,.9,'gold')]
    for k in range(6):
        a=k*math.pi/3;o.append(cap((1+7.6*math.cos(a),7.6*math.sin(a),54+b),(1+8*math.cos(a),8*math.sin(a),57.5+b),1.3,.5,'gold'))
    d=V(*rw);d/=np.linalg.norm(d);B=basis(d,(0,1,0));t=V(*rh)+d*22
    o+=[cape('blue',36+b,4,9.5,sway=math.sin(p['t'])*.6),cap(V(*rh)-d*8,t,1.3,1.3,'wood'),box(t,(4,7,4),'steel',.8,B),box(t+B[1]*6.6,(4.6,1.2,4.6),'gold',.4,B),box(t-B[1]*6.6,(4.6,1.2,4.6),'gold',.4,B),ell(t,(4.7,2,2.2),'e_yel',B)]   # боёк смотрит по направлению удара
    return o+shield(V(*lh)+V(3,2,-3),'blue','gold','gold',9.5,True,(1,.25,.1))
def barbarian(p):
    """Ульф — драконорождённый: синяя чешуя, бригантина, полосатые шаровары, два топора"""
    b=p['bob'];H=(2.5,0,46+b);rh,rw,lh,lw=hands(p,(7,-12,20),(.25,-.28,.95),(8,11,21),(.35,.15,-1));sw=math.sin(p['t'])
    o=legs(p,'stripe','stripe',4.1,17,4.8,mf='scale',claws='black')
    o+=[torso(b,'quilt',(7.2,9.4,10.2),28),cone((0,0,12+b*.5),(0,0,22+b),8.9,7.6,'leather',1,6),tor((0,0,22.4+b),7.7,1.3,'leather'),tor((0,0,25+b),7.5,1.2,'dleather'),
        box((7.3,-2,22.4+b),(.7,1.4,1.2),'steel',.2),box((7.1,2.5,25+b),(.7,1.3,1.1),'steel',.2),cap((5.6,7.8,36+b),(6.6,-7,22+b),1.1,1.1,'dleather')]
    for s in(1,-1):o+=[ell((0,s*9.6,35.5+b),(5.6,5.4,4.6),'steel'),tor((0,s*10.4,33.4+b),4.6,.9,'dsteel')]
    o+=[tor((0,0,36.4+b),6.6,2.3,'dred'),cone((0,0,35+b),(1,0,40.5+b),6.2,4.6,'steel')]
    o+=arm((0,-10,33+b),rh,'scale','scale',3.8,'scale',-1,'leather')+arm((0,10,33+b),lh,'scale','scale',3.8,'scale',1,'leather')
    # хвост
    q=[V(-5,0,18+b),V(-12,1+sw,10),V(-18,3+sw*2,4),V(-23,5+sw*3,1.4),V(-27,6+sw*3.5,1)]
    for i in range(4):o.append(cap(q[i],q[i+1],3.8-.8*i,3-.8*i if i<3 else .5,'scale'))
    o+=[cap(q[3]+V(0,0,1.2),q[3]+V(-1,0,3.6),.7,.2,'bone'),cap(q[2]+V(0,0,2.6),q[2]+V(-1.4,0,5),.8,.2,'bone')]
    # голова ящера
    o+=[cap((0,0,37+b),(3,0,43+b),3.8,3.4,'scale'),cap((4.5,0,39+b),(6,0,43+b),2.6,2.4,'belly'),ell(H,(5.8,5.2,5.4),'scale'),cap((5,0,46.4+b),(13.6,0,45.4+b),3.7,2.6,'scale'),
        cap((3.5,0,42.4+b),(12.8,0,42.6+b),2.9,1.8,'belly'),ell((14,0,45.7+b),(1.4,1.9,1.5),'scale')]
    for s in(1,-1):
        o+=[cap((5,s*2.7,48.6+b),(9,s*2.1,47.8+b),1.5,1,'scale'),ell((14.3,s*1,46.3+b),.5,'dark')]
        o+=[cap((-.5,s*3,49+b),(-9,s*4.4,49.6+b),1.7,.45,'bone'),cap((1,s*4.6,46.4+b),(-6,s*6.6,45.4+b),1.3,.4,'bone'),cap((3,s*4.8,43+b),(-1.5,s*7.2,41+b),1,.3,'belly')]
        o+=[cap((k,s*2.15,44+b),(k,s*2.2,42.8+b),.5,.15,'white') for k in(6.5,9,11.5)]
    o+=[cap((-1.5-k*2.6,0,50.6+b-k*1.4),(-4-k*2.6,0,51.2+b-k*1.6),.9,.25,'belly') for k in range(3)]
    o+=eyepair(H,3.3,5.2,1.6,'goblin','e_y2')
    # топоры: большой с шипом в правой, малый в левой
    d=V(*rw);d/=np.linalg.norm(d);bt=V(*rh)-d*10
    o+=axe(rh,rw,21,two=False,back=10)+[cone(bt,bt-d*4,1.3,.2,'steel'),tor(bt+d*.5,1.3,.7,'steel',tuple(d)),cap(V(*rh)+d*21,V(*rh)+d*25,1.2,.2,'steel')]
    return o+xf(axe(lh,lw,11,two=False,back=2),None,V(*lh)*(1-.7),.7)
def rogue(p):
    """Никс — бродяга: тёмные волосы назад, короткая борода, серый шарф-капюшон, коричневая туника, перевязь, скатка за спиной, высокие сапоги"""
    b=p['bob']-.5;H=(1.2,0,45.6+b);rh,rw,lh,lw=hands(p,(8,-10,20),(.9,.1,.35),(8,10,20),(.9,-.1,.35))
    o=legs(p,'ashc','dleather',2.8,18,3.9,mf='dleather',knee='leather')
    o+=[cone((0,0,14.5+b*.5),(0,0,21+b),6.8,6.2,'black',.3,6),torso(b,'tunic',(5.2,6.8,9.2),28.6),cone((0,0,15.5+b*.5),(0,0,23.5+b),7.1,5.6,'tunic',.8,6)]
    # пояс, пряжка, подсумки, перевязь через грудь
    o+=[tor((0,0,22.4+b),5.9,1.1,'dleather'),box((6,0,22.4+b),(.6,1.4,1.2),'gold',.25),box((5.6,0,22.4+b),(.4,.7,.6),'dleather',.1),
        box((3.4,5.4,20.4+b),(1.6,1.4,1.8),'leather',.6),box((3.6,-5.4,20.4+b),(1.4,1.3,1.6),'leather',.6),box((.2,-6.6,20.6+b),(1.5,1,1.9),'dleather',.5),
        cap((4.4,-6,35+b),(5.6,5.4,22.6+b),.8,.8,'leather')]
    for t_ in(.3,.5,.7):o.append(ell(V(4.4,-6,35+b)*(1-t_)+V(5.6,5.4,22.6+b)*t_+V(.5,0,0),.75,'leather'))
    o+=arm((0,-7,32.6+b),rh,'tunic','skinl',2.3,'skinl',-1,'dleather')+arm((0,7,32.6+b),lh,'tunic','skinl',2.3,'skinl',1,'dleather')
    for s in(1,-1):o.append(ell((-.2,s*7.2,33.4+b),(3.3,3.1,3),'tunic'))   # короткие рукава
    # скатка и мешок за спиной
    o+=[box((-6.2,0,29+b),(1.8,4.4,4.8),'dleather',1.2),cap((-6.4,-6,35.6+b),(-6.4,6,35.6+b),2.3,2.3,'lining'),tor((-6.4,-3,35.6+b),2.3,.4,'dleather',(0,1,0)),tor((-6.4,3,35.6+b),2.3,.4,'dleather',(0,1,0))]
    # серый шарф-капюшон на шее и плечах
    o+=[ell((0,0,36.8+b),(6.2,8,3.4),'ashc'),cone((.3,0,35.5+b),(.8,0,41+b),5.2,4,'ashc',.5,5),cap((-3,2,36+b),(-5,3.4,31+b),1.6,.8,'ashc')]
    # голова: узкое лицо, прямой нос, аккуратная короткая борода
    o+=[ell(H,(4.6,4.3,5.4),'skinl'),ell((2.6,0,42.4+b),(3.4,3.6,2.4),'skinl'),cap((4.9,-2.5,47.2+b),(4.9,2.5,47.2+b),.65,.65,'skinl'),cap((5.4,0,46.8+b),(6.4,0,44.6+b),.7,.5,'skinl'),
        ell((2.8,0,41.8+b),(3.4,4.2,2.6),'beardb'),ell((4.6,0,40.5+b),(1.8,2.4,2.2),'beardb'),cap((5.7,-1.5,43.5+b),(5.7,1.5,43.5+b),.55,.5,'beardb')]
    for s in(1,-1):o+=[cap((5.7,s*1.5,43.5+b),(5.2,s*2.4,42+b),.5,.35,'beardb'),cap((1.4,s*4.1,45.4+b),(3.2,s*3.8,42+b),.9,1,'beardb'),ell((.4,s*4.4,45.6+b),(.9,.6,1.4),'skinl')]
    # волосы: тёмно-каштановые, зачёсаны назад с объёмом, прикрывают виски, сзади до шеи
    o+=[ell((-.6,0,48.6+b),(5.2,4.9,3.6),'beardb'),ell((-2.6,0,45.4+b),(3.8,4.8,5),'beardb'),cap((-3.4,0,44+b),(-4,0,40.6+b),2.6,1.6,'beardb')]
    for k in(-2,-1,0,1,2):o.append(cap((4.3,k*.95,49.4+b-.3*abs(k)),(-4.2,k*1.25,50.6+b-.55*abs(k)),1.25,1,'beardb'))
    for s in(1,-1):o+=[cap((1.6,s*4.3,48.8+b),(-.6,s*4.7,45.8+b),1.1,.8,'beardb'),cap((-2,s*4.4,47.4+b),(-3.2,s*4.2,42.6+b),1.1,.7,'beardb')]
    o+=[cap((4.6,-1.6,49.8+b),(5.6,-3,47.6+b),.7,.3,'beardb')]
    o+=eyepair(H,2,4.5,1.2,'nyx','beardb')
    return o+blade(rh,rw,13,1.4,'steel','dsteel')+blade(lh,lw,13,1.4,'steel','dsteel')
def mage(p):
    """Зефир — старый волшебник: седая длинная борода, густые брови, большой нос, остроконечная шляпа"""
    b=p['bob'];rh,rw,lh,_=hands(p,(8,-11,23),(.05,-.06,1),(8,10,24))
    o=[cone((0,0,.5),(0,0,34+b),10.5,5.2,'robezig',1.2,8),torso(b,'purple',(5.4,6.6,8),28),tor((0,0,23+b),7.3,1.2,'gold')]
    for s,hd in((1,lh),(-1,rh)):o+=[cap((0,s*7,32+b),V(*hd)-V(1,0,-1),2.8,4,'purple'),ell(hd,2.3,'skin')]
    H=(1.5,0,41.5+b);o+=[cap((0,0,35+b),(1,0,39+b),2.6,2.6,'skin'),ell(H,(5.6,5.3,5.8),'skin'),cap((6.4,0,42.4+b),(7.8,0,40+b),1.1,.85,'skin')]
    for s in(1,-1):o+=[ell((.6,s*5.2,41.4+b),(1,.7,1.6),'skin'),cap((5.6,s*.9,44.4+b),(5,s*3.8,44.8+b),.8,.5,'white'),ell((-1,s*4.6,42+b),(2.4,1.6,2.6),'white')]
    # седая борода прядями до пояса + усы
    o+=[ell((4.8,0,37.4+b),(2.8,4.8,3.2),'white')]
    for i,y in enumerate(np.linspace(-3.8,3.8,9)):
        L=12+3*math.cos(y*.42)+(1 if i%2 else 0);e=V(7.4,y*.45,38+b-L)
        o+=[cap((6,y,38.8+b),(7.6,y*.8,38+b-L*.45),1.3,1.1,'white'),cap((7.6,y*.8,38+b-L*.45),e,1.1,.3,'white')]
    for s in(1,-1):o+=[cap((4,s*4.8,41.4+b),(5.6,s*4.4,37+b),1,1.1,'white'),cap((7.2,s*.3,39.4+b),(6.9,s*3.2,38.4+b),.8,.45,'white'),cap((6.9,s*3.2,38.4+b),(6.6,s*3.7,35.6+b),.45,.2,'white')]
    o+=eyepair(H,2.3,5.2,1.6,'old','white')
    w=math.sin(p['t'])*.8
    o+=[cone((.2,0,45.6+b),(0,0,47.4+b),13,11,'purple',.8,5),cone((-.3,0,47+b),(-2.6,0,57+b),8.4,5.2,'purple'),cone((-2.6,0,56.5+b),(-6,w,65+b),5.4,2.6,'purple'),cap((-6,w,64.5+b),(-12,w*2,67+b),2.5,.8,'purple'),ell((-13,w*2,66.5+b),1.7,'e_yel'),tor((-.5,0,48.4+b),8.2,1.3,'gold',(-.2,0,1)),box((7.5,0,50+b),(1.2,2,2),'e_blu',.3)]
    d=V(*rw);d/=np.linalg.norm(d);t=V(*rh)+d*24
    o+=[cap(V(*rh)-d*20,t,1.2,1.5,'wood'),cap(t,t+V(0,4,5),1.4,.8,'wood'),cap(t,t+V(0,-4,5),1.4,.8,'wood'),cap(t,t+V(-4,0,5),1.3,.7,'wood'),ell(t+d*5,(2.8*p['glow'],2.8*p['glow'],4.4*p['glow']),'e_blu')]
    if p['glow']>1.05:
        for k in range(6):a=k*1.05+p['t'];o.append(ell(V(*lh)+V(5+4*math.cos(a),4*math.sin(a)+1,2+4*math.sin(a*1.7)),1.2,'e_blu'))
        o.append(ell(V(*lh)+V(5,0,2),2.6*p['glow']-1,'e_blu'))
    return o
def cleric(p):
    b=p['bob'];rh,rw,lh,_=hands(p,(8,-11,21),(.35,-.1,.95),(9,10,25));H=(1.5,0,43+b)
    o=[cone((0,0,.5),(0,0,34+b),10,5.6,'wtrim',1.,7),torso(b,'white',(5.8,7.4,8.5),28),box((5.9,0,18+b*.6),(2.6,2.6,16),'red',.6,basis((-.2,0,1))),tor((0,0,22.5+b),7.6,1.2,'gold'),
       ell((0,0,36+b),(7.4,9,3.2),'gold'),box((8.4,0,20+b),(1,1,4),'gold',.2),box((8.4,0,21+b),(1,2.6,1),'gold',.2)]
    for s,hd in((1,lh),(-1,rh)):o+=[cap((0,s*7.5,32+b),V(*hd)-V(1,0,-1),2.9,3.8,'white'),ell(hd,2.4,'skin')]
    o+=[ell(H,(7.2,7,7.8),'skin'),sub(ell((-.6,0,44.5+b),(8.8,8.6,9),'white'),ell((7.6,0,42+b),(6.6,6,7.6),'white')),ell((8,0,42.4+b),1.4,'skin'),ell((6.8,0,38+b),(2.6,4,2.8),'white'),cap((7.6,0,37+b),(8.4,0,32.5+b),2.3,.8,'white')]
    o+=[box((8.1,0,44.5+b),(1.2,5.6,1.7),'red',.3)]   # повязка на слепых глазах
    o+=[tor((-6.5,0,51+b),9.5,.95,'e_yel',(1,0,.15))]
    for k in range(8):
        a=k*math.pi/4;o.append(cap((-6.5,9.5*math.sin(a),51+9.5*math.cos(a)+b),(-6.5,12.4*math.sin(a),51+12.4*math.cos(a)+b),.9,.4,'gold'))
    d=V(*rw);d/=np.linalg.norm(d);t=V(*rh)+d*18;B=basis(d)
    o+=[cap(V(*rh)-d*6,t,1.2,1.2,'gold'),ell(t+d*2,4.2,'steel')]
    for k in range(6):
        a=k*math.pi/3;q=B[0]*math.cos(a)+B[1]*math.sin(a);o.append(cap(t+d*2+q*3.4,t+d*2+q*5.8,1.4,.5,'gold'))
    c=V(*lh)+V(1,0,-7)   # кадило-фонарь
    o+=[cap(lh,c+V(0,0,5),.6,.6,'gold'),cone(c-V(0,0,3),c+V(0,0,3),3,3,'e_yel'),cone(c+V(0,0,3),c+V(0,0,5.5),3.8,.8,'gold'),cone(c-V(0,0,4.5),c-V(0,0,3),3.4,3.6,'gold')]
    for s in(1,-1):o+=[cap(c+V(2.7,s*2,-3),c+V(2.7,s*2,3),.7,.7,'gold')]
    if p['glow']>1.05:o.append(tor((0,0,2),17*p['glow']-10,1,'e_yel'))
    return o
def ranger(p):
    b=p['bob'];rh,rw,lh,lw=hands(p,(6,-10,22),(0,0,1),(11,7,26),(.12,0,1));H=(1.5,0,43.5+b)
    """Илар — маска-череп оленя, ветвистые рога с вороном, лиственная накидка, тёмная кожа"""
    sw=math.sin(p['t'])
    o=legs(p,'rangd','dleather',2.7,mf='dleather',knee='leather')+[torso(b,'rangd',(5.2,6.6,9.2)),cone((0,0,10+b*.5),(0,0,23+b),7.6,5.4,'rangd',1.9,9),
        box((6.4,0,15.5+b*.5),(1.2,2.6,6.5),'dgreen',.5,basis((-.25,0,1))),tor((0,0,21.5+b),5.9,1.2,'leather'),box((6,0,21.5+b),(.6,1.3,1.1),'gold',.2),
        tor((0,0,19.4+b),6.4,.75,'dleather',(.15,0,1)),cap((4.8,-5.6,34+b),(5.4,4.6,21+b),1,1,'leather'),cap((4.8,5.6,34+b),(5.4,-4.6,21+b),.8,.8,'dleather')]
    o+=arm((0,-6.8,32+b),rh,'rangd','dleather',2.3,'dleather',-1,'leather')+arm((0,6.8,32+b),lh,'rangd','dleather',2.3,'dleather',1,'leather')
    o+=[cap((-7,-4,22+b),(-6,-8,40+b),3,3.2,'leather')]
    o+=blade((3.4,8.2,21.5+b),(-.45,.25,-.85),13,1.5,'dsteel','gold')+[tor((4.6,8.9,23.8+b),1.2,.45,'gold',(1,0,0))]
    # меховая грива под маской
    o+=[ell((.4,0,39.6+b),(5.4,6.4,3.8),'fur'),ell(H,(5.2,5,6),'black')]
    for k in range(14):
        a=-2.6+k*.4;o.append(cap((2.6*math.cos(a)+1,3.2*math.sin(a),41.5+b),(5.6*math.cos(a)+.6,7*math.sin(a),36.2+b-(k%2)),1.5,.4,'fur' if k%3 else 'rangd'))
    # лиственная накидка: три яруса листьев, свисающих вниз
    rs=np.random.RandomState(7)
    for r in range(3):
        nn=13+r*3
        for i in range(nn):
            a=-2.7+5.4*(i+.5*(r%2))/nn;z=38.6-r*2.7+b+rs.uniform(-.4,.4)
            n=V(math.cos(a)*.95,math.sin(a),.6-.12*r);n/=np.linalg.norm(n);t=V(0,0,-1)-n*(-n[2]);t/=np.linalg.norm(t);M_=np.stack([t,np.cross(n,t),n]).astype(F32)
            Lf=rs.uniform(2.7,3.4);c=V((5+r*.9)*math.cos(a)+.2,(7.2+r*1.1)*math.sin(a),z)+t*Lf*.55
            o.append(ell(c,(Lf,rs.uniform(1.4,1.8),.45),('rleaf','rleaf2','rleaf')[(i+r)%3] if r<2 else 'rleaf2',M_))
    for s in(1,-1):o+=[cap((2,s*3.8,48.6+b),(.4,s*8,48.4+b),1.4,.45,'rangd'),ell((1.4,s*6.2,48.6+b),(.6,1.2,.5),'fur')]
    # серебристый череп оленя: свод, длинная морда, скулы, тёмные глазницы
    o+=[ell((3.2,0,47+b),(4.4,4.4,4.2),'skullw'),cone((5,0,45.6+b),(11.2,0,38.8+b),3.2,1.1,'skullw'),cap((5.6,0,47.6+b),(10.6,0,40.8+b),1.1,.6,'skullw'),
        ell((11.4,0,38.4+b),(.9,1.1,.7),'dark')]+[cap((5.4,s*2.9,45+b),(8,s*1.8,41.8+b),.8,.4,'skullw') for s in(1,-1)]+eyepair((3.2,0,47+b),2.7,4.2,0,'deer','dark')
    # рога: плавно изогнутый ствол + отростки
    for s in(1,-1):
        A=[V(1.2,s*3.2,49.8+b),V(.4,s*5.6,53.4+b),V(-.8,s*8.4,56.6+b),V(-1,s*10.6,60.4+b),V(.2,s*11.6,64.4+b),V(2,s*11.8,67.6+b)]
        for i in range(5):o.append(cap(A[i],A[i+1],1.45-.2*i,1.25-.2*i,'skullw'))
        o+=[cap(A[1],A[1]+V(3,s*.2,3.6),.95,.3,'skullw'),cap(A[2],A[2]+V(2.4,-s*1,4.8),.85,.3,'skullw'),cap(A[3],A[3]+V(-2.2,s*2.6,2.2),.75,.25,'skullw'),
            cap(A[4],A[4]+V(-1.8,s*2.2,2.6),.65,.25,'skullw'),cap(A[3],A[3]+V(2.2,-s*.6,3.4),.7,.25,'skullw')]
    # ворон сидит на правом роге, смотрит вперёд
    R_=V(-.8,-8.6,58.8+b);bb=basis((1,0,.45))
    o+=xf([ell(R_,(2.6,1.5,1.7),'black',bb),ell(R_+V(-.3,1.05,.3),(2.6,.5,1.3),'black',bb),ell(R_+V(-.3,-1.05,.3),(2.6,.5,1.3),'black',bb),
        ell(R_+V(2.2,0,1.7),1.2,'black'),cone(R_+V(3.1,0,1.7),R_+V(4.9,0,1.2),.55,.12,'dsteel'),
        box(R_+V(-3.4,0,-1),(.25,.9,1.7),'black',.2,basis((-.5,0,-1))),cap(R_+V(.4,.5,-1.2),R_+V(.6,.5,-2.4),.2,.2,'dsteel'),cap(R_+V(.4,-.5,-1.2),R_+V(.6,-.5,-2.4),.2,.2,'dsteel'),
        ell(R_+V(2.7,.7,2),.3,'e_y2'),ell(R_+V(2.7,-.7,2),.3,'e_y2')],None,R_*(1-1.4),1.4)
    for k in(-1.6,0,1.6):o+=[cap((-6+k*.5,-8+k,40+b),(-6+k*.5,-8.6+k,47+b),.7,.7,'wood'),cap((-6+k*.5,-8.6+k,45+b),(-6+k*.5,-9+k,48.5+b),1.5,1,'red')]
    c=V(*lh);d=V(*lw);d/=np.linalg.norm(d);fw=V(1,0,-d[0]);pr=c+d*0;pts=[c+d*(k*16)+fw*(3.5-6*k*k) for k in np.linspace(-1,1,9)]
    for i in range(8):o.append(cap(pts[i],pts[i+1],1.3,1.3,'wood'))
    o+=[cap(pts[0],V(*rh) if p['rh'] is not None else (pts[0]+pts[-1])/2,.45,.45,'white'),cap(pts[-1],V(*rh) if p['rh'] is not None else (pts[0]+pts[-1])/2,.45,.45,'white')]
    if p['rh'] is not None and p['glow']>1.05:o+=[cap(rh,c+fw*9,.7,.7,'wood'),cap(c+fw*8,c+fw*12,1.5,.3,'e_grn')]
    return o
def necro(p):
    b=p['bob'];rh,rw,lh,_=hands(p,(8,-11,23),(.05,-.1,1),(9,10,25));H=(2,0,43+b)
    """Мортен — маска-череп без нижней челюсти, из-под неё чёрная борода; тёмная мантия с черепами"""
    o=[cone((0,0,.5),(0,0,34+b),10.2,5,'tatter',1.8,9),torso(b,'black',(5.4,6.6,8),28),box((6.2,0,15+b*.5),(2,2.6,13),'dgreen',.5,basis((-.2,0,1))),tor((0,0,22.5+b),7.1,1.2,'dleather')]
    o+=skull((8.2,0,22.6+b),1.05)+skull((5.6,-4.2,31+b),.75)+[cap((5,6,36+b),(6.6,-6,20+b),.9,.9,'dleather')]
    for a in(-.75,0,.75):o+=skull((9.9*math.cos(a),9.9*math.sin(a),4.2),.8)   # черепа по подолу
    for s,hd in((1,lh),(-1,rh)):
        o+=[cap((0,s*7,32+b),V(*hd)-V(1,0,-1),2.8,3.9,'black'),ell(hd,2.2,'paleskin')]
        o+=skull((0,s*8.6,36.4+b),1.5)+[cap((-1,s*8.6,39.4+b),(-3,s*12,44+b),1.2,.3,'bone')]
    # капюшон; маска — верх черепа (без челюсти), под ней тень и борода
    o+=[sub(ell((-.4,0,45+b),(9.2,8.8,9.8),'tatter'),ell((7.6,0,43+b),(6.8,6.2,7.4),'tatter')),cap((-4,0,52+b),(-9,0,54+b),3.6,.6,'black'),ell((1.8,0,41+b),(5.8,5.6,5.4),'void'),
        box((6.4,0,40.7+b),(2.2,3.2,.9),'bone',.5),ell((8.8,0,42.4+b),(.7,.8,1),'dark')]
    # маска: глазницы вырезаны миндалём, в глубине тень и зелёные зрачки
    mk=inter(ell((2.2,0,44.6+b),(6.4,6.2,6.4),'bone'),box((2.2,0,46.4+b),(7,7,6.2)))
    for s in(1,-1):mk=sub(mk,ell((8.4,s*2.5,45.4+b),(1.4,1.9,1),'bone',rx(-s*.3)));o+=[ell((7,s*2.5,45.3+b),(1,1.9,1),'dark',rx(-s*.3)),ell((7.6,s*2.4,45.2+b),.5,'e_g2')]
    o.append(mk)
    # чёрная борода: объём у челюсти + пряди разной длины, усы
    o+=[ell((5.4,0,37.4+b),(2.8,4.6,3),'beardk')]
    for i,y in enumerate(np.linspace(-3.6,3.6,9)):
        L=6.5+2.2*math.cos(y*.45)+(.8 if i%2 else 0);e=V(6.4,y*.55,37.6+b-L)
        o+=[cap((6.6,y,38.6+b),(7.5,y*.8,37.4+b-L*.45),1.25,1,'beardk'),cap((7.5,y*.8,37.4+b-L*.45),e,1,.3,'beardk')]
    for s in(1,-1):o+=[cap((4.4,s*4.8,42.6+b),(6.2,s*4.2,37.4+b),1,1.1,'beardk'),cap((7.9,s*.4,38.3+b),(7.6,s*3.4,37+b),.75,.4,'beardk'),cap((7.6,s*3.4,37+b),(7.2,s*3.8,34.6+b),.4,.2,'beardk')]
    d=V(*rw);d/=np.linalg.norm(d);t=V(*rh)+d*34
    o+=[cap(V(*rh)-d*20,t,1.2,1.2,'dleather'),ell(t+d*1,(2.6,2.6,3),'bone'),ell(t+d*1+V(2,0,0),1.1,'e_grn')]
    q=[t+V(0,k*17,0)+d*(3+5*math.sin(k*2.6)-k*7) for k in np.linspace(0,1,6)]
    for i in range(5):
        w=2.2-.36*i;o.append(cap(q[i],q[i+1],w,w-.36,'steel'))
    if p['glow']>1.05:
        c=V(*lh)+V(5,0,4);o+=[ell(c,2.5*p['glow']-.8,'e_grn')]
        for k in range(5):a=k*1.26+p['t'];o.append(ell(c+V(2,6*math.cos(a),6*math.sin(a)),1,'e_grn'))
    else:o.append(ell(V(*lh)+V(2,0,4),1.8,'e_grn'))
    return o
# ============ ВРАГИ
def skel(p,armor=True,weapon=True,rhd=(7,-10,21)):
    b=p['bob'];rh,rw,lh,_=hands(p,rhd,(.7,-.1,.7),(6,10,20));H=(2,0,43+b);o=[]
    for s in(1,-1):
        x=z=0.
        if p['ph'] is not None:
            a=p['ph']+(0 if s>0 else math.pi);x=math.sin(a)*6;z=max(0,math.cos(a))*3.5
        o+=[cap((0,s*3.4,17+b),(x*.5+1,s*4,9+z*.6),1.3,1.1,'bone'),ell((x*.5+1,s*4,9+z*.6),1.8,'bone'),cap((x*.5+1,s*4,9+z*.6),(x,s*4,2.5+z),1.2,1,'bone'),box((x+1.6,s*4,1.2+z),(3.6,1.9,1.2),'bone',.8)]
    o+=[cap((-1,0,17+b),(-1,0,36+b),1.3,1.3,'bone'),ell((0,0,17.5+b),(3,5,2.4),'bone')]
    for k in range(4):o.append(tor((0,0,33-k*3.3+b),5.4-.35*k,.9,'bone',(.3,0,1)))
    for s,hd in((-1,rh),(1,lh)):
        o+=arm((0,s*7,34+b),hd,'bone','bone',1.25,'bone',s)
    if armor:o+=[ell((0,-8,35.5+b),(4.6,4.2,3.8),'rust'),ell((0,8,35.5+b),(4.6,4.2,3.8),'dsteel'),cone((0,0,9+b*.5),(0,0,18+b),6.5,5.2,'dred',1.6,5),inter(torso(b,'bsteel',(6.4,7.2,8),31),box((0,0,35+b),(9,9,4),'bsteel'))]
    o+=[ell((1.5,0,45.5+b),(7.4,7,7),'bone'),box((5.2,0,38.6+b),(3.4,3.8,2.2),'bone',.9),ell((9,0,42.4+b),.95,'dark')]+eyepair((1.5,0,45.5+b),2.9,6.8,-.4,'skull','e_r2')+[box((8.5,k,38.8+b),(.5,.4,1.6),'dark') for k in(-2,0,2)]
    return o+(blade(rh,rw,19,1.6,'rust','dsteel') if weapon else[])
def goblin(p):
    b=p['bob'];rh,rw,lh,_=hands(p,(7,-9,14),(.4,-.1,.9),(7,9,17));H=(2,0,29+b)
    o=legs(p,'gob','dleather',2.5,11,3.6)+[torso(b,'leather',(5.6,6.4,7),18),cone((0,0,7+b),(0,0,13+b),6.8,5.6,'dleather',1.2,6),tor((0,0,13.5+b),5.8,1.1,'rust')]
    o+=arm((0,-6,22+b),rh,'gob','gob',2,'gob',-1)+arm((0,6,22+b),lh,'gob','gob',2,'gob')
    o+=[ell(H,(7.6,8,7.2),'gob'),cap((9,0,28.5+b),(12.5,0,26+b),2,1.2,'gob'),box((8.2,0,24.6+b),(1.4,4.4,1),'dark'),ell((-.5,0,33.5+b),(7.8,8.4,5),'rust'),tor((.5,0,32.4+b),8.2,1,'dsteel')]
    for k in(-3,-1,1.6,3.4):o.append(cap((9.4,k,25.4+b),(9.6,k,23.8+b),.8,.4,'white'))
    for s in(1,-1):o+=[cap((0,s*7,30+b),(-3,s*18,34+b),2.8,.5,'gob')]
    o+=eyepair(H,3.2,7,.7,'goblin','e_y2')
    d=V(*rw);d/=np.linalg.norm(d);B=basis(d,(0,1,0));c=V(*rh)+d*9
    o+=[cap(V(*rh)-d*3,V(*rh)+d*4,1.1,1.1,'wood'),box(c+B[0]*1.5,(3,.9,5.5),'steel',.3,B)]
    l=V(*lh)+V(1,0,-6);return o+[cap(lh,l,.5,.5,'rust'),cone(l-V(0,0,2.5),l+V(0,0,2.5),2.4,2.4,'e_yel'),cone(l+V(0,0,2.4),l+V(0,0,4.5),3.2,.8,'rust'),cone(l-V(0,0,4),l-V(0,0,2.5),3,2.6,'rust')]
def mimic(p):
    b=abs(p['bob']);g=.35+.25*math.sin(p['t'])+.25;o=[box((0,0,8),(9,12,8),'wood',1),box((-1,0,15.5),(7,10,1),'dark')]
    for y in(-9,0,9):o.append(box((0,y,8),(9.5,1.2,8.2),'gold',.4))
    lid=[inter(cone((0,-12,0),(0,12,0),9,9,'wood'),box((0,0,6),(12,13,6),'wood'))]+[inter(cone((0,y-1.2,0),(0,y+1.2,0),9.7,9.7,'gold'),box((0,0,6),(12,13,6.2),'gold')) for y in(-9,0,9)]+[box((0,0,-.2),(8,11,.8),'dred')]
    M=ry(-g);o+=xf(lid,M,V(-9,0,16)-M@V(-9,0,0))
    for y in np.linspace(-10,10,7):
        o.append(cap((8,y,15.5),(8.6,y,19.5),1.2,.3,'bone'))
        q=V(8,y,0);a=M@(q-V(-9,0,0))+V(-9,0,16);e=M@(q+V(.5,0,-4)-V(-9,0,0))+V(-9,0,16);o.append(cap(a,e,1.2,.3,'bone'))
    pts=[V(2,0,17),V(9,1,19),V(14,2,15),V(17,3+2*math.sin(p['t']),9)]
    for i in range(3):o.append(cap(pts[i],pts[i+1],2.4-.3*i,2.1-.4*i,'demon'))
    return o+eyepair((0,0,0),4.6,7.5,18.6,'angry','e_y2')
def cube(p):
    k=1+.04*math.sin(p['t']);return None
def wraith(p):
    b=p['bob']*1.5+4;rh,rw,lh,_=hands(p,(10,-10,25),(0,0,1),(10,10,25));o=[cone((0,0,8+b),(0,0,36+b),3.5,7,'dgreen',3,7),torso(b,'dgreen',(5.5,7.5,8),32)]
    def tail(q):
        a=np.arctan2(q[:,1],q[:,0]);rr=np.hypot(q[:,0],q[:,1]);ed=4+b+4*np.abs(np.sin(a*3+p['t']*.5));return np.maximum(np.abs(rr-(10.5-.16*(q[:,2])))-1,np.maximum(ed-q[:,2],q[:,2]-34-b))*.6
    o+=[Pr(tail,'tatter',(0,0,20),22)]
    for s,hd in((1,lh),(-1,rh)):
        o+=[cap((0,s*7,35+b),V(*hd)+V(0,0,4),3,4,'tatter')]+[cap(V(*hd)+V(0,0,4),V(*hd)+V(6,s*(k-1)*2,1),1,.5,'bone') for k in range(3)]
    return o+[sub(ell((0,0,45+b),(9.2,8.8,10),'tatter'),ell((7.6,0,43+b),(6.8,6.2,7.6),'tatter')),cap((-4,0,52+b),(-9,0,56+b),3.6,.5,'tatter'),ell((2,0,43+b),(6,6,7),'void')]+eyepair((2,0,43+b),2.5,5.4,1.2,'angry','e_b2')
def boss(p):
    """Король без плоти"""
    q=dict(p);q['rh']=q['lh']=None;rh,rw,lh,_=hands(p,(9,-13,24),(.25,-.1,.95),(9,12,24))
    q['rh']=tuple(V(*rh)-V(0,0,p['bob']));q['lh']=tuple(V(*lh)-V(0,0,p['bob']));b=p['bob'];o=skel(q,False,False)
    o+=[inter(torso(b,'dsteel',(7.2,8.6,10),30),box((0,0,36+b),(10,10,7),'dsteel')),cone((0,0,4),(0,0,19+b),9,5.6,'dred',1.8,6),tor((0,0,18.5+b),6,1.4,'gold'),cape('dred',37+b,1,12,sway=math.sin(p['t'])*.6,flare=8)]
    for s in(1,-1):
        o+=[ell((0,s*10,37+b),(6.4,5.6,5.2),'dsteel'),tor((0,s*11,34.5+b),5,1.1,'gold')]+[cap((k,s*11,40+b),(k*1.4,s*(15),47+b),1.6,.4,'bone') for k in(-3,2)]
        o+=[ell((0,s*6,38+b),(6,5,4),'fur')]
    for k in range(8):
        a=k*math.pi/4;o.append(cap((1+6.8*math.cos(a),6.8*math.sin(a),50+b),(1+8.2*math.cos(a),8.2*math.sin(a),57+b+(k%2)*2),1.5,.4,'gold'))
    o+=[tor((1,0,49.8+b),7,1.5,'gold'),ell((8.4,0,50+b),1.5,'e_red'),ell((0,0,27+b),(4,4,4),'e_red')]
    return o+blade(rh,rw,34,2.8,'dsteel','gold',1.1)+[cap(V(*rh)+V(*rw)/np.linalg.norm(rw)*8,V(*rh)+V(*rw)/np.linalg.norm(rw)*28,1.3,.8,'e_red')]
CLASSES=[('fighter','ВОИН',fighter,'melee'),('paladin','ПАЛАДИН',paladin,'melee'),('barbarian','ВАРВАР',barbarian,'two'),('rogue','ПЛУТ',rogue,'dual'),
 ('mage','МАГ',mage,'cast'),('cleric','ЖРЕЦ',cleric,'melee'),('ranger','СЛЕДОПЫТ',ranger,'bow'),('necro','НЕКРОМАНТ',necro,'cast')]
ENEMIES=[('skeleton','СКЕЛЕТ',skel,'melee'),('goblin','ГОБЛИН',goblin,'gob'),('mimic','МИМИК',mimic,'none'),('wraith','ПРИЗРАК',wraith,'cast'),('boss','КОРОЛЬ БЕЗ ПЛОТИ',boss,'melee')]
def pose(**k):
    p=dict(BASE);p.update(k);return p
def frames(kind,low=False):
    o=[('idle',pose(bob=[0,.5,1,.5][i],t=i*math.pi/2)) for i in range(4)]
    o+=[('walk',pose(ph=i*math.pi/3,bob=abs(math.cos(i*math.pi/3))*1.5-.5,t=i*math.pi/3)) for i in range(6)]
    if kind=='melee':A=[((-4,-13,34),(-.6,-.2,.8)),((0,-13,40),(-.3,-.1,1)),((13,-8,30),(1,.3,.1)),((11,-1,19),(.7,.7,-.35)),((8,-6,20),(.8,.2,.3))]
    elif kind=='two':A=[((-2,-10,36),(-.7,0,.7)),((2,-9,42),(-.3,0,1)),((13,-5,30),(1,.1,.1)),((12,-3,20),(.8,.3,-.5)),((9,-8,21),(.6,.3,.6))]
    elif kind=='dual':A=[((-3,-11,24),(.5,-.5,.6)),((-5,-10,28),(.6,-.2,.7)),((15,-5,27),(1,.1,0)),((13,0,24),(.8,.6,0)),((8,-9,21),(.9,.1,.3))]
    elif kind=='gob':A=[((-3,-9,24),(-.6,0,.8)),((0,-9,29),(-.2,0,1)),((12,-5,20),(1,.2,.1)),((11,-1,12),(.8,.5,-.3)),((8,-7,13),(.6,0,.7))]
    elif kind=='cast':A=[((8,-11,25),(0,-.1,1)),((9,-11,28),(.1,-.1,1)),((12,-9,30),(.35,-.1,1)),((11,-9,28),(.3,-.1,1)),((9,-11,25),(.1,-.1,1))]
    elif kind=='bow':A=[((9,4,27),0),((4,0,29),0),((-2,-4,30),0),((2,-6,31),0),((5,-8,25),0)]
    else:A=[(None,0)]*5
    gl=[1,1.25,1.6,1.4,1.1]
    for i,(h,w) in enumerate(A):
        k=dict(t=i*1.2,glow=gl[i],bob=[0,1,-1,-1,0][i])
        if h is not None:k['rh']=h
        if h is not None and kind!='bow':k['rw']=w
        if kind=='cast':k['lh']=[(9,10,26),(10,9,30),(14,7,30),(13,8,28),(9,10,25)][i]
        if kind=='bow':k['lh']=(15,5,30) if i<4 else (12,6,27);k['lw']=(0,0,1);k['glow']=1.2 if i<3 else 1
        if kind=='dual':k['lh']=[(6,9,22),(4,10,26),(5,9,26),(14,4,24),(8,10,20)][i]
        o.append(('attack',pose(**k)))
    return o
