"звук мышки: только настоящие записи (CC0, freesound через ESC-50), без синтеза и без музыки"
import numpy as np,subprocess,wave
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
SR=48000; A='/home/claude/esc/audio/'; S=dict(a=2.4,b=5.0,c=2.7,d=6.2,e=1.6,f=5.5,g=3.3,h=9.2); B={}; x0=0
for k in 'abcdefgh': B[k]=x0; x0+=S[k]
END=x0; N=int((END+1)*SR); M=np.zeros((N,2)); WET=np.zeros((N,2)); R=np.random.default_rng(4)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x,axis=0); lp=lambda x,a:sosfilt(butter(2,a,'low',fs=SR,output='sos'),x,axis=0); hp=lambda x,a:sosfilt(butter(2,a,'high',fs=SR,output='sos'),x,axis=0)
def rec(f,a=0,b=5,rate=1.,hpf=60):
    "кусок записи a..b сек, rate>1 выше и быстрее"
    r=subprocess.run(['ffmpeg','-v','error','-i',A+f+'.wav','-af','asetrate=%d,aresample=%d'%(44100*rate,SR),'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; x=np.frombuffer(r,np.float32).astype(float); x=x[int(a/rate*SR):int(b/rate*SR)]; x=hp(x,hpf); return x/max(1e-6,np.abs(x).max())
def fade(x,a=.01,r=.05): x=x.copy(); a=max(1,int(a*SR)); r=max(1,int(r*SR)); x[:a]*=np.linspace(0,1,a)[:len(x[:a])]; x[-r:]*=np.linspace(1,0,r)[-len(x[-r:]):]; return x
def put(x,t,k=1.,pan=0.,wet=.25):
    x=np.stack([x*min(1,1-pan),x*min(1,1+pan)],1); i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: M[i:i+n]+=x[:n]*k; WET[i:i+n]+=x[:n]*k*wet
def loop(x,d,cf=.35):
    c=int(cf*SR); o=np.zeros(int(d*SR)+len(x)); i=0; y=x.copy(); y[:c]*=np.sqrt(np.linspace(0,1,c)); y[-c:]*=np.sqrt(np.linspace(1,0,c))
    while i<int(d*SR): o[i:i+len(y)]+=y; i+=len(y)-c
    return o[:int(d*SR)]
ti=np.arange(N)/SR; b=B; cur=lambda P:np.interp(ti,[p[0] for p in P],[p[1] for p in P])
def bed(x,P,pan=0.):
    x=x[:N]*cur(P)[:len(x)]; M[:len(x)]+=np.stack([x*min(1,1-pan),x*min(1,1+pan)],1)
# воздух комнаты (тихий фон живой записи) и часы на стене
air=lp(loop(rec('4-198962-A-25',.15,.45),END+1,.1),900); air/=np.abs(air).max(); bed(air,[(0,.010),(2,.022),(b['g']-.4,.022),(b['g'],.010),(END,.008)])
clk=loop(rec('3-170377-A-38',0,4.98,1,150),END+1,.02)
bed(clk,[(0,.05),(1.8,.06),(2.5,.17),(b['c'],.13),(b['f']+.4,.20),(b['f']+1.5,.16),(b['g']-.5,.13),(b['g']-.1,.035),(END,.03)],.25)
# отдельные касания из записи мягкой клавиатуры: лапки по дереву
def taps(f,lo,hi,rate):
    x=bp(rec(f,0,5,rate),lo,hi); e=np.sqrt(np.convolve(x**2,np.ones(240)/240,'same')); from scipy.signal import find_peaks; pk,_=find_peaks(e,height=np.percentile(e,70),distance=int(.075*SR)); o=[]
    for i in pk: q=x[max(0,i-int(.012*SR)):i+int(.060*SR)]; o.append(fade(q/np.abs(q).max(),.003,.04)) if len(q)>int(.05*SR) else None
    return o
WD=taps('1-79711-A-32',500,7500,1.25); W2=taps('4-177243-A-32',300,5200,1.05); CL=[fade(x,.008,.05) for x in taps('5-234855-A-25',250,6000,1.9)]
print('касаний',len(WD),len(W2),len(CL))
def run(a,z,f0,f1,kind,k):
    t=a; n=0; P=dict(w=WD,s=W2,c=CL)[kind]
    while t<z:
        q=(t-a)/(z-a); f=f0+(f1-f0)*q; v=.75+.25*np.sin(q*np.pi)
        for j,dt in enumerate((0,.034)): x=P[R.integers(len(P))]; put(x*R.uniform(.55,1),t+dt+R.uniform(-.006,.006),k*v*(1,.65)[j],((-.22,.22)[(n+j)%2]),.3)
        t+=1/f*R.uniform(.92,1.08); n+=1
run(.75,2.3,3.5,5,'w',.30); run(b['b']+1.35,b['b']+4.75,6,11,'w',.42); run(b['c']+.1,b['c']+2.3,8,9,'c',.50); run(b['d']+.3,b['d']+2.3,7,8,'s',.34); run(b['d']+4.5,b['d']+6.1,7,10,'s',.34); run(b['f']+2.0,b['f']+4.9,10,13,'w',.46); run(b['g']+.15,b['g']+.5,5,4,'s',.16); run(b['h']+.3,b['h']+2.0,4,3.5,'s',.18)
# кот спит: живой храп, ближе, когда выглядываем
sn=bp(rec('5-234145-A-28',2.15,3.45,1.08,70),130,4200); sn/=np.abs(sn).max(); 
for t,k in ((-.25,.20),(1.55,.34),(3.45,.48),(5.5,.30)): put(fade(sn,.25,.3),t,k,-.45,.35)
# дыхание мышки: быстрое, тихое (запись испуганного дыхания, ускорена)
br=hp(rec('3-112557-A-23',2.3,3.9,1.75,500),600); b2=hp(rec('3-166125-A-23',1.0,2.0,1.8,500),600)
def breath(a,z,k,step=.95):
    t=a; n=0
    while t<z: put(fade((br,b2)[n%2],.05,.12),t,k,0,.1); t+=step; n+=1
breath(.1,2.2,.050,1.1); breath(b['b']+.2,b['b']+1.3,.075,.85); breath(b['c']+.2,b['d']+.5,.07,.8); breath(b['f']+.5,b['f']+2.0,.12,.72); breath(b['g']+.1,b['h']+1.0,.11,.72); breath(b['h']+5.5,END-.6,.07,1.3)
# сыр: шуршание и надкус
eat=rec('5-204114-A-29',1.85,2.35,1.5,300); put(fade(eat,.01,.1),b['d']+2.95,.26); put(fade(rec('3-169907-A-29',1.95,2.5,1.6,300),.01,.12),b['d']+4.0,.30); put(fade(CL[0]),b['d']+3.1,.3)
# прыжок: взмах ткани, приземление (деревянный стук)
cloth=bp(rec('5-234855-A-25',3.85,4.35,1.3,150),200,5000); put(fade(cloth,.05,.2),b['e']+.50,.34)
th=lp(rec('1-103995-A-30',0,.25,.75,50),1500); put(fade(th,.002,.15),b['f']+.02,.62); put(fade(WD[1]),b['f']+.03,.5); put(fade(WD[2]),b['f']+.07,.4)
# кота нет: половицы скрипят под тяжёлыми лапами
cr=rec('2-123712-A-33',0,.62,.72,90); cr2=rec('2-123712-A-33',3.6,4.25,.66,90); cr3=rec('2-123712-A-33',4.6,4.95,.7,90)
put(fade(cr,.03,.25),b['f']+1.05,.34,-.6,.5); put(fade(cr2,.03,.25),b['f']+2.35,.46,-.35,.5); put(fade(cr3,.02,.2),b['f']+3.35,.50,-.1,.5); put(fade(cr,.02,.25),b['f']+4.1,.55,.1,.5)
step=lp(rec('4-198962-A-25',2.45,2.8,.62,45),700)
for i,(t,k) in enumerate(((1.75,.35),(2.45,.45),(3.05,.55),(3.6,.68),(4.1,.80),(4.5,.9))): put(fade(step,.004,.15),b['f']+t,k,-.3+.07*i,.4)
put(fade(th,.002,.2),b['f']+4.86,.95,0,.4); put(fade(bp(rec('1-155858-A-25',3.95,4.5,.8,60),80,3500),.003,.3),b['f']+4.86,.75,0,.4)   # лапа бьёт в стену у самой норки
# норка: кот сопит в дырку, глаз, шипение
sf=rec('5-261464-A-23',0,2.3,1.0,120); put(fade(bp(sf,150,3800),.35,.5),b['g']+1.15,.42,.15,.2); hs=rec('3-146972-A-5',.05,1.5,.95,120); put(fade(bp(hs,200,8000),.06,.7),b['g']+2.28,.40,.1,.35)
# гнездо: солома, сопение малышей
st=bp(rec('1-17808-A-12',0,5,1.3,700),900,9000)
for t,d,k in ((b['g']+2.9,1.1,.30),(b['h']+1.0,1.0,.36),(b['h']+2.5,.5,.14),(b['h']+3.7,.9,.36),(b['h']+5.0,.6,.22),(b['h']+7.2,.5,.14)): s=int(R.uniform(0,2)*SR); put(fade(st[s:s+int(d*SR)],.15,.35),t,k)
pu=hp(rec('2-95567-A-23',0,2.4,2.1,700),800)
for i in range(7): put(fade(pu,.12,.25),b['h']+1.6+i*1.08,.15*(1 if i<5 else .85),(-.3,.25)[i%2],.05)
put(fade(CL[2]),b['h']+4.25,.35); put(fade(eat[:int(.12*SR)]),b['h']+4.3,.2)
# живая комната: короткое отражение
ir=R.standard_normal((int(.38*SR),2))*np.exp(-np.arange(int(.38*SR))/SR*15)[:,None]; ir=lp(ir,4200); ir/=np.sqrt((ir**2).sum(0)); W_=np.stack([fftconvolve(WET[:,c],ir[:,c])[:N] for c in (0,1)],1); x=M+W_*.9
x=np.tanh(x*1.15)/1.15; x=x[:int(END*SR)]; x/=np.abs(x).max()/.9; x[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None]
H='/home/claude/mysh2'; w=wave.open(H+'/mix0.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
subprocess.run("cd %s; ffmpeg -y -v error -i mix0.wav -af loudnorm=I=-16:TP=-1.5:LRA=14 -ar 48000 mixa.wav; G=$(ffmpeg -hide_banner -i mixa.wav -af ebur128 -f null - 2>&1 | grep 'I:' | tail -1 | awk '{print -16-$2}'); ffmpeg -y -v error -i mixa.wav -af volume=${G}dB,alimiter=limit=.87:level=0 mix.wav; ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:|LRA:' | tail -3; ffmpeg -v error -y -i mix.wav -lavfi showspectrumpic=s=1400x420:legend=0:stop=10000 /tmp/sp.png; ffmpeg -v error -y -i mix.wav -lavfi showwavespic=s=1400x200 /tmp/wv.png; ffmpeg -v error -y -i /tmp/wv.png -i /tmp/sp.png -filter_complex vstack /tmp/s.png"%H,shell=True)
print({k:round(v,1) for k,v in B.items()},END)
