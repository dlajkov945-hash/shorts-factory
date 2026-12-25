import cairocffi as C,numpy as np,random,math,sys
W,H=1080,1920
def draw(eye=0.0,ear=0.0):
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);r=random.Random(4)
    def rgb(h,a=1):c.set_source_rgba(((h>>16)&255)/255,((h>>8)&255)/255,(h&255)/255,a)
    def lg(x0,y0,x1,y1,st):
        g=C.LinearGradient(x0,y0,x1,y1)
        for o,h,*a in st: g.add_color_stop_rgba(o,((h>>16)&255)/255,((h>>8)&255)/255,(h&255)/255,a[0] if a else 1)
        c.set_source(g)
    def rg(x,y,r0,r1,st,fx=None,fy=None):
        g=C.RadialGradient(fx if fx is not None else x,fy if fy is not None else y,r0,x,y,r1)
        for o,h,*a in st: g.add_color_stop_rgba(o,((h>>16)&255)/255,((h>>8)&255)/255,(h&255)/255,a[0] if a else 1)
        c.set_source(g)
    lg(0,0,0,1500,[(0,0x0b1440),(.35,0x27307d),(.62,0x7a4a9c),(.82,0xe07a8c),(1,0xffc08a)]);c.paint()
    # сияние
    for k,(col,yy,al) in enumerate([(0x37f0b0,330,.42),(0x4fd8ff,430,.30),(0xb06bff,250,.28)]):
        for i in range(0,W,6):
            y=yy+90*math.sin(i/170+k*1.7)+40*math.sin(i/70+k);h=260+90*math.sin(i/130+k*2)
            lg(0,y-h,0,y+50,[(0,col,0),(.8,col,al*(.6+.4*math.sin(i/23+k*3)**2)),(1,col,0)]);c.rectangle(i,y-h,6.5,h+50);c.fill()
    for i in range(170):
        x,y=r.uniform(0,W),r.uniform(0,900);rgb(0xffffff,r.uniform(.3,1));c.arc(x,y,r.uniform(.8,2.6),0,7);c.fill()
    # луна
    rg(540,830,300,560,[(0,0xfff2c8,.55),(1,0xffd9a0,0)]);c.arc(540,830,560,0,7);c.fill()
    rg(540,830,20,345,[(0,0xfffbe6),(.8,0xfff0c0),(1,0xffe2a0)]);c.arc(540,830,345,0,7);c.fill()
    for x,y,q in((400,700,46),(680,640,30),(300,860,34),(760,960,40),(640,1060,26)): rgb(0xf2d794,.55);c.arc(x,y,q,0,7);c.fill()
    # ели
    def fir(x,y,h,col,sn):
        for k in range(5):
            yy=y-h*.17*k;w=h*.27*(1-k*.17);rgb(col);c.move_to(x-w,yy);c.curve_to(x-w*.4,yy-h*.10,x-w*.12,yy-h*.2,x,yy-h*.30);c.curve_to(x+w*.12,yy-h*.2,x+w*.4,yy-h*.10,x+w,yy);c.curve_to(x+w*.3,yy+h*.03,x-w*.3,yy+h*.03,x-w,yy);c.fill()
            rgb(sn,.92);c.move_to(x-w,yy);c.curve_to(x-w*.4,yy-h*.10,x-w*.12,yy-h*.2,x,yy-h*.30);c.curve_to(x-w*.05,yy-h*.16,x-w*.25,yy-h*.05,x-w*.45,yy-h*.015);c.close_path();c.fill()
    for x,h in((60,420),(210,330),(900,360),(1040,470),(790,260),(330,240)): fir(x,1330,h,0x2f3f86,0x9fb4ee)
    def hill(y0,a,ph,st):
        c.move_to(0,H)
        for x in range(0,W+8,8): c.line_to(x,y0+a*math.sin(x/230+ph)+a*.4*math.sin(x/90+ph*2))
        c.line_to(W,H);c.close_path();lg(0,y0-a,0,H,st);c.fill()
    hill(1330,26,.6,[(0,0xc9d6ff),(.35,0x8fa4ea),(1,0x5f74c8)])
    for x,h,y in((-10,640,1500),(1090,700,1520),(150,380,1470),(955,330,1460)): fir(x,y,h,0x17305e,0xd6e4ff)
    hill(1490,22,2.4,[(0,0xf2f6ff),(.4,0xb9c9ff),(1,0x7f94e0)])
    # лиса
    OR,OD,WH,BK=0xff7a1f,0xd9520c,0xfff6ea,0x33201f
    rgb(0x5a6cc0,.55);c.save();c.translate(560,1700);c.scale(1,.17);c.arc(0,0,360,0,7);c.restore();c.fill()
    # хвост
    c.move_to(640,1640);c.curve_to(860,1720,1010,1560,930,1390);c.curve_to(900,1320,850,1250,880,1180);c.curve_to(770,1240,740,1330,770,1420);c.curve_to(790,1500,740,1540,660,1520);c.close_path();lg(700,1250,900,1690,[(0,0xff8a2a),(1,OD)]);c.fill()
    c.move_to(880,1180);c.curve_to(770,1240,742,1310,762,1392);c.curve_to(800,1370,820,1400,850,1360);c.curve_to(870,1385,900,1365,926,1382);c.curve_to(898,1318,850,1250,880,1180);c.close_path();rgb(WH);c.fill()
    # тело
    c.move_to(400,1700);c.curve_to(330,1560,370,1300,450,1190);c.line_to(640,1190);c.curve_to(720,1300,770,1560,690,1700);c.close_path();lg(400,1200,700,1700,[(0,0xff8b30),(.6,OR),(1,OD)]);c.fill()
    c.move_to(470,1200);c.curve_to(440,1330,480,1450,545,1500);c.curve_to(610,1450,650,1330,620,1200);c.close_path();lg(0,1200,0,1500,[(0,0xffffff),(1,0xffe3c8)]);c.fill()
    for i in range(5):  # пушок груди
        x=492+i*26;rgb(0xffd3ae,.8);c.move_to(x,1330+20*(i%2));c.line_to(x+13,1372+20*(i%2));c.line_to(x+26,1330+20*(i%2));c.close_path();c.fill()
    for x in(452,570):   # лапы
        c.move_to(x,1500);c.curve_to(x-8,1600,x-4,1660,x-14,1696);c.curve_to(x+10,1716,x+60,1716,x+76,1696);c.curve_to(x+66,1650,x+70,1590,x+66,1500);c.close_path();lg(0,1480,0,1710,[(0,OR),(.35,0x9b3d14),(.55,BK),(1,0x20131a)]);c.fill()
        rgb(0x6a4a48);c.set_line_width(4)
        for z in(18,38): c.move_to(x+z,1706);c.line_to(x+z-1,1688);c.stroke()
    # голова
    def earp(sx,tw):
        c.save();c.translate(545+sx*140,930);c.rotate(sx*(.10+tw));
        c.move_to(-sx*78,60);c.curve_to(-sx*50,-70,sx*10,-170,sx*52,-205);c.curve_to(sx*92,-120,sx*104,-20,sx*82,90);c.close_path();lg(0,-200,0,80,[(0,BK),(.36,BK),(.44,OD),(1,OR)]);c.fill()
        c.move_to(-sx*34,50);c.curve_to(-sx*14,-40,sx*18,-100,sx*44,-128);c.curve_to(sx*66,-70,sx*70,0,sx*54,70);c.close_path();lg(0,-120,0,60,[(0,0x5a2a2a),(1,0xffc9b0)]);c.fill();c.restore()
    earp(-1,0);earp(1,ear)
    c.move_to(545,870);c.curve_to(690,860,790,960,800,1060);c.curve_to(760,1120,660,1190,545,1262);c.curve_to(430,1190,330,1120,290,1060);c.curve_to(300,960,400,860,545,870);c.close_path();lg(0,870,0,1260,[(0,0xff9238),(.55,OR),(1,0xf0691a)]);c.fill()
    for sx in(-1,1): # щёки
        c.move_to(545,1100);c.curve_to(545+sx*60,1040,545+sx*170,1030,545+sx*255,1058);c.curve_to(545+sx*215,1125,545+sx*110,1190,545,1262);c.close_path();rgb(WH);c.fill()
        rg(545+sx*165,1090,4,64,[(0,0xff9f9f,.55),(1,0xff9f9f,0)]);c.arc(545+sx*165,1090,64,0,7);c.fill()
    c.move_to(545,890);c.curve_to(520,960,512,1040,528,1130);c.line_to(562,1130);c.curve_to(578,1040,570,960,545,890);c.close_path();rgb(0xffa552,.75);c.fill()
    for sx in(-1,1): # глаза
        x,y=545+sx*112,1030
        if eye<.12:
            rgb(BK);c.set_line_width(11);c.set_line_cap(C.LINE_CAP_ROUND);c.arc(x,y-14,38,.5,math.pi-.5);c.stroke()
            c.set_line_width(6)
            for q in(.7,1.1): 
                an=q if sx>0 else math.pi-q;c.move_to(x+38*math.cos(an),y-14+38*math.sin(an));c.line_to(x+56*math.cos(an),y-14+54*math.sin(an));c.stroke()
        else:
            c.save();c.translate(x,y);c.scale(1,eye);rgb(BK);c.arc(0,0,40,0,7);c.fill();rg(0,0,4,33,[(0,0xffb52e),(.6,0xf08a14),(1,0x8a4208)]);c.arc(0,0,32,0,7);c.fill();rgb(0x170c10);c.save();c.scale(.62,1);c.arc(0,0,24,0,7);c.restore();c.fill()
            rgb(0xffffff);c.arc(-9,-12,9.5,0,7);c.fill();rgb(0xffffff,.8);c.arc(10,11,4.5,0,7);c.fill();c.restore()
    c.move_to(505,1178);c.curve_to(520,1160,570,1160,585,1178);c.curve_to(585,1204,560,1218,545,1222);c.curve_to(530,1218,505,1204,505,1178);c.close_path();rgb(0x1d1216);c.fill();rgb(0xffffff,.55);c.save();c.translate(532,1180);c.scale(1.6,.7);c.arc(0,0,8,0,7);c.restore();c.fill()
    rgb(BK);c.set_line_width(5);c.set_line_cap(C.LINE_CAP_ROUND);c.move_to(545,1222);c.line_to(545,1236);c.stroke();c.arc(523,1232,22,.1,1.7);c.stroke();c.arc(567,1232,22,1.44,3.04);c.stroke()
    # снег впереди
    hill(1716,20,4.4,[(0,0xffffff),(.5,0xd4deff),(1,0xa3b4f4)])
    for i in range(120):
        x,y=r.uniform(0,W),r.uniform(0,H);q=r.uniform(2,6.5);rgb(0xffffff,r.uniform(.5,.95));c.arc(x,y,q,0,7);c.fill()
    return np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)[...,2::-1].copy()
if __name__=='__main__':
    from PIL import Image
    ims=[draw(e) for e in(0,.3,.65,1)]+[draw(1,.22),draw(0,.22)]
    np.stack(ims).tofile('txt/fox.u8')
    Image.fromarray(np.hstack([ims[0],ims[3]])).resize((864,768)).save('prev/fox.png')
    sys.path.insert(0,'lib');from txt import layer
    layer('fox_1','Это краска\nСмотри, что из неё соберётся',50,650)
    layer('fox_2','На какой секунде ты понял?',52,650)
