# -*- coding: utf-8 -*-
"""Большие комнаты и мелкие спрайты для демки."""
import engine as E
for k,v in dict(angry=['o'],mage=['o','o'],skull=['o'],human=['d'],goblin=['o']).items(): E.EYES['s_'+k]=(v,v)
from lore import *
import lore
PS=.66   # масштаб мебели
CS=.58   # масштаб персонажей
_tr=E.trace
def trace_small(prims,x0,y0,w,h,ss=2,scale=1.,steps=56):
    if scale<.8:
        for p in prims:
            if p.eye is not None and not p.eye[3].startswith('s_'):p.eye=p.eye[:3]+['s_'+p.eye[3]]+p.eye[4:]
    return _tr(prims,x0,y0,w,h,ss,scale,steps)
E.trace=trace_small
import world
def prop_add(s,pr,pos=(0,0,0),yaw=0.,tilt=0.,sc=None,**k):
    if sc is None: sc=CS if isinstance(pr,lore._Lay) else PS
    if sc<.8:
        for p in pr:
            if getattr(p,'eye',None) is not None and not p.eye[3].startswith('s_'):p.eye=p.eye[:3]+['s_'+p.eye[3]]+p.eye[4:]
    return lore._a2(s,pr,pos,yaw,tilt,sc=sc,**k)
Scene.add=prop_add
_vx=Scene.voxels
Scene.voxels=lambda s,*a:_vx(s,(-120,-120,-4),getattr(s,'vhi',(480,480,170)))
def mk(n,m,H,fl,wl):
    s=Scene((n+m)*32+64,H+(n+m)*16+54,m*32+32,H+8);room(s,n,m,H,fl,wl);s.rn,s.rm=n,m;s.vhi=(n*T+40,m*T+40,150);return s
def tx(s,y,k=1.):
    s.add(torch_w(),(2,y*T,50),sc=.8);P=V(8,y*T,61);s.flame(P,.85);s.light(P+V(12,0,4),(255,140,60),210,1.0*k,True,.12)
def ty(s,x,k=1.):
    s.add(torch_w(),(x*T,2,50),np.pi/2,sc=.8);P=V(x*T,8,61);s.flame(P,.85);s.light(P+V(0,12,4),(255,140,60),210,1.0*k,True,.12)
def br(s,x,y):
    s.add(brazier(),(x*T,y*T,0));s.flame((x*T,y*T,18),1.0);s.light((x*T,y*T,34),(255,130,55),200,1.05,True,.12)
def body(s,f,x,y,a,sd=1,b=True):
    if b:blood(s,x,y,16,sd)
    s.add(lay(f),(x*T,y*T,0),a)
def stuff(s,x,y,k=0):
    s.add(crate(),(x*T,y*T,0),.1+k);s.add(barrel(),((x+.45)*T,(y+.1)*T,0));s.add(crate(),((x+.1)*T,(y+.42)*T,0),.3*k)
def prison(op):
    s=mk(14,9,92,'floor','brick');archx(s,5.4*T,17,32,'plank' if not op else 'void')
    for i in range(7):s.add(bars((1+i*2)*T,2,(1+i*2)*T,2.2*T,46),sc=1.)
    for i in range(6):
        x0,x1=(1+i*2)*T,(3+i*2)*T;a,b=x0+.5*T,x1-.5*T
        s.add(bars(x0,2.2*T,a,2.2*T,46),sc=1.);s.add(bars(b,2.2*T,x1,2.2*T,46),sc=1.)
        if op:
            if i%2:s.add(bars(a,2.2*T,a+4,3.1*T,46),sc=1.)
            else:s.add(_fallen(a,b),(0,0,0),sc=1.)
        else:s.add(bars(a,2.2*T,b,2.2*T,46),sc=1.)
        s.add(straw(),(x0+.5*T,.5*T,0),i);s.add(barrel() if i%3==1 else bones(i+3,5),(x1-.35*T,.4*T,0));winy(s,x0+T,6,58,78,'glassG');s.light((x0+T,22,55),(90,180,200),100,.8,False)
    for x,y,r,d in((3.6,3.9,34,3),(9.6,6.9,46,5),(12.7,4.1,26,8),(6.4,8.1,30,9),(2.1,1.5,16,4)):puddle(s,x,y,r,d)
    for x,y,a,d in((4.9,3.0,2.6,3),(2.0,6.6,.6,9),(9.2,4.2,1.2,4),(12.2,6.4,-.7,6)):body(s,guard,x,y,a,d)
    for x,y in((4.2,5.6),(9.8,5.6)):s.add(pillar(120),(x*T,y*T,0))
    br(s,6.9,4.0);br(s,2.2,4.1);br(s,11.8,5.0);br(s,7.2,8.0);tx(s,4.0);tx(s,7.0)
    s.add(table(),(6.4*T,6.0*T,0),.2);s.add(xf(candles(4,2),None,(0,0,18)),(6.4*T,6.0*T,0));s.light((6.4*T,6*T,26),(255,180,90),80,.8,False,.1);s.add(paper(),(3.0*T,5.0*T,0));s.add(paper(),(10.4*T,3.2*T,0))
    stuff(s,13.1,8.2);stuff(s,.5,8.1,1);s.add(shelf(22),(6,7.9*T,0));s.add(rubble(4,10),(10.8*T,8.3*T,0));s.add(rubble(6,9),(5.1*T,8.4*T,0));s.add(cage(),(13.2*T,3.3*T,0));s.add(bones(7),(8.1*T,7.0*T,0))
    s.tufts(160,lambda x,y:y>8*T or x<24 or y<20,'moss',3,3);s.bake((70,84,112));return s,dict(bloom=.45,vig=0)
def _fallen(a,b): return _NS(xf(bars(a,0,b,0,40),rx(-1.45),(0,2.35*T,2)))
class _NS(lore._Lay): pass
def post():
    s=mk(12,11,92,'floor','brick');archy(s,6*T,18,34)
    for i,(x,y,a,f) in enumerate(((2.4,2.2,.4,guard),(7.4,3.4,2.2,guard),(4.2,6.2,-.8,doctor),(8.8,7.4,1.2,guard),(5.8,8.8,.2,guard),(2.2,8.6,2.8,guard),(9.6,4.6,-.4,guard))):body(s,f,x,y,a,i+4)
    for x,y in((2.0,5.0),(8.6,5.4),(4.6,3.2)):
        s.add(table(),(x*T,y*T,0),.1);s.add(xf(candles(4,2),None,(0,0,18)),(x*T,y*T,0));s.light((x*T,y*T,28),(255,180,90),90,.9,False,.1)
        for a in(0,2.2,4.1):s.add(barrel() if a else crate(),((x+.75*math.cos(a+.6))*T,(y+.75*math.sin(a+.6))*T,0),sc=.5)
    for x,y in((3.5,7.4),(8.5,8.6)):s.add(pillar(120),(x*T,y*T,0))
    for y in(2.0,6.6,9.6):s.add(shelf(24),(6,y*T,0))
    s.add(banner(),(2,3.3*T,36));s.add(banner(),(2,8.1*T,36));stuff(s,.6,.6);stuff(s,10.9,.6);stuff(s,10.9,9.9,1);s.add(rubble(3,12),(9.6*T,10.2*T,0));s.add(paper(),(3.4*T,4.8*T,0));s.add(paper(),(9.4*T,2.2*T,0))
    for i in range(4):s.add([box((0,0,6),(11,20,6),'plank',.6),box((0,0,12.6),(10,19,1.4),'dgreen',.6),box((0,-14,14),(8,5,2),'white',1)],((8.0+i*1.0)*T,.75*T,0))
    s.plane('x',.4,lambda x,y,z:(np.abs(y-5.2*T)<12)&(np.abs(z-40)<15),'tan');s.plane('x',.5,lambda x,y,z:(np.abs(y-5.2*T)<8)&(np.abs(z-42)<8)&(fbm(y*.3,z*.3,3)>.45),'dleather');s.plane('x',.5,lambda x,y,z:(np.abs(y-5.2*T)<9)&(np.abs(z-30)<1.5),'dred')
    ty(s,4.4);ty(s,7.6);tx(s,1.1);tx(s,6.0);br(s,6.2,6.8);br(s,10.6,7.0);s.tufts(90,lambda x,y:x>11*T,'moss',3,3);s.bake((64,70,100));return s,dict(bloom=.45,vig=0)
def lab():
    s=mk(13,12,96,'wfloor','brick');archx(s,5*T,18,34)
    for x in(3,5.4,7.8,10.2):
        for y in(3.2,8.4):s.add(optable(),(x*T,y*T,0),np.pi/2)
    s.add(machine(),(1.5*T,1.3*T,0),.3,sc=1.1);s.light((1.5*T+14,1.3*T+14,60),(180,90,255),260,1.2,True,.06)
    for x,y,c in((1.0,8.0,(90,255,120)),(8.0,.9,(90,255,120)),(11.9,5.8,(180,90,255))):s.add(flasks(),(x*T,y*T,0),np.pi/2 if x<9 else 0);s.light((x*T,y*T,28),c,120,.9,False,.06)
    for x in(4.4,6.0,10.4):s.add(shelf(24),(x*T,6,0),np.pi/2)
    for i,(x,y,a) in enumerate(((4.2,4.4,.4),(8.6,4.6,2.4),(2.6,9.6,-.6),(6.6,9.8,1.4),(10.6,9.6,.1),(6.4,6.2,2.9))):body(s,doctor,x,y,a,i+14)
    for x in(11.9,12.4):
        for y in(1.0,2.2,3.4):s.add(cage(),(x*T-10,y*T,0))
    s.add(paper(),(5.8*T,5.2*T,0));s.add(paper(),(2.9*T,6.8*T,0));s.add(rubble(8,14,'stone',18),(11.6*T,10.8*T,0));s.add(cauldron(),(9.4*T,6.4*T,0));s.light((9.4*T,6.4*T,24),(90,255,120),110,.9,False,.08);stuff(s,.6,11.0);stuff(s,12.1,8.2,1);puddle(s,8.8,10.8,36,5)
    tx(s,3.0);tx(s,9.8);ty(s,3.2);ty(s,9.2);br(s,4.6,6.9);br(s,12.2,11.2);s.bake((74,64,108));return s,dict(bloom=.45,vig=0)
def hall(op):
    s=mk(15,14,112,'floor','brick');archy(s,12*T,18,34)
    if op:archx(s,7*T,32,52);s.add(rubble(3,12,'stone',34),(.9*T,5.7*T,0));s.add(rubble(5,12,'stone',34),(.9*T,8.4*T,0));s.light((26,7*T,50),(170,80,255),260,1.2,False,.1)
    else:
        archx(s,7*T,32,52,'plank')
        for z in(18,40,62):s.plane('x',1.1,lambda x,y,zz,z=z:(np.abs(y-7*T)<31)&(np.abs(zz-z)<2.5),'dsteel')
    for y in(2.6,4.8,9.4,11.6):winx(s,y*T,11,40,98,'glassP');s.light((30,y*T,66),(150,100,255),170,.6,False)
    for x in(3,6,9):winy(s,x*T,11,40,98,'glassP');s.light((x*T,30,66),(150,100,255),170,.6,False)
    s.add(_flat([box((0,0,.4),(T*5.6,26,.5),'dred',.3),box((0,0,.3),(T*5.6,30,.4),'gold',.3)]),(7.4*T,7*T,0),ol=False,sc=1.)
    for x in(3,6.5,10,13.4):
        for y in(3.4,10.6):s.add(pillar(130),(x*T,y*T,0))
    s.add(pillar(60,broken=True),(13.2*T,6.0*T,0))
    for i,(x,y,a) in enumerate(((3.4,5.4,.4),(8.4,4.6,2.2),(3.8,9.0,-.8),(8.8,9.4,1.2),(11.4,5.2,.3),(11.8,8.8,2.6),(5.6,12.4,1.1),(6.0,2.0,.1))):
        s.add(lay(skel),(x*T,y*T,0),a);s.add(bones(i+2,5),((x+.5)*T,(y+.4)*T,0),shadow=False)
    blood(s,6.2,8.4,22,3)
    for x,y in((12.2,2.0),(12.2,12.2),(4.8,12.8),(8.2,1.6)):s.add(sarco(),(x*T,y*T,0),.1)
    for x,y in((1.6,4.2),(1.6,9.8),(6.5,5.0),(6.5,9.0),(11.4,7.0+3.0),(11.4,4.0),(13.6,12.6)):br(s,x,y)
    for y in(3.7,10.5):s.add(banner(),(2,y*T,40),sc=.9)
    for x,y,k in((2.2,12.6,1),(13.9,1.2,5),(8.4,12.8,8)):s.add(candles(6,k),(x*T,y*T,0));s.light((x*T,y*T,12),(255,180,90),60,.7,False,.1)
    s.tufts(120,lambda x,y:x>14*T or y>13*T,'moss',3,3);s.bake((70,72,112));return s,dict(bloom=.45,vig=0)
class _flat(lore._Lay): pass
def tunnel():
    s=mk(32,7,92,'floor','brick');archx(s,3.5*T,26,44,'sky');s.light((30,3.5*T,50),(255,190,110),300,1.3,False)
    for i,x in enumerate(range(3,32,4)):
        ty(s,x,.9)
        if i%2:s.add(pillar(110),((x+1.5)*T,5.7*T,0))
        else:s.add(pillar(60,broken=True),((x+1.8)*T,1.3*T,0))
    for i in range(16):
        rs=np.random.RandomState(i+50);x,y=2+i*1.85+rs.uniform(-.5,.5),rs.choice([.8,1.4,5.2,6.1])
        k=i%5
        if k==0:s.add(rubble(i,10,'stone',20),(x*T,y*T,0))
        elif k==1:stuff(s,x,min(y,5.8),i)
        elif k==2:body(s,guard if i%2 else doctor,x,2.6+rs.uniform(0,2),rs.uniform(0,6),i)
        elif k==3:s.add(bones(i,7),(x*T,y*T,0),shadow=False)
        else:puddle(s,x,3.6,34,i)
    for x in(9,17,25):br(s,x,6.2)
    s.tufts(260,lambda x,y:y<24 or y>6.4*T,'moss',3,3);s.bake((62,66,100));return s,dict(bloom=.45,vig=0)
def field():
    n,m=26,18;s=Scene((n+m)*32+64,150+(n+m)*16+40,m*32+32,160);s.rn,s.rm=n,m;s.vhi=(n*T+60,m*T+60,170);s.plane('z',0,lambda x,y,z:x>-9000,'grass')
    s.plane('z',.1,lambda x,y,z:np.abs(y-9*T-30*np.sin(x*.008))<60+26*fbm(x*.03,y*.03,3),'dirt');s.plane('z',.14,lambda x,y,z:(fbm(x*.012+9,y*.012,17)>.6),'dirt')
    s.add(archgate(26,96,10),(0,9*T,0),sc=1.)
    for y in(7.2,10.8):
        s.add([box((0,0,62),(22,22,62),'brick',.5),box((0,0,126),(25,25,4),'stone',.5)]+[box((a*20,b*20,135),(6,6,7),'brick',.5) for a in(-1,1) for b in(-1,1)],(0,y*T,0),sc=1.);s.add(banner(),(25,y*T,50),sc=.9)
    for y in(4.2,1.2,13.8,16.8):s.add(wallseg(150,90,9,'brick',int(y)),(0,y*T,0),sc=1.)
    trs=[(5,.6,2),(9,-.4,3),(13,.5,4),(18,-.2,5),(22,.7,6),(25.5,2,7),(8,17.6,8),(14,18,9),(20,17.4,10),(25,16,11),(3,17,12)]
    for x,y,sd in trs:
        o,tips=tree(80,10,sd,6);s.add(o,(x*T,y*T,0),sd*1.3,sc=.9)
        for k,t in enumerate(tips):s.stampleaf(rz(sd*1.3)@t*.9+V(x*T,y*T,5),(22,22,16),300,'leafA' if sd%3==0 else 'leaf',sd*10+k)
    for i,(x,y) in enumerate(((5,6),(8,12),(12,5.5),(15,13),(19,6),(22,11.5),(10,9.4),(17,9))):
        rs=np.random.RandomState(i);s.add(rubble(i+3,8,'mstone',14),(x*T,y*T,0))
        s.flame((x*T+20,y*T,3),1.2);s.light((x*T+20,y*T,24),(255,130,50),170,1.1,False,.14)
    for i in range(22):
        rs=np.random.RandomState(i+90);body(s,[guard,goblin,guard][i%3],rs.uniform(3,24),rs.uniform(3,15),rs.uniform(0,6),i,i%2)
    for x,y in((4,4),(7,14),(14,3.6),(20,14)):stuff(s,x,y,x);s.add(banner(),(x*T+20,y*T,0),.3,sc=.7)
    s.tufts(5200,lambda x,y:True,'grass',7,4);s.bake((92,72,96),(.2,-1,.6),(190,100,56));return s,dict(bloom=.35,vig=0)
def save(a):
    name,fn,arg,D=a;s,k=fn(*arg);fr=[s.render(i,**k) for i in range(6)];q,pal=quant(fr[0],150);w,h=s.w,s.h;strip=Image.new('RGB',(w,h*6))
    for i,f in enumerate(fr):strip.paste(quant(f,0,pal)[0].convert('RGB'),(0,i*h))
    strip.quantize(256,kmeans=0,dither=0).convert('RGB').save(os.path.join(D,name+'.png'),optimize=True)
    dep=np.where(s.D<-9e4,-400,s.D);d16=np.clip((dep+400)/2400*65535,0,65535).astype(np.uint16);im=np.zeros((h,w,3),np.uint8);im[...,0]=d16>>8;im[...,1]=d16&255;Image.fromarray(im).save(os.path.join(D,name+'_depth.png'))
    WX,WY=s.rn*T,s.rm*T;r=3.;nx,ny=int(WX/r),int(WY/r);occ=s.vg[40:40+nx,40:40+ny,3:9].any(2);occ[:2]=occ[-2:]=True;occ[:,:2]=occ[:,-2:]=True;o2=occ.copy()
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):o2|=np.roll(occ,(dx,dy),(0,1))
    # убрать недостижимые карманы не нужно: игра ищет ближайшую свободную клетку
    Image.fromarray(((~o2)*255).astype(np.uint8).T).save(os.path.join(D,name+'_walk.png'))
    gx,gy=np.meshgrid((np.arange(int(WX/12))+.5)*12,(np.arange(int(WY/12))+.5)*12);P=np.stack([gx.ravel(),gy.ravel(),np.full(gx.size,14)],-1).astype(F32);N=np.zeros_like(P);L=np.zeros((len(P),3),F32)+V(*s.ambc)/255*.85
    for Lp,col,rad,kk,sh,f in s.lights:
        d=Lp-P;rr=ln(d);att=np.clip(1-rr/rad,0,1)**1.5*kk*.85;L+=(att*(s.vis(P,N,Lp,rad,20) if sh else 1))[:,None]*col
    if getattr(s,'outdoor',None) is not None:L+=V(*s.outdoor)
    L=np.clip(.32+1.0*(1-np.exp(-1.5*L)),0,1);Image.fromarray((L.reshape(gx.shape+(3,))*255).astype(np.uint8)).save(os.path.join(D,name+'_light.png'));print(name,flush=True)
    return name,dict(w=w,h=h,ox=s.ox,oy=s.oy,wx=float(WX),wy=float(WY),fires=[[float(c) for c in P_] for P_,_,_ in s.fl])
SM=dict(fighter=(fighter,'melee'),paladin=(paladin,'melee'),barbarian=(barbarian,'two'),rogue=(rogue,'dual'),mage=(mage,'cast'),cleric=(cleric,'melee'),ranger=(ranger,'bow'),necro=(necro,'cast'),skeleton=(skel,'melee'),goblin=(goblin,'gob'),wraith=(wraith,'cast'),basil=(basil,'dual'),guard=(guard,'melee'),topgun=(topgun,'none'),boss=(boss,'melee'),king=(king,'melee'),augur=(augur,'cast'))
BIG={'boss':.85,'king':.85,'augur':.85}
def sh(a):
    k,D=a;f,kind=SM[k];sc=BIG.get(k,CS);n=112 if k in BIG else 72;ox,oy=(56,88) if k in BIG else (36,58);fr=frames(kind);im=Image.new('RGBA',(n*len(fr),n*4))
    for j,d in enumerate(('SE','SW','NW','NE')):
        for i,(nm,p) in enumerate(fr):im.paste(Image.fromarray(sprite(f(p),n,n,ox,oy,sc,3,YAW[d],tilt=.1 if d[0]=='N' else -.16)),(i*n,j*n))
    im.save(os.path.join(D,k+'.png'))
if __name__=='__main__':
    from multiprocessing import Pool
    import shutil
    H_=os.path.dirname(os.path.abspath(__file__));G=os.path.join(H_,'..','игра','assets')
    for k in SM:
        src=os.path.join(H_,'..','персонажи',k+'.png')
        if os.path.exists(src):shutil.copy(src,os.path.join(G,'b_'+k+'.png'))
    only=sys.argv[1:]
    with Pool(12) as p:
        R=[('field',field,(),G),('tunnel',tunnel,(),G),('hall',hall,(False,),G),('hall_open',hall,(True,),G),('prison',prison,(False,),G),('prison_open',prison,(True,),G),('post',post,(),G),('lab',lab,(),G)]
        b=p.map_async(save,[r for r in R if not only or r[0] in only],1)
        if not only:p.map(sh,[(k,G) for k in SM],1)
        J=dict(b.get())
    fn=os.path.join(G,'rooms.json');o=json.load(open(fn)) if only else {};o.update(J);json.dump(o,open(fn,'w'))
