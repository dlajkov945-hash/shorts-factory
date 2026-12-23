from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, sys
W,H=1080,1920
def F(s,w=700):
    f=ImageFont.truetype('../../../engine/motion/fonts/Oswald.ttf',s); f.set_variation_by_axes([w]); return f
def fit(t,w,mx):
    s=mx
    while F(s).getlength(t)>w: s-=2
    return F(s)
def make(src,l1,l2,out,base=1575,g0=.60):
    im=Image.open(src).convert('RGB').resize((W,H),Image.LANCZOS); a=np.asarray(im).astype(np.float32)
    y=np.linspace(0,1,H)[:,None,None]; k=np.clip((y-g0)/.22,0,1); k=k*k*(3-2*k); a=a*(1-.86*k)+np.float32([8,10,20])*(.86*k); im=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA')
    f2=fit(l2,900,230); f1=fit(l1 or 'А',900*.74,190)
    def layer(t,f,cy,grad):
        m=Image.new('L',(W,H),0); ImageDraw.Draw(m).text((W/2,cy),t,font=f,fill=255,anchor='ms')
        sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(14)).point(lambda v:min(255,int(v*1.5)))); im.alpha_composite(sh)
        b=m.getbbox(); g=np.zeros((H,W,3),np.float32); t0=np.clip((np.arange(H)-b[1])/(b[3]-b[1]),0,1)[:,None]
        for i in range(3): g[:,:,i]=np.interp(t0[:,0],[0,.5,1],[c[i] for c in grad])[:,None]
        o=Image.fromarray(g.astype(np.uint8)).convert('RGBA'); o.putalpha(m); im.alpha_composite(o); return b
    b2=layer(l2,f2,base,((255,240,176),(255,204,84),(232,150,34))); l1 and layer(l1,f1,b2[1]-34,((255,255,255),(255,255,255),(214,224,240)))
    # первая серия
    d=ImageDraw.Draw(im); f=F(66,600); t='ПЕРВАЯ СЕРИЯ'; w=f.getlength(t)+13*5; cy=b2[3]+88
    d.rounded_rectangle((W/2-w/2-44,cy-54,W/2+w/2+44,cy+54),16,fill=(196,30,38,255)); x=W/2-w/2+3
    for c in t: d.text((x,cy+1),c,font=f,fill=(255,255,255),anchor='lm'); x+=f.getlength(c)+5
    im.convert('RGB').save(out,quality=91,subsampling=0)
make('c2.png','БЕЗДОМНАЯ','МИЛЛИОНЕРША','cover_v2.jpg'); make('c1.png','','ЛИШНЯЯ ДОЧЬ','cover_v1.jpg',1655,.68)
