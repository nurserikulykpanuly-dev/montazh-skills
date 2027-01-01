import json,subprocess as S,os,glob
T=json.load(open('timeline.json'));os.makedirs('cl',exist_ok=True);L=[]
C=[c for l in T['lines'] for c in l['cuts']]
def go(a):S.run(['ffmpeg','-y','-v','error']+a,check=True)
enc=['-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p']
for c in C:
    n=c['n']*2;o=f"cl/{c['id']}{'_v2' if c['id']=='L07a' else ''}.mp4";L.append(o)
    if os.path.exists(o):continue
    if ':' in c['src']:
        k=len(glob.glob(f"fr/{c['id']}/*.jpg"));assert k==c['n'],(c['id'],k,c['n'])
        go(['-framerate','12.5','-i',f"fr/{c['id']}/%04d.jpg",'-vf','minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,tpad=stop_mode=clone:stop=8,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,'+('crop=1080:1790:0:0,pad=1080:1920:0:130,fillborders=top=130:mode=smear,' if c['id']=='L07a' else '')+'format=yuv420p','-frames:v',str(n),'-r','25']+enc+[o])
    else:
        d=1 if c['src']!='tr' else -1
        go(['-loop','1','-framerate','25','-i',f"plate_{c['src']}.jpg.png",'-vf',f"scale=3240:5760:flags=lanczos,zoompan=z='1.0+0.07*on/{n}':x='(iw-iw/zoom)*.55':y='(ih-ih/zoom)*.55':d=1:s=1080x1920:fps=25,format=yuv420p",'-frames:v',str(n)]+enc+[o])
open('cl/l.txt','w').write(''.join(f"file '{os.path.abspath(o)}'\n" for o in L))
go(['-f','concat','-safe','0','-i','cl/l.txt','-c','copy','cl/all.mp4'])
os.makedirs('out',exist_ok=True)
go(['-i','cl/all.mp4','-framerate','25','-i','ov/q/%05d.png','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-filter_complex','[0][1]overlay=shortest=1:format=auto,format=yuv420p[v]','-map','[v]','-map','2:a','-shortest','-c:v','libx264','-crf','19','-preset','medium','-c:a','aac','-b:a','96k','-movflags','+faststart','out/seriya1.mp4'])
