import sys;sys.path.insert(0,'lib');from syn import *
D=19.4;R0=13.6;m=Mix(D);g=np.random.default_rng(12);A=Mix(R0)
t=T(R0);en=np.interp(t,[0,4.4,5.5,8,13.6],[0,.05,.5,.9,1])
# рой: сотня голосов расходится от одной ноты
sp=np.interp(t,[0,4.6,5.4,7,10,13.6],[0,.001,.03,.5,1,1.05]);sc=np.array([38,45,50,53,57,60,62,65,69,72,74,77,81,84])
for i in range(70):
    tg=sc[i%14]+(12 if i>=56 else 0);n=50+(tg-50)*sp;ph=2*np.pi*np.cumsum(440*2**((n-69)/12))/SR+g.uniform(0,6.28)
    a=(.5+.5*np.sin(2*np.pi*g.uniform(.2,1.3)*t+g.uniform(0,6)))*np.interp(t,[0,.4],[0,1]);A.add(np.sin(ph)*a*(.018+.03*en)/(1+.02*max(0,tg-60)),0,1,pan=np.sin(i*2.4)*.9,send=.35)
for i,x in enumerate(np.arange(0,5,.62)):A.add(celesta([62,65,69,74][i%4],2),x,.24,send=.6)
x=5.0
while x<13.4:
    q=(x-5)/8.4;A.add(celesta(int(g.choice(sc[4:]))+12*(g.random()<.4),1.4),x,.07+.09*g.random(),pan=g.uniform(-1,1),send=.7);x+=g.exponential(.20-.15*q)+.02
A.add(boom(3,58,30,.9),5.35,.8,send=.4);A.add(whoosh(1.6,150,3000,.85,3),4.0,.45,send=.3)
for a,d,ms in((5.3,4.5,[38,50,57,62,65,69]),(9.2,4.6,[34,46,58,62,65,74])):A.add(pad(ms,d+.6,a=.6,r=1,br=.4),a,.55,send=.4)
r=reverb(A.w,3.0,1,dark=6000)[:A.n];y=A.b[:A.n]+r*.8
m.b[:A.n]+=y*env(A.n,.01,.02)[:,None]
# перемотка назад тем же звуком, быстрее
q=np.linspace(0,1,int(4.3*SR));e=q**3*(q*(q*6-15)+10);src=(R0-.05)*(1-e);idx=np.clip((src*SR).astype(int),0,A.n-1);z=y[idx]*(1+.4*np.sin(np.pi*q))[:,None];m.add(z*env(len(z),.01,.05)[:,None],R0,.95)
m.add(celesta(62,2),17.95,.3,send=.7);m.add(celesta(74,2),18.1,.2,send=.7);m.add(celesta(69,2),18.7,.16,send=.7)
m.save('snd/chaos.wav',rev=3,wet=.8,fadeout=.3)
