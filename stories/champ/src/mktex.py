from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
G='/usr/share/fonts/truetype/google-fonts/ofl/'
PF='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
def F(p,s,w=None):
    p=dict(playfair=PF,oswald=G+'montserrat/Montserrat[wght].ttf',lobster=G+'comicrelief/ComicRelief-Bold.ttf').get(p.split('/')[0][:8].replace('oswald','oswald').replace('lobster','lobster'),G+p); f=ImageFont.truetype(p,s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
def T(d,xy,t,f,fill,sp=0,anchor='mm'):
    if not sp: d.text(xy,t,font=f,fill=fill,anchor=anchor); return
    w=sum(d.textlength(c,font=f)+sp for c in t)-sp; x=xy[0]-w/2
    for c in t: d.text((x,xy[1]),c,font=f,fill=fill,anchor='lm'); x+=d.textlength(c,font=f)+sp
# этикетка: своя выдуманная марка
W,H=1500,1000
im=Image.new('RGB',(W,H),(243,235,216)); d=ImageDraw.Draw(im)
rng=np.random.default_rng(1); a=np.asarray(im).astype(np.int16)+rng.integers(-5,6,(H,W,1)); im=Image.fromarray(a.clip(0,255).astype('uint8')); d=ImageDraw.Draw(im)
gold=(168,124,42); dark=(24,40,32)
d.rectangle((28,28,W-28,H-28),outline=gold,width=10); d.rectangle((50,50,W-50,H-50),outline=gold,width=3)
d.rectangle((0,700,W,870),fill=dark); d.rectangle((0,700,W,708),fill=gold); d.rectangle((0,862,W,870),fill=gold)
# циферблат без пяти двенадцать
import math
cx,cy,r=W//2,225,130
d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=gold,width=10)
for k in range(12):
    A=math.radians(k*30); q=.84 if k%3 else .74
    d.line((cx+r*q*math.sin(A),cy-r*q*math.cos(A),cx+r*.92*math.sin(A),cy-r*.92*math.cos(A)),fill=gold,width=8 if k%3==0 else 4)
for ang,l,w in((-30,.72,9),(-2.5,.5,13)):
    A=math.radians(ang); d.line((cx,cy,cx+r*l*math.sin(A),cy-r*l*math.cos(A)),fill=dark,width=w)
d.ellipse((cx-12,cy-12,cx+12,cy+12),fill=dark)
T(d,(W//2,440),'Двенадцатый',F('playfairdisplay/PlayfairDisplay[wght].ttf',170,800),dark)
T(d,(W//2,595),'УДАР',F('playfairdisplay/PlayfairDisplay[wght].ttf',120,700),gold,sp=60)
T(d,(W//2,785),'ИГРИСТОЕ БРЮТ',F('playfairdisplay/PlayfairDisplay[wght].ttf',72,700),(236,214,160),sp=18)
T(d,(W//2,920),'0,75 л',F('playfairdisplay/PlayfairDisplay[wght].ttf',50,600),dark)
im.save('tex/label.png')
# пачка пельменей
W,H=900,1200
im=Image.new('RGB',(W,H),(196,30,36)); d=ImageDraw.Draw(im)
for y in range(H): d.line((0,y,W,y),fill=(int(205-55*y/H),int(34-14*y/H),int(40-12*y/H)))
d.ellipse((-150,640,W+150,1500),fill=(246,240,228)); 
T(d,(W//2,230),'ПЕЛЬМЕНИ',F('oswald/Oswald[wght].ttf',134,800),(255,250,240))
T(d,(W//2,380),'Домашние',F('lobster/Lobster-Regular.ttf',150),(255,214,90))
T(d,(W//2,520),'900 г',F('oswald/Oswald[wght].ttf',70,500),(255,250,240))
im.save('tex/pelm.png')
W,H=900,700
im=Image.new('RGB',(W,H),(38,120,60)); d=ImageDraw.Draw(im)
T(d,(W//2,170),'ГОРОШЕК',F('oswald/Oswald[wght].ttf',150,800),(255,255,250)); T(d,(W//2,310),'замороженный',F('oswald/Oswald[wght].ttf',66,400),(210,240,190))
rng=np.random.default_rng(3)
for _ in range(160):
    x,y=rng.uniform(0,W),rng.uniform(420,H+30); r=rng.uniform(26,40); c=int(rng.uniform(150,200)); d.ellipse((x-r,y-r,x+r,y+r),fill=(int(c*.62),c,50)); d.ellipse((x-r*.5,y-r*.6,x,y-r*.1),fill=(int(c*.75),min(255,c+35),90))
im.save('tex/peas.png')
# циферблат
S=1024; im=Image.new('RGB',(S,S),(247,243,232)); d=ImageDraw.Draw(im); f=F('playfairdisplay/PlayfairDisplay[wght].ttf',110,700)
for k in range(60):
    A=math.radians(k*6); r1=450; r2=420 if k%5 else 400
    d.line((S/2+r2*math.sin(A),S/2-r2*math.cos(A),S/2+r1*math.sin(A),S/2-r1*math.cos(A)),fill=(30,26,22),width=5 if k%5 else 12)
for k in range(1,13):
    A=math.radians(k*30); d.text((S/2+325*math.sin(A),S/2-325*math.cos(A)),str(k),font=f,fill=(30,26,22),anchor='mm')
im.save('tex/clock.png')
