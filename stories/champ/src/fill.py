"собирает все кадры шота из ключей: точный перенос по глубине, двойное сглаживание -> shots/<имя>.mkv"
import numpy as np,cv2,ctypes,sys,os,subprocess
L=ctypes.CDLL('/home/claude/champ/warp2.so'); P=lambda a:a.ctypes.data_as(ctypes.c_void_p); cf=ctypes.c_float
S=1
ZCS={'s15':17.}
def run(name,frames=None,tol=.02,video=None):
    d='/home/claude/champ/fr/'+name; T=np.load(d+'/track.npz'); K=list(T['keys']); n=int(T['n']); W,H=int(T['W']),int(T['H']); M=T['M']; idx=T['idx']; V=T['V']; F=T['f']
    L.setzc(cf(float(os.environ.get('ZC') or ZCS.get(name,1e9))))
    lut=np.zeros(max(idx)+1,np.int32); lut[idx]=np.arange(len(idx)); cache={}; out=[]
    def key(k):
        if k not in cache:
            if len(cache)>2: cache.pop(min(cache))
            a=np.load(d+'/a%04d.npz'%k); im=cv2.imread(d+'/k%04d.png'%k,-1)[...,:3].astype(np.float32)/65535; z=a['z']; H2,W2=z.shape; q=H2//H
            im=np.ascontiguousarray(cv2.resize(im,(W2,H2),interpolation=cv2.INTER_CUBIC)); z=np.ascontiguousarray(np.where(z<=0,500,z).astype(np.float32)); f2=F[k]*q; C=np.linalg.inv(V[k]).astype(np.float32)
            yy,xx=np.mgrid[0:H2,0:W2].astype(np.float32); pos=np.stack([(xx+.5-W2/2)/f2*z,-(yy+.5-H2/2)/f2*z,-z],2)@C[:3,:3].T+C[:3,3]
            ids=a['ids'].astype(np.int32); ids=np.where(ids<len(lut),ids,0); ids=lut[ids].astype(np.int32); cl=np.empty_like(im); L.clean(P(im),P(z),W2,H2,cf(tol),P(cl)); cache[k]=(cl,np.ascontiguousarray(pos.astype(np.float32)),np.ascontiguousarray(ids))
        return cache[k]
    ff=None
    if video: ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb48le','-s','%dx%d'%(W,H),'-r','30','-i','-','-c:v','libx264','-preset','fast','-crf','5','-pix_fmt','yuv444p10le','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','2',video],stdin=subprocess.PIPE)
    W2,H2=W*2,H*2; mx=np.empty((H2,W2),np.float32);my=mx.copy()
    for f in (frames if frames is not None else range(n)):
        a=max(k for k in K if k<=f); b=min([k for k in K if k>=f] or [a]); r=[]
        for k in ((a,) if a==b else (a,b)):
            img,pos,ids=key(k); inv=[None]*len(idx); R=np.ascontiguousarray((M[f]@np.linalg.inv(M[k]))[:,:3].astype(np.float32)); Vt=np.ascontiguousarray(V[f][:3].astype(np.float32)); mz=np.empty((H2,W2),np.float32); st=np.empty((H2,W2),np.uint8)
            L.warp(P(pos),P(ids),W2,H2,P(R),P(Vt),cf(F[f]*2),cf(tol),S,P(mx),P(my),P(mz),P(st)); r.append((cv2.remap(img,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),mz,st))
        if len(r)==1:
            c,z,s=r[0]; im=c
        else:
            al=(f-a)/(b-a); (c0,z0,s0),(c1,z1,s1)=r; Q=np.array([1e-5,1.,.8,.012],np.float32); q0,q1=Q[s0],Q[s1]
            both=(s0>0)&(s0<3)&(s1>0)&(s1<3); near=.03*np.minimum(z0,z1); q0[both&(z0>z1+near)]*=.02; q1[both&(z1>z0+near)]*=.02
            w0=q0*(1-al); w1=q1*al; im=(c0*w0[...,None]+c1*w1[...,None])/(w0+w1)[...,None]
        im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)
        if ff: ff.stdin.write((im[...,::-1].clip(0,1)*65535+.5).astype(np.uint16).tobytes())
        else: out.append(im)
    if ff: ff.stdin.close(); ff.wait()
    return out
if __name__=='__main__': n=sys.argv[1]; run(n,video='/home/claude/champ/shots/%s.mkv'%n)
