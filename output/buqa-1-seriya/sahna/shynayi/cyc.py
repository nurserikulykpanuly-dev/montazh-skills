import bpy,numpy as np,json,base64,sys,math,os
from mathutils import Matrix,Vector
sys.path.insert(0,'.');import mh
D=mh.D
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
Y2Z=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
def mesh(name,v,f,uv=None,col=None,mat=None,smooth=True):
    f=np.asarray(f);tri=f.shape[1]==3;m=bpy.data.meshes.new(name);v=np.asarray(v)@Y2Z.T
    if not tri:
        t=f[:,3]==f[:,0];fl=[tuple(a[:3]) if b else tuple(a) for a,b in zip(f.tolist(),t)]
    else:t=None;fl=f.tolist()
    m.from_pydata(v.tolist(),[],fl)
    if uv is not None:
        fu,tc=uv;fu=np.asarray(fu);l=m.uv_layers.new(name='uv');c=np.concatenate([tc[a[:3] if (t is not None and b) else a] for a,b in zip(fu,t if t is not None else [0]*len(fu))]);l.data.foreach_set('uv',c.astype(np.float32).ravel())
    if col is not None:a=m.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype(np.float32).ravel())
    if smooth:m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    m.validate();m.update();o=bpy.data.objects.new(name,m);sc.collection.objects.link(o)
    if mat:m.materials.append(mat)
    return o
IMG={}
def img(p,data=False):
    k=(p,data)
    if k not in IMG:
        i=bpy.data.images.load(os.path.abspath(p));
        if data:i.colorspace_settings.name='Non-Color'
        IMG[k]=i
    return IMG[k]
def M(name,base=None,tex=None,normal=None,rough=.6,sss=0,alpha=False,tint=None,vc=False,bump=0,bs=60,metal=0,spec=.5,sheen=0,emit=None,sat=1,val=1,apow=1):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Specular IOR Level'].default_value=spec
    s=None
    if tex:t=n.new('ShaderNodeTexImage');t.image=img(tex);s=t.outputs['Color']
    if vc:t2=n.new('ShaderNodeVertexColor');t2.layer_name='Col';s=t2.outputs['Color']
    if s is not None and(sat!=1 or val!=1):h=n.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;l.new(s,h.inputs['Color']);s=h.outputs['Color']
    if tint is not None and s is not None:
        x=n.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;l.new(s,x.inputs[6]);x.inputs[7].default_value=(*tint,1);s=x.outputs[2]
    if s is not None:l.new(s,b.inputs['Base Color'])
    elif base:b.inputs['Base Color'].default_value=(*base,1)
    if alpha:
        pw=n.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=apow;l.new(t.outputs['Alpha'],pw.inputs[0]);l.new(pw.outputs[0],b.inputs['Alpha'])
    nn=None
    if normal:q=n.new('ShaderNodeTexImage');q.image=img(normal,True);k=n.new('ShaderNodeNormalMap');k.inputs['Strength'].default_value=1;l.new(q.outputs['Color'],k.inputs['Color']);nn=k.outputs['Normal']
    if bump:
        w=n.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=bs;w.inputs['Detail'].default_value=6;c=n.new('ShaderNodeTexCoord');l.new(c.outputs['Object'],w.inputs['Vector']);k=n.new('ShaderNodeBump');k.inputs['Strength'].default_value=bump;k.inputs['Distance'].default_value=.01;l.new(w.outputs['Fac'],k.inputs['Height'])
        if nn:l.new(nn,k.inputs['Normal'])
        nn=k.outputs['Normal']
    if nn:l.new(nn,b.inputs['Normal'])
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(1,.35,.2);b.inputs['Subsurface Scale'].default_value=.008
    if sheen:b.inputs['Sheen Weight'].default_value=sheen
    if emit:b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=3
    return m
def fur(name,P,N,col,length=.03,droop=.4,rad=.0007,rand=.35,seed=0,wave=0,flow=None,rough=.35):
    """real hair strands growing from points P along normals N"""
    r=np.random.default_rng(seed);n=len(P);L=length*(1-rand*r.random(n))[:,None];K=5;d=N+r.normal(0,.28,(n,3));
    if flow is not None:d=d*.35+flow
    d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;p=P.copy();pts=[p.copy()];g=np.array([0,-1,0.])
    for k in range(1,K):
        d=d+g*droop/K+r.normal(0,wave,(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;p=p+d*L/(K-1);pts.append(p.copy())
    c=bpy.data.hair_curves.new(name);c.add_curves([K]*n);q=np.stack(pts,1).reshape(-1,3)@Y2Z.T
    c.attributes['position'].data.foreach_set('vector',q.astype(np.float32).ravel()) if 'position' in c.attributes else c.position_data.foreach_set('vector',q.astype(np.float32).ravel())
    ra=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');ra.data.foreach_set('value',np.tile(np.linspace(rad,rad*.25,K),n).astype(np.float32))
    a=c.attributes.new('hcol','FLOAT_COLOR','CURVE');v=np.clip(col*(.75+.5*r.random((n,1))),0,1);a.data.foreach_set('color',np.c_[v,np.ones(n)].astype(np.float32).ravel())
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();h=t.nodes.new('ShaderNodeBsdfHairPrincipled');h.inputs['Roughness'].default_value=rough;at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='hcol';o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(at.outputs['Color'],h.inputs['Color']);t.links.new(h.outputs[0],o.inputs[0]);c.materials.append(m)
    ob=bpy.data.objects.new(name,c);sc.collection.objects.link(ob);return ob
def scatter(v,f,n,seed=0,col=None,keep=None):
    r=np.random.default_rng(seed);f=np.asarray(f)[:,:3];a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];cr=np.cross(b-a,c-a);ar=np.linalg.norm(cr,axis=1);i=r.choice(len(f),n,p=ar/ar.sum());u,w=r.random(n),r.random(n);s=u+w>1;u[s]=1-u[s];w[s]=1-w[s]
    P=a[i]+(b-a)[i]*u[:,None]+(c-a)[i]*w[:,None];N=cr[i]/(ar[i][:,None]+1e-12);C=None if col is None else col[f[i,0]]
    if keep is not None:k=keep(P);P,N=P[k],N[k];C=None if C is None else C[k]
    return P,N,C
# ---------- scene from the yard model
def yard(path,fur_n=520000,boff=(.27,.08,-.1)):
    J=json.load(open(path));dec=lambda s,t:np.frombuffer(base64.b64decode(s),t);tx=[]
    for i,t in enumerate(J['t']):p=f'tx{i}.png';open(p,'wb').write(base64.b64decode(t.split(',')[1]));tx.append(p)
    BP=[]
    for i,e in enumerate(J['m']):
        if e['n']=='human':continue
        v=dec(e['pos'],np.float32).reshape(-1,3).astype(float);W=np.array(e['mat']).reshape(4,4).T;f=dec(e['idx'],np.uint32).reshape(-1,3) if e['idx'] else np.arange(len(v)).reshape(-1,3);col=dec(e['color'],np.float32).reshape(-1,3) if 'color' in e and e['vc'] else None
        if 'inst' in e:
            I=dec(e['inst'],np.float32).reshape(-1,4,4).transpose(0,2,1);ic=dec(e['icol'],np.float32).reshape(-1,3);k=len(I);h=np.c_[v,np.ones(len(v))];vv=np.einsum('nij,vj->nvi',I,h)[...,:3].reshape(-1,3);f=(f[None]+np.arange(k)[:,None,None]*len(v)).reshape(-1,3);col=np.repeat(ic*np.array(e['col']),len(v),0);v=vv
        v=(np.c_[v,np.ones(len(v))]@W.T)[:,:3];uv=(f,dec(e['uv'],np.float32).reshape(-1,2).astype(float)) if 'uv' in e else None
        bl=e['n']=='bull';v=(v*(boff[3] if len(boff)>3 and bl else 1))+np.array(boff[:3])*bl;m=M(f'y{i}',base=e['col'],tex=tx[e['tex']] if 'tex' in e else None,vc=col is not None and 'tex' not in e,rough=e['rough'],metal=e['metal'],bump=0 if e['rough']<.3 else .35,bs=40,emit=e['col'] if e['basic'] else None)
        mesh(f'y{i}',v,f,uv,col,m)
        if bl and col is not None and len(v)>3000 and fur_n:BP.append((v,f,col))
    for j,(v,f,col) in enumerate(BP):
        share=int(fur_n*(.55 if j==0 else .2 if j==2 else .03));P,N,C=scatter(v,f,share,j,col);fl=np.tile([-.55,-.75,.0],(len(P),1));ln=.028 if j!=1 else .05
        fur(f'bf{j}',P,N,C*1.15,ln,.5,.0009,.4,j,.05,fl)
def add_person(items,X,ry,tag,opts={}):
    c,s=math.cos(ry),math.sin(ry);R=np.array([[c,0,s],[0,1,0],[-s,0,c]]);w=lambda v:v@R.T+X
    for i,o in enumerate(items):
        k=o['kind'];f,u,t=o['f'];mt=o['mat'];n=f'{tag}{k}{i}'
        if k=='skin':m=M(n,tex=opts['skin'],rough=.48,sss=.22,bump=.12,bs=900,spec=.45,tint=opts.get('stint'))
        elif k=='cloth':
            nm=mt.get('normalmapTexture') or mt.get('bumpmapTexture');m=M(n,tex=o.get('tex') or mt['diffuseTexture'],normal=nm if nm and os.path.exists(nm) else None,rough=o.get('rough',.85),tint=o.get('tint'),sheen=.25,bump=.25,bs=o.get('bs',500),sat=o.get('sat',1),val=o.get('val',1))
        elif k=='hair':m=M(n,tex=mt['diffuseTexture'],alpha=True,rough=o.get('rough',.38),spec=.25 if 'rough' in o else .5,tint=o.get('tint'),sat=o.get('sat',1),val=o.get('val',1),apow=o.get('apow',1))
        elif k=='eye':
            m=M(n,tex=mt['diffuseTexture'],alpha=True,rough=.08,spec=.35 if opts.get('eyet') else .7,tint=opts.get('eyet'))
        elif k=='teeth':m=M(n,tex=mt.get('diffuseTexture'),rough=.2,base=(.85,.8,.74)) if mt.get('diffuseTexture') else M(n,base=(.85,.8,.74),rough=.2)
        ob=mesh(n,w(o['v']),f,(u,t),None,m)
        if k in('skin','cloth','eye'):q=ob.modifiers.new('s','SUBSURF');q.levels=q.render_levels=2 if k=='skin' else 1
    return w
def finish(cam,look,fov,focus,out,spp=48,res=100,fstop=2.8,winter=True,W=1080,H=1920,render=True):
    sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=spp;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=6;cy.diffuse_bounces=2;cy.glossy_bounces=2;cy.transparent_max_bounces=24;cy.sample_clamp_indirect=4;sc.render.use_persistent_data=True
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=n['Background'];tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sp.inputs[0]);r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    e[0].position=0;e[0].color=(.95,.72,.52,1);e[1].position=.55;e[1].color=(.13,.3,.62,1);x=e.new(.16);x.color=(.62,.72,.86,1);l.new(sp.outputs['Z'],r.inputs[0])
    no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2.2;no.inputs['Detail'].default_value=9;no.inputs['Roughness'].default_value=.6;mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,3.2);l.new(tc.outputs['Generated'],mp.inputs[0]);l.new(mp.outputs[0],no.inputs['Vector']);cr=n.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.5;cr.color_ramp.elements[1].position=.68;l.new(no.outputs['Fac'],cr.inputs[0]);mx=n.new('ShaderNodeMix');mx.data_type='RGBA';l.new(cr.outputs[0],mx.inputs[0]);l.new(r.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(1,.94,.88,1);l.new(mx.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=.95
    su=bpy.data.lights.new('sun','SUN');su.energy=4.2;su.angle=.035;su.color=(1,.82,.62);so=bpy.data.objects.new('sun',su);sc.collection.objects.link(so);so.rotation_euler=Vector((-.62,-.55,.5)).to_track_quat('Z','Y').to_euler()
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;tz=lambda p:Vector((p[0],-p[2],p[1]));co.location=tz(cam);co.rotation_euler=(tz(look)-tz(cam)).to_track_quat('-Z','Y').to_euler();c.sensor_fit='VERTICAL';c.angle=math.radians(fov);c.dof.use_dof=True;c.dof.focus_distance=(tz(focus)-tz(cam)).length;c.dof.aperture_fstop=fstop;c.clip_end=500
    r=sc.render;r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=res;r.filepath=os.path.abspath(out);sc.view_settings.view_transform='AgX'
    try:sc.view_settings.look='AgX - Medium High Contrast'
    except Exception as ex:print(ex)
    if not render:return
    import time;t=time.time();bpy.ops.render.render(write_still=True);print(out,'render',round(time.time()-t,1),'s')
