# -*- coding: utf-8 -*-
"""Пересборка NPC после смены глаз на обычные (не светящиеся): листы, игровые листы, портреты."""
import os,shutil
from lore3 import *
import lore2,lore3,portraits
from export import sheet,SP
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
L=[('cultist',lore3.cultist,'melee'),('cultmage',lore3.cultmage,'cast'),('augur',augur,'cast'),('doctor',doctor,'none')]
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(12) as p:
        a=p.map_async(sheet,L,1);b=p.map_async(lore2.sh,[(k,G) for k,_,_ in L if k in lore2.SM and os.path.exists(os.path.join(G,k+'.png'))],1)
        c=p.map_async(portraits.portrait,[k for k,_,_ in L if os.path.exists(os.path.join(G,'p_'+k+'.png'))],1);a.get();b.get();c.get()
    for k,_,_ in L:
        if os.path.exists(os.path.join(G,'b_'+k+'.png')):shutil.copy(os.path.join(SP,k+'.png'),os.path.join(G,'b_'+k+'.png'))
    print('ok')
