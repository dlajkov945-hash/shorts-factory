"звук фильма: голос + своя музыка + эффекты (синтез и библиотека проекта)"
import sys,subprocess,json,numpy as np
sys.path.insert(0,'/home/claude/nemo/lib'); from syn import *; from syn import tick as tk
from tl import T as TT,W,S,END,K,CUT,EXTRA
A='/home/claude/sf-fresh/assets/'
def ld(p,sr=SR,af=None):
    c=['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-ac','2','-ar',str(sr),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
N=int((END+.4)*SR); vo=np.zeros((N,2)); fx=np.zeros((N,2)); mu=np.zeros((N,2)); amb=np.zeros((N,2))
def put(b,x,t,g=1.,pan=0.):
    if x.ndim==1: x=np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(b)-i); 
    if n>0: b[i:i+n]+=x[:n]*g
sf=lambda n:ld(A+'sfx/%s.mp3'%n)
def nm(x,db=-6): return x/np.abs(x).max()*10**(db/20)
# голос
v=ld('/home/claude/champ/vo/n.mp3',af='atempo=%.4f,highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-24dB:ratio=3:attack=6:release=120:makeup=3'%K)
c=int(CUT/K*SR); put(vo,v[:c],0); put(vo,v[c:],CUT/K+EXTRA); vo*=.16/np.sqrt((vo[np.abs(vo).max(1)>.01]**2).mean())
s={n:(a,a+d) for n,a,d in S}; g=np.random.default_rng(3)
# ---- музыка: до взрыва пульс и часы, после отмотки тёплая шкатулка
def seg(b,x,a,e,fi=.2,fo=.3,gg=1.):
    n=int((e-a)*SR); y=np.resize(x,(n,2)) if len(x)<n else x[:n]; y=y.copy(); f1=int(fi*SR); f2=int(fo*SR); y[:f1]*=np.linspace(0,1,f1)[:,None]; y[-f2:]*=np.linspace(1,0,f2)[:,None]; put(b,y,a,gg)
ms=nm(ld(A+'music/mystery.mp3'),-9); tn=nm(ld(A+'music/tense.mp3'),-9); dr=nm(ld(A+'music/dreamy.mp3'),-9); hp_=nm(ld(A+'music/happy.mp3'),-9)
seg(mu,ms,0,8.65,.02,.15,.50); seg(mu,hp_,8.7,11.75,.05,.12,.50); seg(mu,tn,11.8,31.0,.4,.03,.60); seg(mu,ms[int(4*SR):],34.3,38.3,.8,.3,.38); seg(mu,dr,40.35,END+.3,.4,1.2,.78)
bm=60/112
for i in range(int((31-15.5)/bm)): t=15.5+i*bm; u=(t-15.5)/15.5; put(mu,boom(.5,60,42,.35+.35*u),t)     # сердце
# ---- фон
hum=lp(noise(END+.4,4),170)*.05+.02*np.sin(2*np.pi*50*T(END+.4))+.012*np.sin(2*np.pi*100*T(END+.4)); m=np.zeros(len(hum)); tt=T(END+.4)
for n in('s1','s5','s8','s10'): a,e=s[n]; m+=np.clip((tt-a)/.08,0,1)*np.clip((e-tt)/.08,0,1)
amb+=(hum*m*1.6)[:N,None]
room=bp(noise(END+.4,8),200,1500)*.012; m=np.zeros(len(room))
for n in('s2','s4a','s4b','s4c','s10b','s12','s15'): a,e=s[n]; m+=np.clip((tt-a)/.1,0,1)*np.clip((e-tt)/.1,0,1)
amb+=(room*m)[:N,None]
# ---- эффекты
def crack(k=1.,seed=0,d=.5):
    r=np.random.default_rng(seed); n=int(d*SR); x=np.zeros(n)
    for _ in range(int(7+14*k)):
        i=int(r.exponential(.07)*SR); 
        if i<n-2400: L=2400; t=np.arange(L)/SR; F=r.uniform(2300,7800); x[i:i+L]+=np.sin(2*np.pi*F*t)*np.exp(-t*r.uniform(90,260))*r.uniform(.2,1)
    x+=np.r_[bp(noise(.03,seed),900,9000)*np.exp(-T(.03)*120),np.zeros(n-int(.03*SR))]*1.2; return x*.5*k
def clink(m=88,d=1.2): t=T(d); F=f(m); return sum(a*np.sin(2*np.pi*F*q*t)*np.exp(-dc*t) for q,a,dc in((1,1,5),(2.32,.6,8),(4.25,.35,14),(6.63,.2,22)))*env(len(t),.001,.1)*.3
def freeze(d,seed=1):
    r=np.random.default_rng(seed); n=int(d*SR); x=np.zeros(n)
    for _ in range(int(d*42)):
        i=r.integers(0,n-3000); t=np.arange(3000)/SR; x[i:i+3000]+=np.sin(2*np.pi*r.uniform(3500,9500)*t)*np.exp(-t*r.uniform(120,400))*r.uniform(.05,.5)**2
    return x*env(n,.3,.3)+bp(noise(d,seed),4000,9000)*.010*env(n,.5,.4)
pt=lambda n,t:s[n][0]+t
for h,k in((.82,.9),(1.55,.6),(2.35,.8)): put(fx,crack(k,int(h*10)),pt('s1',h),.62)
put(fx,boom(1.4,60,34),0,.35); put(fx,nm(sf('riser'),-10),.9,.18); put(fx,whoosh(.45,250,4200,.6),2.8,.5)
put(fx,nm(sf('creak'),-8),pt('s2',0),.16); put(fx,whoosh(.9,180,1800,.6,3),pt('s2',1.7),.30); put(fx,clink(86),pt('s2',2.95),.8); put(fx,nm(sf('thud'),-6),pt('s2',2.93),.35); put(fx,clink(83,.6),pt('s2',3.10),.22)
put(fx,whoosh(.7,120,900,.75,4),pt('s3',.15),.6); put(fx,nm(sf('thud'),-3),pt('s3',.76),.9); put(fx,boom(.8,80,45),pt('s3',.76),.5)
for t_ in(8.7,): put(fx,whoosh(.3,400,5000,.5,5),t_-.12,.35)
for t_,m_ in((8.95,90),(9.25,93),(9.7,88)): put(fx,clink(m_,.9),t_,.28,g.uniform(-.4,.4))
put(fx,nm(sf('pop'),-8),10.1,.5); 
for i,m_ in enumerate((84,88,91,96)): put(fx,bell(m_,1.4),10.86+i*.09,.22,(-.5,.1,.4,-.1)[i])
put(fx,whoosh(.4,200,2500,.6,6),11.55,.4); put(fx,freeze(3.6,2),11.85,1.3)
for i in range(9): put(fx,tk(.05,2600),11.95+i*.36*(1-.02*i),.32)     # часы бегут
put(fx,whoosh(.5,200,3200,.6,7),15.25,.4); put(fx,freeze(5.6,5),15.7,1.5); put(fx,boom(.9,70,38),15.5,.4)
for i in range(26): put(fx,np.sin(2*np.pi*(500+900*g.random())*T(.05)*(1+3*T(.05)))*np.exp(-T(.05)*60),15.6+g.random()*2.6,.05,g.uniform(-.5,.5))
put(fx,nm(sf('pop'),-8),pt('s6',3.02),.6); put(fx,nm(sf('creak'),-8),pt('s6',4.2),.22); put(fx,boom(.7,90,50),pt('s6',5.18),.75); put(fx,crack(.4,77),pt('s6',5.2),.4)
put(fx,whoosh(.4,220,3000,.6,8),21.7,.4); put(fx,nm(sf('pop'),-8),pt('s7',1.78),.6)
rl=lp(noise(1.6,9),320)*np.linspace(.2,1,int(1.6*SR))**1.5*env(int(1.6*SR),.2,.25); put(fx,rl,pt('s7',1.95),1.5); put(fx,nm(sf('thud'),-4),pt('s7',3.42),.45); put(fx,nm(sf('pop'),-8),pt('s7',4.02),.6)
for h,k in((.55,.9),(1.0,.7),(1.55,1.),(2.05,.7),(2.9,.8),(3.6,1.)): put(fx,crack(k,int(h*31)),pt('s8',h),.75); put(fx,boom(.35,95,60),pt('s8',h),.35)
r_=sf('riser'); r_=nm(r_[-int(2.6*SR):],-8); r_*=np.linspace(0,1,len(r_))[:,None]; put(fx,r_,31.05-len(r_)/SR,.42)
# взрыв: удар, звон, потом глухая замедленная тишина и медленные осколки
t0=31.05+.06; mu[int(30.99*SR):int(t0*SR)]*=0; put(fx,boom(3.2,120,26,1.25),t0,1.05); put(fx,bp(noise(.5,3),120,7000)*np.exp(-T(.5)*13),t0,1.1); put(fx,nm(sf('boom'),-3),t0,.7)
sh=np.zeros(int(3.2*SR)); r=np.random.default_rng(12)
for k in range(150):
    t=r.exponential(.55)
    if t<2.6: L=int(.6*SR); q=np.arange(L)/SR; i=int(t*SR); F=r.uniform(1300,5200)*(1-.12*min(1,t)); L=min(L,len(sh)-i); sh[i:i+L]+=(np.sin(2*np.pi*F*q)*np.exp(-q*r.uniform(9,26)))[:L]*r.uniform(.05,.4)*np.exp(-t*.9)
put(fx,reverb(sh,2.6,.5),t0,.42); lowair=bp(noise(3.,14),60,240)*env(int(3*SR),.3,.6); put(fx,lowair,t0+.15,1.1)
for i in range(5): put(fx,boom(.5,52,40,.5),t0+.75+i*.5,.55*(1-.1*i))
r=np.random.default_rng(5)
for k in range(10): put(fx,clink(r.integers(78,96),.5),34.15+r.exponential(.35),.16,r.uniform(-.6,.6))
for i in range(4): put(fx,nm(sf('clock'),-8)[:int(.5*SR)] if i<0 else tk(.06,1900),36.45+i*.5,.6)
put(fx,clink(80,1.6),37.2,.15)
# отмотка
rw=nm(sf('rewind'),-6); put(fx,rw[:int(2.0*SR)],38.40,.55); put(fx,nm(sf('glitch'),-8),38.36,.35); put(fx,whoosh(1.7,300,6000,.85,11),38.6,.4); rv=nm(fx[int(t0*SR):int((t0+1.2)*SR)][::-1].copy(),-10); put(fx,rv,39.05,.5)
put(fx,nm(sf('ding'),-10),40.36,.25)
# кухня
put(fx,whoosh(.5,200,1800,.8,12),pt('s12',2.65),.35)
def bucket(k=1): t=T(1.3); return sum(a*np.sin(2*np.pi*q*t+p)*np.exp(-d*t) for q,a,d,p in((238,1,7,0),(411,.8,9,1),(655,.6,11,2),(1040,.4,14,0),(1720,.3,19,1),(2630,.2,26,2)))*env(len(t),.001,.1)*.3*k
put(fx,bucket(1.2),pt('s12',3.17),.95); put(fx,nm(sf('thud'),-4),pt('s12',3.17),.5); put(fx,bucket(.5),pt('s12',3.45),.4)
r=np.random.default_rng(21)
for k in range(34): t=45.05+abs(r.normal(.12,.22)); put(fx,crack(.35,k,.12)+0,t,.5,r.uniform(-.5,.5)); put(fx,bucket(.25*r.random()),t,.35); put(fx,clink(r.integers(80,92),.25),t,.22)
def pour(d,seed=1):
    x=bp(noise(d,seed),350,4200)*.35; t=T(d); mod=1+.5*lp(noise(d,seed+1),14)*6; r=np.random.default_rng(seed); b=np.zeros(len(t))
    for _ in range(int(d*70)): i=r.integers(0,len(t)-2600); q=np.arange(2600)/SR; F=r.uniform(380,1500); b[i:i+2600]+=np.sin(2*np.pi*F*q*(1+2.2*q))*np.exp(-q*75)*r.uniform(.1,.5)
    return (x*np.clip(mod,.3,2)+b*.5)*env(len(t),.06,.12)
put(fx,pour(1.15,3),45.78,.55); sl=hp(noise(1.5,31),4200)*env(int(1.5*SR),.12,.3)*(.6+.4*np.abs(lp(noise(1.5,32),22))*8).clip(0,1.5); put(fx,sl,46.92,.17)
for k in range(24): put(fx,crack(.12,k+50,.08),46.98+r.random()*1.2,.4)
und=lp(noise(3.5,41),420)*env(int(3.5*SR),.15,.25); put(fx,und,48.42,.45); put(fx,whoosh(.4,150,900,.5,13),48.25,.4)
for k in range(30): i=48.6+r.random()*3; put(fx,np.sin(2*np.pi*(300+700*r.random())*T(.07)*(1+3*T(.07)))*np.exp(-T(.07)*45),i,.09,r.uniform(-.6,.6))
for i in range(int(1.2/.12)): put(fx,tk(.04,3000),52.0+i*.12,.16)
put(fx,nm(sf('ding'),-8),53.12,.4); put(fx,pour(.9,9)*np.linspace(1,.1,int(.9*SR)),53.35,.30)
for i,m_ in enumerate((79,83,86,91)): put(fx,bell(m_,2.0),54.72+i*.07,.20)
put(fx,whoosh(.4,300,4000,.6,14),55.5,.3); put(fx,clink(91,1.6),55.95,.5,-.3); put(fx,clink(95,1.5),56.0,.42,.3); fz=hp(noise(3.6,51),5200)*.05*env(int(3.6*SR),.2,.9); put(fx,fz,55.8,.7)
# ---- сведение: музыка уходит под голос
e=np.abs(vo).max(1); k=int(.03*SR); e=np.convolve(e,np.ones(k)/k,'same'); du=1-.52*np.clip(e/.06,0,1); du=lp(du,5); 
fxr=fx+reverb(fx*.5,1.3,.22)[:N]*.35 if True else fx
fd=1-.25*np.clip(e/.06,0,1)
mix=vo*1.0+mu*du[:,None]*.46+amb+np.tanh(fxr*.62)*fd[:,None]*.62
mix=np.tanh(mix*1.35)/1.35; mix/=np.abs(mix).max()/.89
import wave
w=wave.open('/home/claude/champ/mix0.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.clip(-1,1)*32767).astype('<i2').tobytes()); w.close()
subprocess.run("cd /home/claude/champ; ffmpeg -y -v error -i mix0.wav -af loudnorm=I=-14:TP=-1.2:LRA=11:linear=false -ar 48000 mix.wav; ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:|LRA:' | tail -3",shell=True)
