"""film.py <jobs.json> <W> <spp> : renders animated talking shots. job: {id,world,view,fps,frames,speech:[[who,text,t0,t1]],turn}"""
import sys,json,os,time
JOBS,RW,SPP=json.load(open(sys.argv[1])),int(sys.argv[2]),int(sys.argv[3])
from cast import *
from mathutils import Matrix
XP='expression/units/asian/'
FV=dict(open=(.5),)
def chars(text,t0,t1):
    w=[];
    for ch in text.lower():w.append((ch,{' ':.35,',':3.2,'.':3.6,'!':3.6,'?':3.6,':':3}.get(ch,1.5 if ch in 'аәеоөұүуыіиюяэё' else .9)))
    s=sum(x for _,x in w);t=t0;o=[]
    for ch,x in w:d=x/s*(t1-t0);o.append((ch,t,t+d));t+=d
    return o
def vis(ch):   # open, round, spread, close
    if ch in 'аяә':return(.44,0,.1,0)
    if ch in 'еэё':return(.28,0,.45,0)
    if ch in 'оө':return(.27,.85,0,0)
    if ch in 'ұүую':return(.14,1,0,0)
    if ch in 'ыіи':return(.17,0,.5,0)
    if ch in 'мбп':return(0,.05,0,1)
    if ch in 'фв':return(.03,0,.2,.6)
    if ch in 'шжщч':return(.10,.55,0,0)
    if ch in ' ,.!?:':return(0,0,0,.1) if ch!=' ' else None
    return(.12,0,.2,0)
def mouth(sp,who,t):
    acc=np.zeros(4);W_=1e-6
    for w_,cs in sp:
        if w_!=who or t<cs[0][1]-.2 or t>cs[-1][2]+.2:continue
        for ch,a,b in cs:
            v=vis(ch)
            if v is None:continue
            c=(a+b)/2;s=max(.032,(b-a)*.42);g=np.exp(-.5*((t-c)/s)**2);acc+=g*np.array(v);W_+=g
        return acc/max(W_,.35)
    return acc
def talking(sp,who,t):return any(w_==who and cs[0][1]-.1<t<cs[-1][2]+.1 for w_,cs in sp)
class Actor:
    def __init__(s,who,items,info,P,ry,X,rigid,obs,base_e,seed):
        s.who,s.items,s.P,s.seed=who,items,P,seed;c,k=math.cos(ry),math.sin(ry);s.R=np.array([[c,0,k],[0,1,0],[-k,0,c]]);s.X=X;s.y0=info['y0'];s.rest0=info['rest'].copy();s.H0=info['head'].copy();s.base=base_e
        for n,x in base_e.items():mh.tgt(s.rest0,XP+n,-x)      # neutral face; the expression is added per frame
        A=np.eye(4);A[:3,:3]=Y2Z@s.R*.1;A[:3,3]=Y2Z@(X-s.R@np.array([0,s.y0,0])*.1);s.A=A;s.Ai=np.linalg.inv(A)
        s.E=bpy.data.objects.new('E'+who,None);sc.collection.objects.link(s.E);s.rig=[bpy.data.objects[n] for n in rigid];s.live=[]
        for i,o in enumerate(items):
            ob=bpy.data.objects.get(f"{who}{o['kind']}{i}")
            if o['path'] is None or o['path'].split('/')[0]in('eyes','teeth','eyebrows','eyelashes','hair') or who=='F':s.live.append((ob,o['path']))
        for ob in obs:ob.parent=s.E
    def frame(s,t,sp,o):
        rs=lambda f,p=0:math.sin(t*f*2*math.pi+p+s.seed*1.7);talk=talking(sp,s.who,t);op,rd,spd,cl=mouth(sp,s.who,t);e=dict(s.base)
        sm=o.get('smile',.6)*(.8 if talk else 1.15)
        e['mouth-corner-puller']=sm+.25*spd;e['mouth-open']=op*.82;e['mouth-protusion']=rd*.75;e['mouth-pursing']=rd*.45;e['mouth-retraction']=spd*.4;e['mouth-compression']=cl*.9;e['mouth-depression']=op*.35
        per=3.1+.6*(s.seed%2);ph=((t+s.seed*1.3)%per);bl=max(0,1-abs(ph-.12)/.11);
        for sd in('left','right'):
            e[f'eye-{sd}-closure']=bl;e[f'eye-{sd}-slit']=s.base.get(f'eye-{sd}-slit',0)*(1-bl);b0=s.base.get(f'eyebrows-{sd}-inner-up',0);e[f'eyebrows-{sd}-inner-up']=b0;e[f'eyebrows-{sd}-up']=max(0,(.45*rs(.55)+.15)*(1 if talk else .3)+o.get('brow',0))
        v=s.rest0.copy()
        for n,x in e.items():mh.tgt(v,XP+n,x)
        k=1. if talk else .45;hd=np.array(s.P.get('head',(0,0,0)),float);tr=o.get('turn',{}).get(s.who,0)*min(1,max(0,(t-o.get('turn_t',0))/.6))
        em=op*5*(1 if talk else 0);nod=0 if talk else 3.2*max(0,rs(.62))*(max(0,rs(.13,1)))
        P=dict(s.P);P['head']=tuple(hd+[k*(1.6*rs(.43)+.8*rs(1.1,2))+em*.35+nod,k*(2.6*rs(.27,1)+1.2*rs(.71))+tr,k*1.8*rs(.33,2)]);nk=np.array(s.P.get('neck01',(0,0,0)),float);P['neck01']=tuple(nk+[k*.8*rs(.4,.6),tr*.35+k*1.2*rs(.21),0])
        P['jaw']=(op*7,0,0);gz=(1.5*np.sign(rs(.31))*(.5+.5*abs(rs(.17))));P['eye.L']=P['eye.R']=(0,gz-tr*.3,0)
        if s.who=='F':
            g=max(0,rs(.42))*(1 if talk else 0)*min(1,t/.5);a=np.array(s.P['lowerarm01.R'],float);P['lowerarm01.R']=tuple(a+[-16*g,10*g*rs(.8),0]);u=np.array(s.P['upperarm01.R'],float);P['upperarm01.R']=tuple(u+[-6*g,0,0])
        q=mh.pose(v,P);H=mh.pose.head
        for ob,path in s.live:
            c=q if path is None else mh.proxy(q,D+path)[0];w=((c-[0,s.y0,0])*.1)@s.R.T+s.X;ob.data.vertices.foreach_set('co',(w@Y2Z.T).astype(np.float32).ravel());ob.data.update()
        M4=Matrix((s.A@H@np.linalg.inv(s.H0)@s.Ai).tolist())
        for ob in s.rig:ob.matrix_basis=M4
        # breathing / weight shift about the feet
        f=Vector((s.X[0],-s.X[2],0));r=Matrix.Translation(f)@Matrix.Rotation(math.radians(.55*rs(.19)*k),4,'Y')@Matrix.Rotation(math.radians(.5*rs(.27,1)*k),4,'X')@Matrix.Scale(1+.0018*rs(.28),4)@Matrix.Translation(-f);s.E.matrix_basis=r
fp=['clothes/male_casualsuit05/male_casualsuit05','clothes/shoes03/shoes03','hair/short04/short04','eyes/high-poly/high-poly','eyebrows/eyebrow008/eyebrow008','eyelashes/eyelashes02/eyelashes02','teeth/teeth_base/teeth_base',None]
ap=['clothes/male_casualsuit02/male_casualsuit02','clothes/shoes03/shoes03','eyes/high-poly/high-poly','eyebrows/eyebrow004/eyebrow004','eyelashes/eyelashes02/eyelashes02','teeth/teeth_base/teeth_base',None]
for L,Pp in((fa,fp),(ad,ap)):
    assert len(L)==len(Pp)
    for o,p in zip(L,Pp):o['path']=p
Frig=['crown','band','hatfur','mo'];Arig=['hrT','hrM','hrS','brw','mo2','ch2']
allo=[o for o in bpy.data.objects if o.type in('MESH','CURVES')];Fo=[o for o in allo if o.name in Frig or (o.name[0]=='F' and o.name[1:5]in('clot','hair','eye3','teet','skin'))];Ao=[o for o in allo if o not in Fo]
F_=Actor('F',fa,fi,fP,.42,np.array([-.37,0,0]),Frig,Fo,{'mouth-corner-puller':.95,'eye-left-slit':.2,'eye-right-slit':.2,'mouth-open':.12},1)
A_=Actor('A',ad,ai,aP,-.45,np.array([.35,0,.1]),Arig,Ao,{'mouth-corner-puller':.8,'mouth-open':.06,'eyebrows-left-inner-up':.5,'eyebrows-right-inner-up':.5,'eye-left-slit':.12,'eye-right-slit':.12},2)
w0=JOBS[0]['world'];assert all(j['world']==w0 for j in JOBS)
yard(w0+'.json',160000)
def prof():
    for o in bpy.data.objects:
        if o.name in('Fskin7','Askin6') or o.name.startswith(('Fskin','Askin')):o.modifiers[0].levels=o.modifiers[0].render_levels=int(os.environ.get('SUB','1'))
        if o.name=='jacket':o.modifiers[0].levels=o.modifiers[0].render_levels=1
VW={'W':((0,1.62,7.4),(0,1.50,0),17.,(0,1.6,.15)),'F':((.75,1.60,5.2),(-.33,1.68,.05),12.5,(-.33,1.62,.12)),'A':((-.72,1.62,5.2),(.33,1.76,.1),12.5,(.32,1.65,.22))}
first=True
for j in JOBS:
    cam,lk,fov,fc_=VW[j['view']]
    if first:finish(cam,lk,fov,fc_,'x.png',SPP,100,2.8,W=RW,H=RW*16//9,render=False);first=False;sc.cycles.adaptive_threshold=.06;sc.cycles.max_bounces=4;sc.cycles.seed=0;prof()
    co=sc.camera;tz=lambda p:Vector((p[0],-p[2],p[1]));os.makedirs('fr/'+j['id'],exist_ok=True)
    sp=[(w_,chars(tx_,a,b)) for w_,tx_,a,b in j['speech']];n=j['frames'];t0=time.time();c0=0
    for i in range(j.get('from',0),n):
        out=os.path.abspath(f"fr/{j['id']}/{i:04d}.jpg")
        if os.path.exists(out):continue
        t=i/j['fps'];u=i/max(1,n-1);cp=np.array(cam)+(np.array(lk)-np.array(cam))*.045*u;co.location=tz(cp);co.rotation_euler=(tz(lk)-tz(cp)).to_track_quat('-Z','Y').to_euler();co.data.angle=math.radians(fov);co.data.dof.focus_distance=(tz(fc_)-tz(cp)).length
        F_.frame(t+j.get('off',0),[(a,[(c,x+j.get('off',0),y+j.get('off',0)) for c,x,y in b]) for a,b in sp],j) if j['view']!='A' else None
        A_.frame(t+j.get('off',0),[(a,[(c,x+j.get('off',0),y+j.get('off',0)) for c,x,y in b]) for a,b in sp],j) if j['view']!='F' else None
        sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95;sc.render.filepath=out;t_r=time.time();bpy.ops.render.render(write_still=True);c0+=1;tr_=globals().setdefault('TR',[]);tr_.append(time.time()-t_r)
    print('JOB',j['id'],c0,'frames',round((time.time()-t0)/max(1,c0),2),'s/frame render',[round(x,1) for x in TR[-4:]],flush=True)
