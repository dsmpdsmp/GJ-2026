import json,sys,os,numpy as np
from PIL import Image
from scipy import ndimage
A=sys.argv[1];O=sys.argv[2]
R=json.load(open(os.path.join(A,'rooms.json')))
BASE={'board':0,'square':0,'village':1,'house':2,'house_open':2,'auction':2}   # 0 камень, 1 земля, 2 паркет, 3 лужа
for name,J in R.items():
    if name not in BASE:continue
    w,h=J['w'],J['h'];bg=np.array(Image.open(os.path.join(A,name+'.png')).convert('RGB'))[:h].astype(int)
    wk=np.array(Image.open(os.path.join(A,name+'_walk.png')))>127;ny,nx=wk.shape
    X,Y=np.meshgrid((np.arange(nx)+.5)*3,(np.arange(ny)+.5)*3)
    sx=np.clip((J['ox']+(X-Y)*.70711).round().astype(int),0,w-1);sy=np.clip((J['oy']+(X+Y)*.35355).round().astype(int),0,h-1)
    col=bg[sy,sx];r_,g_,b_=col[...,0],col[...,1],col[...,2]
    water=(b_>r_+30)&(b_>g_+6)&wk
    water=ndimage.binary_opening(water);water=ndimage.binary_closing(water,iterations=2)&wk
    lab,n=ndimage.label(water);cls=np.full(X.shape,BASE[name],np.uint8);pud=[]
    if BASE[name]!=2:
        for i in range(1,n+1):
            yy,xx=np.nonzero(lab==i)
            if len(yy)<8:continue
            cls[ndimage.binary_dilation(lab==i)&wk]=3;pud.append([round(float(xx.mean()*3+1.5),1),round(float(yy.mean()*3+1.5),1)])
    Image.fromarray(cls).save(os.path.join(O,name+'_surf.png'))
    ov=bg.copy();m=cls==3;ov[sy[m],sx[m]]=[255,60,255];Image.fromarray(ov.astype(np.uint8)).save('/tmp/surf/pud_'+name+'.png')
    print(name,np.bincount(cls.ravel(),minlength=4),pud)
