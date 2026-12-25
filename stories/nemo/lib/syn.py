# свой синтезатор: никаких чужих сэмплов и платных сервисов
import numpy as np,subprocess,wave
SR=48000
def T(d): return np.arange(int(d*SR))/SR
def f(m): return 440*2**((m-69)/12)
def env(n,a=.005,r=.05):
    e=np.ones(n);A=max(1,int(a*SR));R=max(1,int(r*SR));e[:A]=np.linspace(0,1,A);e[-R:]*=np.linspace(1,0,R);return e
def bell(m,d=2.2,b=1.0):
    t=T(d);F=f(m);s=0
    for k,a,dc in((1,1,1.6),(2.0,.55,2.4),(2.98,.28*b,4),(4.07,.2*b,6),(5.43,.12*b,8),(6.8,.06*b,11)):
        if F*k<18000: s=s+a*np.sin(2*np.pi*F*k*t)*np.exp(-dc*t*(1+max(0,(m-72))/24))
    return s*env(len(t),.002,.1)*.5
def celesta(m,d=1.6):
    t=T(d);F=f(m);s=np.sin(2*np.pi*F*t)*np.exp(-3*t)+.32*np.sin(2*np.pi*F*4*t)*np.exp(-9*t)+.1*np.sin(2*np.pi*F*2*t)*np.exp(-5*t)
    return s*env(len(t),.002,.1)*.6
def marimba(m,d=1.0):
    t=T(d);F=f(m);s=np.sin(2*np.pi*F*t)*np.exp(-5.5*t)+.35*np.sin(2*np.pi*F*3.93*t)*np.exp(-18*t)+.12*np.sin(2*np.pi*F*9.2*t)*np.exp(-40*t)
    return s*env(len(t),.001,.05)*.75
def pluck(m,d=1.6,br=.5,seed=0):
    n=int(d*SR);p=int(SR/f(m));r=np.random.default_rng(seed+m).uniform(-1,1,p)
    k=max(1,int((1-br)*8));r=np.convolve(np.r_[r,r],np.ones(k)/k,'same')[:p]
    o=np.zeros(n);o[:p]=r
    from scipy.signal import lfilter
    x=np.zeros(n);x[:p]=r;a=np.zeros(p+2);a[0]=1;a[p]=-.4985;a[p+1]=-.4985
    return lfilter([1],a,x)*env(n,.001,.2)*.7
def pad(ms,d,det=.004,a=1.2,r=1.5,br=.35):
    t=T(d);L=np.zeros(len(t));R=np.zeros(len(t));g=np.random.default_rng(3)
    for m in ms:
        for k in(1,2,3,4):
            for sgn in(-1,1):
                ph=g.uniform(0,6.28);w=np.sin(2*np.pi*f(m)*k*(1+sgn*det*g.uniform(.4,1))*t+ph+.6*np.sin(2*np.pi*.13*t+ph))*(br**(k-1))
                L+=w*(.5+.4*sgn*g.uniform(0,1));R+=w*(.5-.4*sgn*g.uniform(0,1))
    e=env(len(t),a,r);return np.stack([L,R],1)*e[:,None]*.12/np.sqrt(len(ms))
def noise(d,seed=0): return np.random.default_rng(seed).standard_normal(int(d*SR))
def bp(x,lo,hi):
    from scipy.signal import butter,sosfilt
    return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,c,o=2):
    from scipy.signal import butter,sosfilt
    return sosfilt(butter(o,c,'low',fs=SR,output='sos'),x,axis=0)
def hp(x,c,o=2):
    from scipy.signal import butter,sosfilt
    return sosfilt(butter(o,c,'high',fs=SR,output='sos'),x,axis=0)
def whoosh(d=1.0,lo=200,hi=3500,pk=.6,seed=1):
    n=int(d*SR);x=noise(d,seed);t=np.linspace(0,1,n);out=np.zeros(n);K=14
    fr=lo*(hi/lo)**np.linspace(0,1,K)
    for i,c in enumerate(fr):
        w=np.exp(-((np.where(t<pk,t/pk,1-(t-pk)/(1-pk))*(K-1)-i)**2)/3);out+=bp(x,c*.7,min(c*1.4,20000))*w
    e=np.where(t<pk,(t/pk)**2,((1-t)/(1-pk))**1.6);return out*e*.5
def boom(d=2.2,f0=70,f1=32,k=1.0):
    t=T(d);ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-9*t))/SR
    return (np.sin(ph)*np.exp(-2.2*t)+.25*lp(noise(d,5),220)*np.exp(-7*t))*env(len(t),.002,.2)*.9*k
def tick(d=.05,c=3200,seed=2):
    t=T(d);return (np.sin(2*np.pi*c*t)*.5+bp(noise(d,seed),2000,9000)*.4)*np.exp(-90*t)
def reverb(x,d=2.4,wet=.3,pre=.015,dark=5000,seed=9):
    from scipy.signal import fftconvolve
    if x.ndim==1:x=np.stack([x,x],1)
    t=T(d);g=np.random.default_rng(seed);o=np.zeros((len(x)+len(t)+int(pre*SR),2))
    for c in(0,1):
        ir=lp(g.standard_normal(len(t)),dark)*np.exp(-6.9*t/d);ir/=np.sqrt((ir**2).sum())
        y=fftconvolve(x[:,c],ir);o[int(pre*SR):int(pre*SR)+len(y),c]+=y*wet
    o[:len(x)]+=x*(1-wet*.4);return o
class Mix:
    def __init__(s,d): s.n=int(d*SR);s.b=np.zeros((s.n+SR*6,2));s.w=np.zeros((s.n+SR*6,2))
    def add(s,x,t,g=1,pan=0,send=0):
        if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4)*1.414,x*np.sin((pan+1)*np.pi/4)*1.414],1)
        i=int(t*SR)
        if i<0: x=x[-i:];i=0
        e=min(len(x),len(s.b)-i)
        if e<=0:return
        s.b[i:i+e]+=x[:e]*g
        if send: s.w[i:i+e]+=x[:e]*g*send
    def save(s,p,rev=2.6,wet=.9,dark=5500,lufs=-14,fadeout=.4,fadein=.01):
        y=s.b.copy();r=reverb(s.w,rev,1.0,dark=dark)-0;r=r[:len(y)] if len(r)>=len(y) else np.pad(r,((0,len(y)-len(r)),(0,0)))
        y=(y+r*wet)[:s.n];e=env(s.n,fadein,fadeout);y*=e[:,None]
        y=hp(y,28);y/=np.abs(y).max()+1e-9
        y=np.tanh(y*1.6)/np.tanh(1.6)
        d=(y*.89*32767).astype('<i2');q=p+'.raw.wav'
        w=wave.open(q,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(d.tobytes());w.close()
        import json,re
        o=subprocess.run(['ffmpeg','-hide_banner','-i',q,'-af',f'loudnorm=I={lufs}:TP=-1.2:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
        j=json.loads(o[o.rindex('{'):o.rindex('}')+1])
        g=lufs-float(j['input_i'])
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',q,'-af',f'volume={g}dB,alimiter=limit=0.86:level=false:attack=3:release=60','-ar','48000',p],check=True)
        import os;os.remove(q);print('звук',p,'было',j['input_i'],'стало ~',lufs)
