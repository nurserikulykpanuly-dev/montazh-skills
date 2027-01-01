import onnxruntime as O,numpy as np,soundfile as sf,json,subprocess as SP,unicodedata
d='/home/user/montazh-skills/work/vo/pi/vits-piper-kk_KZ-issai-high/kk_KZ-issai-high.onnx';C=json.load(open(d+'.json'));M=C['phoneme_id_map'];s=O.InferenceSession(d,providers=['CPUExecutionProvider']);SR=22050
def ph(t):
    r=SP.run(['espeak-ng','-v','kk','-q','--ipa=1','--sep=',t],capture_output=True,text=True).stdout;return ' '.join(r.split()).replace('_','').replace('\u200d','')
def tts(t,sid,ns=.5,nw=.6,ls=1.0,seed=0):
    # keep punctuation: phonemise clause by clause
    import re
    q=''.join((ph(a)+p+' ') for a,p in re.findall(r'([^,.!?:]+)([,.!?:]?)',t) if a.strip()).strip();q=unicodedata.normalize('NFD',q);ids=[1,0];miss=set()
    for c in q:
        if c in M:ids+=M[c]+[0]
        else:miss.add(c)
    ids+=[2]
    if miss:print('MISS',miss)
    O.set_seed(seed);a=s.run(None,{'input':np.array([ids],np.int64),'input_lengths':np.array([len(ids)],np.int64),'scales':np.array([ns,ls,nw],np.float32),'sid':np.array([sid],np.int64)})[0].squeeze();return a
def f0(w,sr=SR):
    P=[]
    for i in range(0,len(w)-2048,512):
        x=w[i:i+2048]*np.hanning(2048)
        if np.sqrt((x**2).mean())<.02:continue
        a=np.fft.irfft(np.abs(np.fft.rfft(x,8192))**2);lo,hi=sr//350,sr//60;k=lo+a[lo:hi].argmax()
        if a[k]>.45*a[0]:P.append(sr/k)
    return np.percentile(P,[10,50,90]).round() if P else None
