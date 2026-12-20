import cv2, numpy as np
from PIL import Image, ImageFont, ImageDraw
FONT='/tmp/cairo-var.ttf'
TPL=(528,134)
CH1=(532,601); CH2=(608,747); ROWY=(132,167)
DIG=(656,679); DIGY=(145,155); MENTEND=651; GAP=4
DIGCOL=np.array([52,110,128],np.float32)
SIZE=15.0
def digmask(txt,size,w=900):
    f=ImageFont.truetype(FONT,int(round(size))); f.set_variation_by_axes([w,0])
    img=Image.new('L',(600,160),0); ImageDraw.Draw(img).text((30,30),txt,font=f,fill=255)
    a=np.array(img).astype(np.float32)/255
    yy,xx=np.where(a>0.05); return a[yy.min():yy.max()+1, xx.min():xx.max()+1]
def patch_row(img,sx,sy,X,Y,newtxt='1,100',dbg=False,col=None):
    out=img.copy()
    def FX(rx): return X+(rx-TPL[0])*sx
    def FY(ry): return Y+(ry-TPL[1])*sy
    m=digmask(newtxt,SIZE*sy)
    if abs(sx/sy-1)>0.02: m=cv2.resize(m,None,fx=sx/sy,fy=1.0,interpolation=cv2.INTER_LINEAR)
    wn=m.shape[1]; oldwn=int(round((DIG[1]-DIG[0]+1)*sx))
    SH=int(round((wn-oldwn)/2.0))
    digR=int(round(FX(DIG[1])))+SH; digL=digR-wn+1
    gap=max(2,int(round(GAP*sx)))
    shiftL=int(round(digL-gap-1-FX(MENTEND)))
    y0=max(0,int(FY(ROWY[0]-4))); y1=min(img.shape[0],int(FY(ROWY[1]+4)))
    LS0=max(0,int(FX(CH1[0]-6))); LS1=int(FX(DIG[0]-1))
    RS0=int(FX(DIG[1]+1)); RS1=min(img.shape[1],int(FX(CH2[1]+6)))
    left=img[y0:y1,LS0:LS1].copy(); right=img[y0:y1,RS0:RS1].copy()
    R0=max(0,LS0+shiftL); R1=min(img.shape[1],RS1+SH)
    card=np.median(img[max(0,y0-8):max(0,y0-2), LS0:RS1].reshape(-1,3).astype(np.float32),axis=0)
    reg=np.zeros((y1-y0,R1-R0,3),np.float32); reg[:]=card
    lx=0
    if lx>=0 and lx+left.shape[1]<=reg.shape[1]: reg[:,lx:lx+left.shape[1]]=left
    rx=(RS0+SH)-R0
    if rx>=0 and rx+right.shape[1]<=reg.shape[1]: reg[:,rx:rx+right.shape[1]]=right
    pillcol=img[y0:y1,int(FX(681))].astype(np.float32).copy()
    out[y0:y1,R0:R1]=np.clip(reg,0,255).astype(np.uint8)
    g0=lx+left.shape[1]; g1=rx
    if g1>g0: out[y0:y1, R0+g0:R0+g1]=pillcol[:,None,:].astype(np.uint8)
    C=DIGCOL if col is None else np.asarray(col,np.float32)
    dx=digL; dy=int(FY(DIGY[0]))
    sub=out[dy:dy+m.shape[0], dx:dx+wn].astype(np.float32)
    out[dy:dy+m.shape[0], dx:dx+wn]=np.clip(sub+m[...,None]*(C-sub),0,255).astype(np.uint8)
    return (out,dict(SH=SH,shiftL=shiftL,wn=wn,digL=digL,digR=digR,gap=gap,R0=R0,R1=R1,y0=y0,y1=y1)) if dbg else out
