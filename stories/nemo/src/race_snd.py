import sys;sys.path.insert(0,'lib');from syn import *
E=np.loadtxt('seg/race.ev');tw=E[-1,1];E=E[:-1];D=round(tw+1.5+4.4,2);m=Mix(D);g=np.random.default_rng(6);print('длина',D,'кадров',int(D*60))
GO=3.4
# удары
for t,x,v,k in E:
    if t>D-.2:continue
    a=min(1,v/700);p=(x-540)/600
    if k==1: m.add(celesta(int(g.choice([84,86,88,91,93,96])),.7),t,.13*a+.03,pan=p,send=.4)
    elif k==0: m.add(marimba(int(g.choice([52,55,57,60])),.35),t,.20*a,pan=p,send=.15)
    elif k==2: m.add(marimba(int(g.choice([64,67,69,72])),.5),t,.24*a,pan=p,send=.25)
    elif k==5: m.add(tick(.05,2300,int(x)),t,.20*a+.03,pan=p,send=.15)
    else: m.add(bell(int(g.choice([72,76,79])),.6,.4),t,.12*a,pan=p,send=.3)
# «Jingle Bells» (Дж. Пирпонт, 1857), своя аранжировка
E_,F_,G_,C_,DD=76,77,79,72,74
A=[(E_,1),(E_,1),(E_,2),(E_,1),(E_,1),(E_,2),(E_,1),(G_,1),(C_,1.5),(DD,.5),(E_,4),(F_,1),(F_,1),(F_,1.5),(F_,.5),(F_,1),(E_,1),(E_,1),(E_,.5),(E_,.5),(E_,1),(DD,1),(DD,1),(E_,1),(DD,2),(G_,2)]
B=A[:10]+[(F_,1),(F_,1),(F_,1),(F_,1),(F_,1),(E_,1),(E_,1),(E_,1),(G_,1),(G_,1),(F_,1),(DD,1),(C_,4)]
b=.302
kick=boom(.35,120,45,1)[:int(.3*SR)]*env(int(.3*SR),.001,.1);sn=(bp(noise(.2,3),900,7000)*np.exp(-22*T(.2))+.5*np.sin(2*np.pi*190*T(.2))*np.exp(-25*T(.2)))
sl=hp(noise(.09,7),6500)*np.exp(-38*T(.09))
def tune(t0,tr,mel,lead,full=1):
    p=0
    for no,l in mel:
        t=t0+p*b
        if t<tw+1.2:
            m.add(lead(no+tr,1.4),t,.25,pan=.1,send=.4)
            if full>1:m.add(lead(no+tr-12,1.2),t,.13,pan=-.2,send=.3);m.add(celesta(no+tr+12,.8),t,.09,pan=.4,send=.5)
        p+=l
    return p*b
ch=[(0,48,(55,60,64))]*4+[(1,53,(57,60,65)),(0,48,(55,60,64)),(2,50,(57,62,66)),(3,43,(55,59,62))]
ch2=[(0,48,(55,60,64))]*4+[(1,53,(57,60,65)),(0,48,(55,60,64)),(3,43,(55,59,65)),(0,48,(55,60,64))]
def back(t0,tr,cs,dr):
    for i,(_,ba,no) in enumerate(cs):
        for q in range(4):
            t=t0+(i*4+q)*b
            if t>tw+1.0:return
            if q%2==0:m.add(pluck(ba+tr-(0 if q==0 else 5),.5,.25,1),t,.42,send=.05)
            else:
                for n_ in no:m.add(pluck(n_+tr,.35,.5,2),t,.13,pan=(-.3,.0,.3)[no.index(n_)],send=.15)
            if dr:
                if q%2==0:m.add(kick,t,.62)
                else:m.add(sn,t,.20,send=.12)
            for z in(0,.5):m.add(sl,t+z*b,.10+.05*(z==0),pan=.35)
# до старта: ожидание
for i in range(3):m.add(marimba(60,.6),.4+i,.4,send=.3);m.add(tick(.05,1400),.4+i,.3)
m.add(pad([48,55,60,64],3.4,a=.4,r=.3),0,.4,send=.3);m.add(marimba(72,.9),GO,.6,send=.4);m.add(whoosh(.6,400,4000,.4,3),GO-.15,.4)
L=32*b;t=GO+.05
for r,(tr,mel,cs,ld,fu,dr) in enumerate([(0,A,ch,marimba,1,0),(0,B,ch2,celesta,2,1),(2,A,ch,celesta,2,1),(2,B,ch2,celesta,2,1),(4,A,ch,celesta,2,1)]):
    if t<tw:tune(t,tr,mel,ld,fu);back(t,tr,cs,dr);t+=L
# финиш
m.add(whoosh(1.2,200,2500,.8,4),tw-.9,.4,send=.3);m.add(boom(2,75,38,.9),tw,.7,send=.4)
q=tw+1.5
for i,no in enumerate((67,72,76,79,84,88)):m.add(celesta(no,2.4),q+i*.07,.30,pan=-.4+.16*i,send=.6)
for no in(60,64,67,72):m.add(pluck(no,3,.4,no),q+.45,.32,send=.4)
m.add(pad([48,55,60,64,67,72],4,a=.1,r=1.5,br=.45),q+.42,.8,send=.4);m.add(bp(noise(2.4,2),2500,9000)*np.exp(-1.6*T(2.4)),q,.10,send=.4)
for i in range(10):m.add(celesta(int(g.choice([84,88,91,96])),1.2),q+1+i*.3,.09,pan=g.uniform(-.8,.8),send=.8)
m.save('snd/race.wav',rev=1.8,wet=.6,fadeout=.5)
