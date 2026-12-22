import sys; sys.path.insert(0,'/home/claude/sf-fresh/engine')
from story import *
im=Image.open('raw/thumb.png').convert('RGB').resize((1920,1080),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,80,2))
a=np.dstack([np.array(im),np.full((1080,1920),255,np.uint8)]); bg=skia.Image.fromarray(a,colorType=skia.kRGBA_8888_ColorType)
sf=skia.Surface.MakeRasterN32Premul(1920,1080)
def T(c,t,x,y,s,co,f='black',st='#070b1c',sw=.16,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); ft=font(f,s); 
    for P in (skia.Paint(AntiAlias=True,Color=col('#000000',.7),Style=skia.Paint.kStrokeAndFill_Style,StrokeWidth=s*sw,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,s*.08)),skia.Paint(AntiAlias=True,Color=col(st),Style=skia.Paint.kStroke_Style,StrokeWidth=s*sw,StrokeJoin=skia.Paint.kRound_Join),skia.Paint(AntiAlias=True,Color=col(co))): c.drawString(t,0,0,ft,P)
    c.restore(); return ft.measureText(t)
with sf as c:
    c.drawImageRect(bg,skia.Rect.MakeWH(1920,1080),LIN)
    T(c,'31 ДЕКАБРЯ',70,330,168,'#ffffff'); T(c,'В 1462-Й',70,560,205,'#ffd23a'); T(c,'РАЗ',70,780,205,'#ffd23a')
a=sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3]; Image.fromarray(np.ascontiguousarray(a)).save('thumb_final.jpg',quality=90)
