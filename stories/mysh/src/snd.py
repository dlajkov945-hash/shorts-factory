"звук мышки: шаги, дыхание, часы, кот, сердце, тёплая музыка в гнезде"
import numpy as np,subprocess,wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; A='/home/claude/sf-fresh/assets/'; S=dict(a=2.6,b=5.7,c=3.5,d=5.6,e=1.55,f=5.1,g=2.3,h=10.2); B={}; x0=0
for k in 'abcdefgh': B[k]=x0; x0+=S[k]
END=x0; N=int((END+.6)*SR); M=np.zeros((N,2)); ti=np.arange(N)/SR
T=lambda d:np.arange(int(d*SR))/SR; noise=lambda d,s=0:np.random.default_rng(s).standard_normal(int(d*SR))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,a:sosfilt(butter(2,a,'low',fs=SR,output='sos'),x); hp=lambda x,a:sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
def load(f,lufs=None): r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout; x=np.frombuffer(r,np.float32).reshape(-1,2).astype(float); return x/max(1e-6,np.abs(x).max())
def put(x,t,k=1.,pan=0.):
    if x.ndim==1: x=np.stack([x*min(1,1-pan),x*min(1,1+pan)],1)
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: M[i:i+n]+=x[:n]*k
def env(n,a,r): a,r=int(a*SR),int(r*SR); e=np.ones(n); e[:a]=np.linspace(0,1,a); e[-r:]*=np.linspace(1,0,r)**1.5; return e
R=np.random.default_rng(5)
# комната: тихий фон, холодильник, часы на стене
rm=np.stack([bp(noise(END+.6,1)[:N],120,900),bp(noise(END+.6,2)[:N],120,900)],1)*.010; fr=(np.sin(2*np.pi*50*ti)+.4*np.sin(2*np.pi*100*ti))*.010; out=np.interp(ti,[0,1.9,2.6,B['g']-.25,B['g']+.1,END],[.25,.5,1,1,.35,.22]); M+=rm*out[:,None]+(fr*out)[:,None]
def tick(hi): t=T(.06); return (np.sin(2*np.pi*(2300 if hi else 1750)*t)*np.exp(-t*110)+bp(noise(.06,int(hi)),1500,6000)*np.exp(-t*190)*.6)
t=.35; n=0
while t<END-.2: put(tick(n%2),t,.075*float(np.interp(t,ti[::4800],out[::4800])),.35); t+=.5; n+=1
# шаги лапок: два коротких цока, пол / ткань / стол
def paw(kind,s):
    t=T(.05); 
    if kind=='w': return np.sin(2*np.pi*R.uniform(1500,2300)*t)*np.exp(-t*170)*.5+bp(noise(.05,s),1800,8000)*np.exp(-t*230)*.55+np.sin(2*np.pi*R.uniform(260,340)*t)*np.exp(-t*120)*.35
    if kind=='c': return bp(noise(.09,s),900,6500)*np.hanning(int(.09*SR))*.7
    return bp(noise(.06,s),500,3000)*np.exp(-T(.06)*90)*.5+np.sin(2*np.pi*200*T(.06))*np.exp(-T(.06)*90)*.4
def run(a,b,f0,f1,kind,k):
    t=a; n=0
    while t<b: q=(t-a)/(b-a); f=f0+(f1-f0)*q; put(paw(kind,n%50),t,k*R.uniform(.7,1.1),(-.25,.25)[n%2]); put(paw(kind,(n+9)%50),t+.028,k*.6*R.uniform(.6,1),(.25,-.25)[n%2]); t+=1/f; n+=1
b=B; run(.95,2.1,6,9,'w',.30); run(b['b']+.35,b['b']+.8,7,6,'w',.24); run(b['b']+2.45,b['b']+5.5,8,15,'w',.36); run(b['c']+.05,b['c']+1.4,11,12,'c',.11); run(b['c']+2.35,b['c']+3.35,11,12,'c',.11)
run(b['d']+.35,b['d']+2.35,9,11,'s',.36); run(b['d']+4.35,b['d']+5.55,11,14,'s',.38); run(b['e']+.0,b['e']+.35,12,12,'s',.3); run(b['f']+.12,b['f']+.35,9,9,'w',.3); run(b['f']+1.3,b['f']+4.7,13,17,'w',.42); run(b['h']+.0,b['h']+1.8,7,6,'s',.22); run(b['h']+4.5,b['h']+5.1,5,5,'s',.14)
# дыхание и принюхивание
def sniff(s): d=.075; return bp(noise(d,s),1600,6500)*np.hanning(int(d*SR))
def sn(a,n,f=9,k=.20):
    for i in range(n): put(sniff(i+int(a*10)),a+i/f,k*(1-.35*(i%2)))
sn(.25,4); sn(1.2+b['a'],3); sn(b['b']+1.35,3); sn(b['d']+.1,4); sn(b['d']+2.55,6,10,.26); sn(b['h']+2.1,4,8,.16); sn(b['h']+5.5,3,7,.13)
def pant(a,z,f,k):
    t=a; i=0
    while t<z: d=.5/f; x=bp(noise(d,i+300),(900,600)[i%2],(3200,2200)[i%2])*np.hanning(int(d*SR)); put(x,t,k); t+=.5/f; i+=1
pant(b['c']+.2,b['d']+.3,4,.055); pant(b['f']+.2,b['g']+.5,5,.085); pant(b['g']+1.55,b['h']+1.2,3.4,.075)
# кот: тихий храп/мурлыканье вдали (b), пустота в f, шипение и рык в g
def purr(d,s=0): t=T(d); return lp(noise(d,s)*(.5+.5*np.sin(2*np.pi*25*t))**3,420)*env(len(t),.25,.3)
for i,(t0,d) in enumerate(((b['b']-.5,1.0),(b['b']+.85,.9),(b['b']+2.1,1.0),(b['b']+3.5,.9))): put(purr(d,i),t0,(.35,.55)[i>0],-.5)
# вид вниз: свист высоты
d=.35; put(bp(noise(d,40),300,2200)*np.hanning(int(d*SR)),b['c']+1.35,.20); put(bp(noise(d,41),300,2200)*np.hanning(int(d*SR)),b['c']+2.1,.20)
for i in range(3): put(lp(np.sin(2*np.pi*(150-25*T(.3)/.3)*T(.3)),400)*np.exp(-T(.3)*9),b['c']+1.72+i*.19,.0)
def boom(d,a,bb,q=6): t=T(d); f=bb+(a-bb)*np.exp(-t*14); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*q)
def heart(k=1): x=np.zeros(int(.5*SR)); a=boom(.25,72,50,16); x[:len(a)]+=a; c=boom(.2,66,46,18)*.75; j=int(.19*SR); x[j:j+len(c)]+=c; return lp(x,240)*k
def beats(a,z,p0,p1,k0,k1):
    t=a
    while t<z: q=(t-a)/(z-a); put(heart(),t,k0+(k1-k0)*q); t+=p0+(p1-p0)*q
beats(b['c']+1.6,b['c']+2.4,.34,.34,.5,.5); beats(b['f']+.6,b['g']+.2,.46,.27,.38,.72); beats(b['g']+.35,b['h']+.1,.28,.36,.72,.35)
# сыр: взял, хрустнул
def crunch(s,k=1): d=.16; x=np.zeros(int(d*SR)); r=np.random.default_rng(s); [x.__setitem__(slice(j,j+700),x[j:j+700]+bp(r.standard_normal(700),900,5000)*np.exp(-np.arange(700)/SR*260)) for j in r.integers(0,len(x)-700,9)]; return x*k
put(paw('s',3),b['d']+3.15,.5); put(crunch(1),b['d']+4.0,.34); put(crunch(2),b['d']+4.12,.26)
# прыжок и приземление
put(bp(noise(.9,50),200,1500)*np.hanning(int(.9*SR)),b['e']+.55,.42); put(boom(.3,150,80,14),b['f']+.02,.8); put(paw('w',7),b['f']+.02,.9)
# кота нет: удар и нарастание; тень
st=load(A+'sfx/sting.mp3'); put(st[:int(1.6*SR)]*env(min(len(st),int(1.6*SR)),.004,.7)[:,None],b['f']+.52,.20)
d=3.1; t=T(d); q=t/d; x=(np.sin(2*np.pi*np.cumsum(55*(1+.5*q))/SR)+.6*np.sin(2*np.pi*np.cumsum(58.3*(1+.5*q))/SR)+.35*np.sin(2*np.pi*np.cumsum(220*(1+.9*q*q))/SR)*q)*q**1.3; put(x,b['f']+1.5,.17)
for i in range(7): t0=b['f']+1.9+i*.36; put(lp(boom(.22,90,55,15)+lp(noise(.22,i+80),300)*np.exp(-T(.22)*22),300),t0,.22+.09*i,(-.2,.2)[i%2])
put(boom(.5,120,45,7),b['f']+4.62,.9); put(bp(noise(.35,61),300,2600)*np.exp(-T(.35)*13),b['f']+4.60,.55)   # удар лапы о стену
for i in range(12): put(paw('w',i),b['f']+4.66+R.exponential(.18),.10,R.uniform(-.6,.6))
# глаз: низкий рык, моргнул
d=1.5; t=T(d); gr=lp(noise(d,90)*(.5+.5*np.sin(2*np.pi*np.cumsum(31+5*np.sin(t*4))/SR))**2,650)*env(len(t),.25,.4); put(gr,b['g']+.5,.85); put(bp(noise(.9,91),2500,9000)*env(int(.9*SR),.1,.6),b['g']+.75,.07); put(bp(noise(.10,92),500,2500)*np.hanning(int(.1*SR)),b['g']+1.42,.28)
# гнездо: музыка, писк, сопение
mu=load(A+'music/dreamy.mp3'); d=END-b['h']-1.0; mu=mu[:int((d+.5)*SR)]; mu=mu*np.interp(np.arange(len(mu))/SR,[0,1.6,7.4,d,d+.4],[0,.85,1,.55,0])[:,None]; put(mu,b['h']+1.0,.36)
def squeak(s,k=1): r=np.random.default_rng(s); d=r.uniform(.07,.12); t=T(d); f=r.uniform(3000,3900)*(1+.16*np.sin(np.pi*t/d)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.hanning(len(t))*k
for i,(t0,k) in enumerate(((1.9,.05),(2.05,.04),(6.5,.085),(6.68,.06),(7.5,.055),(7.62,.04))): put(squeak(i+2),b['h']+t0,k,(-.3,.25)[i%2])
for i in range(7): d=.55; put(bp(noise(d,i+120),500,1900)*np.hanning(int(d*SR)),b['h']+2.6+i*1.05,.040)
for t0,k in ((1.2,.18),(1.9,.14),(4.35,.24),(5.6,.10),(8.1,.12)): x=bp(noise(.32,int(t0*10)),1500,7000)*np.hanning(int(.32*SR))*(.4+.6*np.abs(lp(noise(.32,3),60)*8).clip(0,1)); put(x,b['h']+t0,k)
put(paw('s',5),b['h']+4.5,.45)
x=np.tanh(M*1.3)/1.3; x=x[:int(END*SR)]; x/=np.abs(x).max()/.9; x[-int(.15*SR):]*=np.linspace(1,0,int(.15*SR))[:,None]
H='/home/claude/mysh'; w=wave.open(H+'/mix0.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
subprocess.run("cd %s; ffmpeg -y -v error -i mix0.wav -af loudnorm=I=-15:TP=-1.5:LRA=12 -ar 48000 mixa.wav; G=$(ffmpeg -hide_banner -i mixa.wav -af ebur128 -f null - 2>&1 | grep 'I:' | tail -1 | awk '{print -15-$2}'); ffmpeg -y -v error -i mixa.wav -af volume=${G}dB,alimiter=limit=.87:level=0 mix.wav; ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:|LRA:' | tail -3; ffmpeg -v error -y -i mix.wav -lavfi showspectrumpic=s=1400x420:legend=0:stop=9000 /tmp/sp.png; ffmpeg -v error -y -i mix.wav -lavfi showwavespic=s=1400x200 /tmp/wv.png; ffmpeg -v error -y -i /tmp/wv.png -i /tmp/sp.png -filter_complex vstack /tmp/s.png"%H,shell=True)
