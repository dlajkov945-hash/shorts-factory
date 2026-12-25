import sys;sys.path.insert(0,'lib');from syn import *
S0=66/60;D=27.6;m=Mix(D);g=np.random.default_rng(5)
h=np.fromfile('seg/beads.hit','<f4').reshape(-1,4)
# стук стеклянных шариков: частота по расчёту столкновений
bank=[(np.sin(2*np.pi*f0*T(.09))*np.exp(-55*T(.09))+.5*np.sin(2*np.pi*f0*2.7*T(.09))*np.exp(-90*T(.09)))*env(int(.09*SR),.0008,.02) for f0 in g.uniform(1700,5200,40)]
for fr in range(66,min(len(h),66+int(D*60))):
    t=fr/60-S0
    for b in range(4):
        e=h[fr,b];n=min(5,int(e*.05+g.random()*min(1,e*.12)))
        for _ in range(n): m.add(bank[g.integers(40)],t+g.uniform(0,.0166),.045*g.uniform(.4,1),pan=-.75+.5*b,send=.35)
w=bp(noise(D,6),1500,7000);tt=np.arange(len(w))/SR;E=np.interp(tt+S0,np.arange(len(h))/60,np.convolve(h.sum(1),np.ones(9)/9,'same'));m.add(w*np.clip(E/60,0,1)*.035,0,1,send=.2)
# музыкальная шкатулка: «В лесу родилась ёлочка» (мелодия Л. Бекмана, 1903)
C,DD,F,G,A,B,c=60,62,65,67,69,70,72
seq=[(C,1),(A,1),(A,1),(G,1),(A,1),(F,1),(C,1),(C,1),(C,1),(A,1),(A,1),(B,1),(G,1),(c,3),(C,1),(DD,1),(DD,1),(B,1),(B,1),(A,1),(G,1),(F,1),(C,1),(A,1),(A,1),(G,1),(A,1),(F,3)]
bass=[(1,41,57,60),(5,41,57,60),(9,46,58,62),(11,48,58,64),(13,41,57,60),(17,46,58,62),(21,48,58,64),(25,48,60,64),(27,41,57,60)]
u=.335;t0=.35
for rep in range(2):
    t=t0+rep*32*u*(1 if rep==0 else 1);p=0;k=1 if rep==0 else .93
    for no,l in seq:
        x=t+p*u*k;m.add(celesta(no+12,2.0),x,.30,pan=.1,send=.55);m.add(bell(no+24,1.0,.5),x,.045,pan=.3,send=.6)
        if rep: m.add(celesta(no+24,1.2),x+.012,.07,pan=-.3,send=.6)
        p+=l
    for b,*ms in bass:
        x=t+b*u*k;m.add(pluck(ms[0],2,.3,1),x,.26,pan=-.25,send=.4)
        for q,no in enumerate(ms[1:]): m.add(pluck(no,1.4,.35,q),x+u*k*(1+q*0),.13,pan=.2,send=.5)
    m.add(pad([53,57,60,65],32*u*k+1,a=1.5,r=1.5,br=.25),t-.2,.30 if rep==0 else .42,send=.5)
W=25.6-S0
for i,no in enumerate((89,93,96)): m.add(celesta(no,1.6),W-1.5+.08*i,.22,pan=.4,send=.8)   # подмигнул
m.add(boom(1.8,75,38,.6),W,.55,send=.3)
gl=[89,86,84,81,79,77,74,72,69,67,65,62,60,57,55,53]
for i,no in enumerate(gl): m.add(celesta(no,1.2),W+.1+i*.085,.14,pan=.6-.08*i,send=.7)
m.save('snd/beads.wav',rev=2.2,wet=.75,fadeout=.25)
