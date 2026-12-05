# -*- coding: utf-8 -*-
"""Распил большой комнаты (огромного леса) на квадраты для лёгкого рендера.
Картинка, карта глубины и земля без объектов режутся на квадраты CH x CH пикселей:
игра (main.gd, chunk_*) держит в памяти только квадраты вокруг камеры и подгружает соседние в фоне.
Квадраты: игра/assets/chunks/<room>_<c|d|f>_<x>_<y>.png (c - цвет, d - глубина, f - земля).
Целые картинки после распила уходят из игры в исходники/_full (игре они больше не нужны, но по ним можно пилить заново).
rooms.json -> <room>.chunk = [CH, столбцов, строк]
запуск: python chunk_room.py [room]   (по умолчанию forest; forest_big.py зовёт его сам)"""
import os,sys,json,shutil
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
HERE=os.path.dirname(os.path.abspath(__file__))
D=os.path.join(HERE,'..','игра','assets');FULL=os.path.join(HERE,'_full')
CH=1024
# импорт как у целых картинок: цвет и земля сжаты в видеопамяти (BPTC), глубина без потерь (её читают шейдеры)
IMP="""[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="res://assets/chunks/{f}"

[params]

compress/mode={mode}
compress/high_quality={hq}
compress/lossy_quality=0.7
compress/hdr_compression=1
compress/normal_map=0
compress/channel_pack=0
mipmaps/generate=false
mipmaps/limit=-1
roughness/mode=0
roughness/src_normal=""
process/fix_alpha_border=true
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=0
detect_3d/compress_to=1
"""
def src(room,suf):   # свежий рендер лежит в assets, прошлый - в _full
    for d in(D,FULL):
        p=os.path.join(d,room+suf+'.png')
        if os.path.exists(p):return p
    return None
def split(room='forest'):
    out=os.path.join(D,'chunks');os.makedirs(out,exist_ok=True);os.makedirs(FULL,exist_ok=True)
    for f in os.listdir(out):
        if f.startswith(room+'_'):os.remove(os.path.join(out,f))
    J=json.load(open(os.path.join(D,'rooms.json')));w,h=J[room]['w'],J[room]['h'];nx,ny=-(-w//CH),-(-h//CH);n=0
    for k,suf,mode in(('c','',2),('d','_depth',0),('f','_floor',2)):
        p=src(room,suf)
        if p is None:assert k=='f',suf;continue
        a=np.array(Image.open(p).convert('RGB'));assert a.shape[:2]==(h,w),(p,a.shape,w,h)
        for y in range(ny):
            for x in range(nx):
                q=a[y*CH:(y+1)*CH,x*CH:(x+1)*CH]
                ph,pw=-(-q.shape[0]//4)*4,-(-q.shape[1]//4)*4   # сжатие BPTC любит стороны, кратные 4
                if (ph,pw)!=q.shape[:2]:z=np.zeros((ph,pw,3),np.uint8);z[:q.shape[0],:q.shape[1]]=q;q=z
                f='%s_%s_%d_%d.png'%(room,k,x,y);Image.fromarray(q).save(os.path.join(out,f))
                open(os.path.join(out,f+'.import'),'w').write(IMP.format(f=f,mode=mode,hq='true' if mode==2 else 'false'));n+=1
        if os.path.dirname(os.path.abspath(p))==os.path.abspath(D):   # целая картинка игре больше не нужна
            shutil.move(p,os.path.join(FULL,os.path.basename(p)))
            for e in('.import',):
                if os.path.exists(p+e):os.remove(p+e)
    J[room]['chunk']=[CH,nx,ny];json.dump(J,open(os.path.join(D,'rooms.json'),'w'))
    print('chunks',room,nx,'x',ny,'files',n)
if __name__=='__main__':
    split(sys.argv[1] if len(sys.argv)>1 else 'forest')
