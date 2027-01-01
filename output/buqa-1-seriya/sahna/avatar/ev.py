import cv2,numpy as np,json,math,sys,os
cv2.setNumThreads(1)
T=json.load(open('../mh/tl_voice.json'));TL=T['lines'];FPS=25;N=round(T['total']*FPS)
def sm(P,n=17):
    X=np.array([p[0] for p in P],float);Y=np.array([p[1] for p in P],float);g=np.arange(X[0],X[-1]+1);z=np.interp(g,X,Y);h=np.hanning(n+2)[1:-1];return g,np.convolve(np.pad(z,n//2,mode='reflect',reflect_type='odd'),h/h.sum(),'valid')
ci=lambda x,P:np.interp(x,*P)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def pm(n):
    a=cv2.imread(n,-1).astype(np.float32);a[...,:3]*=a[...,3:]/255;return a
# advisor art: same clean-up of backdrop leftovers as in the sample
I=cv2.imread('p.jpg').astype(np.float32);A=cv2.imread('al.png',0).astype(np.float32);h=cv2.cvtColor(I.astype(np.uint8),cv2.COLOR_BGR2HSV);te=((h[...,0]>84)&(h[...,0]<112)&(h[...,1]>75)&(h[...,2]>62)).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(te);keep=np.isin(l,[i for i in range(1,n) if st[i,4]>900]).astype(np.uint8);keep=cv2.dilate(keep,np.ones((7,7)));keep[:620]=0;A*=1-cv2.GaussianBlur(keep.astype(np.float32),(0,0),1.2);A[:,2040:]=A[:,2030:2031]
C={}
C['A']=dict(im=cv2.GaussianBlur(np.dstack([I*(A/255)[...,None],A]),(0,0),.6),lip=sm([(838,1137),(875,1143),(900,1140),(940,1142),(965,1137),(1000,1126),(1040,1119),(1080,1108),(1108,1096)]),cx=973.,hw=132,my=1140,
 eyes=[dict(u=sm([(676,845),(700,815),(725,795),(760,784),(795,784),(820,800),(848,830)]),l=sm([(676,846),(710,847),(745,851),(770,849),(800,841),(848,831)]),b=sm([(676,790),(760,752),(848,752)]),x=(676,848)),dict(u=sm([(1010,805),(1035,775),(1065,750),(1100,742),(1140,744),(1170,760),(1204,778)]),l=sm([(1010,806),(1045,808),(1090,811),(1130,806),(1160,792),(1204,779)]),b=sm([(1010,722),(1100,706),(1204,730)]),x=(1010,1204))],ey=(680,870),
 br=(705,745,1085),hc=(940,880),pv=(960,1420),nk=(1290,1600),ch=(1350,1480),bo=(2048,1450),top=100,lt=14)
o=lambda L:sm([(x+400,y+480) for x,y in L])
C['F']=dict(im=cv2.GaussianBlur(pm('fa_c.png'),(0,0),.6),lip=o([(303,545),(340,545),(380,546),(410,550),(440,545),(480,538),(520,530),(570,529)]),cx=836.,hw=130,my=1022,
 eyes=[dict(u=o([(205,262),(230,235),(260,222),(290,220),(320,235),(343,252)]),l=o([(205,264),(235,262),(270,262),(310,254),(343,253)]),b=o([(205,225),(270,193),(343,207)]),x=(605,743)),dict(u=o([(480,243),(505,218),(540,203),(580,205),(610,222),(632,238)]),l=o([(480,245),(520,244),(560,242),(600,235),(632,239)]),b=o([(480,193),(550,172),(632,197)]),x=(880,1032))],ey=(640,770),
 br=(615,635,965),hc=(843,830),pv=(860,1290),nk=(1170,1460),ch=(1240,1370),bo=(1960,1350),top=170,lt=11)
Z=dict(open=0,round=0,spread=0,press=0,blink=0,brow=0,rot=0,yaw=0,nod=0,smile=0,breath=0)
def person(f,who,S,ox,oy,st):
    c=C[who];st={**Z,**st};H,W=f.shape[:2];y0=max(0,int(oy+(c['top']-70)*S));X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(y0,H,dtype=np.float32));x=(X-ox)/S;y=(Y-oy)/S
    y=y+st['breath']*6*ss(*c['bo'],y);w=1-ss(*c['nk'],y);th=math.radians(st['rot'])*w;cc,s=np.cos(th),np.sin(th);px,py=c['pv'];dx,dy=x-px,y-py;x,y=px+cc*dx+s*dy,py-s*dx+cc*dy
    d=np.exp(-((x-c['hc'][0])/330)**2-((y-c['hc'][1])/400)**2);x=x-st['yaw']*d*w;y=y-st['nod']*d*w
    b0,b1,b2=c['br'];y=y+st['brow']*np.exp(-((y-b0)/75)**2)*(np.exp(-((x-b1)/130)**2)+np.exp(-((x-b2)/150)**2))
    o=st['open'];cx=c['cx'];my=c['my'];hw=c['hw']*(1-.30*st['round']+.05*st['spread']);gm=np.exp(-((x-cx)/210)**2-((y-my)/95)**2);k=.42*st['round']-.07*st['spread'];x0=x;x=cx+(x-cx)*(1+k*gm)
    q0=np.clip(np.abs(x-cx)/135,0,1)**2*gm;yl=ci(x,c['lip'])-st['smile']*10*q0
    u=np.clip(np.abs(x0-cx)/hw,0,1);p=np.sqrt(1-u**2.2);up=o*.16*p;top,bot=yl-up,yl+o*p
    cav=np.clip((y-top)*S+.5,0,1)*np.clip((bot-y)*S+.5,0,1)*(o>2)*np.clip(p*6,0,1)*(u<.995)
    J=np.exp(-((x0-cx)/250)**4);t=ss(0,150,y-bot);dn=o*((1-t)*p+t*J*.9)*(1-ss(*c['ch'],y))
    sy=np.where(y>bot,y-dn,np.where(y<top,y+up*np.exp(-((top-y)/45)**2),yl));sy=sy+st['press']*7*np.sign(y-yl)*np.exp(-((y-yl)/26)**2)*np.exp(-((x-cx)/120)**2)+st['smile']*10*q0
    b=st['blink']
    if b>.01:
        for E in c['eyes']:
            m=(x>E['x'][0])&(x<E['x'][1])&(y>c['ey'][0])&(y<c['ey'][1]);xm,ym=x[m],y[m];yu,yw,yb=ci(xm,E['u']),ci(xm,E['l']),ci(xm,E['b']);TT=c['lt']*np.clip((yw-yu)/40,0,1);yn=yu+b*np.maximum(yw-TT*.6-yu,0)
            sy[m]=np.where(ym<yb,ym,np.where(ym<yn,yb+(ym-yb)*(yu-yb)/np.maximum(yn-yb,1),np.where(ym<yn+TT,yu+(ym-yn),ym)))
    F=np.clip(cv2.remap(c['im'],x.astype(np.float32),sy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),0,255)
    if o>2:
        j=np.where(cav.max(1)>0)[0];i=np.where(cav.max(0)>0)[0]
        if len(j):
            R=(slice(j[0],j[-1]+1),slice(i[0],i[-1]+1));xx,yy,t0,b_,uu,yl_,cv=x[R],y[R],top[R],bot[R],u[R],yl[R],cav[R]
            q=np.empty(xx.shape+(3,),np.float32);q[:]=(34,20,62);tg=np.clip(6*np.clip(1.15-((xx-cx-4)/(hw*.62))**2-((yy-(yl_+o*1.02))/(o*.48+1))**2,0,1),0,1)[...,None];q=q*(1-tg)+np.array([92,88,196])*tg
            tk=np.minimum(27,o*.48)*(1-.35*uu);te=(np.clip((t0+tk-yy)*S*.9+.5,0,1)*ss(.93,.80,uu))[...,None];q=q*(1-te)+np.array([226,238,246])*te
            ln=np.clip(np.exp(-((yy-t0)/5)**2)*.85+np.exp(-((b_-yy)/4)**2)*.7,0,1)[...,None];q=q*(1-ln)+np.array([22,14,52])*ln;F[R][...,:3]=F[R][...,:3]*(1-cv[...,None])+q*cv[...,None]
    f[y0:]=f[y0:]*(1-F[...,3:]/255)+F[...,:3];return f
BU=pm('bu_c.png');BU=cv2.resize(BU,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)   # 2x of base crop
def bull(f,t,S,ox,fy,flip=False,soft=0,shadow=True,keep=None,chew=0):
    """feet line (base y 965) sits at fy"""
    H,W=f.shape[:2];oy=fy-965*S;y0,y1=max(0,int(oy-20)),min(H,int(fy+30));X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(y0,y1,dtype=np.float32));x=(X-ox)/S;y=(Y-oy)/S
    if flip:x=759-x
    sn=lambda f_,q=0:math.sin(2*math.pi*f_*t+q)
    if shadow:
        sh=np.exp(-(((x-330)/300)**2+((y-930)/38)**2)**2)*.38;f[y0:y1]*=1-sh[...,None]
    hd=np.exp(-(((x-580)/175)**4+((y-230)/260)**4));y=y-hd*(5*sn(.22)+3*sn(.55,1)+chew*16*max(0,sn(.16)));x=x-hd*(4*sn(.17,.6))
    mz=np.exp(-((x-630)/70)**2-((y-425)/28)**2);y=y-mz*3*max(0,sn(1.5))
    ta=ss(120,40,x)*ss(560,700,y);x=x-ta*(16*sn(.45)+8*sn(.9,1))
    fl=max(0,1-abs((t%3.7)-1.2)/.14);ea=np.exp(-((x-425)/45)**2-((y-240)/35)**2);y=y+ea*14*fl
    by=np.exp(-((x-270)/190)**2-((y-470)/150)**2);y=y-by*3*sn(.3)
    F=np.clip(cv2.remap(BU,(x*2).astype(np.float32),(y*2).astype(np.float32),cv2.INTER_AREA if S<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),0,255)
    if max(0,1-abs((t%4.3)-2.1)/.11)>.35:
        e=((x-535)/23)**2+((y-271)/17)**2;m=(np.clip((1.05-e)*6,0,1)*(F[...,3]>200))[...,None];F[...,:3]=F[...,:3]*(1-m)+np.array([44,82,150])*m;ln=(np.exp(-((y-(280-((x-535)/23)**2*5))/2.4)**2)*(np.abs(x-535)<22))[...,None];F[...,:3]=F[...,:3]*(1-ln)+np.array([20,22,40])*ln
    if soft:F=cv2.GaussianBlur(F,(0,0),soft)
    if keep is not None:F*=1-keep[y0:y1,:,None]
    f[y0:y1]=f[y0:y1]*(1-F[...,3:]/255)+F[...,:3];return f
CH={'fc':(pm('fc_c.png'),.70,(221*4),445*4),'ac':(pm('ac_c.png'),.765,(198*4),438*4)}
def cheer(f,n,t):
    im,S,cx,yb=CH[n];k=1+.10*math.exp(-t*7)*math.cos(t*14);b=-26*abs(math.sin(t*6.2))*math.exp(-t*1.1);r=math.radians(1.6*math.sin(t*6.2));s=S*k;c,d=s*math.cos(r),s*math.sin(r)
    M=np.float32([[c,-d,540-c*cx+d*yb],[d,c,1950+b-d*cx-c*yb]]);F=np.clip(cv2.warpAffine(im,M,(1080,1920),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_CONSTANT),0,255);return f*(1-F[...,3:]/255)+F[...,:3]
# speech -> mouth
def vis(c):
    for k,v in(('аяә',(54,0,.25,0)),('еэё',(33,0,.8,0)),('оө',(33,.8,0,0)),('ұүую',(20,1,0,0)),('ыіи',(23,0,.7,0)),('мбп',(0,.1,0,1)),('фв',(5,0,.2,.6)),('шжщч',(15,.55,0,0)),(',.?!:',(0,0,0,0))):
        if c in k:return v
    return(14,0,.3,0)
for L in TL:
    L['cs']=[];x=L['text'].lower();ct=L['ct']
    for i,c in enumerate(x):
        if c==' ':continue
        e=next((v for v in ct[i+1:] if v is not None and v>=ct[i]),L['b']);d=min(.16,max(.03,e-ct[i]));L['cs'].append((ct[i]+d/2,d,vis(c)))
def envl(L,t):
    for p,E in L['env']:
        k=(t-p)/.02
        if 0<=k<len(E)-1:return E[int(k)]
    return 0
def mouth(L,t):
    a=np.zeros(4);W=1e-6
    for m,d,v in L['cs']:
        if abs(t-m)<.3:g=math.exp(-.5*((t-m)/max(.036,d*.45))**2);a+=g*np.array(v);W+=g
    return a/max(W,.4)
rng=np.random.RandomState(4);BL={}
for w in 'AF':
    t=.9;BL[w]=[]
    while t<T['total']:BL[w].append(t);t+=rng.uniform(1.9,3.8)
WORRY={5:.4,8:.5,12:.9,15:.9,16:.5,14:.4};HAPPY={2:.9,10:.9,11:1,17:.4,19:1,3:.4}
def state(w,t,L):
    q=0 if w=='A' else 2.1;sn=lambda f,p=0:math.sin(2*math.pi*f*t+p+q);sp=L['who']==w;o,r,s,p=mouth(L,t) if sp else(0,0,0,0);o=min(66,o*1.3*min(1.15,envl(L,t+.01)**.5*1.35)) if sp else 0;o=o if o>2.5 else 0;b=max(max(0,1-abs(t-x)/.10) for x in BL[w]);n=L['n'];ask='?' in L['text'] and sp;e=ss(L['a']+(L['b']-L['a'])*.45,L['b']-.1,t) if ask else 0
    em=.5+.5*math.sin(2*math.pi*.8*(t-L['a'])) if sp and L['a']<t<L['b'] else 0
    return dict(open=o*(.92 if w=='F' else 1),round=r,spread=s,press=p,blink=min(1,b*1.25),brow=3*sn(.5)+5*em+12*e+5*WORRY.get(n,0),rot=1.3*sn(.23)+.9*sn(.47,1)-2.2*e+(1.0*em if sp else 0),yaw=8*sn(.19,.5)+4*sn(.53),nod=5*sn(.41)+o*.07+(6*em if sp else 3*max(0,sn(.6))),smile=.45+.6*HAPPY.get(n,0)-1.1*WORRY.get(n,0)*(w=='F'),breath=.5+.5*sn(.3))
BG={n:cv2.imread(f'c_{n}.png').astype(np.float32) for n in 'aP wP sP aW wW sW s250 s430 tr'.split()}
hh=cv2.cvtColor(BG['tr'].astype(np.uint8),cv2.COLOR_BGR2HSV);K=((hh[...,1]>85)&((hh[...,0]<30))).astype(np.uint8);K[:1105]=0;K[:,:478]=0;K[1410:]=0;K=cv2.morphologyEx(K,cv2.MORPH_CLOSE,np.ones((9,9)));K[1190:1322,484:]=1;KEEP=cv2.GaussianBlur(K.astype(np.float32),(0,0),.8)
def at(n,w):
    L=TL[n-1];return L['ct'][L['text'].lower().index(w)]
# shots: (start, kind, season, options)
SH=[]
def add(t,*a):SH.append((t,)+a)
c=lambda n,i=0:TL[n-1]['cuts'][i]['t']
add(0,'W','a',{});add(c(2),'A','a',{});add(c(3),'F','a',{'bull':1});add(c(3,1),'S','s250',{'s':.76});add(c(4),'A','a',{'bull':1});add(c(4,1),'T','',{});add(c(5),'F','w',{});add(c(6),'A','w',{});add(c(6,1),'T','',{'z':1});add(c(7),'W','w',{'dy':95});add(c(8),'F','w',{'dy':95});add(c(9),'A','w',{'dy':60})
add(c(10),'F','s',{'bull':1});add(c(10,1),'S','s430',{'s':.97});add(TL[9]['b']+.06,'C','s',{'n':'fc'});add(c(11),'C','s',{'n':'ac'});add(at(11,'күніне')-.12,'A','s',{'bull':1});add(c(12),'F','s',{});add(c(13),'A','s',{});add(c(14),'W','s',{'dy':30});add(c(15),'F','s',{});add(c(16),'A','s',{});add(c(17),'W','s',{});add(c(18),'F','s',{'bull':1});add(c(19),'A','s',{'bull':1})
def render(i):
    t=i/FPS+1e-4;k=max(j for j,s in enumerate(SH) if s[0]<=t+.001);s0,kind,sea,op=SH[k];s1=SH[k+1][0] if k+1<len(SH) else T['total'];u=t-s0;g=u/(s1-s0);L=next(l for l in TL if l['t0']<=t<l['t1'] or l is TL[-1]);dy=op.get('dy',0)
    def cam(im,z0=1,z1=1.05,cx=540,cy=1100,flip=False):
        z=z0+(z1-z0)*g;im=im[:,::-1] if flip else im
        return im.copy() if z==1 else cv2.warpAffine(im,np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]]),(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if kind in'AF':
        f=cam(BG[sea+'P'],1,1.05,flip=kind=='A');z=1+.02*g
        if kind=='A':
            if op.get('bull'):f=bull(f,t,.86,-145,1600,flip=True,soft=1.2)
            S=.61*z;return person(f,'A',S,655-980*S,1945-2030*S+dy,state('A',t,L))
        if op.get('bull'):f=bull(f,t,.80,440,1560,soft=1.2)
        S=.69*z;return person(f,'F',S,535-858*S,1935-1955*S+dy,state('F',t,L))
    if kind=='W':
        f=cam(BG[sea+'W'],1.0,1.05);f=bull(f,t,1.0,-65,1385+dy*2.6);S=.53*(1+.015*g);f=person(f,'F',S,262-843*S,1935-1955*S,state('F',t,L));S=.50*(1+.015*g);return person(f,'A',S,812-960*S,1940-2030*S,state('A',t,L))
    if kind=='S':
        f=bull(BG[sea].copy(),t,op['s'],430-330*op['s']+40,1392);return cam(f,1,1.07,480,1250)
    if kind=='T':
        f=bull(BG['tr'].copy(),t,.94,215,1385,keep=KEEP,chew=1);return cam(f,1.0 if not op else 1.08,1.06 if not op else 1.0,620,1200)
    f=cam(BG[sea+'P'],1.05,1.0,flip=op['n']=='ac');return cheer(f,op['n'],u)
if __name__=='__main__':
    if sys.argv[1]=='seq':
        p,P=int(sys.argv[2]),int(sys.argv[3]);os.makedirs('ev',exist_ok=True)
        for i in range(p,N,P):
            fn=f'ev/{i:05d}.jpg'
            if not os.path.exists(fn):cv2.imwrite(fn,np.clip(render(i),0,255).astype(np.uint8),[1,95])
        print('part',p,'ok')
    else:
        os.makedirs('pv',exist_ok=True)
        for t in sys.argv[2].split(','):
            f=np.clip(render(int(float(t)*FPS)),0,255);o=cv2.imread(f'../mh/ov/tv/{t}.png',-1).astype(np.float32);cv2.imwrite(f'pv/{t}.jpg',f*(1-o[...,3:]/255)+o[...,:3]*(o[...,3:]/255))
