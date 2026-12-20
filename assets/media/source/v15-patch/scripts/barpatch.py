import numpy as np, cv2
from PIL import Image, ImageFont, ImageDraw
FONT='/tmp/cairo-var.ttf'
REF_TPL=(505,286)
INK_L,INK_R=510,765
INK_T,INK_B=293,315
DIG_L,DIG_R=655,684
GAP=6
TEXTCOL=np.array([42,45,50],np.float32)
SIZE_REF=20.0
WGHT=800
def digmask(txt,size,w=None):
    w=w or WGHT
    f=ImageFont.truetype(FONT,int(round(size))); f.set_variation_by_axes([w,0])
    img=Image.new('L',(900,220),0); ImageDraw.Draw(img).text((50,50),txt,font=f,fill=255)
    a=np.array(img).astype(np.float32)/255
    yy,xx=np.where(a>0.05); return a[yy.min():yy.max()+1, xx.min():xx.max()+1]
def patch(img,s,x0,y0,newtxt='1,147',dbg=False):
    out=img.copy()
    def X(rx): return x0+(rx-REF_TPL[0])*s
    def Y(ry): return y0+(ry-REF_TPL[1])*s
    m=digmask(newtxt,SIZE_REF*s); wn=m.shape[1]
    old_wn=int(round((DIG_R-DIG_L+1)*s))
    SH=int(round((wn-old_wn)/2.0))
    shiftL=SH-(wn-old_wn)
    digR=int(round(X(DIG_R)))+SH; digL=digR-wn+1
    gap=int(round(GAP*s))
    y0f=max(0,int(Y(INK_T-11))); y1f=min(img.shape[0],int(Y(INK_B+11)))
    LS0=max(0,int(X(INK_L-16))); LS1=int(X(DIG_L-1))
    RS0=int(X(DIG_R+1)); RS1=min(img.shape[1],int(X(INK_R+16)))
    left=img[y0f:y1f, LS0:LS1].copy(); right=img[y0f:y1f, RS0:RS1].copy()
    R0=LS0+shiftL; R1=RS1+SH
    R0=max(0,R0); R1=min(img.shape[1],R1)
    c1=img[int(Y(INK_T-10)):int(Y(INK_T-3)), R0:R1]; c2=img[int(Y(INK_B+4)):int(Y(INK_B+11)), R0:R1]
    bg=np.median(np.concatenate([c1,c2],axis=0).astype(np.float32),axis=0)
    reg=np.zeros((y1f-y0f, R1-R0, 3),np.float32); reg[:]=bg[None,:,:]
    lx=0; reg[:, lx:lx+left.shape[1]]=left
    rx=(RS0+SH)-R0; reg[:, rx:rx+right.shape[1]]=right
    out[y0f:y1f, R0:R1]=np.clip(reg,0,255).astype(np.uint8)
    dx=digL; dy=int(Y(INK_T))
    sub=out[dy:dy+m.shape[0], dx:dx+wn].astype(np.float32)
    out[dy:dy+m.shape[0], dx:dx+wn]=np.clip(sub+m[...,None]*(TEXTCOL-sub),0,255).astype(np.uint8)
    return (out,dict(SH=SH,shiftL=shiftL,wn=wn,digL=digL,digR=digR,gap=gap,R0=R0,R1=R1,y0f=y0f,y1f=y1f)) if dbg else out
