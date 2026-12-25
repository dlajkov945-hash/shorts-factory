import cairocffi as C,numpy as np,math,sys
WINK=len(sys.argv)>1
W,H=1080,1920
s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s)
def rgb(h,a=1):c.set_source_rgba(((h>>16)&255)/255,((h>>8)&255)/255,(h&255)/255,a)
rgb(0x1b3f8f);c.paint()
for i in range(9): rgb(0x2b58b4 if i%2 else 0x1b3f8f);c.arc(540,900,1150-i*110,0,7);c.fill()
# снежинки фона
rgb(0xbfe0ff)
for x,y,q in((130,330,58),(950,420,66),(110,1010,44),(985,1060,50),(860,190,40),(250,140,40)):
    c.set_line_width(17)
    for k in range(3):
        a=k*math.pi/3+.3;c.move_to(x-q*math.cos(a),y-q*math.sin(a));c.line_to(x+q*math.cos(a),y+q*math.sin(a));c.stroke()
# плечи, шуба
rgb(0xc4161c);c.move_to(-20,H);c.curve_to(20,1560,250,1430,540,1430);c.curve_to(830,1430,1060,1560,1100,H);c.close_path();c.fill()
rgb(0xffffff);c.rectangle(455,1500,170,420);c.fill()
rgb(0xffd23c);[ (c.arc(270,1700,34,0,7),c.fill()),(c.arc(810,1700,34,0,7),c.fill())]
# лицо
rgb(0xf6b48c);c.arc(540,840,300,0,7);c.fill()
# шапка
rgb(0xd4181f);c.move_to(215,700);c.curve_to(200,330,400,180,560,190);c.curve_to(760,200,890,380,868,700);c.close_path();c.fill()
rgb(0xf0444a);c.move_to(300,640);c.curve_to(300,400,420,270,540,250);c.curve_to(420,340,380,480,390,640);c.close_path();c.fill()
rgb(0xffffff);c.move_to(180,640);c.curve_to(260,560,820,560,900,640);c.curve_to(935,690,925,770,890,790);c.curve_to(800,720,280,720,190,790);c.curve_to(150,770,150,690,180,640);c.close_path();c.fill()
rgb(0xffffff);c.arc(560,175,82,0,7);c.fill()
# щёки, нос
rgb(0xf07a66);c.arc(345,935,72,0,7);c.fill();c.arc(735,935,72,0,7);c.fill()
# борода
rgb(0xffffff);c.move_to(222,880);c.curve_to(250,1010,400,1010,540,985);c.curve_to(680,1010,830,1010,858,880);c.curve_to(930,1100,900,1400,760,1540);c.curve_to(680,1640,600,1690,540,1740);c.curve_to(480,1690,400,1640,320,1540);c.curve_to(180,1400,150,1100,222,880);c.close_path();c.fill()
rgb(0xd3e2f7);c.set_line_width(20);c.set_line_cap(C.LINE_CAP_ROUND)
for x0,y0,x1,y1 in((330,1130,380,1430),(440,1200,460,1540),(540,1230,540,1620),(640,1200,620,1540),(750,1130,700,1430)): c.move_to(x0,y0);c.curve_to(x0-18,(y0+y1)/2,x1+18,(y0+y1)/2,x1,y1);c.stroke()
# усы, рот
rgb(0xb3262b);c.arc(540,1062,62,0,math.pi);c.close_path();c.fill()
rgb(0xffffff)
for sx in(-1,1): c.move_to(540,985);c.curve_to(540+sx*70,930,540+sx*210,960,540+sx*250,1080);c.curve_to(540+sx*170,1100,540+sx*60,1090,540,1035);c.close_path();c.fill()
rgb(0xb9cdea);c.set_line_width(9)
for sx in(-1,1): c.move_to(540+sx*20,1040);c.curve_to(540+sx*90,1092,540+sx*170,1100,540+sx*246,1082);c.stroke()
rgb(0xe8604c);c.arc(540,935,66,0,7);c.fill();rgb(0xffb09a);c.arc(520,912,20,0,7);c.fill()
# глаза, брови
for sx in(-1,1):
    if WINK and sx>0:
        rgb(0x7a3a24);c.set_line_width(26);c.arc(540+sx*125,875,46,math.pi+.35,2*math.pi-.35);c.stroke()
        rgb(0xffffff);c.set_line_width(38);c.move_to(540+sx*70,785);c.curve_to(540+sx*110,765,540+sx*160,770,540+sx*195,800);c.stroke();continue
    rgb(0xffffff);c.arc(540+sx*125,845,50,0,7);c.fill();rgb(0x1d2b4a);c.arc(540+sx*120,850,34,0,7);c.fill();rgb(0xffffff);c.arc(540+sx*120-12,838,11,0,7);c.fill()
    rgb(0xffffff);c.set_line_width(38);c.move_to(540+sx*70,770);c.curve_to(540+sx*110,745,540+sx*160,750,540+sx*195,785);c.stroke()
im=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)[...,2::-1].copy();im.tofile('txt/moroz2.u8' if WINK else 'txt/moroz.u8')
from PIL import Image;Image.fromarray(im).resize((405,720)).save('prev/moroz.png')
