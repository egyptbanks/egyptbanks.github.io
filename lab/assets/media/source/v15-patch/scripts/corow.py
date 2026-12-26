import cv2, numpy as np
from PIL import Image, ImageFont, ImageDraw
FONT='/tmp/cairo-var.ttf'
ROWY=(172,198)          # region rows for segments
DIGX=(654,680)          # digits columns in f16
ROWX=(530,748)
DIGY=(177,192)
def render(txt,size,w):
    f=ImageFont.truetype(FONT,int(round(size))); f.set_variation_by_axes([w,0])
    img=Image.new('L',(600,200),0); ImageDraw.Draw(img).text((30,30),txt,font=f,fill=255)
    a=np.array(img).astype(np.float32)/255
    yy,xx=np.where(a>0.05); return a[yy.min():yy.max()+1, xx.min():xx.max()+1]
def fit(old='677',target_w=27,target_h=16):
    best=None
    for size in np.arange(16,28,0.5):
        for w in (600,700,800,900,1000):
            m=render(old,size,w)
            d=abs(m.shape[1]-target_w)*1.5+abs(m.shape[0]-target_h)*2
            if best is None or d<best[0]: best=(d,size,w,m.shape)
    return best
def patch(img,size,w,col,newtxt='1,147'):
    out=img.copy()
    m=render(newtxt,size,w); wn=m.shape[1]
    oldwn=DIGX[1]-DIGX[0]+1
    SH=int(round((wn-oldwn)/2.0))
    cx=(DIGX[0]+DIGX[1])//2
    digL=cx-wn//2; digR=digL+wn-1
    y0,y1=ROWY; x0=ROWX[0]; x1=ROWX[1]
    R0=x0-SH-2; R1=x1+SH+3
    left=img[y0:y1, x0:DIGX[0]].copy()      # «منتج في 36 بنك»
    right=img[y0:y1, DIGX[1]+1:x1+1].copy() # «قارن بين»
    card=np.median(img[y0-6:y0-2, x0:x1].reshape(-1,3).astype(np.float32),axis=0)
    reg=np.zeros((y1-y0,R1-R0,3),np.float32); reg[:]=card
    lx=(x0-SH)-R0
    reg[:,lx:lx+left.shape[1]]=left
    rx=(DIGX[1]+1+SH)-R0
    reg[:,rx:rx+right.shape[1]]=right
    out[y0:y1,R0:R1]=np.clip(reg,0,255).astype(np.uint8)
    dy=DIGY[0]
    sub=out[dy:dy+m.shape[0], digL:digL+wn].astype(np.float32)
    out[dy:dy+m.shape[0], digL:digL+wn]=np.clip(sub+m[...,None]*(col-sub),0,255).astype(np.uint8)
    return out, dict(wn=wn,SH=SH,digL=digL,digR=digR,R0=R0,R1=R1)
