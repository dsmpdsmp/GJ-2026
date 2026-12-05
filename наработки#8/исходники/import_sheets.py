# -*- coding: utf-8 -*-
"""присланные листы 15x4 (кадр 144x144, пиксель x2, фон 40,34,44) -> листы игры 15x4 по 72x72 с прозрачностью"""
import sys,os,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));G=os.path.join(H,'..','игра','assets')
for src,dst in(('cultist_new_2x.png','cultist'),('cultpriest_2x.png','cultpriest')):
    a=np.array(Image.open(os.path.join(H,'sheets_src',src)).convert('RGB'))[::2,::2];bg=(np.abs(a.astype(int)-[40,34,44]).sum(-1)<=3)
    o=np.zeros(a.shape[:2]+(4,),np.uint8);o[...,:3]=a;o[...,3]=np.where(bg,0,255);Image.fromarray(o).save(os.path.join(G,dst+'.png'));print(dst,o.shape)
