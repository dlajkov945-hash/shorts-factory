"звук горки: ветер, скрежет по льду, сердце, удар в снег. python3 snd.py -> mix.wav"
import numpy as np,subprocess,wave
from scipy.signal import butter,sosfilt,sosfiltfilt
import post as P
SR=48000; A='/home/claude/sf-fresh/assets/'; END=P.TOT/30; N=int((END+.5)*SR); g=np.random.default_rng(3)
T=lambda d:np.arange(int(d*SR))/SR
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a): return sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
def hp(x,a): return sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
noise=lambda d,s=0:np.random.default_rng(s).standard_normal(int(d*SR))
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout; x=np.frombuffer(r,np.float32).reshape(-1,2).astype(float); return x/max(1e-6,np.abs(x).max())
M=np.zeros((N,2))
def put(x,t,k=1.,pan=0.,B=None):
    B=M if B is None else B
    if x.ndim==1: x=np.stack([x*min(1,1-pan),x*min(1,1+pan)],1)
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i); 
    if n>0: B[i:i+n]+=x[:n]*k
def env(n,a,r): a,r=int(a*SR),int(r*SR); e=np.ones(n); e[:a]=np.linspace(0,1,a); e[-r:]*=np.linspace(1,0,r)**1.5; return e
# ---- непрерывные кривые скорости и высоты
z=np.zeros(N); v=np.zeros(N); ti=np.arange(N)/SR; on=np.zeros(N)
for i in range(10):
    I=P.info(i); a=P.ST[i]/30; n=P.NF[i]
    if I is None: 
        t=np.arange(n)/30; h=P.HOLD[i]; q=np.clip((t-h)/P.RIDE[i],0,1); I=np.stack([P.HS[i]*(1-q**2),2*P.HS[i]/P.RIDE[i]*q],1)
    s=slice(int(a*SR),int((a+n/30)*SR)); tt=ti[s]-a; z[s]=np.interp(tt,np.arange(n)/30,I[:,0]); v[s]=np.interp(tt,np.arange(n)/30,I[:,1]); on[s]=1
sm=lambda x,f:sosfiltfilt(butter(1,f,'low',fs=SR,output='sos'),x)
sp=sm(1.25*np.clip(v/505,0,1)**.55,14); hh=sm(np.clip(np.log2(z/3+1)/9,0,1)*on,8)
L=noise(END+.5,1)[:N]; Rr=noise(END+.5,2)[:N]
def multi(x,lv,bands):  # фильтр «едет» вверх за скоростью
    o=np.zeros(N); K=len(bands)-1; p=np.clip(lv,0,1)*K
    for j,(a,b) in enumerate(bands): o+=bp(x,a,b)*np.clip(1-np.abs(p-j),0,1)
    return o
W_=[(120,420),(200,900),(350,1700),(500,3200)]; gust=1+.35*np.sin(2*np.pi*.31*ti)+.25*np.sin(2*np.pi*.83*ti+1)
bf=1+.55*np.tanh(lp(noise(END+.5,8)[:N],5)*60)*np.clip(sp,0,1)+.25*np.tanh(lp(noise(END+.5,9)[:N],14)*40)*np.clip(sp,0,1); bf=np.clip(bf,.25,2)
lv=np.clip(sp*.8+.1*hh,0,1)
wind=np.stack([multi(L,lv,W_),multi(Rr,lv,W_)],1)*((.05+.30*hh*gust+1.35*np.clip(sp,0,1.3)**1.1)*(.25+.75*on)*bf)[:,None]*.27
ice=np.stack([bp(L[::-1],900,5200),bp(Rr[::-1],900,5200)],1)*(np.clip(v/6,0,1)*(.30-.12*np.clip(sp,0,1)))[:,None]; rat=.6+.4*np.abs(np.sin(np.cumsum(np.clip(v,0,55)/1.1)*2*np.pi/SR)); ice*=(rat*(.55+.45*bf))[:,None]*.30
rum=lp(noise(END+.5,5)[:N],95)*np.clip(v/20,0,1.15)*1.9
M+=wind+ice+np.stack([rum,rum],1)*.55
# столбики вжикают
ph=np.cumsum(np.clip(v/5.5,0,15))/SR; idx=np.flatnonzero(np.diff(np.floor(ph))>0)
for n,i in enumerate(idx):
    d=.085; x=bp(noise(d,n%40),500,4200)*np.hanning(int(d*SR)); put(x,i/SR-.04,.34*min(1,v[i]/30),(-.8,.8)[n%2])
# удары, сердце, высота
def boom(d,a,b,q=6): t=T(d); f=b+(a-b)*np.exp(-t*14); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*q)
def thump(k):
    d=.9; t=T(d); x=bp(noise(d,int(k*99)),250,3800)*np.exp(-t*(9-3*k))*.9; gr=np.zeros(len(t)); r=np.random.default_rng(int(k*50))
    for _ in range(int(30+60*k)): j=int(r.exponential(.13)*SR); j=min(j,len(t)-900); gr[j:j+900]+=bp(r.standard_normal(900),1500,7000)*np.exp(-np.arange(900)/SR*220)*r.uniform(.2,1)
    return x+gr*.7+np.pad(boom(.7,110,42,7),(0,len(t)-int(.7*SR)))*(1.1+.7*k)
def bell(m,d=1.1): f=440*2**((m-69)/12); t=T(d); return sum(a*np.sin(2*np.pi*f*q*t)*np.exp(-c*t) for q,a,c in((1,1,4.5),(2,.35,7),(3.01,.16,11)))*env(len(t),.004,.2)*.3
def heart(k=1): x=np.zeros(int(.6*SR)); a=boom(.25,70,48,16); x[:len(a)]+=a; b=boom(.22,64,44,18)*.75; j=int(.24*SR); x[j:j+len(b)]+=b; return lp(x,220)*k
SC=[60,62,64,67,69,72,74,76,79,84]
for i in range(10):
    a=P.ST[i]/30; e=P.ST[i+1]/30; k=i/9
    put(thump(k),e-.10,.62+.42*k)
    put(bell(SC[i]),a+.05,.34); 
    if i: put(bell(SC[i]+7),a+.16,.20)
    if i>=5:
        t=a+.25; 
        while t<a+P.HOLD[i]+.15: put(heart(),t,.55+.5*k); t+=.72-.14*k
    b=a+P.HOLD[i]; x=bp(noise(.5,i+60),200,1800)*np.hanning(int(.5*SR)); put(x,b-.15,.30)
# подъём перед каждым ударом (натяжение)
for i in range(3,10):
    d=P.RIDE[i]*.8; t=T(d); e=P.ST[i+1]/30; f=110*2**(i/12)*2**(1.5*(t/d)**2); x=(np.sin(2*np.pi*np.cumsum(f)/SR)+.5*np.sin(2*np.pi*np.cumsum(f*1.503)/SR))*(t/d)**2.2; put(x,e-d-.08,.085+.05*i/9)
    sub=np.sin(2*np.pi*np.cumsum(38+20*(t/d))/SR)*(t/d)**1.5; put(sub,e-d-.08,.16)
# барабан под падение
def drum(k): x=np.pad(boom(.42,125,48,9),(0,0))+bp(noise(.42,int(k*77)),180,1400)*np.exp(-T(.42)*30)*.35; return x
for i in range(5,10):
    t=P.ST[i]/30+P.HOLD[i]; e=P.ST[i+1]/30-.12; n=0; d0=.44
    while t<e: q=(t-P.ST[i]/30-P.HOLD[i])/P.RIDE[i]; put(drum(n%4),t,(.34+.42*q)*(1. if n%4==0 else .62),(-.15,.15)[n%2]); t+=d0*(1-.45*q); n+=1
# сквозь облака
for i in (8,9):
    I=P.info(i)
    if I is not None: tc=P.ST[i]/30+np.argmin(np.abs(I[:,0]-620))/30; w=load(A+'sfx/whoosh_big.mp3'); pk=np.argmax(np.abs(w).max(1)[:3*SR]); put(w[:3*SR],tc-pk/SR,.75)
# вершина 1600: почти тишина, скрип, потом срыв
a=P.ST[9]/30; c=load(A+'sfx/creak.mp3'); put(c[:int(1.3*SR)]*env(min(len(c),int(1.3*SR)),.05,.4)[:,None],a+1.1,.22)
# финал: глухо, снег осыпается, дыхание, взгляд вверх
a=P.ST[10]/30; w=np.stack([bp(noise(3.6,71),150,700),bp(noise(3.6,72),150,700)],1); put(w*env(len(w),.5,.4)[:,None],a,.10)
r=np.random.default_rng(9)
for _ in range(46): x=bp(r.standard_normal(1100),1800,8000)*np.exp(-np.arange(1100)/SR*190); put(x,a+.05+r.exponential(.45),.20*r.uniform(.3,1),r.uniform(-.7,.7))
for t0,u in((.55,1),(1.15,0),(1.75,1),(2.3,0)): d=.48; x=bp(noise(d,int(t0*100)),(500,350)[1-u],(2600,1700)[1-u])*np.hanning(int(d*SR)); put(x,a+t0,.16)
put(heart(),a+.3,.5); put(heart(),a+1.1,.4)
put(bell(86),a+2.15,.32); put(bell(91),a+2.27,.24)
# глушим мир сразу после удара
for i in range(1,11): j=int(P.ST[i]/30*SR); 
x=M+0; x=np.tanh(x*1.25)/1.25; x/=np.abs(x).max()/.9
x=x[:int(END*SR)]; x[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]
w=wave.open(P.HERE+'/mix0.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
subprocess.run("cd %s; ffmpeg -y -v error -i mix0.wav -af loudnorm=I=-14:TP=-1.2:LRA=11 -ar 48000 mixa.wav; G=$(ffmpeg -hide_banner -i mixa.wav -af ebur128 -f null - 2>&1 | grep 'I:' | tail -1 | awk '{print -14-$2}'); ffmpeg -y -v error -i mixa.wav -af volume=${G}dB,alimiter=limit=.87:level=0 mix.wav; ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:|LRA:' | tail -3; ffmpeg -v error -y -i mix.wav -lavfi showspectrumpic=s=1400x420:legend=0:stop=9000 /tmp/sp.png; ffmpeg -v error -y -i mix.wav -lavfi showwavespic=s=1400x200 /tmp/wv.png; ffmpeg -v error -y -i /tmp/wv.png -i /tmp/sp.png -filter_complex vstack /tmp/s.png"%P.HERE,shell=True)
