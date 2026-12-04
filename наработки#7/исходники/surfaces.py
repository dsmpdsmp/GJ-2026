import json,sys,os,numpy as np
from PIL import Image
from scipy import ndimage
A=sys.argv[1];O=sys.argv[2]
R=json.load(open(os.path.join(A,'rooms.json')))
CARPET={'auction'}   # где искать ковры (насыщенный красный)
GRASS={'square','village'}   # где искать траву поверх основной поверхности
BLOOD={'village','house','house_open'}   # лужи крови
NOPUD={'square'}   # на площади голубое - фонтан и река, это не лужи
BASE={'board':0,'square':0,'village':4,'house':2,'house_open':2,'auction':2}   # 0 камень, 1 трава, 2 паркет, 3 лужа, 4 земляная тропинка, 5 ковёр, 6 кровь
for name,J in R.items():
    if name not in BASE:continue
    w,h=J['w'],J['h'];bg=np.array(Image.open(os.path.join(A,name+'.png')).convert('RGB'))[:h].astype(int)
    wk=np.array(Image.open(os.path.join(A,name+'_walk.png')))>127;ny,nx=wk.shape
    X,Y=np.meshgrid((np.arange(nx)+.5)*3,(np.arange(ny)+.5)*3)
    sx=np.clip((J['ox']+(X-Y)*.70711).round().astype(int),0,w-1);sy=np.clip((J['oy']+(X+Y)*.35355).round().astype(int),0,h-1)
    col=bg[sy,sx];r_,g_,b_=col[...,0],col[...,1],col[...,2]
    water=(b_>r_+30)&(b_>g_+6)&wk
    water=ndimage.binary_opening(water);water=ndimage.binary_closing(water,iterations=2)&wk
    lab,n=ndimage.label(water);cls=np.full(X.shape,BASE[name],np.uint8);pud=[]
    if name in GRASS:   # газоны и парки поверх основной поверхности
        f=np.stack([ndimage.uniform_filter(bg[...,k].astype(float),5) for k in range(3)],-1)/255   # усреднение 5x5: цветы и камешки не мешают
        mx=f.max(-1);sat=(mx-f.min(-1))/np.maximum(mx,1e-3);fr,fg,fb=f[...,0],f[...,1],f[...,2]
        hue=np.degrees(np.arctan2(np.sqrt(3)*(fg-fb),2*fr-fg-fb))%360
        green=(hue>65)&(hue<175)&(sat>.18)&(fg>=fr)   # по оттенку, чтобы трава в тени тоже считалась травой
        acc=np.zeros(X.shape)   # 5 точек на клетку: трава, если зелёных хотя бы 3
        for ddx,ddy in ((0,0),(-1,-1),(1,-1),(-1,1),(1,1)):
            px=np.clip((J['ox']+((X+ddx)-(Y+ddy))*.70711).round().astype(int),0,w-1);py=np.clip((J['oy']+((X+ddx)+(Y+ddy))*.35355).round().astype(int),0,h-1);acc+=green[py,px]
        gr=ndimage.binary_closing(acc>=3,iterations=2);gr=ndimage.binary_opening(gr,iterations=1)
        gl,gn=ndimage.label(gr);gs=ndimage.sum(gr,gl,range(1,gn+1));gr=np.isin(gl,1+np.nonzero(gs>=80)[0])   # мелкие пятна (кроны, клумбы) отбрасываем
        gr=ndimage.binary_dilation(ndimage.binary_fill_holes(gr),iterations=1)   # +1 клетка по краю: на кромке газона уже трава
        cls[gr]=1
        if name=='square':   # в деревне тропинок отдельно не ищем: вся не-трава там и так земля
         # земляные тропинки: полосы не-травы, почти со всех сторон окружённые газоном (граница на 85%+ - трава)
         park=ndimage.binary_closing(gr,iterations=5);pth=park&~gr&wk;pl,pn=ndimage.label(pth);keep=[]
         for k in range(1,pn+1):
             m=pl==k
             if m.sum()<60:continue
             ring=ndimage.binary_dilation(m)&~m
             if (ring&gr).sum()/ring.sum()>=.85:keep.append(k)
         cls[ndimage.binary_dilation(np.isin(pl,keep))&wk]=4   # тропинка во всю ширину, поверх краёв газона
    if name in CARPET:   # ковры: тёмно-красный ворс (зелёного и синего мало), кайма по краю добавляется расширением
        f=[ndimage.uniform_filter(bg[...,k].astype(float),3) for k in range(3)];red=(f[1]<f[0]*.42)&(f[2]<f[0]*.55)&(f[0]>70)
        acc=np.zeros(X.shape)
        for ddx,ddy in ((0,0),(-1,-1),(1,-1),(-1,1),(1,1)):
            px=np.clip((J['ox']+((X+ddx)-(Y+ddy))*.70711).round().astype(int),0,w-1);py=np.clip((J['oy']+((X+ddx)+(Y+ddy))*.35355).round().astype(int),0,h-1);acc+=red[py,px]
        c=ndimage.binary_fill_holes(ndimage.binary_closing(acc>=3,iterations=3));c=ndimage.binary_opening(c,iterations=1)
        cl,cn=ndimage.label(c);cs=ndimage.sum(c,cl,range(1,cn+1));c=np.isin(cl,1+np.nonzero(cs>=60)[0])
        cls[ndimage.binary_dilation(c,iterations=2)]=5
    if name in BLOOD:   # лужи крови: тёмно-красное на полу (сундуки и огонь оранжевые, их отсекаем)
        f=[ndimage.uniform_filter(bg[...,k].astype(float),3) for k in range(3)];hot=ndimage.maximum_filter(bg[...,0],9)>190
        red=(f[0]>30)&(f[0]<170)&(f[1]<f[0]*.45)&(f[2]<f[0]*.6)&(f[1]<f[2]*1.6+10)&(f[0]>f[1]+18)&~hot   # тёмно-красное, не оранжевое; рядом с огнём не считаем
        acc=np.zeros(X.shape)
        for ddx,ddy in ((0,0),(-1,-1),(1,-1),(-1,1),(1,1)):
            px=np.clip((J['ox']+((X+ddx)-(Y+ddy))*.70711).round().astype(int),0,w-1);py=np.clip((J['oy']+((X+ddx)+(Y+ddy))*.35355).round().astype(int),0,h-1);acc+=red[py,px]
        c=ndimage.binary_closing(acc>=2,iterations=2)&wk;cl,cn=ndimage.label(c);cs=ndimage.sum(c,cl,range(1,cn+1));c=np.isin(cl,1+np.nonzero((cs>=3)&(cs<=150))[0])   # крупное красное - стены домов, не лужи
        cls[ndimage.binary_dilation(ndimage.binary_fill_holes(c),iterations=2)&wk]=6   # +2 клетки: край лужи и место под телом тоже хлюпают
    if BASE[name]!=2 and name not in NOPUD:
        for i in range(1,n+1):
            yy,xx=np.nonzero(lab==i)
            if len(yy)<8:continue
            cls[ndimage.binary_dilation(lab==i)&wk]=3;pud.append([round(float(xx.mean()*3+1.5),1),round(float(yy.mean()*3+1.5),1)])
    Image.fromarray(cls).save(os.path.join(O,name+'_surf.png'))
    ov=bg.copy();m=cls==3;ov[sy[m],sx[m]]=[255,60,255];Image.fromarray(ov.astype(np.uint8)).save('/tmp/surf/pud_'+name+'.png')
    print(name,np.bincount(cls.ravel(),minlength=4),pud)
