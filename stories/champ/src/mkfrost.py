import numpy as np,cv2,os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
S=1024; rng=np.random.default_rng(5)
fx=np.fft.fftfreq(S)[:,None]*S; fy=np.fft.rfftfreq(S)[None]*S; k=np.hypot(fx,fy)+1e-6
def field(k0,k1,p):
    n=np.fft.rfft2(rng.standard_normal((S,S))); a=np.where((k>=k0)&(k<=k1),k**-p,0); a[0,0]=0
    x=np.fft.irfft2(n*a,(S,S)); 
    # выравниваем гистограмму к равномерной
    o=np.empty(S*S,np.float32); o[np.argsort(x.ravel())]=np.linspace(0,1,S*S,dtype=np.float32); return o.reshape(S,S)
big=field(3,260,1.75); 
# иголочки инея: анизотропные штрихи, направление меняется по полю
ang=field(3,12,1.5)*np.pi*2; yy,xx=np.mgrid[:S,:S]
base=rng.random((S,S)).astype(np.float32); acc=np.zeros((S,S),np.float32)
for t in range(-9,10):
    X=(xx+np.cos(ang)*t).astype(np.float32)%S; Y=(yy+np.sin(ang)*t).astype(np.float32)%S
    acc+=base[Y.astype(int)%S,X.astype(int)%S]
acc=(acc-acc.min())/(acc.max()-acc.min()); o=np.empty(S*S,np.float32); o[np.argsort(acc.ravel())]=np.linspace(0,1,S*S,dtype=np.float32); need=o.reshape(S,S)
fine=.55*need+.45*field(40,400,1.0)
im=np.dstack([fine*.6+need*.4,fine,big]).astype(np.float32)  # b,g,r
cv2.imwrite('tex/frost.png',(im*65535).astype(np.uint16)); print(im.shape,im.min(),im.max())
