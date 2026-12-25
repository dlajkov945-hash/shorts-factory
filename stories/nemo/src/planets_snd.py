import sys;sys.path.insert(0,'lib');from syn import *
D=34.0;m=Mix(D);g=np.random.default_rng(1)
w=bp(noise(D,4),180,900);t=T(D);m.add(w*(.5+.5*np.sin(t*.7)*np.sin(t*.23))*.05,0,1)          # ветер
ch=[(0,2.3,[38,50,57,62,65]),(2.0,3.4,[45,57,64,69]),(5,3.2,[43,55,62,67,70]),(7.8,3.6,[41,53,60,65,69]),(11,4.4,[38,50,57,62,65,72]),(15,6.0,[34,46,53,58,62,65,70]),(20.6,6.2,[31,43,50,55,58,62,67,74]),(26.4,5.2,[33,45,52,57,61,64,69,76]),(31.4,2.6,[38,50,57,62,66])]
for i,(a,d,ms) in enumerate(ch): m.add(pad(ms,d+1.2,a=.5 if i not in(0,) else .15,r=1.4,br=.30+.03*min(i,7)),max(0,a-.15),.75+.10*min(i,7),send=.35)
for a,k,f0 in((0,.8,60),(5,.45,85),(7.8,.55,80),(11,.8,70),(15,1.0,60),(20.6,1.3,52)):
    m.add(boom(3,f0,26 if k>.9 else 34,k),a+.12,.75,send=.25)
    m.add(whoosh(1.5,120,1500+500*k,.7,int(a)+2),max(0,a-.75),.22*k,pan=-.3,send=.3)
for a,n in((2.35,81),(2.9,88),(5.6,86),(8.5,84),(8.8,91),(12.0,81),(12.3,88),(16.6,82),(16.95,89),(17.3,94),(22.2,79),(22.6,86),(23.0,91)): m.add(celesta(n,2.4),a,.20,pan=g.uniform(-.6,.6),send=.8)
# колокольчики-снег
for i in range(26): m.add(celesta(int(g.choice([74,77,81,86,89,93])),1.2),g.uniform(2,30),.045,pan=g.uniform(-1,1),send=1)
# Солнце: нарастающий гул
d=4.9;t=T(d);r=lp(noise(d,8),240)*np.linspace(0,1,len(t))**1.6*1.5+bp(noise(d,9),300,2600)*np.linspace(0,1,len(t))**3*.55
m.add(r*env(len(r),.2,.12),26.35,.55,send=.2)
sw=np.sin(2*np.pi*np.cumsum(55*2**(np.linspace(0,1.6,len(t))**2*1.2))/SR)*np.linspace(0,1,len(t))**2;m.add(sw*env(len(sw),.1,.1),26.35,.22,send=.3)
m.add(boom(3,48,24,1.3),31.2,.7,send=.6)
m.add(celesta(86,2.4),32.2,.3,send=.9);m.add(celesta(81,2.4),32.55,.25,send=.9)
m.save('snd/planets.wav',rev=3.2,wet=.9,fadeout=.6)
