# -*- coding: utf-8 -*-
"""Перерисовать ОДИН квадрат огромного леса, не трогая остальные (весь лес рендерится ~50 минут).
Сцена леса (forest_big.bigforest) строится целиком, но картинка у неё маленькая: квадрат плюс запас по краям,
поэтому всё, что вне рамки, отбрасывается сразу и не трассируется. Свет, тени и палитра те же, что у целого леса.
В квадрат вклеивается только круг вокруг правленого места (на земле радиус R клеток), остальное остаётся как было:
так стыки с соседними квадратами не меняются вовсе.
Обновляет: assets/chunks/forest_{c,d,f}_X_Y.png, кусок forest_walk.png вокруг места, _full/forest*.png (тот же кусок).
python one_chunk.py X Y CX CY R      - квадрат X,Y; место - клетка CX,CY, радиус R клеток
пример: python one_chunk.py 2 2 53 69 5.2   (брошенные повозки на месте забытых могил)"""
import os,sys,json,time
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
import forest_big as FB
import world,types
from world import T
HERE=os.path.dirname(os.path.abspath(__file__));D=os.path.join(HERE,'..','игра','assets');FULL=os.path.join(HERE,'_full')
def main(kx,ky,cx,cy,R,M=256):
    J=json.load(open(os.path.join(D,'rooms.json')))['forest'];CH=J['chunk'][0];W,H=J['w'],J['h']
    x0,y0=max(kx*CH-M,0),max(ky*CH-M,0);x1,y1=min((kx+1)*CH+M,W),min((ky+1)*CH+M,H)   # кратно 4: дизеринг совпадает с целым лесом
    base=FB.outdoor
    def crop(n,m,fl,hi=170,top=160):
        s0w,s0h,ox,oy=(n+m)*32+64,top+(n+m)*16+30,m*32+32,top;assert (s0w,s0h)==(W,H),(s0w,s0h,W,H)
        s=world.Scene(x1-x0,y1-y0,ox-x0,oy-y0);s.rn,s.rm=n,m;s.vhi=(n*T+60,m*T+60,hi);s.plane('z',0,lambda x,y,z:x>-9000,fl)
        k=(x1-x0)*(y1-y0)/(W*H);tf=s.tufts   # травинки: их число задано на всю карту, на кусок - по площади, иначе трава в 13 раз гуще
        s.tufts=lambda n_,*a,**kw:tf(max(1,int(n_*k)),*a,**kw);return s
    FB.outdoor=crop;t0=time.time()
    s,_,_,_=FB.bigforest();print('scene',int(time.time()-t0),s.w,s.h,flush=True)
    s.bake((64,74,104),(.3,-.6,.8),(90,90,120));f0=s.render(0,bloom=.35,vig=0);print('render',int(time.time()-t0),flush=True)
    full=Image.open(os.path.join(FULL,'forest.png')).convert('RGB');cols=np.unique(np.asarray(full).reshape(-1,3),axis=0);assert len(cols)<=256,len(cols)
    pal=Image.new('P',(1,1));pal.putpalette(list(cols.ravel())+[0]*(768-cols.size))
    img=np.asarray(world.quant(f0,0,pal)[0].convert('RGB'))
    dep=np.where(s.D<-9e4,-400,s.D);d16=np.clip((dep+400)/J['drange']*65535,0,65535).astype(np.uint16);dimg=np.zeros(dep.shape+(3,),np.uint8);dimg[...,0]=d16>>8;dimg[...,1]=d16&255
    vg=(s.vg,s.vlo,s.vr)
    SP=s.P[...,:2].copy()   # где на карте лежит каждая видимая точка: по ней и вклеиваем (кроны новых деревьев целиком)
    # земля без объектов
    g,_,_,_=FB.bigforest(True);g.vg,g.vlo,g.vr=vg;g.voxels=types.MethodType(lambda self,*a:None,g)
    g.bake((64,74,104),(.3,-.6,.8),(90,90,120));fl=np.asarray(world.quant(g.render(0,bloom=.3,vig=0),0,pal)[0].convert('RGB'));print('floor',int(time.time()-t0),flush=True)
    # круг вокруг места: пиксель -> точка на земле (z=0) -> расстояние в клетках
    ys,xs=np.mgrid[y0:y1,x0:x1].astype(np.float32);a=(xs+.5-J['ox'])/.70711;b=(ys+.5-J['oy'])/.35355;wx,wy=(a+b)/2/T,(b-a)/2/T
    mask=np.hypot(SP[...,0]/T-cx,SP[...,1]/T-cy)<R   # точка объекта или земли в круге R: дерево вклеивается целиком, а не по кругу на земле
    mask&=(xs>=kx*CH)&(xs<(kx+1)*CH)&(ys>=ky*CH)&(ys<(ky+1)*CH)   # и только внутри своего квадрата
    ex=int(os.environ.get('EXTRA','0'))   # EXTRA=N: дописать в палитру леса N новых цветов (у нового предмета цвета, которых в лесу не было)
    if ex:
        F=np.asarray(f0)[...,:3].astype(np.uint8);bad=mask&(np.abs(F.astype(int)-img.astype(int)).sum(-1)>24)
        if bad.sum()>ex:
            q=Image.fromarray(F[bad][None]).quantize(ex,Image.Quantize.MEDIANCUT);nc=np.array(q.getpalette()[:ex*3]).reshape(-1,3)
            cols=np.unique(np.vstack([cols,nc]),axis=0);assert len(cols)<=256,len(cols)
            pal.putpalette(list(cols.ravel())+[0]*(768-cols.size));img=np.asarray(world.quant(F,0,pal)[0].convert('RGB'));print('палитра +%d, всего %d'%(ex,len(cols)),flush=True)
    # для сверки: насколько совпадает с целым лесом там, где ничего не правили
    old=np.asarray(full)[y0:y1,x0:x1];ring=(~mask)&(np.hypot(wx-cx,wy-cy)<R+6)
    print('совпадение вне места: %.1f%% пикселей одинаковы'%(100*(old[ring]==img[ring]).all(-1).mean()),flush=True)
    for k,new,big in(('c',img,'forest.png'),('d',dimg,'forest_depth.png'),('f',fl,'forest_floor.png')):
        p=os.path.join(FULL,big);A=np.array(Image.open(p).convert('RGB'));A[y0:y1,x0:x1][mask]=new[mask];Image.fromarray(A).save(p)
        cp=os.path.join(D,'chunks','forest_%s_%d_%d.png'%(k,kx,ky));C=np.array(Image.open(cp).convert('RGB'))
        q=A[ky*CH:(ky+1)*CH,kx*CH:(kx+1)*CH];C[:q.shape[0],:q.shape[1]]=q;Image.fromarray(C).save(cp)
    # проходимость вокруг места (сетка 3 единицы мира)
    wk=np.array(Image.open(os.path.join(D,'forest_walk.png')).convert('L'));r=3.;g_,lo,res=vg
    X0,X1=int((cx-R-1)*T/r),int((cx+R+1)*T/r);Y0,Y1=int((cy-R-1)*T/r),int((cy+R+1)*T/r)
    for j in range(Y0,Y1):
        for i in range(X0,X1):
            px,py=(i+.5)*r,(j+.5)*r
            if np.hypot(px/T-cx,py/T-cy)>R:continue
            occ=False
            for di,dj in((0,0),(1,0),(-1,0),(0,1),(0,-1)):
                q=(np.array([(i+di+.5)*r,(j+dj+.5)*r])-lo[:2])/res;qi,qj=int(q[0]),int(q[1])
                if 0<=qi<g_.shape[0] and 0<=qj<g_.shape[1] and g_[qi,qj,3:9].any():occ=True;break
            wk[j,i]=0 if occ else 255
    Image.fromarray(wk).save(os.path.join(D,'forest_walk.png'));print('ok',int(time.time()-t0))
if __name__=='__main__':
    a=sys.argv[1:];main(int(a[0]),int(a[1]),float(a[2]),float(a[3]),float(a[4]))
