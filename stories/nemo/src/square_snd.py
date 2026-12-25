import sys,json;sys.path.insert(0,'lib');from syn import *
N=json.load(open('seg/square.json'));TE=float(open('seg/square.txt').readline().split()[1]);D=round(TE+2.9,2);print('кадров',int(D*60),'конец нот',N[-1][0]);m=Mix(D);g=np.random.default_rng(3)
kick=boom(.4,110,42,1)*env(int(.4*SR),.001,.12)
# сильные доли по длительностям
pos=0;last=N[-1][0]
for i,(t,n,l,s) in enumerate(N):
    e=i/len(N);dur=.9 if s<2 else .7;pn=.45*np.sin(i*1.3);gn=.34+.16*e
    m.add(pluck(n,1.1,.35+.3*e,i),t,gn*.9,pan=pn,send=.22+.1*(1-e));m.add(marimba(n,dur),t,gn*.8,pan=pn,send=.2)
    if s>=1:m.add(celesta(n+12,.9),t,.07+.10*e,pan=-pn,send=.4)
    if s>=2:m.add(bell(n+12,.6,.6),t,.05+.05*e,pan=pn,send=.35)
    if s>=4:m.add(pluck(n-12,.8,.6,i),t,.30,send=.1)
    # бас и ударные на сильную долю
    p=int(round(pos))
    if p%4==0:
        rt={0:35,1:35,2:42,3:35,4:35}[s];b=rt if (p//4)%2==0 else rt+7 if s!=2 else rt-5
        m.add(pluck(b,1.0,.25,p),t,.42+.12*e,send=.08);m.add(np.sin(2*np.pi*f(b)*T(.35))*np.exp(-7*T(.35))*env(int(.35*SR),.003,.05),t,.28)
        if s>=1:m.add(kick,t,.28+.45*e)
    elif p%4==2 and s>=2:m.add((bp(noise(.16,p),1200,8000)*np.exp(-26*T(.16))),t,.10+.18*e,send=.15)
    pos+=l
t=T(D);m.add(bp(noise(D,2),70,380)*np.interp(t,[0,10,last,last+.2,D],[.10,.12,.42,.05,0])*.35,0,1,send=.3)
m.add(pad([35,47,54,59,62],12,a=2,r=3,br=.3),0,.40,send=.4);m.add(pad([35,47,54,59,62,66],12,a=3,r=2,br=.36),10.5,.45,send=.4);m.add(pad([42,54,58,61,66],8,a=2,r=1.5,br=.4),18.5,.5,send=.4)
m.add(whoosh(2.2,120,4200,.96,6),last-2.1,.6,send=.2)
m.add(boom(3,75,28,1.3),last,.9,send=.4)
for q in(35,47,54,59,66,71,78,83):m.add(pluck(q,2.8,.6,q),last,.22,pan=(q%5-2)*.2,send=.5);m.add(celesta(min(q+12,93),2.4),last,.10,send=.6)
m.add(bp(noise(2.6,9),2500,9500)*np.exp(-1.7*T(2.6)),last,.20,send=.4)
m.save('snd/square.wav',rev=2.0,wet=.7,fadeout=.4)
