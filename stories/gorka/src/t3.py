from gorka import *
i=int(sys.argv[1]); s,tr,rig,legs,arms,cam=scene(i,8)
for sm,t in ((8,1.0),(8,1.2),(5,1.25)):
    s.cycles.samples=sm; pose(i,tr,rig,legs,arms,cam,t); still(HERE+'/pv/p%d_%s.png'%(i,t))
s.render.resolution_percentage=75; pose(i,tr,rig,legs,arms,cam,1.3); still(HERE+'/pv/pp.png')
