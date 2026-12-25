"""Сборка: шоты -> 1080x1920, свечение, цвет, зерно, счётчик, субтитры по словам, отмотка, метка"""
import sys,subprocess,math,json,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from tl import S,W as WORDS,END
FPS=30; OW,OH=1080,1920; D='/home/claude/champ/'
IN='/usr/share/fonts/opentype/inter/'; F=lambda n,s:ImageFont.truetype(IN+n+'.otf',s)
MONO=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',30)
fB=F('InterDisplay-SemiBold',50); fS=F('Inter-Medium',24); fH=F('InterDisplay-Bold',33); fW=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf',24)
SH={n:(a,d) for n,a,d in S}
class Rd:
    def __init__(s,n):
        s.n=n; s.p=subprocess.Popen(['ffmpeg','-v','error','-i',D+'shots/%s.mkv'%n,'-f','rawvideo','-pix_fmt','rgb48le','-'],stdout=subprocess.PIPE); s.last=None
    def get(s):
        b=s.p.stdout.read(720*1280*6)
        if len(b)==720*1280*6: s.last=np.frombuffer(b,np.uint16).reshape(1280,720,3)
        return s.last
def load(n): 
    r=Rd(n); o=[]
    for _ in range(int(round(SH[n][1]*FPS))): o.append(r.get().copy())
    return o
def sm(x,a,b): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
# --- цвет по сценам: (экспозиция, контраст, насыщ, тепло, свечение)
G={'s1':(1.24,1.10,1.08,-.006,.35),'s5':(1.24,1.10,1.08,-.006,.35),'s8':(1.22,1.12,1.08,-.004,.5),'s9':(1.26,1.12,1.12,-.004,.55),'s10':(1.18,1.10,1.10,0,.35),
   's2':(1.22,1.08,1.08,.004,.75),'s3':(1.22,1.08,1.08,.004,.75),'s4a':(1.42,1.06,1.08,.004,1.1),'s4b':(1.26,1.06,1.06,.004,.4),'s4c':(1.50,1.06,1.10,.004,1.5),'s10b':(1.32,1.06,1.06,.004,1.0),'s15':(1.38,1.07,1.08,.004,1.0),
   's6':(1.20,1.08,1.12,-.002,.7),'s7':(1.22,1.10,1.05,0,.5),'s12':(1.18,1.08,1.06,.002,.7),'s13a':(1.14,1.10,1.06,0,.4),'s13b':(1.12,1.10,1.06,0,.4),'s13c':(1.14,1.10,1.06,0,.4),'s14a':(1.12,1.10,1.10,-.002,.4),'s14b':(1.18,1.08,1.08,.002,.7)}
yy,xx=np.mgrid[0:1280,0:720].astype(np.float32); VG=(1-.30*np.clip(np.hypot((xx-360)/520,(yy-640)/860)-.45,0,1)**1.6)[...,None].astype(np.float32)
def grade(im,n):
    e,c,sa,w,gl=G[n]; x=im.astype(np.float32)/65535; x=x*e
    # мягкая полка в светах
    x=np.where(x>.8,.8+.2*np.tanh((x-.8)/.28),x); x=(x-.42)*c+.42; l=x@np.array([.21,.72,.07],np.float32); x=l[...,None]+(x-l[...,None])*sa
    x[...,0]+=w; x[...,2]-=w
    warm=n not in('s1','s5','s6','s8','s9','s10','s14a'); hl=np.clip(x.max(2)-.90,0,.3)*(7.5 if warm else 3.0); s=cv2.resize(hl,(180,320),interpolation=cv2.INTER_AREA); h=s[...,None]*(np.array([1.,.60,.24],np.float32) if warm else np.array([.80,.92,1.],np.float32))
    b=cv2.GaussianBlur(h,(0,0),4)*.6+cv2.GaussianBlur(h,(0,0),14)*.5; b=cv2.resize(b,(720,1280),interpolation=cv2.INTER_LINEAR); x=x+b*gl*.55*(1-.5*np.clip(x,0,1)); return x*VG
def frame720(raw,n): return np.clip(grade(raw,n),0,1.2)
def up(x):
    x=x[8:-8,5:-5]; y=cv2.resize(x,(OW,OH),interpolation=cv2.INTER_CUBIC); b=cv2.GaussianBlur(y,(0,0),1.6); return y+(y-b)*.38
# --- состояние счётчика: (часы, температура, цвет)
def lerp(a,b,t): return a+(b-a)*min(1,max(0,t))
def hhmm(m): m=int(m)%1440; return '%02d:%02d'%(m//60,m%60)
def hud(t):
    a=lambda n:SH[n][0]
    if t<a('s2'): m=1429; T_=-16
    elif t<a('s4a'): m=1080+ (5 if t>a('s3')+.9 else 0); T_=22
    elif t<a('s5'): m=1088+70*min(1,(t-a('s4a'))/1.4)+max(0,t-a('s4b'))*13; T_=lerp(21.4,12,(t-a('s4a'))/3.1)
    elif t<a('s6'): m=lerp(1180,1260,(t-a('s5'))/3.3); T_=lerp(12,-7,(t-a('s5'))/3.3)
    elif t<a('s7'): m=lerp(1260,1365,(t-a('s6'))/6.2); T_=lerp(-7,-10,(t-a('s6'))/6.2)
    elif t<a('s8'): m=lerp(1365,1420,(t-a('s7'))/4.8); T_=lerp(-10,-15,(t-a('s7'))/4.8)
    elif t<a('s9')+.06: m=lerp(1420,1430,(t-a('s8'))/3.9); T_=-16
    elif t<a('rew'): m=1430; T_=None
    elif t<a('s12'): k=sm(t,a('rew')+.15,a('rew')+1.85); m=lerp(1430,1080,k); T_=lerp(-16,22,k)
    elif t<a('s14a'): m=1080+(t-a('s12'))*.25; T_=22
    elif t<a('s15'): k=(t-a('s14a'))/ (a('s14b')+1.5-a('s14a')); m=lerp(1083,1098,k); T_=22-15*min(1,max(0,k))**.8
    else: m=1439; T_=7
    return m,T_
def tcol(T_): return (255,120,96) if T_ is None else (110,214,255) if T_<=0 else (150,232,190) if T_<=8 else (255,206,140)
def hudlayer(t):
    m,T_=hud(t); im=Image.new('RGBA',(OW,150),(0,0,0,0)); d=ImageDraw.Draw(im); a=int(255*sm(t,.0,.25))
    d.text((64,86),hhmm(m),font=MONO,fill=(255,255,255,235*a//255),anchor='lm'); d.text((64,54),'31 декабря',font=fS,fill=(255,255,255,165*a//255),anchor='lm')
    c=tcol(T_); s=('%+d°'%round(T_)).replace('-','−') if T_ is not None else 'РАЗБИТА'
    d.text((OW-64,86),s,font=MONO,fill=(*c,255*a//255),anchor='rm'); d.text((OW-64,54),'в бутылке' if T_ is not None else 'бутылка',font=fS,fill=(255,255,255,165*a//255),anchor='rm')
    sh=Image.new('RGBA',im.size,(0,0,0,0)); A=np.array(im); src=A[...,3].astype(np.float32); al=np.maximum(cv2.GaussianBlur(src,(0,0),5)*.95,np.minimum(cv2.GaussianBlur(cv2.dilate(src,np.ones((25,45),np.uint8)),(0,0),16)*.62,135)); al*=np.clip((150-np.arange(al.shape[0],dtype=np.float32))/36,0,1)[:,None]; B=np.zeros_like(A); B[...,3]=al.clip(0,255); return np.array(Image.alpha_composite(Image.fromarray(B),im))
# --- субтитры: по 2–4 слова, текущее слово в тонкой рамке
def groups():
    g=[];cur=[]
    for w in WORDS:
        cur.append(w); e=w[0][-1] in '.,!?' or w[0].endswith('...')
        if e or len(cur)>=4 or sum(len(q[0]) for q in cur)>21: g.append(cur); cur=[]
    if cur: g.append(cur)
    # одиночные предлоги не оставляем в хвосте
    for i in range(len(g)-1):
        while len(g[i])>1 and len(g[i][-1][0])<=3 and g[i][-1][0][-1] not in '.,!?': g[i+1].insert(0,g[i].pop())
    return g
GR=groups(); CY=1478
def cap(t):
    for i,g in enumerate(GR):
        nx=GR[i+1][0][1] if i+1<len(GR) else END; e=min(g[-1][2]+.35,nx)
        if g[0][1]-.04<=t<e: break
    else: return None
    im=Image.new('RGBA',(OW,150),(0,0,0,0)); d=ImageDraw.Draw(im); tx=[w[0].rstrip('.,') if not w[0].endswith('?') else w[0] for w in g]; sp=17; ws=[d.textlength(x,font=fB) for x in tx]; x=(OW-sum(ws)-sp*(len(ws)-1))/2; out=sm(t,e-.10,e)
    for (w,a,b),s,q in zip(g,tx,ws):
        if t>=a-.04:
            k=sm(t,a-.04,a+.08); act=t<b+.03 or w is g[-1][0]; al=int(255*k*(1-out)*(1 if act else .72)); y=78+(1-k)*12
            if act and t<b+.12:
                bx=(x-12,y-36,x+q+12,y+36); d.rectangle(bx,fill=(10,16,22,int(96*k*(1-out))),outline=(120,226,255,int(220*k*(1-out))),width=2)
                for cx in(bx[0],bx[2]):
                    for cy in(bx[1],bx[3]): d.rectangle((cx-3,cy-3,cx+3,cy+3),fill=(235,250,255,int(255*k*(1-out))))
            d.text((x,y),s,font=fB,fill=(255,255,255,al),anchor='lm')
        x+=q+sp
    A=np.array(im); pl=np.zeros(A.shape[:2],np.float32); shown=[(w,q) for w,q in zip(g,ws) if t>=w[1]-.04]; x0=int((OW-sum(ws)-sp*(len(ws)-1))/2); x1=int(x0+sum(ws)+sp*(len(ws)-1)); k0=sm(t,g[0][1]-.04,g[0][1]+.10); cv2.rectangle(pl,(x0-26,40),(x1+26,116),206*(1-out)*k0,-1); pl=cv2.GaussianBlur(pl,(0,0),12); al=np.maximum(cv2.GaussianBlur(A[...,3].astype(np.float32),(0,0),7)*.85,pl); B=np.zeros_like(A); B[...,3]=al.clip(0,255); return np.array(Image.alpha_composite(Image.fromarray(B),im))
def over(x,la,y):
    a=la[...,3:].astype(np.float32)/255; h=la.shape[0]; x[y:y+h]=x[y:y+h]*(1-a)+la[...,:3].astype(np.float32)/255*a
def mark():
    im=Image.new('RGBA',(OW,60),(0,0,0,0)); ImageDraw.Draw(im).text((OW-64,30),'лайков',font=fW,fill=(255,255,255,92),anchor='rm'); return np.array(im)
MK=mark(); TRI=None
def rewicon(t):
    im=Image.new('RGBA',(OW,140),(0,0,0,0)); d=ImageDraw.Draw(im); a=int(255*(.55+.45*(math.sin(t*14)>0)))
    for k in(0,1): x=64+k*50; d.polygon([(x+48,25),(x+48,95),(x,60)],fill=(255,255,255,a))
    return np.array(im)
def cta(t):
    a=SH['s15'][0]; k=sm(t,a+.35,a+.75)
    if k<=0: return None
    im=Image.new('RGBA',(OW,160),(0,0,0,0)); d=ImageDraw.Draw(im); s='Скинь другу'; q=d.textlength(s,font=fH); w=q+112; x=(OW-w)/2; y=80+(1-k)*14; A=int(255*k)
    d.rounded_rectangle((x,y-40,x+w,y+40),40,fill=(12,18,24,int(120*k)),outline=(255,255,255,int(190*k)),width=2); px=x+34
    d.polygon([(px,y-17),(px+38,y),(px,y+17),(px+9,y)],fill=(120,226,255,A)); d.text((px+56,y),s,font=fH,fill=(255,255,255,A),anchor='lm'); return np.array(im)
rng=np.random.default_rng(1); GN=[cv2.resize(rng.standard_normal((960,540)).astype(np.float32),(OW,OH),interpolation=cv2.INTER_LINEAR)*.011 for _ in range(6)]
def rewind_src():
    "что мелькает при отмотке: взрыв задом наперёд, трещины, разрез, комната, дверца"
    o=[]
    for n,st,q in(('s10',3,8),('s9',5,17),('s8',9,9),('s7',14,8),('s6',20,9),('s5',12,8),('s2',14,9)):
        f=list(range(0,int(round(SH[n][1]*FPS))))[::-1]; f=f[::max(1,len(f)//q)][:q]; o+=[(n,i) for i in f]
    return o[:int(round(SH['rew'][1]*FPS))+8]
def glitch(x,t,k):
    h,w=x.shape[:2]; r=np.random.default_rng(int(t*30)); y=x.copy(); y=cv2.GaussianBlur(y,(1,0) if 0 else (31,1),0)*.55+y*.45
    for _ in range(int(5+9*k)):
        a=r.integers(0,h-20); b=a+r.integers(4,70); dx=int(r.normal(0,46*k)); y[a:b]=np.roll(y[a:b],dx,1)
    s=int(6+12*k); y[...,0]=np.roll(y[...,0],s,1); y[...,2]=np.roll(y[...,2],-s,1); band=int((t*2.6%1)*h); y[max(0,band-46):band+46]*=1.22; y[max(0,band-46):band+46]+=r.random((len(y[max(0,band-46):band+46]),w,1)).astype(np.float32)*.16
    y*=(1-.10*(np.arange(h)%4<2))[:,None,None].astype(np.float32); return y
def build(frames=None,still=None):
    n=int(round(END*FPS)); cur=None; R=None
    if frames is None:
        ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(OW,OH),'-r','30','-i','-','-i',D+'mix.wav','-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t','%.3f'%END,'-movflags','+faststart',D+'champ.mp4'],stdin=subprocess.PIPE)
    RW=None; cache={}
    for f in (range(n) if frames is None else frames):
        t=f/FPS; nm=[q for q,a,d in S if a-1e-6<=t+1e-4][-1]; i=int(round((t-SH[nm][0])*FPS))
        if nm=='rew':
            if RW is None: RW=rewind_src(); cache={}
            q,j=RW[min(i,len(RW)-1)]
            if q not in cache: cache.clear(); cache[q]=load(q)
            k=.35+.65*math.sin(math.pi*min(1,i/58)); x=up(glitch(frame720(cache[q][min(j,len(cache[q])-1)],q),t,k))
        else:
            if frames is None:
                if cur!=nm: R=Rd(nm); cur=nm
                raw=R.get()
            else:
                if nm not in cache: cache.clear(); cache[nm]=load(nm)
                raw=cache[nm][min(i,len(cache[nm])-1)]
            x=up(frame720(raw,nm))
            if nm=='s9' and i<9: fl=[0,0,1.0,.62,.36,.2,.1,.05,.02][i]; x=x*(1+.8*fl)+fl*.55*np.array([.86,.94,1],np.float32)
            if nm=='s9' and 2<=i<14: q_=math.exp(-(i-2)/4); M=np.float32([[1+.03*q_,0,-16*q_+14*q_*math.sin(i*2.7)],[0,1+.03*q_,-28*q_+14*q_*math.cos(i*3.3)]]); x=cv2.warpAffine(x,M,(OW,OH),borderMode=cv2.BORDER_REPLICATE)
        g=GN[f%6]; x=x+(np.roll(g,(f*37)%400,0))[...,None]
        # затемнение под надписями
        over(x,hudlayer(t),52); over(x,MK,1770)
        if nm=='rew': over(x,rewicon(t),210)
        c=cap(t); 
        if c is not None: over(x,c,CY-78)
        c=cta(t)
        if c is not None and t<END-.02: over(x,c,238)
        o=(x.clip(0,1)*255+.5).astype(np.uint8)
        if frames is None: ff.stdin.write(o.tobytes())
        else: cv2.imwrite(D+'pv/post_%05d.jpg'%f,o[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,93])
    if frames is None: ff.stdin.close(); ff.wait()
if __name__=='__main__':
    build(None if sys.argv[1]=='all' else [int(round(float(q)*FPS)) for q in sys.argv[1].split(',')])
