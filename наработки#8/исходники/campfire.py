# Костёр для секретной концовки: отдельный спрайт (6 кадров в столбик), на карте леса его нет
import os,sys
from lore4 import *
import lore4 as L4
from PIL import Image
def campfire(G):
    W,H=96,96;s=world.Scene(W,H,48,70)
    s.plane('z',.1,lambda x,y,z:np.hypot(x,y)<30,'dirt')
    s.add(L4.logs(),(0,0,0),sc=1.)
    for a,d in((.6,34),(2.4,36),(4.3,34)):s.add([cap((-12,0,4),(12,0,4),3.4,3.4,'wood')],(d*math.cos(a),d*math.sin(a),0),a+1.6,sc=1.)
    s.flame((0,0,4),1.1);s.light((0,0,24),(255,130,50),210,1.2,False,.16)
    s.bake((64,74,104),(.3,-.6,.8),(90,90,120))
    st=np.zeros((H*6,W,4),np.uint8)
    for f in range(6):
        img=s.render(f,bloom=0,vig=0)
        al=(s.mat!=MI['void'])|(np.abs(img.astype(int)-img[0,0].astype(int)).sum(-1)>0)
        st[f*H:(f+1)*H,:,:3]=img;st[f*H:(f+1)*H,:,3]=al*255
    Image.fromarray(st).save(os.path.join(G,'campfire.png'));print('campfire ok')
if __name__=='__main__':campfire(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','игра','assets'))
