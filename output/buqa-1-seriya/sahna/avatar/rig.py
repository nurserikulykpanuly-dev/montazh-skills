import cv2,numpy as np,sys,math,os
I=cv2.imread('p.jpg').astype(np.float32);A=cv2.imread('al.png',0).astype(np.float32)
# clean teal leftovers of the old backdrop near the matte edge
h=cv2.cvtColor(I.astype(np.uint8),cv2.COLOR_BGR2HSV);teal=((h[...,0]>84)&(h[...,0]<112)&(h[...,1]>75)&(h[...,2]>62)).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(teal);keep=np.zeros_like(teal)
for i in range(1,n):
    if st[i,4]>900:keep[l==i]=1
keep=cv2.dilate(keep,np.ones((7,7)));hs=(slice(0,620),slice(None));keep[hs]=0;A*=1-cv2.GaussianBlur(keep.astype(np.float32),(0,0),1.2)
A[:,2040:]=A[:,2030:2031];
PM=np.dstack([I*(A/255)[...,None],A]);PM=cv2.GaussianBlur(PM,(0,0),.6)
_c={}
def ci(x,P):
    k=id(P)
    if k not in _c:
        X=np.array([p[0] for p in P],float);Y=np.array([p[1] for p in P],float);g=np.arange(X[0],X[-1]+1);z=np.interp(g,X,Y);n=17;z=np.convolve(np.pad(z,n//2,mode='reflect',reflect_type='odd'),np.hanning(n+2)[1:-1]/np.hanning(n+2).sum(),'valid');_c[k]=(g,z)
    return np.interp(x,*_c[k])
LIP=[(838,1137),(875,1143),(900,1140),(940,1142),(965,1137),(1000,1126),(1040,1119),(1080,1108),(1108,1096)]
EL=dict(u=[(676,845),(700,815),(725,795),(760,784),(795,784),(820,800),(848,830)],l=[(676,846),(710,847),(745,851),(770,849),(800,841),(848,831)],b=[(676,790),(760,752),(848,752)],x=(676,848))
ER=dict(u=[(1010,805),(1035,775),(1065,750),(1100,742),(1140,744),(1170,760),(1204,778)],l=[(1010,806),(1045,808),(1090,811),(1130,806),(1160,792),(1204,779)],b=[(1010,722),(1100,706),(1204,730)],x=(1010,1204))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def frame(W,H,S,ox,oy,st):
    """st: open(px) round spread press blink brow rot yaw nod smile breath -> premultiplied BGRA"""
    X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));x=(X-ox)/S;y=(Y-oy)/S
    y=y+st['breath']*6*ss(2048,1450,y)
    w=1-ss(1290,1600,y);th=math.radians(st['rot'])*w;c,s=np.cos(th),np.sin(th);px,py=960,1420;dx,dy=x-px,y-py;x,y=px+c*dx+s*dy,py-s*dx+c*dy
    d=np.exp(-((x-940)/330)**2-((y-880)/400)**2);x=x-st['yaw']*d*w;y=y-st['nod']*d*w
    # brows
    g=np.exp(-((y-705)/75)**2)*(np.exp(-((x-745)/130)**2)+np.exp(-((x-1085)/150)**2));y=y+st['brow']*g
    # mouth
    o=st['open'];cx=973.;hw=132*(1-.30*st['round']+.05*st['spread']);gm=np.exp(-((x-cx)/210)**2-((y-1140)/95)**2);k=.42*st['round']-.07*st['spread'];x0=x;x=cx+(x-cx)*(1+k*gm)
    yl=ci(x,LIP);yl=yl-st['smile']*10*np.clip(np.abs(x-cx)/135,0,1)**2*gm
    u=np.clip(np.abs(x0-cx)/hw,0,1);p=np.sqrt(1-u**2.2);up=o*.16*p;lo=o*p
    top,bot=yl-up,yl+lo;cav=np.clip((y-top)*S+.5,0,1)*np.clip((bot-y)*S+.5,0,1)*(o>2)*np.clip(p*6,0,1)*(u<.995)
    J=np.exp(-((x0-cx)/250)**4);t=ss(0,150,y-bot);dn=o*((1-t)*p+t*J*.9);dn=dn*(1-ss(1350,1480,y));
    sy=np.where(y>bot,y-dn,np.where(y<top,y+up*np.exp(-((top-y)/45)**2),yl))
    pr=st['press'];sy=sy+pr*7*np.sign(y-yl)*np.exp(-((y-yl)/26)**2)*np.exp(-((x-cx)/120)**2)
    sy=sy+st['smile']*10*np.clip(np.abs(x-cx)/135,0,1)**2*gm
    # eyelids
    b=st['blink']
    if b>.01:
        for E in(EL,ER):
            m=(x>E['x'][0])&(x<E['x'][1])&(y>680)&(y<870);xm,ym=x[m],y[m];yu,yw,yb=ci(xm,E['u']),ci(xm,E['l']),ci(xm,E['b']);T=14*np.clip((yw-yu)/40,0,1);yn=yu+b*np.maximum(yw-T*.6-yu,0)
            r=np.where(ym<yb,ym,np.where(ym<yn,yb+(ym-yb)*(yu-yb)/np.maximum(yn-yb,1),np.where(ym<yn+T,yu+(ym-yn),ym)));sy[m]=r
    F=cv2.remap(PM,x.astype(np.float32),sy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    F=np.clip(F,0,255)
    if o>2:
        q=np.empty(x.shape+(3,),np.float32);q[:]=(34,20,62)
        tg=np.clip(1.15-((x-cx-4)/(hw*.62))**2-((y-(yl+o*1.02))/(o*.48+1))**2,0,1);tg=np.clip(tg*6,0,1)[...,None];q=q*(1-tg)+np.array([92,88,196],np.float32)*tg
        tk=np.minimum(27,o*.48)*(1-.35*u);te=np.clip((top+tk-y)*S*.9+.5,0,1)*ss(.93,.80,u);q=q*(1-te[...,None])+np.array([226,238,246],np.float32)*te[...,None]
        ln=np.exp(-((y-top)/5)**2)*.85+np.exp(-((bot-y)/4)**2)*.7;q=q*(1-np.clip(ln,0,1)[...,None])+np.array([22,14,52],np.float32)*np.clip(ln,0,1)[...,None]
        F[...,:3]=F[...,:3]*(1-cav[...,None])+q*cav[...,None]
    return F
