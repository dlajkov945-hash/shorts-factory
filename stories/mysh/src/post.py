"сборка мышки: python3 post.py [кадры] -> v.mp4. Без текста"
import sys,os,glob,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
HERE='/home/claude/mysh'; W,H=1080,1920; O='abcdefgh'; S=dict(a=2.6,b=5.7,c=3.5,d=5.6,e=1.55,f=5.1,g=2.3,h=10.2)
NF=[int(round(S[k]*30)) for k in O]; ST=np.cumsum([0]+NF); TOT=int(ST[-1])
ss=lambda x,a,b:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.34*np.clip((np.sqrt(((xx-540)/640)**2+((yy-960)/1130)**2)-.55)/.65,0,1)**1.4)[...,None]
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf',34); q=Image.new('L',(W,60),0); ImageDraw.Draw(q).text((W-54,30),'лайков',font=f,fill=255,anchor='rm'); MK=(np.asarray(q,np.float32)/255*.34)[...,None]
def lid(c):  # c 0 открыт .. 1 закрыт
    u=(xx-540)/900; top=-80+c*1120-170*(1-u*u)*(1-c)*0+ -260*(1-c)+ (u*u)*260*(c); bot=2000+260*(1-c)-c*900-(u*u)*200*c
    m=np.minimum(np.clip((yy-top)/90+.5,0,1),np.clip((bot-yy)/90+.5,0,1)); return m[...,None]
BL={'a':[(0,-.1,.55)],'b':[],'d':[(2.55,.07,.13)],'g':[],'h':[(5.9,.08,.16),(8.75,.10,.20)]}
def frame(F):
    i=int(np.searchsorted(ST,F,'right')-1); g=O[i]; k=F-int(ST[i]); p=HERE+'/fr/%s/%04d.png'%(g,k); t=k/30
    if not os.path.exists(p):
        qq=sorted(glob.glob(HERE+'/fr/%s/[0-9]*.png'%g)) or sorted(glob.glob(HERE+'/pv/%s_*.png'%g)); p=min(qq,key=lambda z:abs(int(z[-8:-4])-k))
    a=cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB).astype(np.float32)/255; a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(a,(0,0),2.2); im=np.clip(a+(a-b)*.5,0,1)
    if g=='a': im=im**(1-.14*float(1-ss(t,1.7,2.6)))
    if g=='f': e=float(ss(t,3.9,4.5)); im=im**(1-.34*e)*(1+.15*e)
    if g=='g': e=float(1-ss(t,.0,.85)); im=im*(1-.62*e)
    hi=cv2.GaussianBlur(np.clip(cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA)-.72,0,1),(0,0),9); im=im+cv2.resize(hi,(W,H))*.55
    im=np.clip(im,0,1); im=im*(1-.38)+(im*im*(3-2*im))*.38; g_=im.mean(2,keepdims=True); im=g_+(im-g_)*1.08; im=im*np.array((1.03,1.,.955),np.float32)*VG
    c=0
    for (m,u,d) in BL.get(g,[]): 
        if g=='a': c=max(c,1-ss(t+.10,.0,.42))
        else: c=max(c,ss(t,m-u,m)*(1-ss(t,m,m+d)))
    if g=='h': c=max(c,.62*ss(t,9.15,9.6)*(1-ss(t,9.62,9.8))+ss(t,9.72,10.14))
    if c>0: im=im*lid(float(c))*(1-.25*c)
    im=im*(1-MK[0:60].max()*0); R=im[1470:1530]; R*=1-MK; R+=MK
    r=np.random.default_rng(F); im=im+cv2.resize(r.normal(0,.012,(960,540)).astype(np.float32),(W,H))[...,None]
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if len(sys.argv)>1:
        o=[cv2.resize(frame(int(x)),(360,640),interpolation=cv2.INTER_AREA) for x in sys.argv[1].split(',')]; cv2.imwrite('/tmp/p.jpg',cv2.cvtColor(np.hstack(o),cv2.COLOR_RGB2BGR),[1,92])
    else:
        from multiprocessing import Pool
        p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -movflags +faststart %s/v.mp4'%HERE,shell=True,stdin=subprocess.PIPE); cv2.setNumThreads(1)
        with Pool(2) as P:
            for n,a in enumerate(P.imap(frame,range(TOT),chunksize=4)):
                p.stdin.write(a.tobytes())
                if n%100==0: print('монтаж',n,TOT,flush=True)
        p.stdin.close(); p.wait()
