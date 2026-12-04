# -*- coding: utf-8 -*-
"""Перегенерация выбранных героев: большие листы, игровые листы, портреты, дизайн-лист героев.
запуск: python heroes.py [paladin barbarian ...]  (без аргументов — все пять переделанных)"""
import sys,os,shutil
from листы import *
import листы as L,lore,lore2,portraits
from export import sheet
DEF=['paladin','barbarian','rogue','ranger','necro']
if __name__=='__main__':
    ks=sys.argv[1:] or DEF;G=os.path.join(L.R,'игра','assets');F={k:(f,a) for k,_,f,a in CLASSES}
    with Pool(12) as p:
        a=p.map_async(sheet,[(k,F[k][0],F[k][1]) for k in ks],1);b=p.map_async(lore2.sh,[(k,G) for k in ks],1);c=p.map_async(portraits.portrait,ks,1)
        a.get();b.get();c.get()
    for k in ks:shutil.copy(os.path.join(SP,k+'.png'),os.path.join(G,'b_'+k+'.png'))
    L.chars('персонажи_1_герои.png','ГЕРОИ: ВОСЕМЬ КЛАССОВ',[('fighter','РОРИК','Воин'),('paladin','ГОДВИН','Паладин'),('barbarian','УЛЬФ','Варвар'),('rogue','НИКС','Плут'),('mage','ЗЕФИР','Маг'),('cleric','ОСМУНД','Жрец'),('ranger','ИЛАР','Следопыт'),('necro','МОРТЕН','Некромант')])
    print('ok',ks)
