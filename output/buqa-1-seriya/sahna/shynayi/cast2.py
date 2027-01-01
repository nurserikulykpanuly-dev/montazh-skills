import sys;from cyc import *
mode='x'
H=D
ARMS={'upperarm01.L':(0,0,-36),'upperarm01.R':(0,0,36)}
for f in range(2,6):
    for k in (1,2,3):ARMS[f'finger{f}-{k}.L']=(0,0,-14-f*2);ARMS[f'finger{f}-{k}.R']=(0,0,14+f*2)
fP={**ARMS,'lowerarm01.R':(-75,20,0),'upperarm01.R':(-8,0,34),'head':(0,10,3),'neck01':(4,8,0)}
aP={**ARMS,'lowerarm01.L':(-58,-52,0),'lowerarm01.R':(-58,52,0),'wrist.L':(0,-55,0),'wrist.R':(0,55,0),'head':(0,3,-3),'neck01':(3,2,0)}
base=lambda br,ey='brown',br_t=None:[('eye','eyes/high-poly/high-poly',{'mat':f'eyes/materials/{ey}.mhmat'}),('hair',f'eyebrows/{br}/{br}',{'tint':br_t or (.25,.2,.18)}),('hair','eyelashes/eyelashes02/eyelashes02',{'tint':(.1,.08,.08)}),('teeth','teeth/teeth_base/teeth_base',{'mat':'teeth/materials/teeth.mhmat'})]
E_=lambda **k:{'expression/units/asian/'+a.replace('_','-'):b for a,b in k.items()}
fa,fv,fi=mh.person('male',74,[('cloth','clothes/male_casualsuit05/male_casualsuit05',{'tint':(1.5,1.05,.75)}),('cloth','clothes/shoes03/shoes03',{}),('hair','hair/short04/short04',{'val':2.6,'sat':.5})]+base('eyebrow008'),fP,muscle=.55,weight=.62,height=.55,extra={**E_(mouth_corner_puller=.95,eye_left_slit=.2,eye_right_slit=.2,mouth_open=.12),'cheek/*cheek-volume-incr':.3})
ad,av,ai=mh.person('male',36,[('cloth','clothes/male_casualsuit02/male_casualsuit02',{'tex':'tee.png'}),('cloth','clothes/shoes03/shoes03',{})]+[(a,b,dict(o,apow=.9,rough=.7) if 'eyebrow0' in b else o) for a,b,o in base('eyebrow004',br_t=(.10,.08,.07))],aP,muscle=.55,weight=.42,height=.6,extra={**E_(mouth_corner_puller=.95,mouth_open=.12,eyebrows_left_inner_up=.5,eyebrows_right_inner_up=.5,eye_left_slit=.12,eye_right_slit=.12),'forehead/forehead-scale-vert-decr':.95,'cheek/*cheek-bones-incr':.3,'nose/nose-scale-horiz-incr':.15,'eyebrows/eyebrows-angle-up':.7,'head/head-oval':.6,'head/head-fat-decr':.35,'cheek/*cheek-volume-decr':.45,'chin/chin-width-decr':.3,'chin/chin-height-incr':.35,'head/head-scale-horiz-decr':.15,'ears/*ear-wing-incr':.45,'nose/nose-scale-vert-incr':.2,'nose/nose-point-width-incr':.3,'nose/nose-width3-incr':.15,'nose/nose-scale-depth-incr':.4,'eyes/*eye-eyefold-down':.25,'eyes/*eye-epicanthus-out':.4,'eyebrows/eyebrows-trans-down':.2,'mouth/mouth-lowerlip-volume-incr':.2,'mouth/mouth-scale-horiz-decr':.1})
print('heights',fv[:13380,1].max(),av[:13380,1].max())
SK=D+'skins/textures/'
w1=add_person(fa,np.array([-.37,0,0]),.42,'F',{'skin':SK+'old_lightskinned_male_diffuse2.png'})
w2=add_person(ad,np.array([.35,0,.1]),-.45,'A',{'skin':SK+'young_lightskinned_male_diffuse3.png','stint':(.80,.60,.46),'eyet':(.45,.38,.33)})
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
# advisor: light stubble + zip collar
r2=ai['rest'];pc2=r2[i[d>d.max()*.5]].mean(0);fc=r2[f].mean(1);e=np.abs(fc[:,0]);print('ph2',pc2)
for nm,s2,n2,ln in(('mo2',(e<.36)&(np.abs(fc[:,1]-(pc2[1]-e*.2))<.08)&(fc[:,2]>pc2[2]-.35),3600,.0028),('ch2',(e<.24)&(fc[:,1]<pc2[1]-.62)&(fc[:,1]>pc2[1]-1.0)&(fc[:,2]>pc2[2]-.45),3600,.0028)):
    fs=f[s2];p,nn,_=scatter(w2(av),np.r_[fs[:,[0,1,2]],fs[:,[0,2,3]]],n2,9);fur(nm,p,nn,np.tile([.03,.022,.017],(len(p),1)),ln,.8,.00008,.5,5,.05)
sh=ad[0];fv4=sh['f'][0];E={}
for q in fv4.tolist():
    q=q[:3] if q[3]==q[0] else q
    for a,b in zip(q,q[1:]+q[:1]):E[(min(a,b),max(a,b))]=E.get((min(a,b),max(a,b)),0)+1
bv=np.array(sorted({x for k_,c in E.items() if c==1 for x in k_}));V=sh['v'][bv];nk=av[mh.SK['joints'][mh.SK['bones']['neck01']['head']]].mean(0);V=V[np.linalg.norm(V-nk,axis=1)<.14];ce=V.mean(0);print('collar',len(V),ce)
an=np.arctan2(V[:,0]-ce[0],V[:,2]-ce[2]);o_=np.argsort(an);an,V=an[o_],V[o_];aa=np.linspace(.62,2*np.pi-.62,90);aw=(aa+np.pi)%(2*np.pi)-np.pi
ring=np.stack([np.interp(aw,np.r_[an-2*np.pi,an,an+2*np.pi],np.tile(V[:,c],3)) for c in range(3)],1);ker=np.ones(9)/9;ring=np.stack([np.convolve(np.pad(ring[:,c],4,'edge'),ker,'valid') for c in range(3)],1)
out_=ring-ce;out_[:,1]=0;out_/=np.linalg.norm(out_,axis=1)[:,None];fr=np.clip(np.cos(aa),0,1)[:,None]
rows=[ring+out_*(.004+.008*np.sin(t*np.pi)+fr*.022*t)+np.array([0,1,0])*(-.012+(.056-.012*fr)*t) for t in np.linspace(0,1,8)]
P=np.concatenate(rows);n_=len(aa);Fq=[[a*n_+b,a*n_+b+1,(a+1)*n_+b+1,(a+1)*n_+b] for a in range(7) for b in range(n_-1)]
ob=mesh('collar',w2(P),Fq,None,None,M('col',base=(.05,.026,.023),rough=.95,spec=.2,bump=.3,bs=600));q=ob.modifiers.new('t','SOLIDIFY');q.thickness=.004;q.offset=1
for sd in(0,n_-1):
    zz=np.array([w2(rows[a][sd][None])[0] for a in range(8)]);c_=np.concatenate([mm+np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)])*.0016 for mm in [zz[0]+(zz[-1]-zz[0])*t for t in np.linspace(0,1,16)]]);mesh('z',c_,np.concatenate([np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])+8*a for a in range(16)]),None,None,M('zz',base=(.6,.6,.62),metal=1,rough=.3),False)
e2=np.mean([r2[mh.SK['joints'][mh.SK['bones'][b]['head']]].mean(0) for b in('eye.L','eye.R')],0);hh=r2[:13380][r2[:13380,1]>e2[1]+.3];zf=hh[:,2].max();zb=hh[:,2].min()
P_=w2(av);rt=np.array([math.cos(-.2),0,-math.sin(-.2)]);fw=np.array([math.sin(-.2),0,math.cos(-.2)])
s2=fc[:,1]>e2[1]-.8;fs=f[s2];tr=np.r_[fs[:,[0,1,2]],fs[:,[0,2,3]]];g_=np.random.default_rng(12)
def smp(tr,n):
    a,b,c=(P_[tr[:,k]] for k in range(3));cr=np.cross(b-a,c-a);ar=np.linalg.norm(cr,axis=1);k=g_.choice(len(tr),n,p=ar/ar.sum());u,v_=g_.random(n),g_.random(n);q=u+v_>1;u[q]=1-u[q];v_[q]=1-v_[q];B_=np.c_[1-u-v_,u,v_]
    return np.einsum('ni,nij->nj',B_,P_[tr[k]]),cr[k]/ar[k][:,None],np.einsum('ni,nij->nj',B_,r2[tr[k]]),k,B_
p,nn,q,_,_=smp(tr,260000);fz=np.clip((q[:,2]-(zb+zf)/2)/((zf-zb)/2),-1,1);ax_=np.abs(q[:,0]);yl=q[:,1]-e2[1]
ln_=np.interp(fz,[-1,-.25,-.05,.08,.27,.37,.46,.6,1],[-.75,-.45,.0,-.30,-.22,.30,.60,.70,.73])+g_.normal(0,.022,len(p))+.03*np.sin(q[:,0]*9)
k=(yl>ln_)&~(((ax_>.76)&(yl<.30)&(fz<.10))|((ax_>.83)&(yl<.2)));p,nn,q,yl,fz=p[k],nn[k],q[k],yl[k],fz[k]
top_=np.clip((yl-.55)/.35,0,1)[:,None];fro=np.clip((fz-.2)/.5,0,1)[:,None];print('strands',len(p),[(round(z,1),round(np.abs(r2[:13380][(np.abs((r2[:13380,2]-(zb+zf)/2)/((zf-zb)/2)-z)<.05)&(np.abs(r2[:13380,1]-e2[1])<.12)][:,0]).max(),2)) for z in np.arange(-.3,.9,.1)])
fl_=top_*(-rt*.75+np.array([0,.30,0])+fro*np.array([0,.28,0])+fw*.12)+(1-top_)*(np.array([0,-.85,0])-fw*.35)
cH=np.array([[.009,.007,.006]])
for nm,s_,L_,wv,nk_ in(('hrT',top_[:,0]>.4,.040,.03,.7),('hrM',(top_[:,0]<=.4)&(yl>.2),.015,.03,.5),('hrS',(top_[:,0]<=.4)&(yl<=.2),.006,.02,.4)):fur(nm,p[s_],nn[s_]*nk_,np.repeat(cH,s_.sum(),0),L_,.45,.00022,.35,13,wv,fl_[s_],.5)
# brow hairs, density from the CC0 brow mask
bi=[o for o in ad if o['kind']=='hair'][0];im=bpy.data.images.load(os.path.abspath(bi['mat']['diffuseTexture']));W_,H_=im.size;al=np.array(im.pixels[:],np.float32).reshape(H_,W_,4)[...,3]
bf,bu,bt=bi['f'];bv_=w2(bi['v']);tf=np.r_[bf[:,[0,1,2]],bf[:,[0,2,3]]];tu=np.r_[bu[:,[0,1,2]],bu[:,[0,2,3]]]
a,b,c=(bv_[tf[:,k]] for k in range(3));cr=np.cross(b-a,c-a);ar=np.linalg.norm(cr,axis=1);n=9000;k=g_.choice(len(tf),n,p=ar/ar.sum());B_=g_.dirichlet([1,1,1],n);p=np.einsum('ni,nij->nj',B_,bv_[tf[k]]);uvp=np.einsum('ni,nij->nj',B_,bt[tu[k]]);aa_=al[np.clip((uvp[:,1]*H_).astype(int),0,H_-1),np.clip((uvp[:,0]*W_).astype(int),0,W_-1)]
kk=g_.random(n)<np.clip(aa_*.8,0,1);p=p[kk];nb=cr[k][kk]/ar[k][kk][:,None];nb*=np.sign(nb@np.array([math.sin(-.4),0,math.cos(-.4)]))[:,None];lat=np.array([math.cos(-.4),0,-math.sin(-.4)]);sd=np.sign((p-p.mean(0))@lat);print('brow',len(p))
fur('brw',p,nb*.5,np.tile([.013,.010,.009],(len(p),1)),.006,.1,.00008,.4,6,.05,np.outer(sd,lat)*.9+np.array([0,.28,0]),.5)
# quilted navy jacket worn open over the half-zip
vj=w2(sh['v']);ff,fu,ft=sh['f'];uvc=ft[fu].mean(1);px=uvc[:,0]*2048;py=(1-uvc[:,1])*2048;ks=(py<832)|(px>1515);ff,fu=ff[ks],fu[ks]
vn=np.zeros_like(vj);t3=np.r_[ff[:,[0,1,2]],ff[:,[0,2,3]]];fn=np.cross(vj[t3[:,1]]-vj[t3[:,0]],vj[t3[:,2]]-vj[t3[:,0]]);[np.add.at(vn,t3[:,c],fn) for c in range(3)];vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-12
mj=M('jk',tex='kh.png',normal='kh_n.png',alpha=True,rough=.85,spec=.2);uj=np.unique(ff);rm=np.zeros(len(vj),int);rm[uj]=np.arange(len(uj));ob=mesh('jacket',(vj+vn*.010)[uj],rm[ff],(fu,ft),None,mj);q=ob.modifiers.new('s','SUBSURF');q.levels=q.render_levels=2
aj=np.linspace(.95,2*np.pi-.95,90);aq=(aj+np.pi)%(2*np.pi)-np.pi;rg=np.stack([np.interp(aq,np.r_[an-2*np.pi,an,an+2*np.pi],np.tile(V[:,c],3)) for c in range(3)],1);rg=np.stack([np.convolve(np.pad(rg[:,c],4,'edge'),ker,'valid') for c in range(3)],1);oj=rg-ce;oj[:,1]=0;oj/=np.linalg.norm(oj,axis=1)[:,None];fj=np.clip(np.cos(aj)+.2,0,1)[:,None]
rw=[rg+oj*(.012+.006*np.sin(t*np.pi)+.014*t+fj*.03*t)+np.array([0,1,0])*(-.014+(.040-.022*fj)*t) for t in np.linspace(0,1,8)];ob=mesh('jcol',w2(np.concatenate(rw)),Fq,None,None,M('jc',base=(.11,.078,.048),rough=.85,spec=.2));q=ob.modifiers.new('t','SOLIDIFY');q.thickness=.003;q.offset=1
# tablet in her hands
wr=w2(np.array([av[mh.SK['joints'][mh.SK['bones'][b]['tail']]].mean(0) for b in('wrist.L','wrist.R')]));print('hands',wr);hnd=w2(np.array([av[mh.SK['joints'][mh.SK['bones'][b]['head']]].mean(0) for b in('finger3-2.L','finger3-2.R')]));ct=hnd.mean(0)+np.array([.005,.01,-.011])
def box(name,c,hs,ry,rx,m):
    P=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)*hs;cx_,sx_=math.cos(rx),math.sin(rx);cy_,sy_=math.cos(ry),math.sin(ry);P=P@np.array([[1,0,0],[0,cx_,-sx_],[0,sx_,cx_]]).T@np.array([[cy_,0,sy_],[0,1,0],[-sy_,0,cy_]]).T
    ob=mesh(name,P+c,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]],None,None,m,False);b=ob.modifiers.new('b','BEVEL');b.width=.004;b.segments=3
box('tab',ct,np.array([.125,.0875,.004]),-.40,.3,M('tb',base=(.02,.02,.022),rough=.25))

for q in list(bpy.data.objects):
    if q.name=='collar' or q.name=='z' or q.name.startswith('z.'):bpy.data.objects.remove(q)
# aviator sunglasses, built on the resting head
eL,eR=(r2[mh.SK['joints'][mh.SK['bones'][b]['head']]].mean(0) for b in('eye.L','eye.R'));em=(eL+eR)/2;zf_=r2[:13380][(np.abs(r2[:13380,0])<.06)&(np.abs(r2[:13380,1]-em[1]+.02)<.12)][:,2].max()+.05;hx=abs(eL[0])*1.03
def lens(sg,k=1.,dz=0.,N=48):
    a=np.linspace(0,2*np.pi,N,endpoint=False);x=.285*np.cos(a);y=.25*np.sin(a);y=np.where(y<0,y*1.14,y*.84);x=x*(1+.10*np.sin(a));y=y+np.where(y<0,.05*np.cos(a)*-1,0)
    X=sg*(hx+x*k);return np.c_[X,em[1]-.03+y*k,zf_-.34*(np.abs(X)/.62)**2+dz]
mm=M('gm',base=(.02,.02,.022),metal=1,rough=.25);ml=M('gl',base=(.025,.018,.016),rough=.04,spec=.8)
def tube(nm,P,rad,closed):
    n=len(P);R_=[];
    for i in range(n):
        d=P[(i+1)%n]-P[i-1] if closed or 0<i<n-1 else(P[1]-P[0] if i==0 else P[-1]-P[-2]);d=d/np.linalg.norm(d);u_=np.cross(d,[0,1,.13]);u_/=np.linalg.norm(u_)+1e-9;v__=np.cross(d,u_);R_.append([P[i]+rad*(math.cos(t)*u_+math.sin(t)*v__) for t in np.linspace(0,2*np.pi,8,endpoint=False)])
    V_=np.concatenate(R_);Fx=[[i*8+j,i*8+(j+1)%8,((i+1)%n)*8+(j+1)%8,((i+1)%n)*8+j] for i in range(n if closed else n-1) for j in range(8)];mesh(nm,w2(headspace(ai,V_)),Fx,None,None,mm)
for sg in(-1,1):
    o_l=lens(sg);tube('gr%d'%sg,o_l,.016,True);c_=np.r_[np.array([[sg*hx,em[1]-.04,zf_-.34*(hx/.62)**2+.035]]),lens(sg,.5,.022),o_l];n=48;Fx=[[0,1+i,1+(i+1)%n,0] for i in range(n)]+[[1+i,49+i,49+(i+1)%n,1+(i+1)%n] for i in range(n)];mesh('gl%d'%sg,w2(headspace(ai,c_)),Fx,None,None,ml)
    ex=sg*(hx+.285);p0=np.array([ex,em[1]+.06,zf_-.34*(abs(ex)/.62)**2]);earz=(zb+zf)/2+.0*(zf-zb);tube('gt%d'%sg,np.array([p0,p0+[sg*.05,0,-.06],[sg*.80,em[1]+.05,(p0[2]+earz)/2],[sg*.84,em[1]+.04,earz-.05],[sg*.82,em[1]-.16,earz-.25]]),.014,False)
xi=hx-.285;tube('gb',np.array([[-xi-.02,em[1]+.03,zf_-.02],[-.06,em[1]+.07,zf_+.03],[.06,em[1]+.07,zf_+.03],[xi+.02,em[1]+.03,zf_-.02]]),.014,False);tube('gb2',np.array([[-hx+.1,em[1]+.172,zf_-.05],[0,em[1]+.18,zf_+.02],[hx-.1,em[1]+.172,zf_-.05]]),.012,False)
