# -*- coding: utf-8 -*-
"""Персонажи v3: плоское (2D) затенение, проработанные доспехи и одежда, правки по списку:
следопыт с маской-черепом без челюсти, треугольные капюшоны культистов, разбойник с полумаской,
волшебник-старик с седой бородой, безумный дворф с тесаком, более страшный некромант.
Игру не трогает:  python chars_v3.py [папка]"""
from lore3 import *
import lore, lore3, cult_new
import engine as E_
# ================= плоское затенение: 3 полосы света вместо плавного градиента
def shade_flat(G,outline=True,ao=True):
    h,w=G['mask'].shape;img=np.zeros((h,w,4),np.uint8);N=G['N']
    d=np.maximum(N@E_.KEY,0);rim=np.maximum(N@E_.RIM,0)
    v=.34+.2*(d>.3)+.14*(d>.72)
    H=E_.KEY+E_.F;H=H/np.linalg.norm(H);sp=(np.maximum(N@H,0)**18>.45)*.3
    if 'm' in G:v=v*G['m']
    e,mt=E_.edges(G)
    for i in np.unique(G['mat'][G['mask']]):
        s=G['mask']&(G['mat']==i);M=MATS[i];r=M['ramp'];n=len(r)
        if M['emit']:k=np.clip(((.45+.6*d[s])*(G['m'][s] if 'm' in G else 1)*n).astype(int),0,n-1)
        else:
            q=v[s]+M['spec']*sp[s];q=np.where(rim[s]>.7,q+.12,q)
            k=np.clip((q*n).astype(int),0,n-1);k=np.where(mt[s],np.maximum(k-1,0),k);k=np.where(e[s],0,k)
        img[s,:3]=r[k];img[s,3]=255
    if outline:
        a=G['mask'];o=np.zeros_like(a)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):o|=np.roll(a,(dy,dx),(0,1))
        o&=~a;img[o]=E_.OUT+(255,)
    return img
E_.shade=shade_flat
# ================= приглушённая палитра (как в референсе)
for M in MATS:
    if M['emit']:continue
    r=M['ramp'];l=r@np.array([.3,.55,.15],F32);M['ramp']=(r*.78+l[:,None]*.22)*.95
# ================= детали материалов
def wrap(name,fn):
    i=MI[name];t0=MATS[i]['tex']
    def t(P,N):
        m,o=(np.ones(len(P),F32),None) if t0 is None else t0(P,N);m2,o2=fn(P,N)
        if o2 is not None:o=o2 if o is None else np.where(o2>=0,o2,o)
        return m*m2,o
    MATS[i]['tex']=t
def metal(P,N):   # швы пластин и заклёпки
    z=P[:,2];u=np.arctan2(P[:,1],P[:,0])*7.5;m=np.ones(len(P),F32)
    seam=(z%4.6)<.55;m=np.where(seam,.62,m)
    riv=((z%4.6)>.9)&((z%4.6)<1.7)&((u%3.2)<.8);m=np.where(riv,1.35,m)
    m=m*(.97+.06*h2(np.floor(P[:,0]*1.2),np.floor(z*1.2),3))
    return m,None
for k in('steel','dsteel','bsteel'):wrap(k,metal)
def cloth(P,N):   # складки, потёртости, кайма с вышивкой
    z=P[:,2];a=np.arctan2(P[:,1],P[:,0]);m=.9+.12*np.sin(a*9+z*.08+2*fbm(P[:,0]*.15,z*.1,4))
    m=m*(.92+.16*fbm(P[:,0]*.4+P[:,1]*.4,z*.4,7))
    hem=(z>2.4)&(z<5.2);zz=np.abs(((a*14/np.pi)%2)-1)*2.2+2.6
    m=np.where(hem&(np.abs(z-zz)<.55),1.32,m);m=np.where((z>5.2)&(z<5.8),.7,m)
    st=(np.abs(P[:,1])<.5)&(P[:,0]>2)&((z%2.2)<1.1)&(z>8);m=np.where(st,.72,m)   # шов спереди
    return m,None
for k in('red','dred','blue','green','dgreen','purple','black','white','teal','tan','cult','cultb','rag','robezig','wtrim','tatter','crosstab','crobe','cmant'):
    if k in MI:wrap(k,cloth)
def leather(P,N):  # строчка
    z=P[:,2];u=np.arctan2(P[:,1],P[:,0])*6
    st=((z%3.4)<.45)&((u%1.6)<.8);return np.where(st,.7,np.ones(len(P),F32))*(.9+.2*fbm(P[:,0]*.5,z*.5,11)),None
for k in('leather','dleather'):wrap(k,leather)
def bonet(P,N):    # трещины и грязь на кости
    n=fbm(P[:,1]*.6+P[:,0]*.3,P[:,2]*.6,21);c=np.abs(n-.5)<.025;return np.where(c,.55,.9+.2*fbm(P[:,0]*.8,P[:,2]*.8,22)),None
wrap('bone',bonet)
mat('beard','17151c 3b3842 6e6a72 a29ea2 cfcbc8 f0ece4',tex=lambda P,N:(np.where((np.arctan2(P[:,1],P[:,0]-4)*18%1.)<.3,.78,1.)*(.95+.1*np.sin(P[:,2]*1.3)),None))
mat('mask','0a090d 141218 211d26 2f2a35 413a48 564d5c',tex=lambda P,N:(np.where((P[:,2]%1.7)<.4,.7,1.),None))
mat('skin2','231019 4a2228 7a3f38 a96750 cf9472 e9bd93')   # обветренная кожа старика
# ================= глаза-штампы
E_.EYES['socket']=(['dd','dd'],['.ddd.','ddddd','ddddd','.ddd.'])
E_.EYES['mad']=(['dd','wd'],['dd....','.dddd.','wwwww.','wwdww.','wwwww.','.www..'])
E_.EYES['old']=(['ww','.d'],['wwww.','.wwww','..dd.','..d..'])
E_.EYES['rog']=(['d.','wd'],['ddd..','.dddd','wwdd.','.ww..'])
E_.EYES['skull2']=(['dd','do'],['.dddd.','dddddd','ddoddd','dddddd','.dddd.'])
# ================= персонажи
def ranger(p):
    """следопыт: маска из человеческого черепа без нижней челюсти, глаза не светятся"""
    o=[q for q in chars.ranger(p) if MATS[q.m]['name']!='bone' and q.eye is None]
    b=p['bob'];c=V(4.6,0,45+b)
    o+=[ell(c,(4.6,5.2,5.0),'bone'),box(c+V(3.6,0,.8),(.9,4.6,1.0),'bone',.5),          # лобная кость и надбровье
        ell(c+V(2.8,2.0,-3.4),(1.6,1.6,1.4),'bone'),ell(c+V(2.8,-2.0,-3.4),(1.6,1.6,1.4),'bone'),   # скулы
        ell(c+V(4.4,0,-3.2),(.9,.8,1.1),'dark'),                                         # носовая впадина
        box(c+V(3.4,0,-5.6),(1.,2.8,.9),'bone',.3)]+\
       [box(c+V(4.4,k,-6.0),(.2,.18,.7),'dark') for k in(-1.8,-.9,0,.9,1.8)]+\
       eyepair(c,2.4,4.2,-.6,'socket','dark')
    return o
def rogue(p):
    """разбойник: открытые глаза, тканевая полумаска с металлической окантовкой"""
    b=p['bob']-1;o=[q for q in chars.rogue(p) if not(MATS[q.m]['name'] in('void','black','e_y2') and q.c[2]>37+b and q.c[2]<47+b) and q.eye is None]
    F0=V(1.5,0,43+b)
    o+=[ell(F0,(6.4,6.2,6.8),'skin'),ell(F0+V(-.6,0,1.6),(6.4,6.4,6.4),'dred'),
        inter(ell(F0+V(.3,0,0),(7.,6.8,7.2),'mask'),box(F0+V(4,0,-6),(6,8,5.4),'mask')),   # полумаска
        cap(F0+V(5.6,-5.2,-.7),F0+V(7.2,0,-.5),.55,.55,'steel'),cap(F0+V(7.2,0,-.5),F0+V(5.6,5.2,-.7),.55,.55,'steel'),  # окантовка
        cap(F0+V(7.6,0,-1),F0+V(7.8,0,-5),.4,.4,'dark')]+[ell(F0+V(6.4,s*3.4,-3.4),.5,'steel') for s in(1,-1)]
    return o+eyepair(F0,2.6,6,1.2,'rog')
def mage(p):
    """волшебник: старик с длинной седой бородой"""
    b=p['bob'];H=V(1.5,0,41+b)
    o=[]
    for q in chars.mage(p):
        n=MATS[q.m]['name']
        if q.eye is not None or (n=='void' and q.c[2]>36+b) or (n=='gold' and 33+b<q.c[2]<38.5+b):continue
        if n=='void':q.m=MI['skin2']   # руки старика
        o.append(q)
    o+=[ell(H,(6.6,6.6,6.9),'skin2'),ell(H+V(6.6,0,-.6),(1.5,1.3,1.9),'skin2'),                         # лицо и нос
        cone(H+V(5,0,-3.4),H+V(7.6,0,-22),5.8,1.,'beard',.7,9),ell(H+V(4.4,0,-4.2),(4.4,6.6,3.6),'beard'), # борода до пояса
        cap(H+V(6.8,0,-2.6),H+V(6.6,4.4,-5.4),1.1,.5,'beard'),cap(H+V(6.8,0,-2.6),H+V(6.6,-4.4,-5.4),1.1,.5,'beard'),   # усы
        cap(H+V(2,6.2,1),H+V(.5,6.6,-6),1.6,.8,'beard'),cap(H+V(2,-6.2,1),H+V(.5,-6.6,-6),1.6,.8,'beard')]
    return o+eyepair(H,2.7,6.4,.9,'old')
def dwarf(p):
    """дворф: тесак в руке и безумный взгляд"""
    q=dict(p,norazor=1);o=[x for x in lore3.dwarf(q) if x.eye is None]
    rh,rw,lh,_=hands(p,(7,-9,14),(.5,-.1,.9),(7,9,16));z=abs(math.sin(p['ph']))*4 if p['ph'] is not None else 0.
    b=p['bob']+1+z;H=(2,0,29+b);rh=V(*rh)+V(0,0,z);d=V(*rw);d/=np.linalg.norm(d);B=basis(d,(0,1,0));c=rh+d*9.5
    o+=[cap(rh-d*4,rh+d*3,1.2,1.2,'dleather'),cap(rh+d*2.4,rh+d*3.6,1.5,1.5,'steel'),
        box(c+B[0]*2.4,(4.2,.6,6.6),'bsteel',.3,B),box(c+B[0]*6.3,(.5,.5,6.4),'white',.1,B),ell(c+B[0]*1.2+d*4.4,.9,'dark')]   # тесак
    o+=[box((9.0,0,25.4+b),(.6,3.4,.8),'white',.2)]+[box((9.5,k,25.4+b),(.3,.2,.85),'dark') for k in(-2.2,-1.1,0,1.1,2.2)]   # оскал
    return o+eyepair(H,3.0,6.6,.9,'mad','e_y2')
def necro(p):
    """некромант: выше капюшон, клыки, рога, ожерелье из черепов"""
    b=p['bob'];o=[q for q in chars.necro(p) if q.eye is None]
    S=V(2.2,0,44+b)
    o+=[cone(V(-1.5,0,46+b),V(-6,0,64+b),7.6,.6,'tatter',.8,5),
        sub(ell(V(-.4,0,46+b),(10.,9.6,10.6),'tatter'),ell(V(7.8,0,44+b),(7.,6.6,8),'tatter'))]
    for s in(1,-1):o+=[cap(S+V(-1,s*5,4),S+V(-3,s*9,10),1.5,1.1,'bone'),cap(S+V(-3,s*9,10),S+V(-1,s*9.5,16),1.1,.3,'bone')]   # рога
    o+=[cap(S+V(5.2,k,-4.6),S+V(5.6,k*1.2,-8.2),.45,.15,'bone') for k in(-2.2,-.8,.8,2.2)]   # клыки
    o+=[box(S+V(5.4,0,-10.2),(1.4,3.2,.8),'bone',.4),ell(S+V(5.4,0,-6.6),(1.,2.6,1.6),'dark')]   # отвисшая челюсть, пасть
    for k,y in enumerate((-4.2,0,4.2)):
        c=V(7.4,y,27.5+b-abs(y)*.3);o+=[ell(c,(1.7,1.6,1.8),'bone'),ell(c+V(1.4,.6,.3),.4,'dark'),ell(c+V(1.4,-.6,.3),.4,'dark')]
    o+=[cap(V(6.4,-5.4,32+b),V(7.6,0,28+b),.3,.3,'dleather'),cap(V(7.6,0,28+b),V(6.4,5.4,32+b),.3,.3,'dleather')]
    return o+eyepair(S,2.8,5.8,.8,'skull2','e_g2')
import chars
def phood3(b,z=45,peak=1.):
    """треугольный капюшон: конус с острой вершиной, ниспадает на плечи"""
    top=V(-4.,0,z+13.5*peak+b);base=V(-.4,0,z-5.5+b)
    sh=cone(base,top,8.2,.5,'chood',.5,7);cav=ell((6.9,0,z-2.8+b),(6.,5.2,6.6),'chood')
    return [sub(sh,cav),
            sub(inter(ell((4.2,0,z-2.4+b),(4.2,7.2,8.4),'chood'),cone(base-V(0,0,1),top,9.,.8,'chood')),ell((7.2,0,z-3.+b),(5.8,4.9,6.2),'chood')),
            ell((1.6,0,z-2.6+b),(5.8,5.,6.),'void'),
            cone(V(-.6,0,z-10.5+b),V(-.6,0,z-4.5+b),10.4,7.6,'chood',.8,7)]
cult_new.phood=phood3
for k in('chood',):wrap(k,cloth)
REG=dict(arion=(lore3.arion,'SE'),barbarian=(chars.barbarian,'SE'),boy=(lore3.boy,'SE'),cleric=(chars.cleric,'SE'),clerk=(lore3.clerk,'SE'),
         cultist=(cult_new.cultist2,'SE'),cultmage=(cult_new.cultmage2,'SE'),dwarf=(dwarf,'SE'),fighter=(chars.fighter,'SE'),gravano=(lore3.gravano,'SE'),
         guard=(lore.guard,'SE'),mage=(mage,'SE'),necro=(necro,'SE'),paladin=(chars.paladin,'SW'),ranger=(ranger,'SW'),rogue=(rogue,'SE'))
# ================= рендер
def full(a):
    k,D,n,sc=a;f,y=REG[k];o=sprite(f(pose()),n,n,n//2,int(n*.9),sc,3,YAW[y]);Image.fromarray(o).save(os.path.join(D,k+'_full.png'));return k
HZ=dict(dwarf=(2,29),boy=(1.5,27),paladin=(1,43),arion=(1.5,47),barbarian=(2,44),necro=(2.2,44),cultist=(1.,40.5),cultmage=(1.,41.5),guard=(1,45))
def portrait(a):
    k,D,N=a;f,y=REG[k];K=N/74;SC=2.2*K;W=int(260*K);oy=int(210*K);o=sprite(f(pose()),W,W,W//2,oy,SC,3,YAW[y])
    hx,hz=HZ.get(k,(1.5,43.5));M=rz(YAW[y])@ry(-.16);P=M@V(hx,0,hz)
    x=int(W//2+(P@E_.R)*SC);yc=int(oy-(P@E_.U)*SC);y0=yc-int(N*.47)
    c=Image.fromarray(o).crop((x-N//2,y0,x+N//2,y0+N));bg=Image.new('RGBA',c.size,(24,19,34,255));bg.paste(c,(0,0),c)
    bg.save(os.path.join(D,'p_'+k+'_v3.png'));return k
if __name__=='__main__':
    from multiprocessing import Pool
    D=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','персонажи_v3');os.makedirs(D,exist_ok=True)
    ks=sys.argv[2:] or list(REG)
    with Pool(4) as p:print(p.map(full,[(k,D,128,1.6) for k in ks],1));print(p.map(portrait,[(k,D,64) for k in ks],1))
