import cv2,numpy as np,sys
def toon(n,blur):
    a=cv2.imread(f'b_{n}.png');a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_CUBIC);b=a.copy()
    for _ in range(6):b=cv2.bilateralFilter(b,9,38,9)
    q=b.astype(np.float32);lum=q.mean(2,keepdims=True);ql=cv2.GaussianBlur(np.round(lum/26)*26,(0,0),2)[...,None];q2=q*(ql/np.maximum(lum,1));h0=cv2.cvtColor(b,cv2.COLOR_BGR2HSV);sky=((h0[...,0]>95)|(h0[...,1]<45)).astype(np.float32);sky[1050:]=0;sky=cv2.GaussianBlur(sky,(0,0),5)[...,None];q=q*(.45+.55*sky)+q2*.55*(1-sky)
    h=cv2.cvtColor(np.clip(q,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32);h[...,1]=np.clip(h[...,1]*1.15,0,255);h[...,2]=np.clip(h[...,2]*1.06,0,255);q=cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32)
    e=cv2.Canny(cv2.GaussianBlur(b,(0,0),2),28,66);e[sky[...,0]>.9]=0;e=cv2.dilate(e,np.ones((3,3)));c,l,s_,_=cv2.connectedComponentsWithStats(e);k=np.isin(l,[i for i in range(1,c) if s_[i,4]>300]).astype(np.float32);k=cv2.GaussianBlur(k,(0,0),1)
    q=q*(1-.8*k[...,None])+np.array([24,30,58])*.8*k[...,None];q=np.clip(q,0,255).astype(np.uint8);cv2.imwrite(f'c_{n}.png',cv2.GaussianBlur(q,(0,0),blur) if blur else q)
for n in sys.argv[1:]:toon(n,1.6 if n[-1]=='P' else .8 if n[-1]=='W' else 0)
