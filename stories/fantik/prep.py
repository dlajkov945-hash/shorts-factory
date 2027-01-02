"режет лист фантиков с зелёного фона по связным областям"
import numpy as np; from PIL import Image; from scipy import ndimage as nd; import os,shutil
H=os.path.dirname(os.path.abspath(__file__)); a=np.array(Image.open(H+'/raw/fantiki.png').convert('RGB')).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]
k=np.clip((g-np.maximum(r,b)-30)/90,0,1); al=1-k; out=a.copy(); out[...,1]=np.minimum(g,np.maximum(r,b)+12*(al>.98)); m=nd.binary_closing(al>.5,iterations=2); lb,n=nd.label(m); B=[(s,(lb[s]==i+1).sum(),i+1) for i,s in enumerate(nd.find_objects(lb))]; B=[q for q in B if q[1]>4000]; B.sort(key=lambda q:(q[0][0].start//300,q[0][1].start)); print(len(B))
for j,(s,_,i) in enumerate(B):
    y0,y1,x0,x1=max(0,s[0].start-4),s[0].stop+4,max(0,s[1].start-4),s[1].stop+4; ms=nd.binary_dilation(lb==i,iterations=3)[y0:y1,x0:x1]; im=np.dstack([out[y0:y1,x0:x1],(al[y0:y1,x0:x1]*ms*255)]).clip(0,255).astype(np.uint8); Image.fromarray(im,'RGBA').save(H+f'/cut/w{j}.webp',lossless=True)
S=H+'/../'
for f,t in (('shoko/bg/kitchen.jpg','bg/kitchen.jpg'),('kover/cut/c0.webp','cut/cat.webp'),('kover/cut/cat_shock.webp','cut/cat_shock.webp'),('kover/cut/g_shock.webp','cut/g_shock.webp')): shutil.copy(S+f,H+'/'+t)
for x in ('g_point','g_shout','g_wait','g_smug','d_sly','d_angel','d_chew','d_grin'): shutil.copy(S+f'shoko/cut/{x}.webp',H+f'/cut/{x}.webp')
