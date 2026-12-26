import cv2, numpy as np, sys
sys.path.insert(0,'/tmp')
import rowA5, corow
base=cv2.imread('/tmp/v14f/f01400.png')
pA=rowA5.patch(base.copy(),size=16.0,wght=700)
AX0,AX1,AY0,AY1=450,880,126,176
corow.ROWY=(243,269); corow.DIGX=(654,680); corow.ROWX=(530,750); corow.DIGY=(248,263)
pB,_=corow.patch(base.copy(),17.0,700,(50,48,42))
BX0,BX1,BY0,BY1=510,765,236,278
def alpha_of(im,x0,x1,y0,y1):
    g=cv2.cvtColor(im[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY).astype(np.float32)
    b=cv2.cvtColor(base[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY).astype(np.float32)
    return float(np.clip((240-g.min())/(240-b.min()),0,1))
def reconstruct(im,x0,x1,y0,y1,patched):
    reg=im[y0:y1,x0:x1].astype(np.float32); g=reg.mean(axis=2)
    bright=g>200
    bg=np.median(reg[bright],axis=0) if bright.sum()>50 else np.array([240.,236.,230.])
    a=alpha_of(im,x0,x1,y0,y1)
    out=im.copy()
    out[y0:y1,x0:x1]=np.clip(a*patched[y0:y1,x0:x1].astype(np.float32)+(1-a)*bg[None,None,:],0,255).astype(np.uint8)
    return out
n=0
for f in list(range(81,1529))+list(range(1341,1502)):
    im=cv2.imread('/tmp/v14f/f%05d.png'%f)
    if im is None: continue
    out=im
    if 81<=f<=1528: out=reconstruct(out,AX0,AX1,AY0,AY1,pA)
    if 1341<=f<=1501: out=reconstruct(out,BX0,BX1,BY0,BY1,pB)
    cv2.imwrite('/tmp/v14q/f%05d.png'%f,out); n+=1
print('frames written',n)
