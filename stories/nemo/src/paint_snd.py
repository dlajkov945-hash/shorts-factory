import sys;sys.path.insert(0,'lib');from syn import *
D=26.8;m=Mix(D);g=np.random.default_rng(2)
# вязкая краска: мягкий шум с медленным движением
n=noise(D,3);t=T(D);a=np.clip(1-np.maximum(t-13,0)/6,0,1);a[t>24.9]=1.6
m.add(bp(n,120,700)*a*(.6+.4*np.sin(t*1.7)*np.sin(t*.61))*.06,0,1,send=.3)
ch=[[45,52,57,60,64],[41,53,57,60,65],[48,55,60,64,67],[43,55,59,62,67]]
for i in range(5): m.add(pad(ch[i%4],5.2,a=1.2,r=1.6,br=.3),i*3.8-.4,.62,send=.4)
ar=[57,60,64,69,72,76,72,69];k=0;tt=.0
scale={0:[57,60,64,69,72,76],1:[53,57,60,65,69,72],2:[55,60,64,67,72,76],3:[55,59,62,67,71,74]}
while tt<18.6:
    s=scale[int((tt+.4)//3.8)%4];d=.30-.0*tt;no=s[[0,2,4,1,3,5,2,4][k%8]]+(12 if k%3==0 else 0)
    m.add(pluck(no,1.8,.45,k),tt,.23+.12*(tt/19),pan=.6*np.sin(k*.9),send=.7);tt+=.3 if tt<13 else .3-.0125*(tt-13);k+=1
# подъём к лисе
for i,no in enumerate([69,72,76,79,81,84,88,91,93]): m.add(celesta(no,1.8),17.5+i*.135,.10+.02*i,pan=-.5+i*.12,send=.9)
m.add(pad([41,48,53,57,60,64,69],5.8,a=.25,r=1.5,br=.38),18.8,1.0,send=.5);m.add(boom(2.5,62,34,.7),18.85,.6,send=.4)
for i,(no,dt) in enumerate([(88,0),(93,.16),(96,.34)]): m.add(celesta(no,2.4),19.72+dt,.28,pan=-.2+.2*i,send=.9)     # глаза открылись
m.add(tick(.04,2400),20.72,.25,send=.4);m.add(tick(.04,2700),21.07,.25,send=.4)
for i,no in enumerate([76,81,84]): m.add(celesta(no,2),21.4+i*.18,.18,send=.9)
m.add(whoosh(2.0,150,2600,.8,3),24.8,.55,send=.4)
r=np.concatenate([celesta(x,.5)[:int(.07*SR)] for x in(93,88,84,81,76,72,69,64,60,57)*2]);m.add(r,25.2,.18,send=.8)
m.save('snd/paint.wav',rev=3.0,wet=.85,fadeout=.15)
