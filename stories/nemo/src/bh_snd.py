import sys;sys.path.insert(0,'lib');from syn import *
D=38.0;m=Mix(D);g=np.random.default_rng(4);t=T(D)
# гул
dr=sum(np.sin(2*np.pi*f0*t+p+.8*np.sin(2*np.pi*.07*k*t))*a for k,(f0,a,p) in enumerate([(36.7,.8,0),(55,.55,1),(73.4,.35,2),(110.2,.16,3)],1))
en=np.interp(t,[0,3,10,20,30,33.4,33.8,38],[.35,.45,.8,.7,1.0,1.25,.0,.0]);m.add(dr*en*.30,0,1,send=.15)
m.add(bp(noise(D,2),60,420)*np.interp(t,[0,8,12,20,32,33.6,33.9,38],[.05,.35,.5,.2,.15,.5,0,0])*.35,0,1,send=.3)
for a,d,ms,k in((0,8,[38,45,50,57,62,65],.55),(7,7.5,[34,46,53,58,62,69],.65),(13.4,7.5,[41,48,53,60,65,69,72],.75),(20,7,[43,50,58,62,67,70],.65),(26,7.7,[37,44,49,56,61,64,68],.65)): m.add(pad(ms,d+1,a=2,r=2,br=.36),a,k,send=.5)
# часы Земли: чем ближе к дыре, тем быстрее идут; на 100 ударах в секунду это уже звук
kt=np.array([0,3.5,8,11.5,15,18,20.5,23,25.5,28,30.3,32,36]);kv=np.array([1.36,1.16,.78,.42,0,-.45,-.95,-1.6,-2.9,-5.2,-9.5,-22,-25])
from scipy.interpolate import CubicSpline
lx=np.interp(t,kt,kv);G=np.sqrt(1+10**(-lx));rate=np.minimum(G,2400);ph=np.cumsum(rate)/SR
idx=np.where(np.diff(np.floor(ph))>0)[0];tk=[tick(.06,2600,1)+.5*tick(.06,1500,2),tick(.06,2150,3)+.5*tick(.06,1200,4)]
y=np.zeros(len(t)+SR)
for i,k in enumerate(idx):
    r=rate[k]
    if t[k]>33.5:break
    q=tk[i%2][:int(min(.06,2.5/r)*SR)];y[k:k+len(q)]+=q*env(len(q),.0004,min(.01,.8/r))*(1 if r<6 else max(.10,(6/r)**.55))
m.add(y[:len(t)],0,.55,pan=.12,send=.35)
m.add(whoosh(3.6,90,1500,.5,5),11.2,.55,send=.4);m.add(boom(3,48,24,1),10.4,.6,send=.4)
for i in range(16): m.add(celesta(int(g.choice([77,81,84,86,89,93])),2),13.5+i*.42,.07,pan=g.uniform(-.8,.8),send=1)
m.add(boom(4,60,22,1.3),33.55,.9,send=.7)
# пропущенный звонок
for a in(34.15,34.5): m.add(celesta(88,.9),a,.22,send=.5);m.add(celesta(83,.9),a+.11,.18,send=.5)
z=np.sin(2*np.pi*170*T(.35))*np.sign(np.sin(2*np.pi*25*T(.35)))*env(int(.35*SR),.01,.05);m.add(z,34.12,.05,send=.1);m.add(z,34.62,.05,send=.1)
m.save('snd/bh.wav',rev=4.5,wet=.9,dark=3800,fadeout=.5)
