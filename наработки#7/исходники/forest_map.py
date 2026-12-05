# -*- coding: utf-8 -*-
"""Карта огромного леса для команды: весь фон (_full/forest.png) в масштабе 0.4, сетка квадратов (forest_c_X_Y),
подписи мест (те же клетки, что F_* в main.gd). Печать на скале в игре поначалу скрыта - на карте она показана бледно.
Выход: ../карта_леса.png      запуск: python forest_map.py"""
import os,json
from PIL import Image,ImageDraw,ImageFont
Image.MAX_IMAGE_PIXELS=None
HERE=os.path.dirname(os.path.abspath(__file__));A=os.path.join(HERE,'..','игра','assets')
T=45.254833995939045;K=.4
PLACES=[('Водопад',(10.4,3.4)),('Высокое дерево',(29.3,18.3)),('Хижина и печать',(54.0,4.2)),('Болото',(18.0,58.0)),('Руины',(41.0,41.0)),
        ('ПОЛЯНА РАСПРАВЫ',(13.0,82.7),'red'),('Брошенные повозки',(54.6,69.2)),('Овраг со скелетом',(75.7,33.7)),('Стоянка',(82.0,54.5)),
        ('Церквушка',(107.0,17.9)),('Опушка',(96.4,92.2)),('Повозка в город',(112.0,93.4))]
def main():
    J=json.load(open(os.path.join(A,'rooms.json'),encoding='utf-8'))['forest'];CH=J['chunk'][0]
    full=Image.open(os.path.join(HERE,'_full','forest.png')).convert('RGBA')
    s=Image.open(os.path.join(A,'seal.png')).convert('RGBA');a=s.getchannel('A').point(lambda v:v*45//100);s.putalpha(a)   # печать бледно: в игре скрыта
    sx=J['ox']+54*T*.70711;sy=J['oy']+54*T*.35355-84*.866;full.alpha_composite(s,(int(sx-s.width/2),int(sy-s.height/2)))
    W,H=int(full.width*K),int(full.height*K);m=full.resize((W,H),Image.LANCZOS).convert('RGB');d=ImageDraw.Draw(m)
    f=ImageFont.truetype(os.path.join(HERE,'pixel.ttf'),16);fs=ImageFont.truetype(os.path.join(HERE,'pixel.ttf'),12)
    for x in range(0,J['w'],CH):d.line([(x*K,0),(x*K,H)],fill=(150,130,60),width=1)
    for y in range(0,J['h'],CH):d.line([(0,y*K),(W,y*K)],fill=(150,130,60),width=1)
    for x in range(0,J['w'],CH):
        for y in range(0,J['h'],CH):d.text((x*K+3,y*K+2),'%d,%d'%(x//CH,y//CH),font=fs,fill=(200,180,110))
    for p in PLACES:
        n,(cx,cy)=p[0],p[1];col=(255,80,70) if len(p)>2 else (240,240,240)
        X=(J['ox']+(cx-cy)*T*.70711)*K;Y=(J['oy']+(cx+cy)*T*.35355)*K
        d.ellipse([X-4,Y-4,X+4,Y+4],outline=col,width=2);d.text((X+7,Y-9),n,font=f,fill=col,stroke_width=2,stroke_fill=(10,8,14))
    m.save(os.path.join(HERE,'..','карта_леса.png'));print('карта',W,H)
if __name__=='__main__':main()
