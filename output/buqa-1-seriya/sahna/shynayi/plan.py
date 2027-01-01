import re,json
L=[];
for l in open('../../output/buqa-1-seriya/scenariy.md',encoding='utf8'):
    m=re.match(r'\| (\d+) \| (\S+) \| (.+?) \|',l)
    if m:L.append(('F' if m[2]=='Фермер' else 'A',m[3]))
assert len(L)==19
F=12.5
# line -> [(source, share of the line)]  source = world:view or plate name
CUT={1:['ya:W'],2:['ya:A'],3:[('ya:F',.42),('s250',.58)],4:[('ya:A',.40),('tr',.60)],5:['yw:F'],6:[('yw:A',.42),('tr',.58)],7:['yw:W'],8:['yw:F'],9:['yw:A'],10:[('ys:F',.5),('s430',.5)],11:['ys:A'],12:['ys:F'],13:['ys:A'],14:['ys:W'],15:['ys:F'],16:['ys:A'],17:['ys:W'],18:['ys:F'],19:['ys:A']}
t=0;tl=[];jobs={}
for i,(w,x) in enumerate(L,1):
    sp=round(len(x)*.069+.25,2);d=round((sp+(.45 if i not in(9,12,17) else 1.1)+(1.6 if i==19 else 0))*F)/F;a,b=t+.15,t+.15+sp;tl.append(dict(n=i,who=w,text=x,a=round(a,3),b=round(b,3),t0=round(t,3),t1=round(t+d,3),cuts=[]))
    N=round(d*F);k=0;cs=[(c,1) if isinstance(c,str) else c for c in CUT[i]]
    for q,(s,sh) in enumerate(cs):
        n=N-k if q==len(cs)-1 else round(N*sh);id=f'L{i:02d}{"ab"[q]}';tl[-1]['cuts'].append(dict(id=id,src=s,t=round(t+k/F,3),n=n))
        if ':' in s:
            wd,v=s.split(':');j=dict(id=id,world=wd,view=v,fps=F,frames=n,off=round(t+k/F,3),speech=[[w,x,round(a-t-k/F,3),round(b-t-k/F,3)]],smile=.3 if i in(12,15,16) else .65,brow=.5 if i in(1,5,8,12,15,18) else .1)
            if i in(17,19):j.update(turn={'A':13},turn_t=.5+t)
            jobs.setdefault(wd,[]).append(j)
        k+=n
    t+=d
json.dump(dict(total=t,lines=tl),open('timeline.json','w'),ensure_ascii=False,indent=1)
for w,j in jobs.items():json.dump(j,open(f'jobs_{w}.json','w'),ensure_ascii=False)
print('total',t,{w:sum(x['frames'] for x in j) for w,j in jobs.items()})
