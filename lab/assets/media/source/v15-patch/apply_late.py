import cv2, numpy as np, sys, json, os
sys.path.insert(0,'/tmp')
import rowA5, corow
base=cv2.imread('/tmp/v14f/f01400.png')
# row A delta
pA=rowA5.patch(base.copy(),size=16.0,wght=700)
AX0,AX1,AY0,AY1=450,880,126,176
dA=(pA[AY0:AY1,AX0:AX1].astype(np.float32)-base[AY0:AY1,AX0:AX1].astype(np.float32))
# row B delta
corow.ROWY=(243,269); corow.DIGX=(654,680); corow.ROWX=(530,750); corow.DIGY=(248,263)
pB,_=corow.patch(base.copy(),17.0,700,(50,48,42))
BX0,BX1,BY0,BY1=510,765,236,278
dB=(pB[BY0:BY1,BX0:BX1].astype(np.float32)-base[BY0:BY1,BX0:BX1].astype(np.float32))
# alpha estimate helper: use darkest base ink in region
def alpha_of(im,x0,x1,y0,y1):
    b=base[y0:y1,x0:x1].astype(np.float32); f=im[y0:y1,x0:x1].astype(np.float32)
    m=(b.mean(axis=2)<120)
    if m.sum()<20: return 1.0
    num=(230-f.mean(axis=2))[m]; den=(230-b.mean(axis=2))[m]
    den=np.where(np.abs(den)<1e-3,1e-3,den)
    return float(np.clip(np.median(num/den),0,1))
AR=(81,1524); BR=(1341,1501)
os.makedirs('/tmp/v14q',exist_ok=True)
log=[]
for f in range(1,1536):
    im=cv2.imread('/tmp/v14f/f%05d.png'%f)
    if im is None: continue
    out=im.astype(np.float32)
    if AR[0]<=f<=AR[1]:
        a=alpha_of(im,AX0,AX1,AY0,AY1)
        if a>0.02: out[AY0:AY1,AX0:AX1]+=dA*a
        if f in (81,82,100,800,1400,1520,1523,1524): log.append(('A',f,round(a,2)))
    if BR[0]<=f<=BR[1]:
        a=alpha_of(im,BX0,BX1,BY0,BY1)
        if a>0.02: out[BY0:BY1,BX0:BX1]+=dB*a
        if f in (1341,1342,1400,1495,1500,1501): log.append(('B',f,round(a,2)))
    cv2.imwrite('/tmp/v14q/f%05d.png'%f,np.clip(out,0,255).astype(np.uint8))
print(json.dumps(log))
print('done',len(os.listdir('/tmp/v14q')))
