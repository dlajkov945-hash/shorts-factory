from gorka import *
import sys
i=int(sys.argv[1]); s,tr,rig,legs,arms,cam=scene(i,10)
for t in sys.argv[2].split(','):
    print(pose(i,tr,rig,legs,arms,cam,float(t))); still(HERE+'/pv/r%d_%s.png'%(i,t))
