from city import *
import time
s=reset(12); world((.5,.6,.8)); t=time.time(); build(); sky(); finish(); cam=camera(18); print('сцена',time.time()-t,flush=True)
for n,a,b in (('a',(0,-30,24),(0,10,2)),('b',(0,-1000,1200),(0,60,0)),('c',(4,-12,2),(0,40,9))):
    aim(cam,a,b); still(HERE+'/pv/t1%s.png'%n)
