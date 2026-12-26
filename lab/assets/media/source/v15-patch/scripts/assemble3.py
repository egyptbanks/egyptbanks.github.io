import cv2, numpy as np, json, sys, os; sys.path.insert(0,'/tmp')
from copatch import patch_row
from corow import patch as rowpatch
an=json.load(open('/tmp/co_aniso.json'))
BAR=set(range(113,297))|set(range(1341,1502))
def grad(img,box):
    y0,y1,x0,x1=box
    g=cv2.cvtColor(img[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY).astype(np.float32)
    return float(np.mean(np.abs(cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3)))+np.mean(np.abs(cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3))))
def blend(orig,patched,box,sigma,feather=5):
    y0,y1,x0,x1=box
    m=np.zeros(orig.shape[:2],np.float32); m[y0:y1,x0:x1]=1
    m=cv2.GaussianBlur(m,(0,0),feather)
    pb=cv2.GaussianBlur(patched,(0,0),sigma).astype(np.float32) if sigma>0 else patched.astype(np.float32)
    o=orig.astype(np.float32); mm=m[...,None]
    return np.clip(pb*mm+o*(1-mm),0,255).astype(np.uint8)

import rowA5
_base=cv2.imread('/tmp/v14f/f01400.png')
_pA=rowA5.patch(_base.copy(),size=16.0,wght=700)
AX0,AX1,AY0,AY1=450,880,126,176
import corow as _cw
_cw.ROWY=(243,269); _cw.DIGX=(654,680); _cw.ROWX=(530,750); _cw.DIGY=(248,263)
_pB,_=_cw.patch(_base.copy(),17.0,700,(50,48,42))
BX0,BX1,BY0,BY1=510,765,236,278
def _alpha(im,x0,x1,y0,y1):
    g=cv2.cvtColor(im[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY).astype(np.float32)
    b=cv2.cvtColor(_base[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY).astype(np.float32)
    return float(np.clip((240-g.min())/(240-b.min()),0,1))
def _recon(im,x0,x1,y0,y1,patched):
    reg=im[y0:y1,x0:x1].astype(np.float32); g=reg.mean(axis=2); bright=g>200
    bg=np.median(reg[bright],axis=0) if bright.sum()>50 else np.array([240.,236.,230.])
    a=_alpha(im,x0,x1,y0,y1)
    out=im.copy()
    out[y0:y1,x0:x1]=np.clip(a*patched[y0:y1,x0:x1].astype(np.float32)+(1-a)*bg[None,None,:],0,255).astype(np.uint8)
    return out

rowcol=np.array([50,48,42],np.float32)
log=[]
for f in range(1,1536):
    im=cv2.imread('/tmp/v14f/f%05d.png'%f)
    if f in BAR: im=cv2.imread('/tmp/v14p/f%05d.png'%f)
    if 14<=f<=19:
        im=rowpatch(im,17.0,700,rowcol)[0]
    elif 20<=f<=77:
        d=an[str(f)]; sx,sy,(X,Y)=d[1],d[2],d[3]
        if f<=70:
            im=patch_row(im,sx,sy,X,Y)
        else:
            dy=int(Y+(145-134)*sy); dh=int(11*sy)+2
            bg=np.median(im[max(0,dy-6):dy-2, 400:900].reshape(-1,3).astype(np.float32),axis=0)
            odL=int(round(X+(656-528)*sx)); odR=int(round(X+(679-528)*sx))
            sub=im[max(0,dy-2):dy+dh+3, max(0,odL-2):odR+3].reshape(-1,3).astype(np.float32)
            lum=sub.mean(axis=1); ink=sub[np.argsort(lum)[:max(3,len(lum)//12)]]
            k=float(np.clip((bg.mean()-np.median(ink,axis=0).mean())/(bg.mean()-93.0),0.35,1.0))
            col=bg+k*(np.array([52,110,128],np.float32)-bg)
            p=patch_row(im,sx,sy,X,Y,col=col)
            box=(max(0,int(round(Y+(128-134)*sy))-6), min(720,int(round(Y+(171-134)*sy))+7),
                 max(0,int(round(X))-10), min(1280,int(round(X+(747-528)*sx))+12))
            dbox=(max(0,dy-2),min(720,dy+dh+3),max(0,odL-2),min(1280,odR+3))
            go=grad(im,dbox); best=(9e9,0.0)
            for sg in np.arange(0.0,2.41,0.2):
                pb=cv2.GaussianBlur(p,(0,0),sg) if sg>0 else p
                dd=abs(grad(pb,dbox)-go)
                if dd<best[0]: best=(dd,float(sg))
            im=blend(im,p,box,best[1])
            log.append((f,round(k,2),best[1]))
    if (61<=f<=69) or (81<=f<=1528): im=_recon(im,AX0,AX1,AY0,AY1,_pA)
    if 1341<=f<=1501: im=_recon(im,BX0,BX1,BY0,BY1,_pB)
    cv2.imwrite('/tmp/v14q/f%05d.png'%f,im)
print('frames done'); print('blur log',log)
