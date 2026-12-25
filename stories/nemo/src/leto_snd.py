import sys;sys.path.insert(0,'lib');from syn import *
D=26.0;m=Mix(D);g=np.random.default_rng(8);t=T(D)
w=bp(noise(D,4),150,800)*np.interp(t,[0,14.8,15.1,26],[.10,.22,0,0])*(.6+.4*np.sin(t*.9));m.add(w,0,1)
m.add(pad([45,52,57,59,64],15.6,a=1.5,r=.6,br=.3),0,.55,send=.4);m.add(pad([57,64,69,71],8,a=6,r=.3),7.4,.5,send=.4)
for s in range(15):
    m.add(tick(.05,1900),s,.35,send=.25);m.add(celesta(64+[0,3,7,10,12][s%5]+(12 if s>9 else 0),1.6),s,.14+.008*s,pan=.4*(-1)**s,send=.8)
m.add(whoosh(1.4,200,5000,.93,2),13.7,.6,send=.3);m.add(boom(2,70,40,.7),15,.5,send=.3)
m.add(pad([48,55,60,64,67,72,76],7.8,a=.15,r=1,br=.42),15,1.0,send=.5);m.add(pad([53,57,60,65,69,72,77],4.2,a=.6,r=.8,br=.42),22.2,.95,send=.5)
for i,no in enumerate((72,76,79,84,88,91)):m.add(celesta(no,2.2),15.05+i*.09,.22,pan=-.5+.2*i,send=.8)
# птицы и кузнечики
def chirp(f0,f1,d,v=0):
    q=T(d);f_=f0+(f1-f0)*(q/d)**.8+v*np.sin(2*np.pi*38*q);return np.sin(2*np.pi*np.cumsum(f_)/SR)*np.sin(np.pi*q/d)**1.3
x=15.3
while x<25.4:
    k=g.integers(3);b=g.uniform(2600,4300);pn=g.uniform(-.9,.9)
    for j in range(int(g.integers(2,6))):
        m.add(chirp(b*g.uniform(.95,1.2),b*g.uniform(.8,1.35),g.uniform(.05,.12),(0,260,90)[k]),x+j*g.uniform(.09,.15),.11,pan=pn,send=.35)
    x+=g.uniform(.35,.9)
c=np.sin(2*np.pi*4700*t)*(np.sin(2*np.pi*31*t)>0)*(np.sin(2*np.pi*1.9*t)>.1)*np.interp(t,[15,16.5,26],[0,1,1]);m.add(lp(c,7000),0,.018,pan=-.6);m.add(bp(noise(D,3),400,3000)*np.interp(t,[15,17,26],[0,1,1])*(.6+.4*np.sin(t*1.3))*.03,0,1)
m.save('snd/leto.wav',rev=2.4,wet=.7,fadeout=.5)
