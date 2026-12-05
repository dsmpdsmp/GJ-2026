# -*- coding: utf-8 -*-
"""иконки зелий для лавки Хитрована (48x48): регенерация, стремительность, мана.
python potions2d.py [папка assets]"""
import sys,os,math,numpy as np
import pix2d as P
P.PAL.update(
 glass=[(70,86,104),(120,140,158),(176,196,210),(232,244,250)],
 lregen=[(96,14,30),(168,28,44),(226,64,70),(255,150,140)],
 lswift=[(140,80,10),(214,148,24),(250,206,64),(255,246,170)],
 lmana=[(18,30,96),(36,70,170),(70,130,232),(160,210,255)],
 ldmg=[(110,24,8),(190,56,16),(240,110,40),(255,200,130)],
 cork=[(60,34,20),(104,64,36),(150,100,58),(196,146,96)])
def potion(liq,shape):
    c=P.Cv(48,48)
    if shape=='round':
        c.ell(24,31,14,13,'glass',2,bias=.1);c.ell(24,33,12.4,10.4,liq,3,clip=c.yy>27)
    elif shape=='tall':
        c.put(c.polym([(14,44),(34,44),(33,22),(27,18),(21,18),(15,22)]),'glass',2,2);c.put(c.polym([(15,43),(33,43),(32.5,26),(15.5,26)]),liq,3,np.digitize(-(c.xx-24)/9+.3,[-.6,0,.6]))
    elif shape=='sword':   # бутылка-меч: клинок из стекла остриём вниз, гарда - золотая перекладина
        c.put(c.polym([(19,18),(29,18),(29,36),(24,46),(19,36)]),'glass',2,2);c.put(c.polym([(20,24),(28,24),(28,35.5),(24,44),(20,35.5)]),liq,3,np.digitize(-(c.xx-24)/4+.2,[-.6,0,.6]))
        c.rect(23,25,25,40,liq,9,3)   # дол клинка
    else:   # треугольная колба
        c.put(c.polym([(10,44),(38,44),(27,20),(21,20)]),'glass',2,2);c.put(c.polym([(11.5,43),(36.5,43),(30,30),(18,30)]),liq,3,np.digitize(-(c.xx-24)/12+.2,[-.6,0,.6]))
    c.rect(20,10,28,20,'glass',4,2);c.rect(21,11,22,19,'glass',5,3)
    c.rect(19,5,29,11,'cork',6,2);c.rect(19,5,29,6,'cork',7,3);c.rect(18,15,30,17,'gold',6,2)
    if shape=='sword':c.rect(9,15,39,19,'gold',6,2);c.ell(9,17,2.4,2.4,'gold',7,3);c.ell(39,17,2.4,2.4,'gold',7,3)
    c.ell(21 if shape=='sword' else 17,28 if shape in('round','sword') else 32,1.0 if shape=='sword' else 1.6,3.4,'glass',8,3)   # блик
    for k,(x,y) in enumerate(((22,36),(27,39),(25,33)) if shape!='sword' else ((22,30),(26,34))):c.ell(x,y,1.1,1.1,liq,9,3)   # пузырьки
    return c.img()
if __name__=='__main__':
    D=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
    for n,l,s in(('p_regen','lregen','round'),('p_swift','lswift','tall'),('p_mana','lmana','tri'),('p_dmg','ldmg','sword')):potion(l,s).save(os.path.join(D,'it_'+n+'.png'))
    print('ok')
