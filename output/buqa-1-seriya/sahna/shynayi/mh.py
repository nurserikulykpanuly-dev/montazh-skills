"""Realistic people from MakeHuman CC0 data: morph -> pose -> fit clothes/hair. Units: metres, y up, facing +z."""
import numpy as np,json,os,glob,re
D='rel/ex/makehuman/data/'
B=np.load(D+'3dobjs/base.npz');_t=np.load(D+'targets.npz')
class _L:
    def __init__(s):s.c={};s.n=set(_t.files)
    def __contains__(s,k):return k in s.n
    def __getitem__(s,k):
        if k not in s.c:s.c[k]=_t[k]
        return s.c[k]
T=_L()
SK=json.load(open(D+'rigs/default.mhskel'));WT=json.load(open(D+'rigs/default_weights.mhw'))['weights']
NV=len(B['coord'])
def mat(p):
    r={'dir':os.path.dirname(p)}
    for l in open(p,encoding='utf8'):
        w=l.split()
        if len(w)>1 and w[0].endswith('Texture'):r[w[0]]=os.path.normpath(os.path.join(r['dir'],w[1]))
        if len(w)==4 and w[0]=='diffuseColor':r['col']=list(map(float,w[1:]))
    return r
def tgt(v,n,w):
    if abs(w)<1e-4:return
    k='targets/'+n
    if k+'.index' not in T:print('no target',n);return
    v[T[k+'.index']]+=T[k+'.vector']*1e-3*w
def body(gender,age,muscle=.5,weight=.5,height=.5,extra={}):
    v=B['coord'].astype(np.float64).copy()
    old=np.clip((age-25)/65,0,1);A={'young':1-old,'old':old}
    m={'maxmuscle':max(0,muscle*2-1),'minmuscle':max(0,1-muscle*2)};m['averagemuscle']=1-sum(m.values())
    w={'maxweight':max(0,weight*2-1),'minweight':max(0,1-weight*2)};w['averageweight']=1-sum(w.values())
    h={'maxheight':max(0,height*2-1),'minheight':max(0,1-height*2)}
    for a,x in A.items():
        tgt(v,f'macrodetails/asian-{gender}-{a}',x)
        for mk,mv in m.items():
            for wk,wv in w.items():
                tgt(v,f'macrodetails/universal-{gender}-{a}-{mk}-{wk}',x*mv*wv)
                for hk,hv in h.items():tgt(v,f'macrodetails/height/{gender}-{a}-{mk}-{wk}-{hk}',x*mv*wv*hv)
    for k,x in extra.items():
        for s in ('l-','r-') if '/*' in k else ('',):tgt(v,k.replace('*',s),x)
    return v
WA={b:(np.array(l)[:,0].astype(int),np.array(l)[:,1]) for b,l in WT.items() if l}
def pose(v,P):
    """P: bone -> (rx,ry,rz) degrees about world axes at the bone head."""
    J=SK['joints'];hd={b:v[J[d['head']]].mean(0) for b,d in SK['bones'].items()};M={}
    def rot(r):
        x,y,z=np.radians(r);cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
        return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
    def g(b):
        if b in M:return M[b]
        p=SK['bones'][b]['parent'];m=np.eye(4)
        if b in P:R=rot(P[b]);m[:3,:3]=R;m[:3,3]=hd[b]-R@hd[b]
        M[b]=(g(p) if p else np.eye(4))@m;return M[b]
    out=np.zeros((NV,3));tw=np.zeros(NV);h=np.c_[v,np.ones(NV)]
    for b,(i,w) in WA.items():
        out[i]+=w[:,None]*(h[i]@g(b).T)[:,:3];tw[i]+=w
    r=tw>1e-6;out[r]/=tw[r][:,None];out[~r]=v[~r];pose.head=g('head');return out
def faces(z):
    f=z['fvert'].astype(int);return f,z['fuvs'].astype(int),z['texco'].astype(float)
class _C(dict):
    files=property(lambda s:list(s))
_nz={}
def NZ(p):
    if p not in _nz:
        z=np.load(p);_nz[p]=_C({k:z[k] for k in z.files})
    return _nz[p]
def proxy(v,path):
    p=NZ(path+'.mhpxy');z=NZ(path+'.npz');n=len(p['ref_vIdxs'])
    if int(p['num_refverts'])==3:
        S=np.ones(3)
        if 'tmat_scale' in p.files:
            i=p['tmat_scale_idx'];d=p['tmat_scale'];S=np.array([abs(v[i[2*k]][k]-v[i[2*k+1]][k])/d[k] for k in range(3)])
        c=np.einsum('ni,nij->nj',p['weights'],v[p['ref_vIdxs'].astype(int)])+p['offsets']*S
    else:c=v[p['ref_vIdxs'].astype(int)]
    dl=p['deleteVerts'] if 'deleteVerts' in p.files else None
    return c,faces(z),dl
def person(gender,age,items,P={},hide=True,**k):
    v=body(gender,age,**k);jaw=v.copy();v=pose(v,P);out=[];dead=np.zeros(NV,bool)
    for kind,path,o in items:
        c,f,dl=proxy(v,D+path);
        if dl is not None and kind in('cloth',):dead|=dl
        m=mat(D+(o.get('mat') or path+'.mhmat')) if (o.get('mat') or os.path.exists(D+path+'.mhmat')) else {}
        out.append(dict(kind=kind,v=c,f=f,mat=m,**{a:b for a,b in o.items() if a!='mat'}))
    f,u,t=faces(B);q=(B['group']==0)&~dead[f].any(1)
    out.append(dict(kind='skin',v=v,f=(f[q],u[q],t),mat=mat(D+'skins/'+k.get('skin','')) if 0 else {}))
    y0=v[f[B['group']==0]].reshape(-1,3)[:,1].min()
    for o in out:o['v']=(o['v']-[0,y0,0])*.1
    return out,(v-[0,y0,0])*.1,dict(rest=jaw,head=pose.head,y0=y0)
