import sys;sys.path.insert(0,'src')
from sneg import *
labs();import time
t0=time.time()
ims=[]
def sv(k):a=np.frombuffer(k.s.get_data(),np.uint8).reshape(int(H*k.sc),int(W*k.sc),4)[...,:3].copy();ims.append(a)
k=K(.4);yard(k,1,'spring');snowman(k,600,1560,1.5,(-.6,.2),-1,1,.7,0,(),1.2);kid_body(k,300,1640,1.75,0);head(k,300,1240,118,7,(.8,.1),1,-1,True);sv(k)
k=K(.4);yard(k,1,'winter');snowfall(k,2,120);snowman(k,600,1560,1.3,(-.6,0),1,1,0,1,(),1.2);kid_body(k,330,1640,1.75,0);head(k,330,1240,118,7,(.8,.1),1,1,True,mouth=.8);sv(k)
def p(age,**kw):
    return lambda k:head(k,430,880,150,age,(-.5,.5),1,1,**kw)
for i,(a,s,st) in enumerate([(7,'summer',0),(12,'autumn',0),(17,'spring',1),(25,'summer',2),(35,'winter',3),(50,'autumn',4),(60,'winter',4)]):
    k=K(.4);fridge_freezer(k,1,'x',1,dict(x=330,y=1590,s=1.35,look=(.5,-.6),mood=1,op=1,t=1,arm=.6),p(a),s,0,st);sv(k)
k=K(.4);fridge_freezer(k,1,'x',0,dict(x=330,y=1590,s=1.35,look=(.5,-.3),mood=-1,op=1,t=1),p(7),'summer',.8,4);sv(k)
print(time.time()-t0)
cv2.imwrite('prev/sn.jpg',np.vstack([np.hstack(ims[:5]),np.hstack(ims[5:10])]))
