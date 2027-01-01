import sys;from cyc import *
sys.argv+=['']*3;mode=sys.argv[1];res=int(sys.argv[2] or 40);spp=int(sys.argv[3] or 24)
H=D
ARMS={'upperarm01.L':(0,0,-36),'upperarm01.R':(0,0,36)}
for f in range(2,6):
    for k in (1,2,3):ARMS[f'finger{f}-{k}.L']=(0,0,-14-f*2);ARMS[f'finger{f}-{k}.R']=(0,0,14+f*2)
fP={**ARMS,'lowerarm01.R':(-75,20,0),'upperarm01.R':(-8,0,34),'head':(0,10,3),'neck01':(4,8,0)}
aP={**ARMS,'lowerarm01.L':(-72,-72,0),'lowerarm01.R':(-72,72,0),'head':(0,-8,-3),'neck01':(3,-8,0)}
base=lambda br,ey='brown',br_t=None:[('eye','eyes/high-poly/high-poly',{'mat':f'eyes/materials/{ey}.mhmat'}),('hair',f'eyebrows/{br}/{br}',{'tint':br_t or (.25,.2,.18)}),('hair','eyelashes/eyelashes02/eyelashes02',{'tint':(.1,.08,.08)}),('teeth','teeth/teeth_base/teeth_base',{'mat':'teeth/materials/teeth.mhmat'})]
E_=lambda **k:{'expression/units/asian/'+a.replace('_','-'):b for a,b in k.items()}
fa,fv,fi=mh.person('male',74,[('cloth','clothes/male_casualsuit05/male_casualsuit05',{'tint':(1.5,1.05,.75)}),('cloth','clothes/shoes03/shoes03',{}),('hair','hair/short04/short04',{'val':2.6,'sat':.5})]+base('eyebrow008'),fP,muscle=.55,weight=.62,height=.55,extra={**E_(mouth_corner_puller=.95,eye_left_slit=.2,eye_right_slit=.2,mouth_open=.12),'cheek/*cheek-volume-incr':.3})
ad,av,ai=mh.person('female',27,[('cloth','clothes/male_casualsuit02/male_casualsuit02',{'tex':'green.png'}),('cloth','clothes/shoes01/shoes01',{}),('hair','hair/ponytail01/ponytail01',{'tint':(.28,.2,.17),'sat':.8})]+base('eyebrow001'),aP,muscle=.45,weight=.45,height=.62,extra=E_(mouth_corner_puller=1.0,mouth_open=.18,eye_left_slit=.1,eye_right_slit=.1))
print('heights',fv[:13380,1].max(),av[:13380,1].max())
SK=D+'skins/textures/'
w1=add_person(fa,np.array([-.37,0,0]),.42,'F',{'skin':SK+'old_lightskinned_male_diffuse2.png'})
w2=add_person(ad,np.array([.35,0,.1]),-.45,'A',{'skin':SK+'young_lightskinned_female_diffuse3.png','stint':(.93,.74,.62)})
# fur hat + moustache (built on the resting head, then moved with it)
def headspace(info,p):
    q=np.c_[p,np.ones(len(p))]@info['head'].T;return (q[:,:3]-[0,info['y0'],0])*.1
r=fi['rest'];ey=np.mean([r[mh.SK['joints'][mh.SK['bones'][b]['head']]].mean(0) for b in('eye.L','eye.R')],0);bd=r[:13380];hd=bd[bd[:,1]>ey[1]+.35]
cx=0;cz=(hd[:,2].min()+hd[:,2].max())/2;ax=hd[:,0].max();az=(hd[:,2].max()-hd[:,2].min())/2;tp=hd[:,1].max();print('head',ax,az,tp-ey[1])
def surf(fn,nu,nv):
    u=np.linspace(0,2*np.pi,nu,endpoint=False);w=np.linspace(0,1,nv);P=np.array([fn(a,b) for b in w for a in u]);F=[[i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j] for i in range(nv-1) for j in range(nu)];return P,np.array(F)
yb=ey[1]+.27
def crown(a,b):
    t=b*np.pi/2;return[(ax+.1)*np.cos(t)*np.sin(a),yb+.25+(tp-yb+.12)*np.sin(t),cz+(az+.1)*np.cos(t)*np.cos(a)]
def band(a,b):
    t=b*2*np.pi;tilt=.12*np.cos(a);rr=.13*np.cos(t);return[(ax+.13+rr)*np.sin(a),yb+.44+tilt*.8+.52*np.sin(t),cz+(az+.13+rr)*np.cos(a)]
P,Fc=surf(crown,96,24);cw=w1(headspace(fi,P));mesh('crown',cw,Fc,None,None,M('cr',base=(.045,.022,.012),rough=.55,bump=.3,bs=120,sheen=.3))
P,Fb=surf(band,96,24);bw=w1(headspace(fi,P));mesh('band',bw,Fb,None,None,M('bn',base=(.05,.03,.02),rough=.9))
tri=np.r_[Fb[:,[0,2,1]],Fb[:,[0,3,2]]];p,nn,_=scatter(bw,tri,60000,3);c0=bw.mean(0);sg=np.sign(np.einsum('ij,ij->i',nn,p-c0));fur('hatfur',p,nn*sg[:,None],np.tile([.17,.10,.065],(len(p),1)),.024,.25,.00055,.4,4,.12)
# moustache on the skin between nose and lip
i=T_=mh.T['targets/mouth/mouth-philtrum-volume-incr.index'];d=np.abs(mh.T['targets/mouth/mouth-philtrum-volume-incr.vector']).sum(1);pc=r[i[d>d.max()*.5]].mean(0);print('philtrum',pc)
f=mh.B['fvert'][mh.B['group']==0].astype(int);fc=r[f].mean(1);e=np.abs(fc[:,0]);sel=(e<.34)&(np.abs(fc[:,1]-(pc[1]+.02-e*.22))<.075)&(fc[:,2]>pc[2]-.35);fs=f[sel];pv=w1(fv);tri=np.r_[fs[:,[0,1,2]],fs[:,[0,2,3]]]
p,nn,_=scatter(pv,tri,5200,8);mid=w1(headspace(fi,pc[None]))[0];sx=np.sign((p-mid)@np.array([math.cos(.42),0,-math.sin(.42)]));side=np.outer(sx,[math.cos(.42),0,-math.sin(.42)]);fur('mo',p,nn,np.tile([.10,.075,.055],(len(p),1)),.012,.5,.00016,.35,2,.06,side*.55+np.array([0,-.75,0]))
# tablet in her hands
wr=w2(np.array([av[mh.SK['joints'][mh.SK['bones'][b]['tail']]].mean(0) for b in('wrist.L','wrist.R')]));print('hands',wr);ct=wr.mean(0)+np.array([-.03,.075,.075])
def box(name,c,hs,ry,rx,m):
    P=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)*hs;cx_,sx_=math.cos(rx),math.sin(rx);cy_,sy_=math.cos(ry),math.sin(ry);P=P@np.array([[1,0,0],[0,cx_,-sx_],[0,sx_,cx_]]).T@np.array([[cy_,0,sy_],[0,1,0],[-sy_,0,cy_]]).T
    ob=mesh(name,P+c,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]],None,None,m,False);b=ob.modifiers.new('b','BEVEL');b.width=.004;b.segments=3
box('tab',ct,np.array([.125,.085,.005]),-.45,-.9,M('tb',base=(.02,.02,.022),rough=.25))
if mode!='plain':yard('scene3.json')
if mode=="close":finish((0,1.62,7.4),(0,1.6,0),8.2,(0,1.6,.15),"h_close.png",spp,res,W=1200,H=900)
else:finish((0,1.62,7.4),(0,1.45 if mode!='face' else 1.42,0),15.5 if mode=='face' else 22,(0,1.6,.15),f'h_{mode}.png',spp,res)
