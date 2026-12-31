const Q=new URLSearchParams(location.search),SHOT=Q.get('shot')||'1',PASS=+(Q.get('p')||24),W=1080,H=1920,RS=+(Q.get('rs')||1);
const V=(x,y,z)=>new THREE.Vector3(x,y,z),C=c=>new THREE.Color(c);
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W*RS,H*RS,false);document.body.prepend(R.domElement);
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.autoClear=true;
const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(30,W/H,.1,300);
let sd=7;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
// ---- materials: standard + procedural 3D noise bump (cloth, wool, snow)
const NOISE=`float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
function M(o={},b=0,f=[40,40,40],tint=0){const rim=o.rim||0;delete o.rim;const m=new THREE.MeshStandardMaterial(Object.assign({roughness:.8},o));
 m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 oP;').replace('#include <begin_vertex>','#include <begin_vertex>\noP=position;');
 s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 oP;\n'+NOISE+`\nfloat bf(vec3 p){vec3 q=p*vec3(${f.map(v=>v.toFixed(2)).join(',')});return n3(q)*.6+n3(q*2.3+7.)*.4;}`)
 .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 {float h=bf(oP);vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);float hx=dFdx(h),hy=dFdy(h);vec3 r1=cross(dy,normal),r2=cross(normal,dx);float dt=dot(dx,r1);vec3 g=sign(dt)*(hx*r1+hy*r2);normal=normalize(max(abs(dt),1e-9)*normal-${b.toFixed(4)}*g);}`)
 .replace('#include <color_fragment>',`#include <color_fragment>\ndiffuseColor.rgb*=1.+${tint.toFixed(3)}*(bf(oP)*2.-1.);`)
 .replace('#include <opaque_fragment>',`{float fr=pow(1.-max(dot(normal,normalize(vViewPosition)),0.),3.);outgoingLight+=diffuseColor.rgb*fr*${rim.toFixed(2)};}\n#include <opaque_fragment>`);};
 m.customProgramCacheKey=()=>[b,f,tint,rim].join();return m}
function add(g,m,x=0,y=0,z=0,p=S){const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o}
const G=(x=0,y=0,z=0,p=S)=>{const g=new THREE.Group();g.position.set(x,y,z);p.add(g);return g};
// ---- sculpting: soft-blended shapes -> one smooth skin (surface nets)
const E=(c,r,col,rot=[0,0,0])=>{const q=new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot)).invert(),R3=V(...c),v=V(0,0,0),mr=Math.max(...r);
 return{col:C(col),bb:[c.map(a=>a-mr),c.map(a=>a+mr)],d:(x,y,z)=>{v.set(x-R3.x,y-R3.y,z-R3.z).applyQuaternion(q);const a=Math.hypot(v.x/r[0],v.y/r[1],v.z/r[2]),b=Math.hypot(v.x/r[0]**2,v.y/r[1]**2,v.z/r[2]**2);return b<1e-6?-Math.min(...r):a*(a-1)/b}}};
const K=(a,b,ra,rb,col)=>{const ba=b.map((v,i)=>v-a[i]),l=ba[0]**2+ba[1]**2+ba[2]**2;return{col:C(col),bb:[a.map((v,i)=>Math.min(v-ra,b[i]-rb)),a.map((v,i)=>Math.max(v+ra,b[i]+rb))],d:(x,y,z)=>{const p=[x-a[0],y-a[1],z-a[2]],h=Math.min(1,Math.max(0,(p[0]*ba[0]+p[1]*ba[1]+p[2]*ba[2])/l));return Math.hypot(p[0]-ba[0]*h,p[1]-ba[1]*h,p[2]-ba[2]*h)-(ra+(rb-ra)*h)}}};
function vn(x,y,z){const h=(a,b,c)=>{let n=Math.sin(a*127.1+b*311.7+c*74.7)*43758.5453;return n-Math.floor(n)},i=Math.floor(x),j=Math.floor(y),k=Math.floor(z),s=t=>t*t*(3-2*t),u=s(x-i),v=s(y-j),w=s(z-k),l=(a,b,t)=>a+(b-a)*t;
 return l(l(l(h(i,j,k),h(i+1,j,k),u),l(h(i,j+1,k),h(i+1,j+1,k),u),v),l(l(h(i,j,k+1),h(i+1,j,k+1),u),l(h(i,j+1,k+1),h(i+1,j+1,k+1),u),v),w)}
function sculpt(P,{k=.05,n=70,paint=[],fur=0,ff=20}={}){
 const lo=[0,1,2].map(i=>Math.min(...P.map(p=>p.bb[0][i]))-.04),hi=[0,1,2].map(i=>Math.max(...P.map(p=>p.bb[1][i]))+.04),st=Math.max(...hi.map((v,i)=>v-lo[i]))/n,N=hi.map((v,i)=>Math.ceil((v-lo[i])/st)+1);
 const sm=(x,y,z)=>{let s=0;let m=1e9;const ds=P.map(p=>{const d=p.d(x,y,z);m=Math.min(m,d);return d});for(const d of ds)s+=Math.exp(-(d-m)*4/k);let r=m-Math.log(s)*k/4;if(fur&&Math.abs(r)<.12)r-=fur*(vn(x*ff,y*ff,z*ff)-.4);return r};
 const F=new Float32Array(N[0]*N[1]*N[2]),id=(i,j,l)=>i+N[0]*(j+N[1]*l);
 for(let l=0;l<N[2];l++)for(let j=0;j<N[1];j++)for(let i=0;i<N[0];i++)F[id(i,j,l)]=sm(lo[0]+i*st,lo[1]+j*st,lo[2]+l*st);
 const vi=new Int32Array(F.length).fill(-1),pos=[],col=[],idx=[];const cc=C('#000');
 const ed=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
 for(let l=0;l<N[2]-1;l++)for(let j=0;j<N[1]-1;j++)for(let i=0;i<N[0]-1;i++){const c=[];for(let q=0;q<8;q++)c.push(F[id(i+(q&1),j+(q>>1&1),l+(q>>2&1))]);const s=c.map(v=>v<0);if(s.every(v=>v)||!s.some(v=>v))continue;
  let a=[0,0,0],m=0;for(const[e,f]of ed)if(s[e]!==s[f]){const t=c[e]/(c[e]-c[f]);for(let q=0;q<3;q++)a[q]+=(e>>q&1)+((f>>q&1)-(e>>q&1))*t;m++}
  const p=[lo[0]+(i+a[0]/m)*st,lo[1]+(j+a[1]/m)*st,lo[2]+(l+a[2]/m)*st];vi[id(i,j,l)]=pos.length/3;pos.push(...p);
  let w=0;cc.setRGB(0,0,0);const ds=P.map(q=>q.d(...p)),mn=Math.min(...ds);P.forEach((q,z)=>{const g=Math.exp(-(ds[z]-mn)*140);w+=g;cc.r+=q.col.r*g;cc.g+=q.col.g*g;cc.b+=q.col.b*g});cc.multiplyScalar(1/w);
  for(const q of paint){const t=Math.min(1,Math.max(0,.5-q.d(...p)/.03));cc.lerp(q.col,t)}col.push(cc.r,cc.g,cc.b)}
 for(let l=1;l<N[2]-1;l++)for(let j=1;j<N[1]-1;j++)for(let i=1;i<N[0]-1;i++){const a=F[id(i,j,l)]<0;
  const q=(b,A,B,Cc,D)=>{if(a===b)return;a?idx.push(A,B,Cc,A,Cc,D):idx.push(A,Cc,B,A,D,Cc)};
  q(F[id(i+1,j,l)]<0,vi[id(i,j-1,l-1)],vi[id(i,j,l-1)],vi[id(i,j,l)],vi[id(i,j-1,l)]);
  q(F[id(i,j+1,l)]<0,vi[id(i-1,j,l-1)],vi[id(i-1,j,l)],vi[id(i,j,l)],vi[id(i,j,l-1)]);
  q(F[id(i,j,l+1)]<0,vi[id(i-1,j-1,l)],vi[id(i,j-1,l)],vi[id(i,j,l)],vi[id(i-1,j,l)])}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.setIndex(idx);
 const nn=[],e=.004+st*.35;for(let i=0;i<pos.length;i+=3){const[x,y,z]=[pos[i],pos[i+1],pos[i+2]],v=V(sm(x+e,y,z)-sm(x-e,y,z),sm(x,y+e,z)-sm(x,y-e,z),sm(x,y,z+e)-sm(x,y,z-e)).normalize();nn.push(v.x,v.y,v.z)}
 g.setAttribute('normal',new THREE.Float32BufferAttribute(nn,3));return g}
const vc=(o,b,f,t)=>M(Object.assign({vertexColors:true},o),b,f,t);
const mir=f=>[f(1),f(-1)].flat();
const eyeW=M({color:'#fdf8f0',roughness:.15}),eyeB=M({color:'#150d0a',roughness:.05}),glint=new THREE.MeshBasicMaterial({color:'#fff'});
function eye(p,x,y,z,r,iris,yaw=0,look=[0,0]){const g=G(x,y,z,p);g.rotation.y=yaw;add(new THREE.SphereGeometry(r,32,24),eyeW,0,0,0,g);const q=G(0,0,0,g);q.rotation.set(-look[1],look[0],0);
 const i=add(new THREE.SphereGeometry(r*.62,32,16),M({color:iris,roughness:.1}),0,0,r*.5,q);i.scale.z=.9;add(new THREE.SphereGeometry(r*.36,24,16),eyeB,0,0,r*.76,q).scale.z=.85;add(new THREE.SphereGeometry(r*.13,12,8),glint,r*.22,r*.26,r*1.02,q).castShadow=false;return g}

// ================= BULL (faces +x)
function bull({graze=0,s=1}={}){const b=G();b.name='bull';const c='#8a4c2b',d='#5d3019',L='#b07a4e',cr='#efdcc4';
 const leg=(x,z,h)=>[K([x,.72,z*.95],[x+(h?-.05:.0),.42,z],.17,.095,c),K([x+(h?-.05:0),.42,z],[x+.01,.12,z],.092,.08,d),E([x+.02,.13,z],[.1,.07,.09],d)];
 add(sculpt([E([.5,1.06,0],[.46,.5,.4],c),E([0,1.0,0],[.66,.45,.43],c),E([-.6,1.08,0],[.46,.44,.4],c),E([-.86,1.16,0],[.2,.24,.27],c),K([.55,1.24,0],[1.0,1.42,0],.36,.25,c),E([.78,.8,0],[.24,.3,.18],L),E([0,.68,0],[.5,.16,.28],L),E([.35,1.42,0],[.4,.16,.2],c),
  ...leg(.55,.22,0),...leg(.55,-.22,0),...leg(-.68,.23,1),...leg(-.68,-.23,1)],{k:.17,n:120}),vc({roughness:.75,rim:.35},.006,[60,18,60],.13),0,0,0,b);
 for(const[x,z]of[[.57,.22],[.57,-.22],[-.66,.23],[-.66,-.23]]){const h=add(new THREE.CylinderGeometry(.085,.105,.11,24),M({color:'#2b201c',roughness:.4}),x,.055,z,b)}
 add(sculpt([K([-1.02,1.3,0],[-1.12,1.05,.02],.045,.035,c),K([-1.12,1.05,.02],[-1.1,.62,.04],.035,.03,c),E([-1.1,.5,.04],[.07,.16,.07],'#4a2415')],{k:.04,n:60,fur:.02,ff:40}),vc({roughness:.9},.005,[80,20,80],.2),0,0,0,b);
 const h=G(1.12,1.5,0,b);if(Q.get('real'))h.scale.set(1.16,1,.86);h.rotation.z=-graze;h.rotation.y=-.45;
 add(sculpt([E([.02,.02,0],[.24,.24,.2],c),K([.05,-.02,0],[.34,-.18,0],.18,.135,c),E([.4,-.2,0],[.13,.12,.16],cr),E([.36,-.29,0],[.11,.06,.11],cr),K([-.12,-.04,0],[.05,-.02,0],.22,.2,c),...mir(s=>[E([.1,.09,s*.15],[.09,.05,.05],c),E([-.08,.06,s*.31],[.055,.085,.17],c,[s*.35,0,0])]),E([-.02,.25,0],[.13,.08,.12],d)],
  {k:.05,n:100,paint:[E([.2,.05,0],[.2,.26,.055],cr,[0,0,-.55]),...mir(s=>[E([.0,.05,s*.33],[.06,.05,.12],'#dc9c80',[s*.35,0,0]),E([.5,-.15,s*.075],[.035,.025,.022],'#3a1c18')]),E([.5,-.28,0],[.05,.012,.1],'#7a4538')]}),vc({roughness:.7,rim:.35},.005,[60,60,60],.1),0,0,0,h);
 for(const s of[1,-1]){const ew=Q.get('real');if(ew){const e=add(new THREE.SphereGeometry(.043,32,24),M({color:'#120804',roughness:.06}),.165,.045,s*.142,h);
   add(sculpt([K([.115,.075,s*.155],[.17,.095,s*.165],.016,.018,d),K([.17,.095,s*.165],[.225,.05,s*.145],.018,.013,d),K([.12,.02,s*.165],[.18,.0,s*.165],.012,.013,d),K([.18,.0,s*.165],[.225,.03,s*.145],.013,.011,d)],{k:.02,n:50}),vc({roughness:.7}),0,0,0,h)}else{eye(h,.15,.05,s*.142,.062,'#4b2a15',Math.PI/2-s*.75);
  const lid=add(new THREE.SphereGeometry(.068,32,16,0,7,0,1.2),M({color:d}),.15,.052,s*.143,h);lid.rotation.set(s*.2,0,-.12)}
  add(sculpt([K([-.05,.19,s*.14],[-.03,.25,s*.25],.045,.036,'#e8d7b8'),K([-.03,.25,s*.25],[.03,.36,s*.27],.036,.014,'#5a4632')],{k:.02,n:40}),vc({roughness:.35}),0,0,0,h)}
 const tag=add(new THREE.BoxGeometry(.012,.09,.075),M({color:'#ffc93a',roughness:.4}),-.02,-.02,.39,h);tag.rotation.y=.3;b.scale.setScalar(s);return b}

// ================= PEOPLE (face +z)
function face(h,{skin,cheek,iris,brow,old}){
 add(sculpt([E([0,.02,0],[.2,.225,.195],skin),E([0,-.12,.035],[old?.165:.135,.115,.14],skin),...mir(s=>[E([s*.095,-.065,.115],[.075,.065,.065],cheek),E([s*.2,-.02,-.01],[.03,.055,.035],cheek)]),K([0,.0,.185],[0,-.055,.215],.022,old?.044:.03,cheek),...mir(s=>E([s*.027,-.062,.195],[old?.026:.018,.02,.022],cheek)),E([0,-.205,.09],[.055,.035,.05],skin),K([0,-.12,-.02],[0,-.34,-.02],.085,.09,skin)],
  {k:.035,n:96,paint:[...mir(s=>E([s*.115,-.07,.17],[.045,.035,.05],old?'#d8906c':'#efa892'))]}),vc({roughness:.55,rim:.25},.0008,[90,90,90],.03),0,0,0,h);
 for(const s of[1,-1]){eye(h,s*.074,.032,.146,old?.047:.054,iris,s*.12,[0,0]);
  const lid=add(new THREE.SphereGeometry(old?.0495:.0565,32,16,0,7,0,old?1.02:.86),M({color:cheek,roughness:.55}),s*.074,.033,.146,h);lid.rotation.set(old?.12:.05,0,0);if(!old){const la=add(new THREE.TorusGeometry(.0575,.0045,8,32,2.5),M({color:'#1a1110'}),s*.074,.0665,.149,h);la.scale.set(.8,.8,1);la.rotation.set(Math.PI/2+.1,0,.32)};
  add(sculpt([K([s*.035,.112,.188],[s*.08,.127,.176],old?.014:.0075,old?.013:.0075,brow),K([s*.08,.127,.176],[s*.12,.106,.148],old?.013:.008,.005,brow)],{k:.02,n:36,fur:old?.006:0,ff:90}),vc({roughness:.95}),0,0,0,h)}
}
function mouth(h,y,z,w,open){const g=G(0,y,z,h);const m=add(new THREE.SphereGeometry(1,32,20,0,Math.PI*2,Math.PI/2,Math.PI/2),M({color:'#6b1f22',roughness:.4}),0,.012,0,g);m.scale.set(w,open,.03);
 const te=add(new THREE.SphereGeometry(1,24,12),M({color:'#fffaf2',roughness:.3}),0,.006,.006,g);te.scale.set(w*.78,.009,.027);return g}
function farmer(){const f=G();f.name='human';const co='#3f5166',ve='#8d5a2e',sk='#d99a72';
 // legs, boots
 add(sculpt(mir(s=>[K([s*.12,.86,0],[s*.14,.4,.01],.15,.12,'#3b3a40'),K([s*.14,.42,.01],[s*.145,.12,0],.12,.105,'#4a3020'),E([s*.15,.075,.08],[.1,.075,.18],'#4a3020')]),{k:.05,n:90}),vc({roughness:.8,rim:.2},.003,[60,60,60],.12),0,0,0,f);
 // sleeves + vest
 add(sculpt([K([.27,1.36,0],[.42,1.1,.04],.115,.095,co),K([.42,1.1,.04],[.3,1.04,.29],.092,.075,co),K([-.27,1.36,0],[-.46,1.17,.05],.115,.092,co),K([-.46,1.17,.05],[-.52,1.4,.22],.09,.07,co),E([0,1.2,0],[.27,.33,.2],co)],{k:.05,n:90}),vc({roughness:.9,rim:.3},.004,[120,120,120],.08),0,0,0,f);
 const q=[];for(let i=0;i<5;i++)q.push(E([0,.86+i*.125,.0],[[.315,.32,.31,.3,.275][i],[.1,.1,.1,.1,.09][i],[.255,.265,.25,.23,.2][i]],ve));q.push(E([0,1.1,0],[.312,.4,.252],ve));
 add(sculpt(q,{k:.035,n:90}),vc({roughness:.65,rim:.3},.004,[40,40,40],.07),0,0,0,f);
 add(sculpt([...mir(s=>K([s*.1,1.47,.1],[s*.16,1.44,-.1],.062,.07,'#e9d9bd')),K([-.14,1.45,-.13],[.14,1.45,-.13],.075,.075,'#e9d9bd')],{k:.05,n:60,fur:.035,ff:38}),vc({roughness:1,rim:.4},.012,[90,90,90],.12),0,0,0,f);
 add(new THREE.BoxGeometry(.012,.56,.01),M({color:'#d9b25c',metalness:.7,roughness:.3}),0,1.12,.262,f).rotation.x=-.09;
 // hands
 add(sculpt([E([.24,1.03,.35],[.06,.05,.065],sk),K([.22,1.05,.37],[.19,1.08,.39],.022,.018,sk)],{k:.03,n:40}),vc({roughness:.6}),0,0,0,f);
 add(sculpt([E([-.54,1.49,.27],[.058,.065,.035],sk,[-.3,0,.2]),...[0,1,2,3].map(i=>K([-.585+i*.028,1.53,.275],[-.6+i*.036,1.605+(i==1||i==2?.012:0),.285],.017,.014,sk)),K([-.5,1.47,.28],[-.455,1.52,.3],.02,.016,sk)],{k:.014,n:64}),vc({roughness:.6}),0,0,0,f);
 const h=G(0,1.77,.02,f);face(h,{skin:sk,cheek:'#dc9a76',iris:'#5a3118',brow:'#2c2522',old:1});
 mouth(h,-.128,.178,.05,.045);
 add(sculpt(mir(s=>[K([s*.008,-.098,.214],[s*.06,-.108,.196],.02,.018,'#332a27'),K([s*.06,-.108,.196],[s*.108,-.142,.155],.018,.007,'#332a27')]),{k:.02,n:64,fur:.01,ff:80}),vc({roughness:.95},.004,[160,60,160],.3),0,0,0,h);
 // fur hat with ear flaps
 const fu='#8a7f76',cl='#4a2f20';
 add(sculpt([E([0,.02,-.05],[.207,.2,.185],'#4d4744')],{n:50}),vc({roughness:1},.004,[90,40,90],.2),0,0,0,h).scale.set(1,1,1);
 add(sculpt([K([-.1,.225,.165],[.1,.225,.165],.075,.075,fu),K([-.1,.19,.17],[.1,.19,.17],.055,.055,fu),...mir(s=>[K([s*.2,.19,.05],[s*.2,.18,-.1],.06,.06,fu),K([s*.12,.21,.15],[s*.2,.19,.05],.065,.06,fu)]),K([-.15,.16,-.18],[.15,.16,-.18],.07,.07,fu)],{k:.05,n:110,fur:.017,ff:60}),vc({roughness:1,rim:.8},.005,[170,70,170],.3),0,0,0,h);
 add(sculpt([E([0,.26,-.02],[.2,.125,.19],cl)],{k:.06,n:50}),vc({roughness:.6,rim:.3},.004,[60,60,60],.1),0,0,0,h);
 return{g:f,h}}
function advisor(){const f=G();f.name='human';const ja='#1f6b4a',sk='#f0bd98',hr='#2e1c15';
 add(sculpt(mir(s=>[K([s*.09,.86,0],[s*.1,.42,.01],.12,.085,'#33425c'),K([s*.1,.44,.01],[s*.1,.12,0],.09,.075,'#a9713f'),E([s*.105,.06,.06],[.07,.06,.14],'#a9713f')]),{k:.05,n:90}),vc({roughness:.8,rim:.2},.003,[90,90,90],.1),0,0,0,f);
 const q=[];for(let i=0;i<5;i++)q.push(E([0,.82+i*.115,0],[[.255,.235,.215,.225,.21][i],.09,[.205,.19,.18,.18,.155][i]],ja));
 add(sculpt([...q,K([.21,1.28,0],[.33,1.03,.05],.09,.075,ja),K([.33,1.03,.05],[.13,1.06,.25],.073,.06,ja),K([-.21,1.28,0],[-.33,1.03,.05],.09,.075,ja),K([-.33,1.03,.05],[-.16,1.03,.26],.073,.06,ja)],{k:.035,n:110}),vc({roughness:.55,rim:.35},.003,[50,50,50],.05),0,0,0,f);
 add(sculpt([K([-.1,1.4,.06],[.1,1.4,.06],.05,.05,'#f3e4c6'),K([-.11,1.41,-.06],[.11,1.41,-.06],.055,.055,'#f3e4c6'),E([0,1.39,0],[.15,.055,.13],'#f3e4c6'),K([.05,1.38,.12],[.07,1.18,.17],.042,.045,'#f3e4c6')],{k:.04,n:70}),vc({roughness:1,rim:.3},.012,[150,60,150],.08),0,0,0,f);
 add(sculpt([E([.1,1.06,.29],[.045,.04,.05],sk),E([-.13,1.03,.3],[.045,.04,.05],sk),K([-.1,1.05,.31],[-.05,1.07,.33],.017,.014,sk)],{k:.02,n:60}),vc({roughness:.55}),0,0,0,f);
 const t=G(-.01,1.11,.34,f);t.rotation.set(-.75,0,.03);add(new THREE.BoxGeometry(.3,.2,.014),M({color:'#22262b',roughness:.3}),0,0,0,t);add(new THREE.BoxGeometry(.27,.17,.002),new THREE.MeshBasicMaterial({color:'#bfe8d2'}),0,0,.009,t);
 const h=G(0,1.65,.01,f);face(h,{skin:sk,cheek:'#f2b796',iris:'#3a2012',brow:hr,old:0});mouth(h,-.125,.165,.04,.034);h.scale.setScalar(.96);
 add(sculpt([E([0,.085,-.05],[.226,.215,.2],hr),E([.06,.2,.085],[.15,.07,.1],hr,[.5,0,-.45]),E([-.1,.2,.075],[.11,.06,.1],hr,[.5,0,.6]),...mir(s=>[K([s*.185,.13,.07],[s*.205,-.04,.045],.036,.03,hr),K([s*.205,-.04,.045],[s*.175,-.2,.06],.03,.012,hr)]),K([0,.12,-.22],[.04,-.02,-.3],.08,.075,hr),K([.04,-.02,-.3],[.05,-.36,-.24],.075,.025,hr)],{k:.05,n:100}),vc({roughness:.45,rim:.35},.003,[120,14,120],.2),0,0,0,h);
 return{g:f,h}}

// ================= PROPS
const TX=(w,h,d)=>{const c=document.createElement('canvas');c.width=w;c.height=h;d(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
const swirl=TX(512,512,(g,w)=>{g.fillStyle='#c79a45';g.fillRect(0,0,w,w);for(let i=0;i<5200;i++){const r=Math.sqrt(rnd())*250,a=rnd()*6.28,l=8+rnd()*26;g.strokeStyle=['#e8c877','#a97a2e','#f1d890','#8b6224','#d5ab56'][i%5];g.globalAlpha=.65;g.lineWidth=1+rnd()*2;g.beginPath();g.arc(256,256,r,a,a+l/(r+8));g.stroke()}g.globalAlpha=.3;g.strokeStyle='#5d3d12';g.lineWidth=4;g.beginPath();for(let a=0;a<44;a+=.1)g.lineTo(256+Math.cos(a)*a*5.6,256+Math.sin(a)*a*5.6);g.stroke()});
const straw=TX(512,512,(g,w)=>{g.fillStyle='#c3963f';g.fillRect(0,0,w,w);for(let i=0;i<5000;i++){g.strokeStyle=['#ecd08a','#a4752b','#f4dd9b','#8f6626','#d5ab56'][i%5];g.globalAlpha=.6;g.lineWidth=1+rnd()*2;const x=rnd()*w,y=rnd()*w;g.beginPath();g.moveTo(x,y);g.lineTo(x+(rnd()-.5)*12,y+14+rnd()*30);g.stroke()}});
const sideM=M({map:straw,roughness:1},.02,[14,14,14],.12),endM=M({map:swirl,roughness:1},.012,[24,24,24],.08);
const bale=(x,y,z,ry=0,r=.55,snow=0)=>{const g=G(x,y,z);g.rotation.y=ry;const pts=[[0,-.5],[r*.9,-.5],[r*.97,-.47],[r,-.4],[r,.4],[r*.97,.47],[r*.9,.5],[0,.5]].map(p=>new THREE.Vector2(...p));const m=add(new THREE.LatheGeometry(pts,56),sideM,0,0,0,g);m.rotation.x=Math.PI/2;for(const s of[1,-1]){const e=add(new THREE.CircleGeometry(r*.93,48),endM,0,0,s*.503,g);if(s<0)e.rotation.y=Math.PI}
 for(let i=0;i<60;i++){const a=rnd()*6.28,k=add(new THREE.CylinderGeometry(.003,.003,.16),M({color:'#e3bf6d'}),Math.cos(a)*r,Math.sin(a)*r,(rnd()-.5),g);k.rotation.set(rnd()*3,rnd()*3,rnd()*3)}
 if(snow){add(sculpt([E([0,r*.98,0],[.3,.09,.5],'#f4f8ff')],{n:40,fur:.03,ff:8}),snowM,0,0,0,g)}return g};
const snowM=M({color:'#eef4ff',roughness:.75,rim:.15},.02,[9,9,9],.02);
const woodT=(c1,c2)=>TX(256,1024,(g,w,h)=>{g.fillStyle=c1;g.fillRect(0,0,w,h);for(let i=0;i<260;i++){g.strokeStyle=i%2?c2:'#ffffff';g.globalAlpha=i%2?.22:.05;g.lineWidth=1+rnd()*3;let x=rnd()*w;g.beginPath();g.moveTo(x,0);for(let y=0;y<=h;y+=60)g.lineTo(x+=(rnd()-.5)*6,y);g.stroke()}for(let i=0;i<4;i++){g.globalAlpha=.4;g.fillStyle=c2;g.beginPath();g.ellipse(rnd()*w,rnd()*h,9,20,0,0,7);g.fill()}});
const wd=['#8a5a38','#7d4f30','#96663f','#84553a'].map(c=>M({map:woodT(c,'#3c2212'),roughness:.85},.01,[30,4,30],.1));
const grey=['#8b7a66','#7b6b5a','#97866f'].map(c=>M({map:woodT(c,'#3a2d22'),roughness:.9},.01,[30,4,30],.12));
function barn(x,z,ry,snow){const g=G(x,0,z);g.rotation.y=ry;for(let i=0;i<22;i++){const px=-3.3+i*.3,o=Math.abs(px)<1.15,t=2.7+(3.3-Math.abs(px))*.62,b=o?2.35:0;add(new THREE.BoxGeometry(.285,t-b,.09),wd[i%4],px+.15,(t+b)/2,rnd()*.02,g)}
 add(new THREE.BoxGeometry(2.4,2.4,.05),M({color:'#1c120d'}),.0,1.2,-.35,g);const w=M({color:'#efe6d6',roughness:.7},.005,[20,20,20],.06);for(const s of[1,-1])add(new THREE.BoxGeometry(.14,2.45,.14),w,s*1.2,1.2,.06,g);add(new THREE.BoxGeometry(2.55,.16,.14),w,0,2.42,.06,g);
 for(const s of[1,-1]){const L=4.35,r=add(new THREE.BoxGeometry(L,.12,5),M({color:'#5b3a34',roughness:.8},.01,[8,30,30],.15),s*1.85,3.72,-2.1,g);r.rotation.z=-s*.555;if(snow){const q=add(new THREE.BoxGeometry(L,.2,5.1),snowM,s*1.8,3.86,-2.1,g);q.rotation.z=-s*.555}}
 for(let i=0;i<16;i++)for(const s of[1,-1])add(new THREE.BoxGeometry(.05,2.75,.29),wd[i%4],s*3.3,1.37,-.15-i*.3,g);
 const L=add(new THREE.SphereGeometry(.09,20,16),new THREE.MeshBasicMaterial({color:'#ffdc9a'}),0,2.75,.2,g);L.castShadow=false;return g}
function fence(x0,z0,x1,z1,snow){const n=Math.round(Math.hypot(x1-x0,z1-z0)/1.5),a=Math.atan2(z1-z0,x1-x0);for(let i=0;i<=n;i++){const x=x0+(x1-x0)*i/n,z=z0+(z1-z0)*i/n;const p=add(new THREE.CylinderGeometry(.065,.075,1.25,12),grey[i%3],x,.6,z);p.rotation.z=(rnd()-.5)*.05;if(snow)add(new THREE.SphereGeometry(.085,16,10),snowM,x,1.24,z).scale.y=.6;if(i<n)for(const y of[.45,.95]){const l=Math.hypot(x1-x0,z1-z0)/n+.1,m=add(new THREE.CylinderGeometry(.04,.045,l,10),grey[(i+1)%3],x+(x1-x0)/n/2,y+(rnd()-.5)*.04,z+(z1-z0)/n/2);m.rotation.set(0,-a,Math.PI/2,'YXZ')}}}
function sack(x,y,z,ry,label){const g=G(x,y,z);g.rotation.y=ry;add(sculpt([E([0,.26,0],[.22,.25,.155],'#cfae78'),E([0,.12,0],[.24,.12,.17],'#cfae78'),K([0,.48,0],[0,.55,0],.075,.05,'#c4a26c'),E([0,.62,0],[.1,.05,.06],'#cfae78')],{k:.06,n:64}),vc({roughness:1},.006,[130,130,130],.12),0,0,0,g);add(new THREE.TorusGeometry(.055,.013,8,24),M({color:'#7a3b20'}),0,.55,0,g).rotation.x=Math.PI/2;
 const t=TX(256,128,(c,w,h)=>{c.fillStyle='#4a321c';c.font='800 62px Inter';c.textAlign='center';c.fillText(label,w/2,84)});const m=add(new THREE.PlaneGeometry(.27,.135),M({map:t,transparent:true}),0,.27,.163,g);m.rotation.x=-.06;m.castShadow=false;return g}
function scale(x,z,kg){const g=G(x,0,z);const st=M({color:'#6d757c',metalness:.6,roughness:.45},.003,[20,20,20],.1),dk=M({color:'#2e3338',metalness:.5,roughness:.5});add(new THREE.BoxGeometry(2.6,.09,1.15),st,0,.1,0,g);for(const s of[1,-1])add(new THREE.BoxGeometry(2.66,.06,.06),M({color:'#e2a32b',roughness:.5}),0,.125,s*.58,g);for(let i=0;i<9;i++)add(new THREE.BoxGeometry(.03,.012,1.05),dk,-1.15+i*.29,.15,0,g);
 const px=-.5;add(new THREE.CylinderGeometry(.05,.06,2.2,20),dk,px,1.2,-.66,g);const d=G(px,2.62,-.62,g);d.scale.setScalar(1.12);d.rotation.y=.05;const c=add(new THREE.CylinderGeometry(.36,.36,.12,56),M({color:'#c8452e',roughness:.35,metalness:.2}),0,0,0,d);c.rotation.x=Math.PI/2;
 const T=TX(512,512,(q,w)=>{q.fillStyle='#fff8ea';q.beginPath();q.arc(256,256,252,0,7);q.fill();q.translate(256,256);for(let i=0;i<=50;i++){const a=-2.3+i*4.6/50;q.save();q.rotate(a);q.fillStyle='#2a211c';q.fillRect(-2-(i%10?0:3),-232,(i%10?4:10),i%10?20:38);q.restore();if(i%10==0){q.font='700 40px Inter';q.textAlign='center';q.fillText(i*10,Math.sin(a)*165,-Math.cos(a)*165+14)}}q.font='800 74px Inter';q.fillStyle='#b5301c';q.textAlign='center';q.fillText(kg,0,130);q.font='700 38px Inter';q.fillStyle='#2a211c';q.fillText('кг',0,172);q.save();q.rotate(-2.3+kg/500*4.6);q.beginPath();q.moveTo(-9,20);q.lineTo(0,-180);q.lineTo(9,20);q.fillStyle='#c8321e';q.fill();q.restore();q.beginPath();q.arc(0,0,18,0,7);q.fill()});
 const f=add(new THREE.CircleGeometry(.33,56),M({map:T,roughness:.5}),0,0,.063,d);f.castShadow=false;return g}
function trough(x,z,ry){const g=G(x,0,z);g.rotation.y=ry;add(new THREE.BoxGeometry(1.5,.06,.55),wd[1],0,.2,0,g);for(const s of[1,-1]){const p=add(new THREE.BoxGeometry(1.6,.34,.05),wd[s>0?0:2],0,.34,s*.3,g);p.rotation.x=s*.22;add(new THREE.BoxGeometry(.05,.34,.6),wd[3],s*.76,.34,0,g);for(const t of[1,-1])add(new THREE.BoxGeometry(.09,.25,.09),wd[2],s*.62,.1,t*.2,g)}
 const hay=M({color:'#d8b45e',roughness:1});const im=new THREE.InstancedMesh(new THREE.CylinderGeometry(.005,.004,.3,4),hay,900),o=new THREE.Object3D(),cc=C('#000');for(let i=0;i<900;i++){const u=(rnd()-.5)*1.4,v=(rnd()-.5)*.5;o.position.set(u,.3+(.16-Math.abs(v)*.4)*(1+.3*Math.sin(u*5))+rnd()*.05,v);o.rotation.set(rnd()*3,rnd()*3,1.57+(rnd()-.5));o.updateMatrix();im.setMatrixAt(i,o.matrix);im.setColorAt(i,cc.set(['#e4c274','#c79d4a','#a8b058','#f0d58c'][i%4]))}im.castShadow=im.receiveShadow=true;g.add(im)}

// ================= WORLD
function world(winter){const top=winter?'#7fb2e6':'#5f9fdc',hor=winter?'#fbe3cf':'#ffdca6';
 const sun=V(-.62,.36,-.45).normalize();
 const sky=new THREE.Mesh(new THREE.SphereGeometry(200,48,32),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:{a:{value:C(top)},b:{value:C(hor)},s:{value:sun}},vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:NOISE+`varying vec3 d;uniform vec3 a,b,s;void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 c=mix(b,a,smoothstep(0.,.3,y));float g=max(dot(v,normalize(s)),0.);c+=vec3(1.,.72,.4)*(pow(g,7.)*.35);
 vec2 p=v.xz/(v.y+.22);float n=0.,w=.5;vec3 q=vec3(p*1.5,2.);for(int i=0;i<5;i++){n+=w*n3(q);q=q*2.05+3.;w*=.5;}float m=smoothstep(.5,.74,n)*smoothstep(.03,.2,v.y);c=mix(c,vec3(1.18,1.13,1.08),m*.85);gl_FragColor=vec4(c,1.);}`}));S.add(sky);
 S.fog=new THREE.Fog(hor,14,120);
 // rolling ground
 const g=new THREE.PlaneGeometry(160,160,320,320);g.rotateX(-Math.PI/2);const p=g.attributes.position,cl=[],SP=Q.get('dry')==='sp',c1=C(winter?'#eaf1fc':SP?'#7f9a45':'#b98f45'),c2=C(winter?'#d6e3f6':SP?'#62803a':'#94763a'),c3=C(winter?'#cbb89a':'#8a5f38'),t=C('#000');
 for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),r=Math.hypot(x,z-1),f=Math.min(1,Math.max(0,(r-4.5)/12));p.setY(i,(vn(x*.13,0,z*.13)-.45)*2.4*f+(vn(x*.9,3,z*.9)-.5)*.1*Math.min(1,Math.max(0,(r-1.5)/3))-.01);t.copy(c1).lerp(c2,vn(x*.6,1,z*.6));const m=Math.max(0,1-r/3.6)*vn(x*2,5,z*2)*1.5;t.lerp(c3,Math.min(.75,m*(winter?.6:1)));cl.push(t.r,t.g,t.b)}
 g.setAttribute('color',new THREE.Float32BufferAttribute(cl,3));g.computeVertexNormals();add(g,vc({roughness:winter?.8:1,rim:0},winter?.03:.05,winter?[7,7,7]:[12,12,12],winter?.03:.25)).castShadow=false;
 // grass / stubble
 const N=winter?1500:16000,bl=new THREE.ConeGeometry(.012,1,4);bl.translate(0,.5,0);const im=new THREE.InstancedMesh(bl,M({color:'#fff',roughness:1}),N),o=new THREE.Object3D(),gc=Q.get('dry')==='sp'?['#7fa03e','#5f8a34','#a3b656','#6c9440','#8fae4a']:['#d9b25a','#b98a3a','#e9cd82','#9a8d45','#c8983f'];let n=0;while(n<N){const x=(rnd()-.5)*26,z=(rnd()-.62)*26+3,r=Math.hypot(x,z-.5);if(r<2.3&&rnd()<.96)continue;if(r<3.6&&rnd()<.55)continue;const y=(vn(x*.13,0,z*.13)-.45)*2.4*Math.min(1,Math.max(0,(Math.hypot(x,z-1)-4.5)/12));o.position.set(x,y-.05,z);o.rotation.set((rnd()-.5)*.6,rnd()*6,(rnd()-.5)*.6);const h=.12+rnd()*.26;o.scale.set(1,h,1);o.updateMatrix();im.setMatrixAt(n,o.matrix);im.setColorAt(n,t.set(gc[n%5]).multiplyScalar(.75+rnd()*.35));n++}im.castShadow=im.receiveShadow=true;S.add(im);
 // mountains
 for(const[z,h,c,s,fr]of[[-95,24,winter?'#a9bfdc':'#8ba3c6',3,.05],[-68,12,winter?'#c3d3ea':'#a98f74',9,.07]]){const m=new THREE.PlaneGeometry(260,40,200,26);const q=m.attributes.position,co=[];for(let i=0;i<q.count;i++){const x=q.getX(i),u=(q.getY(i)+20)/40,r=(vn(x*fr,s,0)*.65+vn(x*fr*2.4,s,2)*.25+vn(x*fr*6,s,4)*.12);const y=u*h*r*1.35;q.setY(i,y-1);q.setZ(i,(1-u)*18+vn(x*.3,y*.4,s)*4);t.set(c);const sn=Math.min(1,Math.max(0,(y-h*(winter?.25:.52)+vn(x*.35,y*.3,1)*5-2.5)/3));if(s==3)t.lerp(C('#fff'),sn);co.push(t.r,t.g,t.b)}m.setAttribute('color',new THREE.Float32BufferAttribute(co,3));m.computeVertexNormals();const k=add(m,vc({roughness:1,fog:false},0,[1,1,1],0),0,0,z);k.castShadow=k.receiveShadow=false}
 return sun}
// ================= SHOTS
let sunDir,focus,lens=.035,UI='';const DRY=Q.get('dry'),winter=DRY?false:SHOT!=='1';sunDir=world(winter);
if(SHOT==='1'){
 scale(.0,0,+(Q.get('kg')||250));const b=bull({s:.92});b.position.set(.02,.14,0);b.rotation.y=-.1;
 const f=farmer();f.g.position.set(-.82,-.04,1.35);f.g.rotation.y=.3;f.h.rotation.set(-.02,.1,.05);
 const a=advisor();a.g.position.set(.6,-.04,1.55);a.g.rotation.y=-.32;a.h.rotation.set(.02,-.12,-.05);
 barn(2.3,-7.4,-.32,0);fence(-9,-3.4,-.6,-4.4,0);bale(-1.9,.55,-2.6,.5);bale(-3.0,.55,-2.3,.35);bale(-2.42,1.44,-2.45,.42);
 cam.fov=28;cam.position.set(.1,1.75,12.2);focus=V(0,1.5,1.0);cam.userData.l=V(.02,2.12,0);
}else if(SHOT==='2'){
 const b=bull({graze:.75,s:.95});b.position.set(-.62,0,.1);b.rotation.y=-.2;trough(.85,.55,-.12);
 barn(2.6,-7.8,-.32,1);fence(-9,-3.2,.2,-4.2,1);bale(-1.35,.55,-1.9,.45,.55,0);bale(-2.45,.55,-1.6,.3,.55,1);bale(-1.9,1.45,-1.75,.4,.55,1);
 sack(-1.18,0,1.35,.3,'АРПА');sack(-.72,0,1.6,.05,'АРПА');
 const a=advisor();a.g.position.set(1.2,-.04,-.35);a.g.rotation.y=-.4;a.h.rotation.set(.08,-.3,0);
 cam.fov=28;cam.position.set(.05,2.1,12);focus=V(0,1.1,.6);cam.userData.l=V(0,2.75,0);
}else{
 const f=farmer();f.g.position.set(-.46,-.04,0);f.g.rotation.y=.45;f.h.rotation.set(-.02,.2,.06);
 const a=advisor();a.g.position.set(.5,-.04,.12);a.g.rotation.y=-.5;a.h.rotation.set(0,-.1,-.06);
 const b=bull({s:Q.get('real')?.84:1});b.position.set(Q.get('real')?-1.35:-1.22,0,Q.get('real')?-1.9:-2.2);b.rotation.y=-.25;barn(2.6,-8,-.3,winter?1:0);fence(-9,-3.8,3,-4.4,winter?1:0);bale(-2.2,.55,-3.4,.4,.55,winter?1:0);
 cam.fov=22;cam.position.set(0,1.62,8.4);focus=V(0,1.7,.2);cam.userData.l=V(0,1.52,0);lens=.07;
}
const sunC=winter?'#ffdcb4':'#ffc98a',key=new THREE.DirectionalLight(sunC,winter?3.4:3.9),dome=new THREE.DirectionalLight('#fff',1),fill=new THREE.HemisphereLight(winter?'#cfe0ff':'#cfdcf5',winter?'#b9c4d8':'#a8804e',.55);
for(const[l,s]of[[key,3072],[dome,1536]]){l.castShadow=true;l.shadow.mapSize.set(s,s);Object.assign(l.shadow.camera,{left:-6.5,right:6.5,top:6.5,bottom:-6.5,near:1,far:50});l.shadow.bias=-.0006;l.shadow.normalBias=.018;l.target.position.set(0,1,-.5);S.add(l,l.target)}S.add(fill);
const kd=V(-.55,.62,.62).normalize();              // sunlight on faces, sky glow behind
const T=()=>new THREE.WebGLRenderTarget(W*RS,H*RS,{type:THREE.FloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter}),r1=T(),acc=T(),b1=T(),b2=T();r1.depthBuffer=true;
const oc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),fs=(u,f,o={})=>{const m=new THREE.ShaderMaterial(Object.assign({uniforms:u,vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;uniform sampler2D t,b;uniform vec2 d;uniform float k;'+f,depthTest:false,depthWrite:false},o));const s=new THREE.Scene();const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2),m);q.frustumCulled=false;s.add(q);s.m=m;return s};
const addS=fs({t:{value:r1.texture},k:{value:1/PASS}},'void main(){gl_FragColor=(texture2D(t,u).r>=0.?min(texture2D(t,u),vec4(3.)):vec4(.5))*k;}',{blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor});
const blur=fs({t:{value:null},d:{value:new THREE.Vector2()},k:{value:0}},'void main(){vec3 c=vec3(0.);float s=0.;for(int i=-14;i<=14;i++){float w=exp(-float(i*i)/70.);vec3 x=texture2D(t,u+d*float(i)).rgb;c+=w*mix(x,max(x-.85,0.),k);s+=w;}gl_FragColor=vec4(c/s,1.);}');
const fin=fs({t:{value:acc.texture},b:{value:b2.texture}},NOISE+`vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec3 c=texture2D(t,u).rgb+texture2D(b,u).rgb*.55;c=aces(c*.8);c=pow(c,vec3(1./2.2));float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.02);c*=1.-.28*pow(length((u-.5)*vec2(.8,1.)),2.2)*2.;c+=(h3(vec3(gl_FragCoord.xy,1.))-.5)*.012;gl_FragColor=vec4(c,1.);}`);
window.go=()=>{const hal=(i,b)=>{let f=1,r=0;while(i){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};
 R.setRenderTarget(acc);R.setClearColor(0,1);R.clear();const bp=cam.position.clone(),L=cam.userData.l;
 for(let i=0;i<PASS;i++){const a=hal(i+1,2),b=hal(i+1,3),c=hal(i+1,5),d=hal(i+1,7);
  cam.position.copy(bp);cam.lookAt(L);cam.updateMatrixWorld();const X=V(1,0,0).applyQuaternion(cam.quaternion),Y=V(0,1,0).applyQuaternion(cam.quaternion),Z=V(0,0,-1).applyQuaternion(cam.quaternion),fd=focus.clone().sub(bp).dot(Z),r=lens*Math.sqrt(a),th=b*6.283,ox=r*Math.cos(th),oy=r*Math.sin(th);
  cam.position.addScaledVector(X,ox).addScaledVector(Y,oy);const nh=Math.tan(cam.fov*Math.PI/360)*.1,nw=nh*W/H,sx=-ox*.1/fd,sy=-oy*.1/fd,jx=(c-.5)*2*nw/(W*RS)*1.3,jy=(d-.5)*2*nh/(H*RS)*1.3;
  cam.projectionMatrix.makePerspective(-nw+sx+jx,nw+sx+jx,nh+sy+jy,-nh+sy+jy,.1,300);cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();cam.updateMatrixWorld();
  key.position.copy(kd).add(V((c-.5)*.09,(a-.5)*.09,(b-.5)*.09)).multiplyScalar(18).add(key.target.position);
  const ph=d*6.283,y=Math.sqrt(1-a*.93),q=Math.sqrt(1-y*y),dd=V(q*Math.cos(ph),y,q*Math.sin(ph));dome.position.copy(dd).multiplyScalar(18).add(dome.target.position);
  const wa=Math.max(0,dd.dot(sunDir));dome.color.set(winter?'#c4d8ff':'#bcd2ff').lerp(C('#ffc890'),Math.pow(wa,1.5)*.8);dome.intensity=1.75;
  R.setRenderTarget(r1);R.setClearColor(0,1);R.clear();R.render(S,cam);R.setRenderTarget(acc);R.autoClear=false;R.render(addS,oc);R.autoClear=true}
 cam.position.copy(bp);const u=blur.m.uniforms;u.t.value=acc.texture;u.d.value.set(2/W,0);u.k.value=1;R.setRenderTarget(b1);R.render(blur,oc);u.t.value=b1.texture;u.d.value.set(0,2/H);u.k.value=0;R.setRenderTarget(b2);R.render(blur,oc);R.setRenderTarget(null);R.render(fin,oc);R.getContext().finish()};
if(!Q.get('ex'))document.fonts.load('700 20px Mont','Ә').then(()=>{go();document.title='ready'});else document.title='ready';

const U=document.getElementById('ui'),P='font-family:Mont;font-weight:700;';
if(!Q.get('nu')){
if(SHOT==='1')U.innerHTML=`<div style="position:absolute;top:170px;left:70px;right:70px;text-align:center;${P}">
<div style="display:inline-block;background:#143d2b;color:#f4d98f;font-size:34px;letter-spacing:.08em;padding:14px 34px;border-radius:40px">1-СЕРИЯ</div>
<div style="font-size:104px;line-height:1.04;margin-top:26px;color:#fff;text-shadow:0 5px 30px rgba(60,30,0,.6),0 2px 5px rgba(60,30,0,.55)">1 БҰҚАШЫҚ<br><span style="color:#ffd56b">6 АЙ</span></div>
<div style="display:inline-block;margin-top:26px;background:#fffaf0;color:#22301f;font-size:50px;padding:20px 42px;border-radius:26px;box-shadow:0 14px 40px rgba(50,25,0,.3)">Пайда ма, шығын ба?</div></div>
<div style="position:absolute;bottom:250px;left:80px;right:80px;text-align:center;${P}font-size:48px;line-height:1.25;text-wrap:balance;text-shadow:0 3px 14px #000a,0 0 4px #0009">Осы бұқашықтан қанша пайда табам?</div>`;
if(SHOT==='2'){const r=(i,n,d,v,o=1)=>`<div style="display:flex;align-items:center;gap:22px;padding:17px 0;border-top:2px solid #e6dcc6;opacity:${o}"><div style="width:62px;height:62px;border-radius:18px;background:${i[1]};display:flex;align-items:center;justify-content:center">${i[0]}</div><div style="flex:1"><div style="font-size:38px">${n}</div><div style="font:500 27px Inter;color:#6b7165;margin-top:4px">${d}</div></div><div style="font-size:42px;white-space:nowrap">${v} ₸</div></div>`;
const ic=(p,b)=>[`<svg width="42" height="42" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">${p}</svg>`,b];
U.innerHTML=`<div style="position:absolute;top:130px;left:54px;right:54px;background:#fffaf0;color:#1f2a20;border-radius:40px;padding:34px 42px 0;box-shadow:0 24px 70px rgba(20,40,80,.35);${P};overflow:hidden">
<div style="display:flex;justify-content:space-between;align-items:baseline;padding-bottom:20px"><div style="font-size:46px">6 айдың шығыны</div><div style="font:600 30px Inter;color:#6b7165">1 бас · 180 күн</div></div>`
+r(ic('<path d="M5 11c0-4 3-6 7-6s7 2 7 6-3 8-7 8-7-4-7-8zM5 9L2 6M19 9l3-3M9 15h6"/>','#8a4c2b'),'Бұқашық','250 кг тірі салмақ','450 000')
+r(ic('<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>','#c9982f'),'Шөп','күніне 6 кг → айына 180 кг → 6 орам','80 000')
+r(ic('<path d="M12 21V8M12 8c0-3 0-4 0-5M12 12c-3 0-4-2-4-4 3 0 4 2 4 4zM12 12c3 0 4-2 4-4-3 0-4 2-4 4zM12 17c-3 0-4-2-4-4 3 0 4 2 4 4zM12 17c3 0 4-2 4-4-3 0-4 2-4 4z"/>','#2f7d55'),'Арпа','күніне 4 кг → 6 айда шамамен 700 кг','65 000')
+`<div style="background:#143d2b;color:#fff;margin:14px -42px 0;padding:26px 42px;display:flex;justify-content:space-between;align-items:center"><div style="font-size:36px;color:#f4d98f">Қазірге дейін</div><div style="font-size:60px">595 000 ₸</div></div></div>
<div style="position:absolute;bottom:250px;left:80px;right:80px;text-align:center;${P}font-size:48px;line-height:1.25;text-wrap:balance;text-shadow:0 3px 14px #012a,0 0 5px #012b">Тек жемнің өзі күніне 805 теңге</div>`}
if(SHOT==='3')U.innerHTML=`<div style="position:absolute;bottom:250px;left:80px;right:80px;text-align:center;${P}font-size:48px;line-height:1.25;text-wrap:balance;text-shadow:0 3px 14px #000b,0 0 5px #000b">Ал күніне 600 грамм ғана қосса ше?</div>`;
}

window.dump=()=>{const out=[],b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let r='';for(let i=0;i<u.length;i+=32768)r+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(r)},tx=new Map();
S.updateMatrixWorld(true);S.traverse(o=>{if(!o.isMesh||o.material.isShaderMaterial)return;let g=o.geometry;const m=o.material,e={n:o.userData.n||(()=>{let p=o;while(p){if(p.name)return p.name;p=p.parent}return''})(),col:m.color.toArray(),rough:m.roughness??1,metal:m.metalness||0,basic:!!m.isMeshBasicMaterial,vc:!!m.vertexColors,mat:o.matrixWorld.elements.slice(),pos:b64(new Float32Array(g.attributes.position.array)),idx:g.index?b64(new Uint32Array(g.index.array)):null};
if(g.attributes.color)e.color=b64(new Float32Array(g.attributes.color.array));if(m.map){e.uv=b64(new Float32Array(g.attributes.uv.array));if(!tx.has(m.map.image))tx.set(m.map.image,m.map.image.toDataURL('image/png'));e.tex=[...tx.keys()].indexOf(m.map.image)}
if(o.isInstancedMesh){e.inst=b64(o.instanceMatrix.array);e.icol=b64(o.instanceColor.array)}out.push(e)});return{m:out,t:[...tx.values()]}};
