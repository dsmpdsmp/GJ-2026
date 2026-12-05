# -*- coding: utf-8 -*-
"""Обряд в церквушке: звук рога (horn.wav) и жертвенные животные (rite_beasts.png, 5 кадров 32x24 по вертикали).
Животные лежат связанные посреди церкви: петух, кролик, ягнёнок, поросёнок, чёрный козёл (последняя, главная жертва).
python rite_art.py      - пишет оба файла в игра/assets"""
import os,wave
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets')
W,H=32,24

def horn():
    """рог в горн: низкий медный тон с медленной атакой, дрожью и эхом леса; два захода, второй выше и дольше"""
    R=22050;rs=np.random.RandomState(7)
    x=np.arange(int(R*5.2))/R;a=np.zeros(len(x))
    for t0,dur,f0 in((0.,1.5,98.),(1.7,2.6,110.)):
        q=x-t0;on=(q>0)&(q<dur+.6);q=np.maximum(q,0)
        env=np.clip(q/.35,0,1)*np.clip((dur+.6-q)/.6,0,1)**1.5
        f=f0*(1+.012*np.sin(2*np.pi*5.2*q))*(1+.03*np.exp(-q*6))   # дрожь и подъезд к ноте
        ph=2*np.pi*np.cumsum(f)/R
        s=sum(np.sin(ph*k)*g for k,g in((1,1.),(2,.55),(3,.42),(4,.22),(5,.12),(6,.06)))
        s=np.tanh(s*1.6)*.55   # медная хрипотца
        a+=s*env*on
    a+=rs.uniform(-1,1,len(x))*.015*np.convolve(np.abs(a),np.ones(200)/200,'same')   # дыхание
    out=a.copy()   # эхо: лес отвечает
    for dl,g in((.33,.35),(.71,.22),(1.13,.12)):
        n=int(dl*R);out[n:]+=a[:-n]*g
    b=np.ones(9)/9;out=np.convolve(out,b,'same')   # издалека: глуше
    out/=np.abs(out).max()*1.05
    f=wave.open(os.path.join(D,'horn.wav'),'wb');f.setnchannels(1);f.setsampwidth(2);f.setframerate(R);f.writeframes((out*26000).astype('<i2').tobytes());f.close()

def beast(k):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    rope=(176,150,98,255)
    if k==0:   # петух
        d.ellipse((9,11,22,19),fill=(132,52,30,255));d.ellipse((11,11,19,15),fill=(170,84,40,255))
        d.polygon([(21,13),(28,9),(29,13),(27,17),(22,17)],fill=(28,46,36,255));d.line([(23,12),(28,10)],fill=(60,96,70,255))
        d.ellipse((5,9,11,15),fill=(150,64,34,255));d.rectangle((6,7,9,9),fill=(210,30,30,255));d.point((5,8),fill=(210,30,30,255))
        d.polygon([(3,12),(5,11),(5,13)],fill=(230,190,60,255));d.point((7,11),fill=(10,10,10,255));d.rectangle((6,14,7,16),fill=(200,30,30,255))
        d.line([(12,19),(10,21)],fill=(220,180,60,255));d.line([(15,19),(15,21)],fill=(220,180,60,255))
        d.line([(14,11),(15,19)],fill=rope)
    elif k==1:   # кролик
        d.ellipse((10,12,24,20),fill=(122,104,88,255));d.ellipse((12,12,20,16),fill=(150,132,112,255))
        d.ellipse((5,11,12,18),fill=(130,112,94,255));d.polygon([(8,11),(11,3),(13,4),(11,12)],fill=(122,104,88,255));d.line([(10,10),(11,5)],fill=(190,140,130,255))
        d.polygon([(6,11),(5,4),(7,4),(9,11)],fill=(112,94,80,255))
        d.point((7,14),fill=(10,10,10,255));d.point((5,15),fill=(200,140,140,255));d.ellipse((22,14,26,18),fill=(220,214,204,255))
        d.line([(16,12),(17,20)],fill=rope)
    elif k==2:   # ягнёнок
        d.ellipse((8,9,25,20),fill=(214,208,192,255))
        for x,y in((10,10),(14,9),(18,9),(22,11),(11,16),(16,17),(21,16)):d.ellipse((x-2,y-2,x+2,y+2),fill=(232,228,214,255))
        d.ellipse((3,10,10,17),fill=(52,44,40,255));d.ellipse((7,9,11,12),fill=(62,52,46,255));d.point((5,13),fill=(200,190,170,255))
        d.rectangle((11,19,12,22),fill=(52,44,40,255));d.rectangle((20,19,21,22),fill=(52,44,40,255))
        d.line([(15,9),(16,20)],fill=rope)
    elif k==3:   # поросёнок
        d.ellipse((8,10,25,20),fill=(222,150,150,255));d.ellipse((10,10,21,15),fill=(240,180,176,255))
        d.ellipse((3,11,11,18),fill=(226,156,154,255));d.ellipse((1,13,5,17),fill=(206,120,124,255));d.point((2,15),fill=(120,50,60,255));d.point((3,15),fill=(120,50,60,255))
        d.polygon([(7,11),(9,8),(10,12)],fill=(206,126,128,255));d.point((6,13),fill=(10,10,10,255))
        d.line([(25,13),(27,12),(27,14)],fill=(206,126,128,255))
        d.rectangle((11,19,12,21),fill=(196,116,120,255));d.rectangle((20,19,21,21),fill=(196,116,120,255))
        d.line([(16,10),(17,20)],fill=rope)
    else:   # чёрный козёл
        d.ellipse((7,9,27,20),fill=(34,30,34,255));d.ellipse((10,9,22,14),fill=(52,46,52,255))
        d.ellipse((1,8,9,17),fill=(40,36,40,255));d.polygon([(2,16),(4,16),(3,21)],fill=(30,26,30,255))   # морда и борода
        d.arc((3,1,13,11),180,330,fill=(160,146,120,255),width=2);d.arc((5,2,15,12),190,340,fill=(130,118,98,255),width=1)
        d.point((4,11),fill=(230,170,40,255));d.point((5,11),fill=(230,170,40,255))
        d.rectangle((11,19,12,22),fill=(26,22,26,255));d.rectangle((22,19,23,22),fill=(26,22,26,255));d.line([(27,12),(29,10)],fill=(40,36,40,255))
        d.line([(16,9),(17,20)],fill=rope);d.line([(20,9),(21,20)],fill=rope)
    a=np.array(im);m=a[...,3]>0
    ol=ndimage.binary_dilation(m)&~m;a[ol]=(14,10,14,255)   # контур
    sh=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(sh).ellipse((5,18,28,23),fill=(0,0,0,90))   # тень на полу
    return Image.alpha_composite(sh,Image.fromarray(a))

if __name__=='__main__':
    horn()
    sheet=Image.new('RGBA',(W,H*5))
    for k in range(5):sheet.paste(beast(k),(0,k*H))
    sheet.save(os.path.join(D,'rite_beasts.png'))
    sheet.resize((W*6,H*30),Image.NEAREST).save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rite_beasts_x6.png'))
    print('ok')
