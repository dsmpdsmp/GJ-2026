# -*- coding: utf-8 -*-
"""Спрайт-листы, GIF, карточки классов, тайлы, предметы."""
from world import *
from PIL import ImageDraw,ImageFont
from multiprocessing import Pool
import time
_sv=Image.Image.save
def _save(self,f,*a,**k):
    for i in range(8):
        try:return _sv(self,f,*a,**k)
        except OSError:
            if i==7:raise
            time.sleep(1.5)
Image.Image.save=_save
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.join(HERE,'..');SP=os.path.join(ROOT,'персонажи');TL=os.path.join(ROOT,'тайлы')
FN={k:ImageFont.truetype(os.path.join(HERE,'pixel.ttf'),k) for k in(8,16,24,32)}
DIRS=['SE','SW','NW','NE'];CELL=112
def text(im,xy,t,c,size=8,anchor='la'):
    d=ImageDraw.Draw(im);d.fontmode='1';w=d.textlength(t,font=FN[size]);x=xy[0]-(int(w)//2 if anchor[0]=='m' else 0);d.text((x,xy[1]),t,fill=c,font=FN[size])
def job(a):
    f,p,d,sc=a;n=int(CELL*sc);return sprite(f(p),n,n,n//2,int(88*sc),sc,3,YAW[d],tilt=.1 if d[0]=='N' else -.16)
def sheet(args):
    key,f,kind=args;fr=frames(kind);im=np.zeros((4*CELL,len(fr)*CELL,4),np.uint8)
    for j,d in enumerate(DIRS):
        for i,(n,p) in enumerate(fr):im[j*CELL:(j+1)*CELL,i*CELL:(i+1)*CELL]=job((f,p,d,1))
    Image.fromarray(im).save(os.path.join(SP,key+'.png'));return key,im,[n for n,_ in fr]
def onbg(a,bg=(28,24,36)):
    o=np.zeros(a.shape[:2]+(3,),np.uint8);o[:]=bg;m=a[...,3]>0;o[m]=a[m][:,:3];return o
INFO={'fighter':('Танк / ближний бой',(5,3,1,2),'Павший страж короля','Рывок щитом'),'paladin':('Танк / поддержка',(5,2,3,1),'Клятва держит его в теле','Печать света'),
'barbarian':('Урон / ближний бой',(4,5,0,3),'Чем ближе смерть, тем злее','Кровавая ярость'),'rogue':('Криты / скорость',(2,3,1,5),'Украл имя у мертвеца','Шаг в тень'),
'mage':('Урон по области',(1,1,5,2),'Глаза видели изнанку','Осколочный шторм'),'cleric':('Лечение / нежить',(3,2,5,1),'Слеп, но видит души','Круг воскрешения'),
'ranger':('Дальний бой / ловушки',(2,4,2,4),'Носит череп своего бога','Охотничья метка'),'necro':('Призыв / проклятия',(2,3,5,1),'Торгуется с Королём','Поднять павших')}
def cards(S):
    W,H=236,300;im=Image.new('RGB',(W*4+16,H*2+16),(10,8,16));P=Image.new
    with Pool(8) as p:big=p.map(job,[(f,frames(a)[0][1],'SE' if 0 else 'SW' if k in('paladin','ranger') else 'SE',2) for k,n,f,a in CLASSES])
    ac={'fighter':(156,41,47),'paladin':(74,127,196),'barbarian':(201,112,45),'rogue':(200,64,58),'mage':(134,87,181),'cleric':(239,198,89),'ranger':(90,138,72),'necro':(69,224,106)}
    for i,(k,n,f,a) in enumerate(CLASSES):
        x,y=8+(i%4)*W,8+(i//4)*H;d=ImageDraw.Draw(im);d.rectangle((x+3,y+3,x+W-4,y+H-4),fill=(22,18,30),outline=(84,69,49));d.rectangle((x+5,y+5,x+W-6,y+H-6),outline=(44,36,34));c=ac[k]
        for q in range(60,0,-6):  # ступенчатый ореол
            t=1-q/60;d.ellipse((x+78-q,y+112-q,x+78+q,y+112+q),fill=tuple(int(22*(1-t*.35)+c[z]*t*.35*.8) for z in range(3)))
        for j in range(21):
            hw=(21-abs(j-10)*2)*2+2;d.line((x+78-hw,y+170+j,x+78+hw,y+170+j),fill=(52,49,58) if (j%6) else (34,32,42))
        d.line((x+76-40,y+181,x+78,y+200),fill=(20,18,26))
        b=Image.fromarray(big[i]).crop((30,0,194,224));im.paste(b,(x-4,y+6),b)
        text(im,(x+W//2,y+204),n,c if k!='fighter' else (232,115,90),16,'ma');r=INFO[k]
        text(im,(x+W//2,y+224),r[0],(221,211,184),8,'ma');text(im,(x+W//2,y+236),r[2],(146,138,144),8,'ma')
        for j,(nm,v) in enumerate(zip(('ЖИВ','СИЛ','МАГ','ЛОВ'),r[1])):
            X,Y=x+16+(j%2)*108,y+252+(j//2)*12;text(im,(X,Y),nm,(179,151,107))
            for q in range(5):d.rectangle((X+32+q*12,Y+1,X+41+q*12,Y+6),fill=c if q<v else (44,40,52))
        text(im,(x+W//2,y+280),'УЛЬТА: '+r[3],(255,226,116),8,'ma')
        _,s,_=S[k]
        for j,dd in enumerate((0,1,3)):
            q=Image.fromarray(s[dd*CELL:(dd+1)*CELL,:CELL]).crop((26,8,90,100)).resize((64,92),0);im.paste(q,(x+152+(6 if j%2 else 0),y-12+j*59),q)
    im.resize((im.width*2,im.height*2),0).save(os.path.join(ROOT,'классы_карточки.png'),optimize=True)
def lineup(S):
    L=[(k,n) for k,n,_,_ in CLASSES];E=[(k,n) for k,n,_,_ in ENEMIES];W=96;im=Image.new('RGB',(W*8+16,300),(18,15,25));d=ImageDraw.Draw(im)
    for r,(row,off) in enumerate(((L,0),(E,W*3//2))):
        for i,(k,n) in enumerate(row):
            x,y=8+off+i*W,8+r*146
            for j in range(33):
                hw=(16-abs(j-16))*2+1;d.line((x+48-hw,y+78+j,x+48+hw,y+78+j),fill=((58,56,66),(46,44,55))[(j//8)%2])
            q=Image.fromarray(S[k][1][:CELL,:CELL]);im.paste(q,(x-8,y+6),q);
            for j,t in enumerate(n.split(' ',1) if len(n)>11 else [n]):text(im,(x+48,y+116+j*10),t,(239,198,89) if r==0 else (200,64,58),8,'ma')
    im.resize((im.width*2,im.height*2),0).save(os.path.join(ROOT,'все_персонажи.png'),optimize=True)
def gif(S):
    ks=[k for k,*_ in CLASSES+ENEMIES];out=[]
    for part in('idle','walk','attack'):
        for rep in range(2):
            idx=[i for i,n in enumerate(S[ks[0]][2]) if n==part]
            for i in idx:
                im=Image.new('RGB',(7*96,2*112),(28,24,36))
                for q,k in enumerate(ks):
                    s=S[k][1];c=Image.fromarray(s[:CELL,i*CELL:(i+1)*CELL]);im.paste(c,((q%7)*96-8,(q//7)*112),c)
                out.append(im.resize((im.width*2,im.height*2),0))
    p=out[0].quantize(250,kmeans=1);Q=[o.quantize(palette=p,dither=0) for o in out];Q[0].save(os.path.join(ROOT,'персонажи_анимация.gif'),save_all=True,append_images=Q[1:],duration=120,loop=0)
def block(m,off,h=12,side=None):
    b=box((0,0,-h/2),(T/2,T/2,h/2),m);o=V(*off,0);q=Pr.__new__(Pr);q.f=b.f;q.m=b.m;q.c=b.c;q.r=b.r;return [q]
def tile(m,off=(0,0),h=12,ht=0):
    """кубик тайла: верх 64x32"""
    G=trace([box((0,0,(ht-h)/2),(T/2,T/2,(h+ht)/2),m)],-34,-20-int(ht*.87),68,64+int(ht*.87),2)
    P=G['P'].copy();G['P']=P+V(off[0]*T+T/2,off[1]*T+T/2,0);texture(G);G['P']=P;return shade(G)
def tiles():
    it=[]
    for nm,m in(('камень','floor'),('тёплый камень','wfloor'),('трава','grass'),('земля','dirt'),('вода','water'),('лава','lavaT'),('доски','plank')):
        for k in range(4 if m not in('lavaT','water') else 2):it.append((nm,k,tile(m,(k*2+(0 if k%2 else 0),k))))
    for nm,m in(('стена','brick'),('тёплая стена','wbrick'),('низкая стена','brick')):
        for k in range(3):it.append((nm,k,tile(m,(k,k*2),4,96 if 'низкая' not in nm else 34)))
    for nm,k,a in it:Image.fromarray(a).save(os.path.join(TL,f'{nm.replace(" ","_")}_{k+1}.png'))
    lo=[a for n,_,a in it if 'стена' not in n];hi=[a for n,_,a in it if 'стена' in n];im=Image.new('RGB',(9*74+10,4*70+170),(18,15,25))
    for i,a in enumerate(lo):q=Image.fromarray(a);im.paste(q,(8+(i%9)*74,6+(i//9)*70),q)
    for i,a in enumerate(hi):q=Image.fromarray(a);im.paste(q,(8+(i%9)*74,4*70+160-a.shape[0]-10),q)
    im=im.crop((0,0,im.width,im.height));return im
PROPS=[('колонна',pillar),('колонна_сломана',lambda:pillar(60,broken=True)),('бочка',barrel),('ящик',crate),('сундук_закрыт',lambda:chest(False)),('сундук_открыт',chest),('жаровня',brazier),('свечи',candles),('могила',grave),('крест',lambda:grave(1)),
('саркофаг',sarco),('кости',bones),('обломки',rubble),('котёл',cauldron),('книжный_шкаф',shelf),('знамя',banner),('трон',throne),('лестница',stairs),('клетка',cage),('грибы',mush),('фонарь',lantern_post),('факел',torch_w),('дерево',lambda:tree(110,13,3)[0]),('ворота',archgate),('скелет_сидит',skel_sit),('павший_рыцарь',dead_knight),('меч_в_земле',lambda:blade((0,0,28),(.12,.05,-1),22))]
def prop(a):
    n,_=PROPS[a];f=dict(PROPS)[n];o=sprite(f(),240,260,120,180,1,2,np.pi/2 if n in('книжный_шкаф','знамя') else .0 if n in('ворота','лестница','трон','скелет_сидит') else .15,tilt=0)
    ys,xs=np.where(o[...,3]>0);o=o[ys.min():ys.max()+1,xs.min():xs.max()+1];Image.fromarray(o).save(os.path.join(TL,n+'.png'));return o
if __name__=='__main__':
    with Pool(13) as p:
        S={k:(k,i,n) for k,i,n in p.map(sheet,[(k,f,a) for k,_,f,a in CLASSES+ENEMIES],1)};PR=p.map(prop,range(len(PROPS)))
    cards(S);lineup(S);gif(S);t=tiles()
    W=t.width;x=8;y=t.height;rowh=0;pos=[]
    for a in sorted(PR,key=lambda q:-q.shape[0]):
        if x+a.shape[1]+8>W:x=8;y+=rowh+8;rowh=0
        pos.append((a,x,y));x+=a.shape[1]+10;rowh=max(rowh,a.shape[0])
    im=Image.new('RGB',(W,y+rowh+10),(18,15,25));im.paste(t,(0,0))
    for a,x,y in pos:q=Image.fromarray(a);im.paste(q,(x,y),q)
    im.resize((im.width*2,im.height*2),0).save(os.path.join(ROOT,'тайлы_и_предметы.png'),optimize=True);print('ok')
