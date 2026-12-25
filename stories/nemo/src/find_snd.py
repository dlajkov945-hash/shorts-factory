import sys;sys.path.insert(0,'lib');from syn import *
D=35.6;m=Mix(D);g=np.random.default_rng(31)
LV=[(0,7.0),(9.2,8.0),(19.4,11.0)]
pat=[(48,0),(60,.5),(64,.5),(43,1),(59,1.5),(62,1.5),(45,2),(60,2.5),(64,2.5),(41,3),(57,3.5),(60,3.5)]
hook=[(72,0),(76,.5),(79,1),(78,1.5),(79,2),(76,2.5),(72,3),(0,3.5),(74,4),(77,4.5),(81,5),(80,5.5),(81,6),(77,6.5),(74,7),(0,7.5)]
for li,(a,d) in enumerate(LV):
    b=(.46,.42,.37)[li];up=(0,2,3)[li];x=0
    while x*b<d-.05:
        for n,p in pat:
            t=a+(x+p)*b
            if t<a+d-.05:m.add(pluck(n+up,.45 if n<55 else .3,.35,n),t,.34 if n<55 else .16,pan=-.15 if n<55 else .2,send=.12)
        x+=4
    x=0
    while x*b<d-.05:
        for n,p in hook:
            t=a+(x+p)*b
            if n and t<a+d-.05:m.add(marimba(n+up,.5),t,.24,pan=.1,send=.2);m.add(celesta(n+up+12,.6),t,.06,pan=.3,send=.4)
        x+=8
    n=int(d)
    for i in range(n):m.add(tick(.05,1700 if i%2 else 2100),a+i,.22+.02*i,send=.15)
    for i in range(6):m.add(tick(.04,2500),a+d-1.5+i*.25,.22,send=.1)
    r=a+d;m.add(whoosh(.6,300,3500,.5,li),r-.15,.4,send=.2)
    for i,no in enumerate((72,76,79,84,88)):m.add(celesta(no+up,1.8),r+.1+i*.07,.28,pan=-.4+.2*i,send=.6)
    m.add(pad([48+up,55+up,60+up,64+up],2.2,a=.1,r=1,br=.4),r+.1,.6,send=.4)
    if li:
        for i in range(12):m.add(tick(.03,900+90*i),a+.03+i*.03,.16,pan=-.8+.14*i,send=.2)
for w in(2.2,5.0,7.4,9.6):m.add(pluck(79,.3,.6,1),19.4+w,.16,send=.4);m.add(pluck(83,.3,.6,2),19.4+w+.07,.14,send=.4)
t=31.6;ns=[(76,.0),(79,.3),(84,.6),(83,1.05),(79,1.35),(76,1.65),(72,2.1),(84,2.7)]
for n,x in ns:m.add(marimba(n,.8),t+x,.28,send=.3);m.add(celesta(n+12,1.4),t+x,.10,send=.6)
for n,x in((48,0),(43,.6),(45,1.05),(43,1.65),(48,2.1),(48,2.7)):m.add(pluck(n,.8,.3,n),t+x,.36,send=.1)
m.save('snd/find.wav',rev=1.6,wet=.6,fadeout=.4)
