import cv2, numpy as np
from PIL import Image, ImageFont, ImageDraw
FONT='/tmp/cairo-var.ttf'
CARD=(240,236,230)        # RGB of card bg (BGR 230,236,240)
FILL=(248,242,233)        # RGB pill fill (BGR 233,242,248)
BORDER=(248,238,239)      # RGB border (BGR 239,238,248)
DARK=(49,47,45)           # RGB
GOLD=(120,102,42)         # RGB
SS=4
def render(txt,size,w,color):
    f=ImageFont.truetype(FONT,int(round(size*SS))); f.set_variation_by_axes([w,0])
    img=Image.new('RGBA',(1200*SS//1,200*SS),(0,0,0,0))
    ImageDraw.Draw(img).text((50*SS,40*SS),txt,font=f,fill=color+(255,))
    a=np.array(img); al=a[...,3]
    ys,xs=np.where(al>8)
    return a[ys.min():ys.max()+1, xs.min():xs.max()+1]
def patch(img,size=21.0,wght=700,newtxt='1,100',dbg=False):
    out=img.copy()
    # 1) shift left pill left by 10
    SH=9
    lp=img[131:171, 523:603].copy()
    out[131:171, 514:594]=lp
    out[131:171, 594:605]=np.array(CARD[::-1],np.uint8)
    # 2) rebuild right pill
    X0,X1=596,754; Y0,Y1=133,169
    out[Y0-2:Y1+2, X0-2:X1+2]=np.array(CARD[::-1],np.uint8)
    W=(X1-X0)*SS; H=(Y1-Y0)*SS
    pil=Image.new('RGB',(W,H),CARD)
    d=ImageDraw.Draw(pil)
    d.rounded_rectangle([0,0,W-1,H-1],radius=17*SS,fill=FILL,outline=BORDER,width=SS)
    mp=render('منتج',size,wght,DARK)
    md=render(newtxt,size,wght,GOLD)
    mr=render('أكثر من',size,wght,DARK)
    padL=16*SS; padR=13*SS
    total=mp.shape[1]+5*SS+md.shape[1]+4*SS+mr.shape[1]
    x=padL
    for m in (mp,md,mr):
        yi=(H-m.shape[0])//2
        pil.paste(Image.fromarray(m), (int(x),int(yi)), Image.fromarray(m))
        x+=m.shape[1]+ (5*SS if m is mp else 4*SS)
    small=pil.resize((X1-X0,Y1-Y0),Image.LANCZOS)
    out[Y0:Y1, X0:X1]=np.array(small)[:,:,::-1]
    return (out,dict(total=total//SS,pillw=X1-X0)) if dbg else out
