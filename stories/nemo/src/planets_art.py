import cairocffi as C,numpy as np,random,math
W,H=1080,1920
random.seed(12)
def surf(): 
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);return s,C.Context(s)
A,a=surf(); E,e=surf()   # A отражение (альбедо), E свечение
def rgb(c,h,al=1): 
    c.set_source_rgba(((h>>16)&255)/255,((h>>8)&255)/255,(h&255)/255,al)
def rect(c,x,y,w,h): c.rectangle(x,y,w,h);c.fill()
def both(path,col):  # предмет: цвет в A, чёрная дыра в E
    path(a);rgb(a,col);a.fill();path(e);rgb(e,0);e.fill()
# дальняя степь и лес
def hills(y0,amp,col,seed,ex=1):
    rnd=random.Random(seed);ph=[rnd.uniform(0,6.28) for _ in range(6)]
    def p(c):
        c.move_to(0,H)
        for x in range(0,W+6,6):
            c.line_to(x,y0+amp*(math.sin(x/210+ph[0])+.5*math.sin(x/90+ph[1])+.2*math.sin(x/37+ph[2])))
        c.line_to(W,H);c.close_path()
    both(p,col)
hills(1392,9,0x5a6170,1)
rnd=random.Random(5)
for i in range(130):   # лес
    x=rnd.uniform(0,W);h=rnd.uniform(18,46);y=1402+rnd.uniform(-4,6)
    def p(c):
        for k in range(3):
            yy=y-h*(.25*k);w=h*.30*(1-k*.25)
            c.move_to(x-w,yy);c.line_to(x,yy-h*.5);c.line_to(x+w,yy);c.close_path()
    both(p,0x2a3038)
for i in range(46):  # огни посёлка
    x=rnd.uniform(330,760);y=1404+rnd.uniform(-5,8);rgb(e,rnd.choice([0xffb454,0xffd58a,0xff9a3c,0xcfe4ff]),rnd.uniform(.4,1));e.arc(x,y,rnd.uniform(1,2.1),0,7);e.fill()
hills(1424,6,0xb9c4d2,3)
# панельный дом: фасад + торец + окна
def house(x,y,cols,floors,cw,fh,side,col,seed,lit=.45):
    r=random.Random(seed);w=cols*cw;h=floors*fh+26;top=y-h
    sd=side*(cw*1.5)
    # торец
    xe=x+w if side>0 else x
    def p(c): c.move_to(xe,y);c.line_to(xe,top);c.line_to(xe+sd,top+14);c.line_to(xe+sd,y-8);c.close_path()
    both(p,int(col*0) or 0x4b4f58)
    def p(c): c.rectangle(x,top,w,h)
    both(p,col)
    # швы панелей
    a.set_line_width(1.6)
    for i in range(cols+1): rgb(a,0x3b3f49,.8);a.move_to(x+i*cw,top);a.line_to(x+i*cw,y);a.stroke()
    for j in range(floors+1): rgb(a,0x3b3f49,.7);a.move_to(x,y-j*fh);a.line_to(x+w,y-j*fh);a.stroke()
    for j in range(floors):
        for i in range(cols):
            wx=x+i*cw+cw*.2;wy=y-(j+1)*fh+fh*.2;ww=cw*.6;wh=fh*.56
            if i%4==2: # балкон
                rgb(a,0x6d7482);rect(a,x+i*cw+cw*.06,wy+wh*.55,cw*.88,fh*.34)
                rgb(a,0xe8eef6);rect(a,x+i*cw+cw*.06,wy+wh*.52,cw*.88,3.2)
            rgb(a,0x11141a);rect(a,wx,wy,ww,wh)
            q=r.random()
            if q<lit:
                c0=r.choice([0xffb648,0xffc56a,0xffa23a,0xffd894,0xffbd5a,0x9fc4ff,0xff8f55])
                k=r.uniform(.45,1);g=C.LinearGradient(wx,wy,wx,wy+wh)
                R,G,B=((c0>>16)&255)/255,((c0>>8)&255)/255,(c0&255)/255
                g.add_color_stop_rgba(0,R,G,B,k);g.add_color_stop_rgba(1,R*.8,G*.7,B*.6,k*.75);e.set_source(g);rect(e,wx,wy,ww,wh)
                if i%4==2: rgb(e,0);rect(e,wx-2,wy+wh*.55,ww+4,wh*.5)
                rgb(e,0x000000,.75);rect(e,wx+ww/2-1.1,wy,2.2,wh)      # рама
                if r.random()<.35: rgb(e,0x2a0d05,.7);rect(e,wx,wy,ww*.26,wh);rect(e,wx+ww*.74,wy,ww*.26,wh) # шторы
                if r.random()<.12: # гирлянда
                    for z in range(6): rgb(e,r.choice([0xff3030,0x30ff60,0x40a0ff,0xffe040]));e.arc(wx+ww*(z+.5)/6,wy+4+3*math.sin(z*2),1.9,0,7);e.fill()
            rgb(a,0xeef3fa);rect(a,wx-2,wy+wh,ww+4,2.6)
    # крыша
    def p(c):
        c.move_to(x-5,top+4)
        for i in range(0,int(w)+11,12): c.line_to(x-5+i,top-7-2.5*math.sin(i*.05+seed))
        c.line_to(x+w+5,top+4);c.close_path()
    both(p,0xf2f6fc)
    for i in range(cols//2):
        ax=x+cw*(1+2*i)+r.uniform(-8,8);ah=r.uniform(22,56)
        for c,co in((a,0x23272f),(e,0)):
            rgb(c,co);c.set_line_width(2.2);c.move_to(ax,top-4);c.line_to(ax,top-ah);c.stroke();c.set_line_width(1.5)
            for z in range(3): c.move_to(ax-10+z*2,top-ah+z*7);c.line_to(ax+10-z*2,top-ah+z*7);c.stroke()
    def p(c): c.rectangle(x+w*.42,top-30,34,30)
    both(p,0x5a606c)
    def p(c): c.rectangle(x+w*.42-3,top-36,40,8)
    both(p,0xf2f6fc)
    return top
house(-46,1560,7,9,46,44,1,0x868d9b,3)
house(800,1546,8,7,46,44,-1,0x7b8494,8)
# двор
def ground(c):
    c.move_to(0,H);c.line_to(0,1548)
    for x in range(0,W+8,8): c.line_to(x,1550+10*math.sin(x/160+.6)+5*math.sin(x/61))
    c.line_to(W,H);c.close_path()
ground(a);g=C.LinearGradient(0,1540,0,H);g.add_color_stop_rgb(0,.80,.85,.92);g.add_color_stop_rgb(1,.95,.97,1);a.set_source(g);a.fill();ground(e);rgb(e,0);e.fill()
def drift(y0,amp,ph,al):
    def p(c):
        c.move_to(0,H)
        for x in range(0,W+8,8): c.line_to(x,y0+amp*math.sin(x/190+ph)+amp*.4*math.sin(x/70+ph*2))
        c.line_to(W,H);c.close_path()
    p(a);g=C.LinearGradient(0,y0-amp,0,y0+130);g.add_color_stop_rgba(0,1,1,1,al);g.add_color_stop_rgba(1,.72,.78,.88,0);a.set_source(g);a.fill()
drift(1612,14,.3,.5);drift(1690,20,2.1,.5);drift(1790,24,4.0,.55)
# следы
for i in range(26):
    t=i/25;x=700-t*250+(i%2)*13;y=1602+t*150;s=3+5*t;rgb(a,0x8fa0bb,.7);a.save();a.translate(x,y);a.scale(1,.5);a.arc(0,0,s,0,7);a.restore();a.fill()
# фонарь слева
def lampp(c): c.rectangle(286,1330,7,300)
both(lampp,0x20242b)
def lh(c): c.move_to(286,1336);c.curve_to(286,1306,320,1304,338,1312);c.line_to(338,1319);c.curve_to(322,1314,296,1318,293,1340);c.close_path()
both(lh,0x20242b)
g=C.RadialGradient(332,1322,1,332,1322,170);g.add_color_stop_rgba(0,1,.74,.38,.95);g.add_color_stop_rgba(.06,1,.68,.32,.5);g.add_color_stop_rgba(1,1,.6,.2,0);e.set_operator(C.OPERATOR_ADD);e.set_source(g);e.arc(332,1322,170,0,7);e.fill()
g=C.LinearGradient(0,1320,0,1640);g.add_color_stop_rgba(0,1,.7,.36,.26);g.add_color_stop_rgba(1,1,.65,.3,.02);e.set_source(g);e.move_to(326,1322);e.line_to(220,1640);e.line_to(452,1640);e.line_to(338,1322);e.close_path();e.fill()
e.save();e.translate(336,1640);e.scale(1,.24);g=C.RadialGradient(0,0,4,0,0,190);g.add_color_stop_rgba(0,1,.7,.36,.55);g.add_color_stop_rgba(1,1,.6,.3,0);e.set_source(g);e.arc(0,0,190,0,7);e.fill();e.restore();e.set_operator(C.OPERATOR_OVER)
# качели: рама (сиденье рисует C)
def sw(c):
    c.set_line_width(8);c.set_line_cap(C.LINE_CAP_ROUND);c.set_line_join(C.LINE_JOIN_ROUND)
    for x in(700,930): c.move_to(x-26,1672);c.line_to(x,1486);c.line_to(x+26,1672);c.stroke()
    c.move_to(690,1486);c.line_to(940,1486);c.stroke()
rgb(a,0x9c3b33);sw(a);rgb(e,0);sw(e)
rgb(a,0xf4f8ff);a.set_line_width(5);a.move_to(694,1480);a.line_to(936,1480);a.stroke()
# снеговик
def ball(x,y,r,col=0xf6f9ff):
    def p(c): c.arc(x,y,r,0,7)
    both(p,col)
    g=C.RadialGradient(x-r*.3,y-r*.5,r*.1,x,y,r);g.add_color_stop_rgba(0,1,1,1,.3);g.add_color_stop_rgba(1,.35,.42,.55,.55);a.set_source(g);a.arc(x,y,r,0,7);a.fill()
ball(196,1700,42);ball(196,1640,30);ball(196,1594,21)
rgb(a,0xd9601a);a.move_to(198,1594);a.line_to(226,1600);a.line_to(198,1601);a.close_path();a.fill()
rgb(a,0x101318);[ (a.arc(x,y,2.8,0,7),a.fill()) for x,y in((190,1588),(203,1588),(197,1632),(197,1646))]
rgb(a,0x7a2430);a.set_line_width(9);a.arc(196,1612,17,.1,3.0);a.stroke()
rgb(a,0x3a4048);a.rectangle(180,1562,32,18);a.fill();a.rectangle(174,1577,44,5);a.fill()
rgb(a,0x3b2a1c);a.set_line_width(4);a.move_to(168,1636);a.line_to(128,1606);a.stroke();a.move_to(222,1636);a.line_to(258,1612);a.stroke()
# мальчик спиной с санками и пёс
x0,y0=470,1790
rgb(a,0x6f83a8,.55);a.save();a.translate(x0+30,y0+4);a.scale(1,.16);a.arc(0,0,120,0,7);a.restore();a.fill()
def leg(c):
    c.rectangle(x0-26,y0-58,22,54);c.rectangle(x0+4,y0-58,22,54)
both(leg,0x27303f)
def boot(c): 
    c.arc(x0-15,y0-4,14,0,7);c.close_path();c.arc(x0+15,y0-4,14,0,7)
both(boot,0x1b1f26)
def coat(c):
    c.move_to(x0-40,y0-44);c.curve_to(x0-48,y0-120,x0-34,y0-150,x0,y0-152);c.curve_to(x0+34,y0-150,x0+48,y0-120,x0+40,y0-44);c.close_path()
both(coat,0xb23a34)
rgb(a,0x7e231f,.7);a.set_line_width(3);a.move_to(x0-41,y0-74);a.curve_to(x0-10,y0-66,x0+10,y0-66,x0+41,y0-74);a.stroke()
def armR(c): c.move_to(x0+26,y0-136);c.curve_to(x0+52,y0-120,x0+58,y0-92,x0+52,y0-66);c.line_to(x0+36,y0-70);c.curve_to(x0+40,y0-94,x0+34,y0-108,x0+22,y0-116);c.close_path()
both(armR,0x9c302b)
def armL(c): c.move_to(x0-26,y0-136);c.curve_to(x0-52,y0-120,x0-58,y0-92,x0-52,y0-66);c.line_to(x0-36,y0-70);c.curve_to(x0-40,y0-94,x0-34,y0-108,x0-22,y0-116);c.close_path()
both(armL,0x9c302b)
for sx in(-45,45):
    def m(c): c.arc(x0+sx,y0-62,10,0,7)
    both(m,0x2e6b57)
def head(c): c.arc(x0,y0-178,33,0,7)
both(head,0x47566b)
def cuff(c):
    c.move_to(x0-34,y0-172);c.curve_to(x0-34,y0-150,x0+34,y0-150,x0+34,y0-172);c.line_to(x0+33,y0-186);c.curve_to(x0+20,y0-170,x0-20,y0-170,x0-33,y0-186);c.close_path()
both(cuff,0xe9eef6)
def pom(c): c.arc(x0,y0-214,12,0,7)
both(pom,0xe9eef6)
def scarf(c): c.move_to(x0-27,y0-156);c.curve_to(x0-10,y0-142,x0+10,y0-142,x0+27,y0-156);c.line_to(x0+27,y0-143);c.curve_to(x0+10,y0-130,x0-10,y0-130,x0-27,y0-143);c.close_path()
both(scarf,0xe0b030)
# санки
for c,co in((a,0x6b4a2c),(e,0)):
    rgb(c,co);c.set_line_width(6)
    c.move_to(x0-190,y0+6);c.line_to(x0-92,y0+6);c.curve_to(x0-74,y0+6,x0-72,y0-14,x0-80,y0-20);c.stroke()
    for z in range(3): c.move_to(x0-178+z*34,y0+6);c.line_to(x0-178+z*34,y0-18);c.stroke()
    c.set_line_width(8);c.move_to(x0-190,y0-22);c.line_to(x0-90,y0-22);c.stroke()
    c.set_line_width(2);c.move_to(x0-80,y0-18);c.curve_to(x0-70,y0-10,x0-58,y0-40,x0-46,y0-60);c.stroke()
# пёс сидит спиной, смотрит вверх
dx,dy=x0+112,y0+2
def dbody(c): c.move_to(dx-34,dy);c.curve_to(dx-44,dy-44,dx-26,dy-84,dx,dy-86);c.curve_to(dx+26,dy-84,dx+44,dy-44,dx+34,dy);c.close_path()
both(dbody,0x8a5a32)
def dhead(c): c.arc(dx,dy-98,25,0,7)
both(dhead,0x936238)
def ears(c):
    for s in(-1,1): c.move_to(dx+s*22,dy-104);c.line_to(dx+s*25,dy-138);c.line_to(dx+s*5,dy-119);c.close_path()
both(ears,0x6e4524)
rgb(a,0xe9dcc6,.9);a.move_to(dx-9,dy-2);a.curve_to(dx-12,dy-44,dx+12,dy-44,dx+9,dy-2);a.close_path();a.fill()
rgb(a,0xb23a34);a.set_line_width(6);a.arc(dx,dy-88,21,.4,2.74);a.stroke()
def get(s):
    b=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4).astype(np.float32)/255
    return b[...,2::-1],b[...,3]
A_,al=get(A);E_,ea=get(E)
np.concatenate([A_**2.2,(E_**2.2),al[...,None]],2).astype(np.float32).tofile('txt/planets_fg.f')
import sys;sys.path.insert(0,'lib');from txt import layer
layer('pl_q','А если бы вместо Луны\nбыл Юпитер?',56,650)
layer('pl_0','Обычная Луна',50,650)
for i,(n,k) in enumerate([('Марс','в 2 раза шире Луны'),('Ещё одна Земля','в 3,7 раза шире Луны'),('Нептун','в 14 раз шире Луны'),('Сатурн','шар в 35 раз шире Луны'),('Юпитер','в 41 раз шире Луны'),('Солнце','Земля оказалась бы внутри')],1):
    sh=255 if i==6 else 150
    layer(f'pl_{i}',n,56,700,shadow=sh);layer(f'pl_{i}s',k,36,600 if i==6 else 500,alpha=255 if i==6 else 215,shadow=sh)
layer('pl_n','размеры настоящие, расстояние как до Луны',30,500,alpha=170)
layer('pl_e','Что оставим?',54,650)
from PIL import Image
Image.fromarray((np.clip(A_*.5+E_,0,1)*255).astype('uint8')[1100:]).resize((720,547)).save('prev/pl_art.png')
