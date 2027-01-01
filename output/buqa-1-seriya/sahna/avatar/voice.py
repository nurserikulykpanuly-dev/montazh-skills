from t import *;from asr import rec
import re,json,sys
U=['','бір','екі','үш','төрт','бес','алты','жеті','сегіз','тоғыз'];D=['','он','жиырма','отыз','қырық','елу','алпыс','жетпіс','сексен','тоқсан']
def nw(n):
    o=[]
    for v,w in((1000000,'миллион'),(1000,'мың')):
        if n>=v:k=n//v;o+=([] if k==1 and v==1000 else nw(k).split())+[w];n%=v
    if n>=100:o+=([U[n//100]] if n>=200 else [])+['жүз'];n%=100
    return' '.join(o+[x for x in(D[n//10],U[n%10]) if x])
def norm(s):
    s=s.lower();s=re.sub(r'(?<=\d)[  ](?=\d{3})','',s);s=re.sub(r'\d+',lambda m:' '+nw(int(m[0]))+' ',s);s=s.replace('₸',' теңге ').replace('кг',' келі ').replace('-','');return ' '.join(re.sub(r'[^\w ]',' ',s).split()).replace('бір мың ','мың ')
def ed(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1):q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
        p=q
    return p[-1]
def trim(w):
    e=np.array([np.sqrt((w[i:i+220]**2).mean()) for i in range(0,len(w)-220,220)]);k=np.where(e>.006)[0];return w[max(0,k[0]-2)*220:(k[-1]+6)*220]
T=json.load(open('tl_old.json'))['lines'];part=int(sys.argv[1]);out={}
LS={'A':1.13,'F':1.02}
import os;os.makedirs('w',exist_ok=True)
for L in T[part::2]:
    for i,s in enumerate(x.strip() for x in re.findall(r'[^.!?:]+[.!?:]+',L['text'])):
        sid=0 if L['who']=='A' else 1;best=[]
        for k in range(6):
            w=trim(tts(s,sid,ns=.62,nw=.65,ls=LS[L['who']]*(1+.03*(k%3-1)),seed=11+k*7));r=rec(np.concatenate([np.zeros(4000,np.float32),w,np.zeros(4000,np.float32)]),SR).text;a,b=norm(s).replace(' ',''),norm(r).replace(' ','');q=f0(w);best.append((ed(a,b)/len(a),-(q[2]-q[0])/q[1],k,w,r,q))
        best.sort(key=lambda z:z[:3]);c=best[0];sf.write(f"w/{L['n']:02d}_{i}.wav",c[3],SR);print(L['n'],i,L['who'],'cer %.2f'%c[0],[round(z[0],2) for z in best],round(len(c[3])/SR,2),c[5],'|',s,'|',c[4],flush=True)
