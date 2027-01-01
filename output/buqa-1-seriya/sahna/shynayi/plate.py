import sys
from cyc import *
n,res,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
yard(n+'.json',450000,(.1,.03,0,.82) if n=='s250' else (0,0,0))
c=dict(s250=((.1,1.75,12.2),(.33,1.35,0),26,(0,1.3,.4)),s430=((.5,1.6,12.2),(.33,1.35,0),26,(0,1.3,.4)),tr=((.05,1.9,11),(.15,.95,0),24,(0,.9,.6)))[n]
finish(*c,f'plate_{n}.jpg.png',spp,res,fstop=1.6)
