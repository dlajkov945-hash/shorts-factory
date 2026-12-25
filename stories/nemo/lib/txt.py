# надписи: аккуратные, небольшие, мягкая тень
import struct,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def font(sz,w=600):
    f=ImageFont.truetype(F,sz); f.set_variation_by_axes([w]); return f
def layer(name,text,size=54,weight=600,color=(255,255,255),alpha=255,shadow=150,spacing=12,align='center',maxw=None):
    f=font(size,weight); d=ImageDraw.Draw(Image.new('L',(8,8)))
    b=[int(round(v)) for v in d.multiline_textbbox((0,0),text,font=f,spacing=spacing,align=align)]; p=40
    w,h=b[2]-b[0]+2*p,b[3]-b[1]+2*p; w+=w%2; h+=h%2
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).multiline_text((p-b[0],p-b[1]),text,font=f,fill=255,spacing=spacing,align=align)
    s=np.asarray(m.filter(ImageFilter.GaussianBlur(9)),float)/255*shadow/255*(1.5 if shadow<200 else 2.6); s=np.clip(s,0,.75 if shadow<200 else .8)
    a=np.asarray(m,float)/255*alpha/255
    out=a+s*(1-a); rgb=np.zeros((h,w,3)); 
    for c in range(3): rgb[...,c]=np.where(out>0,color[c]*a/np.maximum(out,1e-6),0)
    r=np.dstack([rgb,out*255]).round().clip(0,255).astype(np.uint8)
    open(f'txt/{name}.l','wb').write(struct.pack('ii',w,h)+r.tobytes()); return w-2*p
if __name__=='__main__':
    layer('wm','лайков',30,500,alpha=95,shadow=40)
