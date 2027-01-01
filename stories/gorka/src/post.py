"сборка горки: python3 post.py [кадр,кадр..]  без кадров = весь фильм в v.mp4"
import sys,os,subprocess,numpy as np,cv2,glob
from PIL import Image,ImageDraw,ImageFont
HERE='/home/claude/gorka'; W,Hh=1080,1920
HS=[3,6,12,25,50,100,200,400,800,1600]; HOLD=[.75,.35,.35,.4,.75,.9,1.0,1.2,1.5,2.5]; RIDE=[1.1,1.25,1.5,1.8,2.1,2.5,3.0,3.6,4.6,6.6]
KM=np.r_[np.arange(0,75,1.25),np.arange(75,90),np.arange(90,165,1.8),np.arange(165,273)].round().astype(int)
NF=[int(round((a+b)*30)) for a,b in zip(HOLD,RIDE)]+[99]; NF[9]=len(KM); RIDE[9]=(len(KM)-60)/30; HOLD[9]=2.0; ST=np.cumsum([0]+NF); TOT=int(ST[-1])
INF={}
def info(i):
    if i not in INF:
        p=HERE+'/fr/r%02d/info.npy'%i; INF[i]=np.load(p) if os.path.exists(p) else None
        if i==9 and len(INF[i])==273: INF[i]=INF[i][KM]
    return INF[i]
ss=lambda x,a,b:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
F1='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; F2='/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'; cache={}
def txt(s,f,z,col=(255,255,255)):
    k=(s,f,z,col)
    if k not in cache:
        ft=ImageFont.truetype(f,z); b=ft.getbbox(s); w,h=b[2]-b[0]+60,int(z*1.25)+60; sh=Image.new('L',(w,h),0); ImageDraw.Draw(sh).text((30-b[0],30),s,font=ft,fill=255); a=np.asarray(sh,np.float32)/255
        cache[k]=(a,np.clip(cv2.GaussianBlur(a,(0,0),9)*1.0,0,1)*.58,col)
    return cache[k]
def put(im,s,f,z,cx,cy,al=1,sc=1.,col=(255,255,255),anchor='m'):
    a,sh,c=txt(s,f,z,col)
    if sc!=1: a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR); sh=cv2.resize(sh,(a.shape[1],a.shape[0]))
    h,w=a.shape; x=int(cx-(w/2 if anchor=='m' else 30*sc if anchor=='l' else w-30*sc)); y=int(cy-h/2); x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(Hh,y+h)
    a=a[y0-y:y1-y,x0-x:x1-x,None]*al; sh=sh[y0-y:y1-y,x0-x:x1-x,None]*al; R=im[y0:y1,x0:x1]; R*=1-sh; R*=1-a; R+=a*np.array(c,np.float32)/255
rs=np.random.default_rng(7)
def fbm(seed,h=480,w=270):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); a=1
    for k in (4,8,16,32,64): o+=cv2.resize(r.random((k*2,k)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*a; a*=.62
    o-=o.min(); return o/o.max()
FB=[fbm(s) for s in range(4)]
yy,xx=np.mgrid[0:Hh,0:W].astype(np.float32); VX,VY=540.,905.
R0=np.sqrt(((xx-VX)/540)**2+((yy-VY)/960)**2); EDGE=np.clip((R0-.16)/.75,0,1)[...,None]
LG=np.zeros((Hh,W),np.uint8); cv2.fillPoly(LG,[np.array([[int(.33*W),int(.655*Hh)],[int(.70*W),int(.655*Hh)],[int(.99*W),Hh],[int(.0*W),Hh]])],255); LG=(cv2.GaussianBlur(LG,(0,0),38)/255.).astype(np.float32)[...,None]
VG=(1-.20*np.clip((np.sqrt(((xx-540)/620)**2+((yy-960)/1120)**2)-.62)/.6,0,1)**1.5)[...,None].astype(np.float32)
NP=520; PX=rs.uniform(-5,5,NP); PY=rs.uniform(-4.5,4,NP); PZ=rs.uniform(0,26,NP); PS=rs.uniform(.5,1.4,NP); ok=(np.hypot(PX,PY)>.75); PX,PY,PZ,PS=[q[ok] for q in (PX,PY,PZ,PS)]
VV=[np.cumsum(58*info(i)[:,1]/(info(i)[:,1]+45)/30) if info(i) is not None else None for i in range(10)]
def load(i,k):
    if i==9: k=int(KM[min(k,len(KM)-1)])
    p=HERE+'/fr/r%02d/%04d.png'%(i,k)
    if not os.path.exists(p):
        q=sorted(glob.glob(HERE+'/fr/r%02d/[0-9]*.png'%i)); 
        if not q: return np.full((Hh,W,3),.6,np.float32)
        p=min(q,key=lambda z:abs(int(z[-8:-4])-k))
    a=cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB).astype(np.float32)/255; a=cv2.resize(a,(W,Hh),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(a,(0,0),2.2); return np.clip(a+(a-b)*.55,0,1)
def nz(t,s): return sum(np.sin(t*f*6.283+s*p) for f,p in ((5.3,1.7),(8.1,2.9),(12.7,4.1)))/3
SNOW=np.array((.93,.96,1.0),np.float32)
def spray(im,b,seed,up=True):
    "b 0..1: снег закрывает объектив"
    if b<=0: return im
    N=cv2.resize(FB[seed%4],(W,Hh),interpolation=cv2.INTER_CUBIC); g=(yy/Hh) if up else 1-R0*.55
    f=N*.75+g*.55; th=1.45-1.55*b; m=np.clip((f-th)/.20,0,1)[...,None]; sh=(.86+.14*N)[...,None]; return im*(1-m)+SNOW*sh*m
def frame(F):
    i=int(np.searchsorted(ST,F,'right')-1); k=F-int(ST[i]); n=NF[i]; im=load(i,k); t=k/30
    if i<10:
        I=info(i); z,v=(I[min(k,len(I)-1)] if I is not None else (HS[i],0)); sp=min(1,v/95)
        if v>3:
            s=.018*sp+.055*max(0,min(1,(v-15)/120))
            if s>.004:
                ac=im.copy(); 
                for j in range(1,6): q=1+s*j/5; ac+=cv2.warpAffine(im,np.float32([[q,0,VX*(1-q)],[0,q,VY*(1-q)]]),(W,Hh),borderMode=cv2.BORDER_REFLECT)
                m=EDGE*(1-.96*LG); im=im*(1-m)+ac/6*m
            # снежная пыль навстречу
            D=VV[i][min(k,len(VV[i])-1)]; L=58*v/(v+45)/30*.55; Zp=(PZ-D)%26+.35; lay=np.zeros((Hh,W),np.float32); fp=880
            for x,y,zq,s_ in zip(PX,PY,Zp,PS):
                a=(VX+fp*x/zq,VY+fp*y/zq); b=(VX+fp*x/(zq+L),VY+fp*y/(zq+L))
                if not(-200<b[0]<W+200 and -200<b[1]<Hh+200): continue
                cv2.line(lay,tuple(int(c*16) for c in a),tuple(int(c*16) for c in b),float(min(1,.25+1.6/zq)*min(1,(26-zq)/8)),max(1,int(round(9*s_/zq))),cv2.LINE_AA,4)
            lay=cv2.GaussianBlur(lay,(0,0),1.3)[...,None]*(.25+.55*sp)*min(1,v/14)*(1-.75*LG); im=im*(1-lay*.8)+lay*.8
        if HS[i]>=800: 
            fog=float(np.exp(-((z-620)/62)**2))*.97; im=im*(1-fog)+SNOW*.97*fog
        # тряска
        A=(1.2+10*sp**1.2)*min(1,v/8); rot=.35*sp*nz(t,5.); q=1.018+.012*sp; M=cv2.getRotationMatrix2D((540,960),rot,q); M[0,2]+=A*nz(t,1.3); M[1,2]+=A*1.1*nz(t,2.2)+(7*np.exp(-((n-1-k)/3.)**2)); im=cv2.warpAffine(im,M,(W,Hh),borderMode=cv2.BORDER_REFLECT)
    # цвет
    im=np.clip(im,0,1); g=im.mean(2,keepdims=True); im=g+(im-g)*1.16; im=np.clip(im,0,1); im=im*(1-.34)+(im*im*(3-2*im))*.34; im=im*np.array((1.012,1.0,.992),np.float32); im*=VG
    if i<10: im=spray(im,float(ss(k,n-5.5,n-.5))*1.0,i)
    if i>0: im=spray(im,float(1-ss(k,-1.2,8 if i<10 else 13)),i-1,up=i<10)
    # цифры
    if i<10:
        new=max(0,1-k/7.); sc=1+.30*new**2; h_='%d m'%max(0,int(round(z))); put(im,h_,F1,104,540,300,sc=sc)
        if i>0 and k<max(20,HOLD[i]*30+4): al=float(ss(k,2,6)*(1-ss(k,max(15,HOLD[i]*30-2),max(20,HOLD[i]*30+4)))); w=txt(h_,F1,104)[0].shape[1]-60; put(im,'×2',F1,58,540+w/2+26,282,al=al,col=(255,214,92),anchor='l')
        if v>1.5: put(im,'%d km/h'%int(round(v*3.6)),F2,50,540,392,al=float(min(1,(v-1.5)/3)))
    else:
        a=float(ss(k,62,70))
        if a>0: put(im,'3200 m',F1,104,540,300,al=a,sc=1+.25*(1-a)); put(im,'×2',F1,58,540+(txt('3200 m',F1,104)[0].shape[1]-60)/2+26,282,al=a,col=(255,214,92),anchor='l')
    put(im,'лайков',F2,34,1080-54,1500,al=.38,anchor='r')
    r=np.random.default_rng(F); im=im+cv2.resize(r.normal(0,.005,(960,540)).astype(np.float32),(W,Hh),interpolation=cv2.INTER_LINEAR)[...,None]
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if len(sys.argv)>1:
        L=[int(x) for x in sys.argv[1].split(',')]; o=[cv2.resize(frame(f),(360,640),interpolation=cv2.INTER_AREA) for f in L]; cv2.imwrite('/tmp/p.jpg',cv2.cvtColor(np.hstack(o),cv2.COLOR_RGB2BGR),[1,92])
    else:
        from multiprocessing import Pool
        p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart %s/v.mp4'%HERE,shell=True,stdin=subprocess.PIPE); cv2.setNumThreads(1)
        with Pool(2) as P:
            for n,a in enumerate(P.imap(frame,range(TOT),chunksize=4)):
                p.stdin.write(a.tobytes())
                if n%100==0: print('монтаж',n,TOT,flush=True)
        p.stdin.close(); p.wait()
