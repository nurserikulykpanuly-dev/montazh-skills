import json,re,subprocess as SP,numpy as np,soundfile as sf,os
T=json.load(open('tl_old.json'))['lines'];SR=48000;os.makedirs('p',exist_ok=True)
GAP={3:.45,4:.7,6:.7,7:.5,8:.3,9:1.2,10:1.15,11:1.0,12:1.3,13:.9,14:1.0,15:.35,16:1.1,17:1.5,18:.35,19:2.2}
IN={'.':.30,'!':.30,'?':.3,':':.28}
def rd(n,i,who):
    f=f'w/{n:02d}_{i}.wav';o=f'p/{n:02d}_{i}.wav'
    eq='highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=2,highshelf=f=7000:g=2,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120'
    ch='asetrate=21168,aresample=48000,' if who=='F' else 'aresample=48000,atempo=0.95,'
    SP.run(['ffmpeg','-y','-v','error','-i',f,'-af',ch+eq,'-ar','48000','-ac','1',o],check=True);w=sf.read(o)[0];e=np.sqrt((w[np.abs(w)>.01]**2).mean());return w*(.11/e)
t=0;tl=[];S=[]
for L in T:
    n,x,who=L['n'],L['text'],L['who'];a=t+.14;p=a;ct=[None]*(len(x)+1);env=[]
    for i,m in enumerate(re.finditer(r'[^.!?:]+[.!?:]+',x)):
        s=m[0];w=rd(n,i,who)
        if i:p+=IN[x[m.start()-1]]
        S.append((p,w));h=480;E=np.array([np.sqrt((w[j:j+h]**2).mean()) for j in range(0,len(w)-h,h)]);v=(E>.018).astype(float)
        # clauses separated by commas are matched to the real pauses
        for q in range(len(v)):pass
        cum=np.concatenate([[0],np.cumsum(v)]);tot=cum[-1];W=[0 if not c.isalpha() else 1.6 if c in 'аәеоөұүуыіиюяэёАӘЕОӨҰҮУЫІИЮЯЭЁ' else 1 for c in s];k=np.concatenate([[0],np.cumsum(W)])/sum(W)*tot
        for j in range(len(s)+1):
            idx=int(np.searchsorted(cum,k[j],side='right' if j<len(s) else 'left'));idx=min(idx,len(cum)-1)
            if j<len(s) and ct[m.start()+j] is None or j==len(s):ct[m.start()+j]=round(p+max(0,idx-1)*h/48000,3) if j<len(s) else None
        env+=[[round(p,3),[round(float(y),2) for y in np.clip(np.convolve(E,np.ones(5)/5,'same')/.13,0,1)[::2]]]];p+=len(w)/48000
    ct[-1]=round(p,3)
    d=round((p-t+GAP.get(n,.30))*25)/25;tl.append(dict(n=n,who=who,text=x,a=round(a,3),b=round(p,3),t0=round(t,3),t1=round(t+d,3),ct=ct,env=env));t+=d
at=lambda n,w:tl[n-1]['ct'][tl[n-1]['text'].lower().index(w)]
C2={3:at(3,'салмағы')-.1,4:at(4,'алты айда')-.1,6:at(6,'алты айда')-.1,10:at(10,'төрт жүз')-.1}
for L in tl:L['cuts']=[dict(t=L['t0'])]+([dict(t=round(C2[L['n']],3))] if L['n'] in C2 else [])
json.dump(dict(total=round(t,3),lines=tl),open('tl.json','w'),ensure_ascii=False);M=np.zeros(int(t*SR)+SR)
for p,w in S:i=int(p*SR);M[i:i+len(w)]+=w
sf.write('mix0.wav',M[:int(round(t*SR))],SR);print('total',t,[(l['n'],l['t0']) for l in tl])
SP.run(['ffmpeg','-y','-v','error','-i','mix0.wav','-af','aecho=0.9:0.5:23|41:0.10|0.06,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000','-ac','2','mix.wav'],check=True)
