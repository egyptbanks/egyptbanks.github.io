import cv2, numpy as np, json
ref=cv2.imread('/tmp/v14f/f01400.png')
tA=ref[136:170,455:875]; tB=ref[243:272,528:752]
res=[]
for f in range(1280,1536):
    im=cv2.imread('/tmp/v14f/f%05d.png'%f)
    if im is None: continue
    a=float(cv2.matchTemplate(im,tA,cv2.TM_CCOEFF_NORMED).max())
    b=float(cv2.matchTemplate(im,tB,cv2.TM_CCOEFF_NORMED).max())
    res.append((f,a,b))
json.dump(res,open('/tmp/scanlate.json','w'))
prev=None
for f,a,b in res:
    sa='A' if a>0.9 else ('a' if a>0.5 else '.')
    sb='B' if b>0.9 else ('b' if b>0.5 else '.')
    tag=sa+sb
    if tag!=prev:
        print(f,tag,round(a,2),round(b,2)); prev=tag
print('last',res[-1])
