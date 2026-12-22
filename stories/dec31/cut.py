import cv2,numpy as np,os
from PIL import Image
def load(n):
    im=np.array(Image.open(f'raw/{n}.png').convert('RGBA'))
    if im[...,3].min()>250:
        rgb=im[...,:3].astype(np.float32); r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
        ex=g-np.maximum(r,b)                       # green excess
        a=1-np.clip((ex-40)/120,0,1)
        g2=np.minimum(g,np.maximum(r,b)+ (g-np.maximum(r,b))*(ex<40))
        g2=np.where(ex>18,np.minimum(g,np.maximum(r,b)+12),g)
        im=np.dstack([r,g2,b,a*255]).clip(0,255).astype(np.uint8)
    return im
grids={'hero_full1':(4,2),'hero_full2':(4,2),'hero_face':(4,1),'hero_med':(4,1),'dad_home':(4,1),'dad_med':(4,1),'dad_out1':(3,2),'duo':(3,1),'alina':(4,1),'extras':(4,2),'table':(1,1)}
os.makedirs('cut',exist_ok=True)
for n,(c,r) in grids.items():
    im=load(n); a=(im[...,3]>40).astype(np.uint8)
    H,W=a.shape
    k=cv2.dilate(a,np.ones((9,9)))
    nl,lab,st,cen=cv2.connectedComponentsWithStats(k)
    groups={}
    for i in range(1,nl):
        if st[i,4]<150: continue
        cx,cy=cen[i]; key=(min(r-1,int(cy/H*r)),min(c-1,int(cx/W*c))); groups.setdefault(key,[]).append(i)
    for (row,col),ids in sorted(groups.items()):
        m=np.isin(lab,ids); ys,xs=np.where(m&(a>0)); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
        o=im[y0:y1,x0:x1].copy(); o[...,3]=o[...,3]*m[y0:y1,x0:x1]
        nm=f'{n}_{row*c+col+1}'; Image.fromarray(o).save(f'cut/{nm}.png'); print(nm,o.shape[1],o.shape[0],end=' | ')
