# -*- coding: utf-8 -*-
"""Дизайн-листы: локации, персонажи, текстуры -> ../дизайн"""
from lore3 import *
from export import text,onbg,tile,TL,SP,FN,CELL
from PIL import ImageDraw
from multiprocessing import Pool
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');A=os.path.join(R,'игра','assets');O=os.path.join(R,'дизайн')
BG=(18,15,25);PN=(28,24,36);GO=(239,198,89);TX=(221,211,184);GR=(146,138,144)
NEWT=[('брусчатка','cob',12,0),('пепел','ash',12,0),('горелые_доски','charf',12,0),('фахверк','plaster',4,72),('горелое_дерево','charw',4,72),('черепица_красная','roofR',12,0),('черепица_синяя','roofB',12,0),('навес','awn',12,0)]
NEWP=[('дом_красный',house),('дом_синий',lambda:house(roof='roofB')),('сгоревший_дом',burnhouse),('доска_заданий',board),('прилавок',stall),('колодец',wellp),('сгоревший_колодец',lambda:wellp(True)),('повозка',wagon),('лошадь',horse),('лошадь_тёмная',lambda:horse('dleather')),('тело_под_тканью',cloth),('ограждение',lambda:barrier((-18,0),(18,0))),('горелая_балка',lambda:charbeam(50)),('фундамент',lambda:found(50,44,2)),('стол',table),('сгоревшее_дерево',lambda:[(setattr(q,'m',MI['charw']),q)[1] for q in tree(80,9,2,6)[0]])]
def nt(i):
    n,m,h,ht=NEWT[i];Image.fromarray(tile(m,(1,1),h,ht)).save(os.path.join(TL,n+'.png'))
def np_(i):
    n,f=NEWP[i];o=sprite(f(),380,420,190,290,1,2,math.pi/4 if n=='доска_заданий' else .15,tilt=0);y,x=np.where(o[...,3]>0);assert y.min()>0 and x.min()>0 and y.max()<419 and x.max()<379,n
    Image.fromarray(o[y.min():y.max()+1,x.min():x.max()+1]).save(os.path.join(TL,n+'.png'))
def paste(im,q,x,y): q=q.convert('RGBA');im.paste(q,(x,y),q)
def panel(w,h,t):
    im=Image.new('RGB',(w,h),BG);text(im,(16,12),t,GO,32);return im
def rooms():
    for i,(k,n) in enumerate((('board','ДОСКА ЗАДАНИЙ'),('square','ПЛОЩАДЬ И КРАТЕР'),('village','СОЖЖЁННАЯ ДЕРЕВНЯ'),('house','ДОМ КАРЛИКА: ДВЕРЬ ЗАПЕРТА'),('house_open','ДОМ КАРЛИКА: ДВЕРЬ ОТКРЫТА'))):
        q=Image.open(os.path.join(A,k+'.png')).convert('RGBA');q=q.crop((0,0,q.width,q.height//6));z=2 if 'house' in k else 1;q=q.resize((q.width*z,q.height*z),0)
        im=panel(q.width+32,q.height+76,n);paste(im,q,16,60);im.save(os.path.join(O,f'локация_{i+1}_{k}.png'))
    L=(('st_crater','КРАТЕР'),('st_incident','ИНЦИДЕНТ АРИОНА'),('st_sign','ЗНАК ЧЁРНОГО РОГА'),('st_road','ДОРОГА'),('menu_bg','ФОН МЕНЮ'));im=panel(16+2*976,60+3*588,'КАДРЫ И ФОН МЕНЮ')
    for i,(k,n) in enumerate(L):
        x,y=16+i%2*976,60+i//2*588;text(im,(x,y),n,TX,24);paste(im,Image.open(os.path.join(A,k+'.png')).resize((960,540),0),x,y+32)
    im.save(os.path.join(O,'локация_6_кадры.png'))
def chars(fn,title,L):
    if len(L)>6:
        h=(len(L)+1)//2
        for i,q in enumerate((L[:h],L[h:])):chars(fn.replace('.png','_%s.png'%'аб'[i]),title+' (%d/2)'%(i+1),q)
        return
    H=392;W=24+15*104;im=panel(W,64+len(L)*H,title)
    for r,(k,n,note) in enumerate(L):
        y=64+r*H;d=ImageDraw.Draw(im);d.rectangle((12,y,W-13,y+H-12),fill=PN,outline=(84,69,49))
        s=Image.open(os.path.join(SP,k+'.png'));pf=os.path.join(A,'p_'+({'gravsit':'gravano','dwarf2':'dwarf'}.get(k,k))+'.png')
        text(im,(28,y+10),n,GO,24);text(im,(28,y+38),note,GR,16)
        if os.path.exists(pf):paste(im,Image.open(pf).resize((148,148),0),28,y+68)
        for j in range(4):
            c=s.crop((0,j*CELL,CELL,(j+1)*CELL));paste(im,c.resize((224,224),0),200+j*240,y+8);text(im,(312+j*240,y+216),('ЮВ','ЮЗ','СЗ','СВ')[j],GR,16,'ma')
        # силуэт персонажа в игре
        g=os.path.join(A,k+'.png')
        if os.path.exists(g):
            c=Image.open(g).crop((0,0,72,72));paste(im,c.resize((216,216),0),1200,y+8);text(im,(1308,y+216),'В ИГРЕ (х3)',GR,16,'ma')
        for i in range(15):paste(im,s.crop((i*CELL+4,0,i*CELL+108,CELL)),12+i*104,y+240)
        for a,b,t in((0,4,'СТОИТ'),(4,10,'ИДЁТ'),(10,15,'АТАКА / ДЕЙСТВИЕ')):
            d.line((20+a*104,y+356,4+b*104,y+356),fill=(84,69,49));text(im,(12+(a+b)*52,y+360),t,GR,16,'ma')
    im.save(os.path.join(O,fn))
def flow(fn,title,groups,W=1640,z=2):
    its=[];y=64
    for g,names in groups:
        its.append((None,g,16,y));y+=36;x=16;row=0
        for n in names:
            q=Image.open(os.path.join(TL,n+'.png')).convert('RGBA');q=q.resize((q.width*z,q.height*z),0);lb=n.replace('_',' ');w=max(q.width,int(FN[16].getlength(lb)))+20
            if x+w>W-8 and x>16:y+=row+36;x=16;row=0
            its.append((q,lb,x,y,w));x+=w;row=max(row,q.height)
        rowend=y+row+44;y=rowend
    # выравнивание по нижней кромке ряда
    rows={}
    for t in its:
        if t[0]:rows[t[3]]=max(rows.get(t[3],0),t[0].height)
    im=panel(W,y,title)
    for t in its:
        if t[0] is None:text(im,(t[2],t[3]),t[1],TX,24);continue
        q,lb,x,yy,w=t;h=rows[yy];paste(im,q,x+(w-20-q.width)//2,yy+h-q.height);text(im,(x+(w-20)//2,yy+h+4),lb,GR,16,'ma')
    im.save(os.path.join(O,fn))
def palette():
    nm={'steel':'сталь','dsteel':'тёмная сталь'};M=[m for m in MATS];C=5;W=1640;cw=(W-16)//C;im=panel(W,64+((len(M)+C-1)//C)*56+12,'ПАЛИТРЫ МАТЕРИАЛОВ');d=ImageDraw.Draw(im)
    for i,m in enumerate(M):
        x,y=16+i%C*cw,64+i//C*56;ra=m.get('ramp',m.get('r'));text(im,(x,y),m['name'],TX,16)
        for j,c in enumerate(ra):d.rectangle((x+j*48,y+20,x+j*48+47,y+43),fill=tuple(int(v) for v in c))
    im.save(os.path.join(O,'текстуры_4_палитры.png'))
if __name__=='__main__':
    os.makedirs(O,exist_ok=True);from export import sheet
    sheet(('arion',arion,'none'))
    if 'skip' not in sys.argv:
        with Pool(8) as p:a=p.map_async(nt,range(len(NEWT)),1);b=p.map_async(np_,range(len(NEWP)),1);a.get();b.get()
    rooms()
    chars('персонажи_1_герои.png','ГЕРОИ: ВОСЕМЬ КЛАССОВ',[('fighter','РОРИК','Воин'),('paladin','ГОДВИН','Паладин'),('barbarian','УЛЬФ','Варвар'),('rogue','НИКС','Плут'),('mage','ЗЕФИР','Маг'),('cleric','ОСМУНД','Жрец'),('ranger','ИЛАР','Следопыт'),('necro','МОРТЕН','Некромант')])
    chars('персонажи_2_глава_1.png','ПЕРСОНАЖИ ГЛАВЫ 1',[('arion','ГЕРЦОГ АРИОН','Пропал'),('gravano','ГРАВАНО ДАНТЕ','Союзник'),('gravsit','ГРАВАНО','Сидит'),('cultist','КУЛЬТИСТ','Ближний бой'),('cultmage','КУЛЬТИСТ','Дальний бой'),('dwarf','КАРЛИК','С бритвой'),('dwarf2','КАРЛИК','Без бритвы'),('boy','МАЛЬЧИК','Глава 1'),('guard','СТРАЖНИК','Глава 1'),('clerk','ЧИНОВНИК','Площадь'),('scout','СЛЕДОПЫТ','Площадь'),('skeleton','СКЕЛЕТ','Слуга Мортена')])
    chars('персонажи_3_архив.png','АРХИВ: СЕЙЧАС В ИГРЕ НЕ УЧАСТВУЮТ',[('goblin','ГОБЛИН','Враг'),('mimic','МИМИК','Враг'),('wraith','ПРИЗРАК','Враг'),('boss','ПОЛКОВОДЕЦ','Древних, босс'),('basil','БАЗИЛЬ','Старый сюжет'),('king','ГЕЙЗЕРИХ III','Король'),('topgun','ТОП-ГАН','Рузвельт'),('augur','АУГУР','Грейвз'),('doctor','ДОКТОР','Старый сюжет')])
    k=lambda s,n:[f'{s}_{i}' for i in range(1,n+1)]
    flow('текстуры_1_тайлы.png','ТАЙЛЫ',[('ГЛАВА 1',['брусчатка','пепел','горелые_доски','черепица_красная','черепица_синяя','навес','фахверк','горелое_дерево']),('ЗЕМЛЯ И ПРИРОДА',k('трава',4)+k('земля',4)+k('вода',2)+k('лава',2)),('КАМЕНЬ И ДОСКИ',k('камень',4)+k('тёплый_камень',4)+k('доски',4)),('СТЕНЫ',k('стена',3)+k('тёплая_стена',3)+k('низкая_стена',3))])
    flow('текстуры_2_объекты_главы_1.png','ОБЪЕКТЫ ГЛАВЫ 1',[('ПОСТРОЙКИ',[n for n,_ in NEWP[:3]]+['фундамент']),('ПРЕДМЕТЫ',[n for n,_ in NEWP[3:] if n!='фундамент'])])
    flow('текстуры_3_предметы.png','ОБЩИЕ ПРЕДМЕТЫ',[('КРУПНЫЕ',['дерево','ворота','лестница','колонна','колонна_сломана','трон','клетка','знамя','книжный_шкаф','саркофаг']),('МЕЛКИЕ',['бочка','ящик','сундук_закрыт','сундук_открыт','жаровня','котёл','фонарь','факел','свечи','могила','крест','кости','обломки','грибы','скелет_сидит','павший_рыцарь','меч_в_земле'])])
    palette();print('ok')
