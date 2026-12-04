# -*- coding: utf-8 -*-
import листы as L,os
from town_parts import *
from PIL import ImageDraw
Q=[('дом_охра',lambda:house6(5,40,52,96,'ochre','red','timber',1)),('дом_небо',lambda:house6(18,40,46,68,'sky','brown','plain',0)),('дом_белый',lambda:house6(31,40,44,68,'white','blue','timber',0)),('дом_терракота',lambda:house6(44,40,50,44,'terra','thatch','plain',1)),('дом_шалфей',lambda:house6(57,40,40,96,'sage','violet','quoin',1)),('дом_сирень',lambda:house6(83,40,46,68,'lilac','green','plank',1)),('дом_кремовый',lambda:house6(96,40,38,96,'cream','red','brick',0)),('дом_роза',lambda:house6(109,40,50,68,'rose','teal','plain',1)),('башня',tower),('фонтан',fountain),('арка',arch6),('скамья',bench),('тележка',cart6),('лодка',boat)]+[('прилавок_'+n,lambda a=a,g=g:stall6(a,g)) for n,a,g in(('фрукты','R','fruit'),('рыба','B','fish'),('ткани','G','cloth'),('хлеб','Y','bread'),('зелья','V','potion'),('горшки','O','pots'),('цветы','Y','flower'),('сыр','B','cheese'))]
for n,f in Q:
    o=sprite(f(),420,460,210,350,1,2,.0 if 'дом' in n or n=='башня' else .25,tilt=0);y,x=np.where(o[...,3]>0);Image.fromarray(o[y.min():y.max()+1,x.min():x.max()+1]).save(os.path.join(L.TL,n+'.png'))
L.flow('текстуры_5_город.png','ГОРОД',[('ДОМА',[n for n,_ in Q[:9]]),('ПЛОЩАДЬ',[n for n,_ in Q[9:14]]),('ПРИЛАВКИ',[n for n,_ in Q[14:]])],1980)
L.chars('персонажи_4_горожане.png','ГОРОЖАНЕ',[('woman','ГОРОЖАНКА','С корзиной'),('woman2','ГОРОЖАНКА','Рыжая'),('man','ГОРОЖАНИН','В шляпе'),('man2','ГОРОЖАНИН','В кепке'),('merchant','ТОРГОВЕЦ','Рынок')])
L.rooms();print('ok')
