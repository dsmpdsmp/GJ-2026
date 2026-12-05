# -*- coding: utf-8 -*-
"""Старое высохшее дерево у левой стены церквушки - НАЛОЖЕНИЕМ поверх готового леса (лес не перерисовывается).
Рендерим маленькую сцену: церковь + дерево и церковь без дерева, в той же проекции и при том же свете, что и лес.
Где поменялась глубина - пиксели дерева (old_tree.png: в игре стоит в ysort, герои за ним прячутся),
где только потемнело - его тень на земле и на церкви (old_tree_shadow.png: под героями).
Смещение и место в мире пишутся в rooms.json -> forest.overlays; main.gd (forest_overlays) кладёт их и закрывает ствол для ходьбы.
python tree_overlay.py"""
import os,json
import numpy as np
from PIL import Image
import church
from church import church_ext,old_tree,OLD_TREE
from lore3 import outdoor
import trails
from world import T
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
N=7;C=(3.5*T,3.5*T)
def scene(tree):
    s=outdoor(N,N,'grass',hi=260,top=260);s.add(church_ext(),(C[0],C[1],0),0.,sc=1.25)
    if tree:s.add(old_tree(),(C[0]+OLD_TREE[0],C[1]+OLD_TREE[1],0),0.,sc=1.)
    s.bake((64,74,104),(.3,-.6,.8),(90,90,120))   # свет как у леса (forest_big.save_big)
    return s,s.render(0,bloom=0,vig=0).astype(np.float32)
if __name__=='__main__':
    A,ia=scene(True);B,ib=scene(False)
    tree=np.abs(A.D-B.D)>.5
    la=ia@[.3,.5,.2];lb=ib@[.3,.5,.2]
    sh=(~tree)&(la<lb*.96);al=np.clip(1-la/np.maximum(lb,1),0,.7)*sh
    ys,xs=np.where(tree|(al>.03));x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1
    t=np.zeros((y1-y0,x1-x0,4),np.uint8);t[...,:3]=np.clip(ia[y0:y1,x0:x1],0,255);t[...,3]=tree[y0:y1,x0:x1]*255
    s_=np.zeros_like(t);s_[...,3]=(al[y0:y1,x0:x1]*255).astype(np.uint8)
    Image.fromarray(t).save(os.path.join(D,'old_tree.png'));Image.fromarray(s_).save(os.path.join(D,'old_tree_shadow.png'))
    wx,wy=C[0]+OLD_TREE[0],C[1]+OLD_TREE[1]   # основание ствола в мини-сцене -> пиксель
    bx,by=A.ox+(wx-wy)*.70711,A.oy+(wx+wy)*.35355
    at=[trails.CHURCH[0]*T+OLD_TREE[0],trails.CHURCH[1]*T+OLD_TREE[1]]   # то же место в лесу (единицы мира)
    fn=os.path.join(D,'rooms.json');o=json.load(open(fn))
    o['forest']['overlays']=[{"tex":"old_tree","shadow":"old_tree_shadow","at":at,"off":[float(x0-bx),float(y0-by)],"block":30.0}]
    json.dump(o,open(fn,'w'));print('ok',t.shape,o['forest']['overlays'])
