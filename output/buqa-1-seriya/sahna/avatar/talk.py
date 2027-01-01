import sys,math,subprocess as S;from rig import *
from PIL import Image,ImageDraw,ImageFont
TX=["Бұқаны алты ай бордақыласақ,","пайда қанша болады?","Қазір бірге есептейік."];FPS=25;D=6.2;part,parts=int(sys.argv[1]),int(sys.argv[2])
# letter timing
cs=[];t=.45;subs=[]
for ln in TX:
    t0=t
    for ch in ln.lower():
        d={' ':.03,',':.22,'.':.1,'?':.36}.get(ch,.092 if ch in 'аәеоөұүуыіиюяэё' else .058);cs.append((ch,t,t+d));t+=d
    subs.append((t0-.08,t-.02,ln))
def vis(c):
    if c in 'аяә':return(56,0,.25,0)
    if c in 'еэё':return(34,0,.8,0)
    if c in 'оө':return(34,.8,0,0)
    if c in 'ұүую':return(20,1,0,0)
    if c in 'ыіи':return(24,0,.7,0)
    if c in 'мбп':return(0,.1,0,1)
    if c in 'фв':return(5,0,.2,.6)
    if c in 'шжщч':return(15,.55,0,0)
    if c in ',.?':return(0,0,0,0)
    return(15,0,.3,0)
def mouth(t):
    a=np.zeros(4);W=1e-6
    for c,x,y in cs:
        if c==' ':continue
        g=math.exp(-.5*((t-(x+y)/2)/max(.036,(y-x)*.45))**2);a+=g*np.array(vis(c));W+=g
    return a/max(W,.4)
bg=cv2.imread('bgc.png').astype(np.float32);F='../mh/ov/Montserrat-700.ttf'
def card():
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((60,110,1020,430),36,fill=(255,250,240,255));d.text((102,142),'1-серия',font=ImageFont.truetype(F,34),fill=(138,90,43));f=ImageFont.truetype(F,74);d.text((102,196),'1 бұқа, 6 ай:',font=f,fill=(29,43,34));x=102
    for w,c in(('пайда',(23,128,61)),(' ма, ',(29,43,34)),('шығын',(198,47,34)),(' ба?',(29,43,34))):d.text((x,290),w,font=f,fill=c);x+=d.textlength(w,font=f)
    return np.array(im).astype(np.float32)
def sub(s):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im);d.text((540,1690),s,font=ImageFont.truetype(F,56),fill='white',anchor='mm',stroke_width=7,stroke_fill=(18,22,30,235));return np.array(im).astype(np.float32)
C=card();SB=[(a,b,sub(s)) for a,b,s in subs]
def over(f,L,k=1,dy=0):
    if dy:L=np.roll(L,dy,0)
    a=L[...,3:]/255*k;return f*(1-a)+L[...,2::-1]*a
N=int(D*FPS)
for i in range(part,N,parts):
    t=i/FPS;o,r,s_,p=mouth(t);talk=1 if .35<t<cs[-1][2]+.1 else 0
    bl=max([max(0,1-abs(t-b)/.10) for b in(.25,1.95,3.55,5.35)]);sn=lambda f,q=0:math.sin(2*math.pi*f*t+q)
    em=ss(2.45,2.7,t)*(1-ss(3.3,3.6,t))     # the question: brows up, head tilts
    st=dict(open=o,round=r,spread=s_,press=p,blink=min(1,bl*1.25),brow=3*sn(.5)+13*em+4*talk*max(0,sn(.9,1)),rot=1.3*sn(.23)+1.0*sn(.47,1)-2.4*em,yaw=9*sn(.19,.5)+4*sn(.53),nod=5*sn(.41)+o*.07,smile=.5+.7*ss(4.9,5.3,t)*(1-talk*.3),breath=.5+.5*sn(.3))
    z=1+.05*t/D;M=np.float32([[z,0,540*(1-z)-6*sn(.05)],[0,z,1150*(1-z)]]);f=cv2.warpAffine(bg,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    S_=.60*(1+.018*t/D);P=frame(1080,1920,S_,655-980*S_+3*sn(.13),1945-2030*S_,st);f=f*(1-P[...,3:]/255)+P[...,:3]
    k=float(ss(.1,.5,t));f=over(f,C,k,int(-60*(1-k)))
    for a,b,L in SB:
        if a<=t<b:f=over(f,L)
    cv2.imwrite(f'f/{i:04d}.jpg',np.clip(f,0,255).astype(np.uint8),[1,96])
