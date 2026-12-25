import numpy as np,cv2,sys
G=int(sys.argv[1]);a=np.fromfile('/home/claude/nemo/seg/flakes.f','<f4').reshape(9,G,G)
o=[]
for k in range(9):
    yy,xx=np.mgrid[0:360,0:360];s=360/(G*.86);X=(xx-180)/s;Y=(yy-180)/s;j=Y/.8660254;i=X-j*.5
    m=cv2.remap(a[k],(i+G//2).astype('f4'),(j+G//2).astype('f4'),cv2.INTER_NEAREST,borderValue=-1);o.append(np.where(m>=0,80+175*(np.sin(m*40)*.3+.7),0).astype('u8'))
cv2.imwrite('/home/claude/nemo/prev/fl.png',np.vstack([np.hstack(o[r*3:r*3+3]) for r in range(3)]))
