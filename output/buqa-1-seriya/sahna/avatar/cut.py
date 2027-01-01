import cv2,numpy as np,onnxruntime as o,sys
c1=cv2.imread('card1.jpg')[int(2304*.62):]
IM=dict(fa=cv2.imread('fa.png'),fc=cv2.imread('fc.png'),al=c1[80:548,230:625],ac=c1[80:548,1105:1485],bu=cv2.imread('bu.png'))
off=dict(al=(230,80),ac=(1105,80))
P=dict(fa=[(112,200),(112,165),(122,100),(160,50),(215,42),(280,60),(310,105),(312,148),(326,160),(323,200),(305,235),(290,255),(340,300),(421,345),(421,490),(18,490),(18,395),(50,355),(130,315),(165,290),(140,250),(125,215)],
fc=[(148,240),(138,200),(138,165),(140,110),(170,65),(225,45),(290,60),(325,100),(328,145),(346,158),(342,200),(322,235),(326,246),(350,271),(421,313),(420,490),(20,490),(18,420),(32,400),(30,350),(36,290),(70,267),(128,285),(130,305),(112,345),(185,296),(195,285),(165,245)],
al=[(322,165),(327,115),(360,100),(425,85),(490,110),(530,135),(528,235),(530,265),(505,310),(500,335),(560,370),(609,412),(609,547),(245,547),(245,425),(310,385),(360,350),(355,315),(330,300),(322,240)],
ac=[(1202,165),(1208,115),(1240,100),(1300,85),(1370,110),(1410,135),(1405,235),(1413,245),(1410,290),(1385,310),(1385,325),(1430,360),(1482,385),(1482,547),(1128,547),(1120,500),(1117,440),(1135,420),(1130,350),(1190,335),(1224,355),(1218,400),(1255,345),(1245,320),(1215,300),(1205,245)],
bu=[(75,540),(85,385),(115,345),(165,300),(300,298),(390,250),(383,235),(460,212),(380,175),(372,110),(430,15),(442,25),(432,120),(450,150),(495,160),(545,135),(620,150),(650,160),(700,130),(685,35),(740,80),(738,150),(690,205),(722,225),(720,245),(665,270),(690,375),(688,425),(640,445),(590,450),(600,540),(555,660),(520,800),(530,880),(560,930),(480,940),(465,880),(475,720),(400,690),(390,790),(405,900),(410,965),(330,965),(325,900),(330,800),(300,690),(265,690),(240,760),(270,840),(305,880),(235,885),(228,830),(205,730),(200,680),(165,650),(130,720),(120,850),(138,895),(72,897),(75,830),(85,740),(78,600),(45,760),(25,770),(10,680),(60,600)])
so=o.SessionOptions();so.intra_op_num_threads=1;s=o.InferenceSession('sr/av3.onnx',so,providers=['CPUExecutionProvider']);nm=s.get_inputs()[0].name;T=256;p=24
def up(a):
    a=a[...,::-1].astype(np.float32)/255;H,W=a.shape[:2];b=np.pad(a,((p,T),(p,T),(0,0)),'reflect');R=np.zeros((H*4,W*4,3),np.float32);st=T-2*p
    for y in range(0,H,st):
        for x in range(0,W,st):
            r=s.run(None,{nm:np.ascontiguousarray(b[y:y+T,x:x+T].transpose(2,0,1))[None]})[0][0].transpose(1,2,0)[p*4:-p*4,p*4:-p*4];h,w=min(st*4,H*4-y*4),min(st*4,W*4-x*4);R[y*4:y*4+h,x*4:x*4+w]=r[:h,:w]
    return (R.clip(0,1)[...,::-1]*255).round().astype(np.uint8)
n=sys.argv[1];a=up(IM[n]);b=cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
q=((np.array(P[n])-off.get(n,(0,0)))*2).astype(np.int32);o1=np.zeros(b.shape[:2],np.uint8);cv2.fillPoly(o1,[q],1);d,e=(14,20) if n!='bu' else (16,15)
E=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*k+1,)*2);m=np.full(o1.shape,0,np.uint8);m[cv2.dilate(o1,E(d))>0]=3;m[cv2.erode(np.pad(o1,((0,40),(40,40)),'edge'),E(e))[:-40,40:-40]>0]=1
if n!='bu':
    X0,X1=q[:,0].min()+2,q[:,0].max()-2;Y1=q[:,1].max()-3;m[:,:X0]=0;m[:,X1:]=0;m[Y1:]=0
cv2.grabCut(b,m,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK)
al=((m==1)|(m==3)).astype(np.uint8);k,l,st,_=cv2.connectedComponentsWithStats(al);al=(l==1+np.argmax(st[1:,4])).astype(np.uint8)

h=cv2.cvtColor(b,cv2.COLOR_BGR2HSV).astype(int)
if n in('al','ac'):pale=(h[...,2]>170)&(h[...,1]<125)&(h[...,0]>16)&(h[...,0]<36)
elif n=='bu':pale=(h[...,2]>185)&(h[...,1]<95)
else:pale=np.zeros(al.shape,bool)
if n!='fa' and n!='fc':
    z=((al==0)|pale).astype(np.uint8);k,l,st,_=cv2.connectedComponentsWithStats(z,connectivity=4);z=(l==l[2,2]).astype(np.uint8);al=al*(1-z);al[cv2.dilate(z&pale.astype(np.uint8),np.ones((5,5)))>0]=0
    k,l,st,_=cv2.connectedComponentsWithStats(al);al=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
if n!='bu':
    yb=Y1-36;al[yb:]=0;al[yb:Y1+1]=al[yb-6:yb-5]
inv=1-al;k,l,st,_=cv2.connectedComponentsWithStats(inv)
for i in range(1,k):
    if st[i,4]<500:al[l==i]=1
al=cv2.resize(al*255,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC);al=cv2.GaussianBlur(al,(0,0),3).astype(np.float32);al=np.clip((al-145)/70,0,1)
cv2.imwrite(f'{n}_c.png',np.dstack([a,(al*255).astype(np.uint8)]))
