import numpy as np, cv2, sys
from PIL import Image, ImageFont, ImageDraw
avg=np.array(Image.open('/tmp/chip_avg.png').convert('RGB')).astype(np.float32)
OX,OY=500,120
def sub(x0,y0,x1,y1): return avg[y0-OY:y1-OY, x0-OX:x1-OX].copy()
FILL=np.array([247,241,234],np.float32); BAND=np.array([240,236,230],np.float32)
import os as _os
if _os.environ.get('BG'): BAND=np.array([float(v) for v in _os.environ['BG'].split(',')],np.float32)
DIGCOL=np.array([128,110,52],np.float32)
import os
SIZE=15; WGHT=int(os.environ.get("WG","900")); K=0.0
def digmask(txt):
    f=ImageFont.truetype('/tmp/cairo-var.ttf',SIZE); f.set_variation_by_axes([WGHT,0])
    img=Image.new('L',(240,70),0); ImageDraw.Draw(img).text((30,20),txt,font=f,fill=255)
    a=np.array(img).astype(np.float32)/255
    yy,xx=np.where(a>0.05); m=a[yy.min():yy.max()+1, xx.min():xx.max()+1]
    if K: m=np.clip(m+K*(m-cv2.GaussianBlur(m,(3,3),0.7)),0,1)
    return m
new=digmask('1,100')
GAP=5; ME=651; DR=679
wn=new.shape[1]; Sn=DR-wn+1; En=Sn-GAP; dLeft=ME-En; SH=int(round(dLeft/2))
L0,L1=500,655; R0,R1=680,799; c0,c1=455,835
canvas=np.zeros((70,c1-c0,3),np.float32); canvas[:]=BAND
lx=L0-c0-dLeft+SH; canvas[:,lx:lx+(L1-L0)]=sub(L0,120,L1,190)
rx=R0-c0+SH; canvas[:,rx:rx+(R1-R0)]=sub(R0,120,R1,190)
col=sub(690,120,691,190)[:,0,:].copy(); col[141-OY:164-OY]=FILL
for x in range(lx+(L1-L0),rx): canvas[:,x]=col
x0=DR-c0+SH-wn+1; y0=145-OY
reg=canvas[y0:y0+new.shape[0],x0:x0+wn]
canvas[y0:y0+new.shape[0],x0:x0+wn]=reg+new[...,None]*(DIGCOL-reg)
Image.fromarray(np.clip(canvas,0,255).astype(np.uint8)).save(os.environ.get('OUT','/tmp/row_new.png'))
np.save('/tmp/row_geo.npy',np.array([c0,dLeft,SH]))
print('wn',wn,'Sn',Sn,'En',En,'dLeft',dLeft,'SH',SH,'x0',x0)
