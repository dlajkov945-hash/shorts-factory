import cairocffi as C,numpy as np,random,math,sys,subprocess,cv2
sys.path.insert(0,'lib');from txt import layer
import struct
W,H=1080,1920
s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);r=random.Random(7)
def rgb(h,a=1):c.set_source_rgba(((h>>16)&255)/255,((h>>8)&255)/255,(h&255)/255,a)
def lg(y0,y1,st,x0=0,x1=0):
    g=C.LinearGradient(x0,y0,x1,y1)
    for o,h in st:g.add_color_stop_rgb(o,((h>>16)&255)/255,((h>>8)&255)/255,(h&255)/255)
    c.set_source(g)
lg(0,1100,[(0,0x1f86ee),(1,0x7cc6ff)]);c.paint()
rgb(0xffd21a);c.arc(835,330,135,0,7);c.fill()
for k in range(14):
    a=k*2*math.pi/14;c.set_line_width(20);c.set_line_cap(C.LINE_CAP_ROUND);c.move_to(835+170*math.cos(a),330+170*math.sin(a));c.line_to(835+215*math.cos(a),330+215*math.sin(a));c.stroke()
def cloud(x,y,k):
    rgb(0xffffff)
    for dx,dy,q in((-90,10,52),(-30,-24,70),(45,-10,62),(100,16,46)): c.arc(x+dx*k,y+dy*k,q*k,0,7);c.fill()
    c.rectangle(x-90*k,y+10*k,190*k,52*k);c.fill()
cloud(260,330,1.15);cloud(560,560,.8)
def hill(y0,a,ph,st):
    c.move_to(0,H)
    for x in range(0,W+8,8):c.line_to(x,y0+a*math.sin(x/250+ph))
    c.line_to(W,H);c.close_path();lg(y0-a,H,st);c.fill()
hill(1040,46,.2,[(0,0x4fae3f),(1,0x2f8d34)]);hill(1160,40,2.4,[(0,0x6fd043),(1,0x3aa334)])
# поле подсолнухов справа вдали
c.move_to(560,1230);c.curve_to(760,1150,960,1140,1080,1160);c.line_to(1080,1330);c.curve_to(900,1300,740,1290,560,1300);c.close_path();rgb(0xffc80a);c.fill()
hill(1330,30,4.2,[(0,0x7fdc48),(1,0x2f9632)])
# дом
rgb(0xfff0c2);c.rectangle(170,1010,430,400);c.fill();rgb(0xe8cf90)
for i in range(1,8):c.rectangle(170,1010+i*50,430,5);c.fill()
c.move_to(120,1030);c.line_to(385,770);c.line_to(650,1030);c.close_path();rgb(0xe32620);c.fill();rgb(0xb5120f);c.set_line_width(14);c.move_to(120,1030);c.line_to(385,770);c.line_to(650,1030);c.stroke()
rgb(0xb5120f);c.rectangle(500,800,54,120);c.fill()
for x in(225,445):
    rgb(0x1b62d8);c.rectangle(x-24,1100,148,150);c.fill();rgb(0xbfe6ff);c.rectangle(x,1114,100,122);c.fill();rgb(0xffffff);c.rectangle(x+45,1114,10,122);c.fill();c.rectangle(x,1168,100,10);c.fill()
rgb(0x1b62d8);c.rectangle(345,1240,84,170);c.fill();rgb(0xffd21a);c.arc(412,1330,8,0,7);c.fill()
# дерево
rgb(0x8a4a1c);c.move_to(826,1420);c.curve_to(850,1300,846,1200,836,1120);c.line_to(900,1120);c.curve_to(890,1200,892,1300,916,1420);c.close_path();c.fill()
for x,y,q in((866,960,150),(760,1040,104),(976,1040,106),(866,1080,120)):rgb(0x1f8a2e);c.arc(x,y,q,0,7);c.fill()
for x,y,q in((840,930,100),(750,1020,64),(960,1010,66)):rgb(0x43b13a);c.arc(x,y,q,0,7);c.fill()
for x,y in((800,960),(900,900),(960,1030),(850,1060),(730,1060),(915,1120),(790,870)):rgb(0xf0231c);c.arc(x,y,25,0,7);c.fill()
# забор
for i in range(12):
    x=20+i*92
    if 150<x<620: continue
    rgb(0xffffff);c.move_to(x,1500);c.line_to(x,1390);c.line_to(x+25,1362);c.line_to(x+50,1390);c.line_to(x+50,1500);c.close_path();c.fill()
rgb(0xffffff);c.rectangle(640,1420,440,18);c.fill();c.rectangle(0,1420,120,18);c.fill()
# дорожка и цветы
c.move_to(350,1410);c.curve_to(330,1600,180,1720,120,1920);c.line_to(520,1920);c.curve_to(500,1740,430,1580,430,1410);c.close_path();rgb(0xffc66b);c.fill()
for i in range(46):
    x,y=r.uniform(0,W),r.uniform(1540,1900)
    if 120<x<540:continue
    q=20+(y-1500)/22;co=r.choice([0xff2f7a,0xffffff,0xff3b20,0xffd21a,0x7a3cff])
    for k in range(5):
        a=k*2*math.pi/5;rgb(co);c.arc(x+q*.62*math.cos(a),y+q*.62*math.sin(a),q*.5,0,7);c.fill()
    rgb(0xffb400 if co!=0xffd21a else 0x8a4a1c);c.arc(x,y,q*.38,0,7);c.fill()
im=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)[...,2::-1].astype(np.float64)/255
lin=np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4)
M1=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]])
M2=np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.4072456426,-.4328 if False else -.4331497]]) if False else np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.7827717662,-.8086757660]])
lab=np.cbrt(lin@M1.T)@M2.T
def back(L):
    l=(L@np.linalg.inv(M2).T)**3;x=np.clip(l@np.linalg.inv(M1).T,0,1);return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
L=lab[...,0];ab=lab[...,1:]
neg=np.zeros_like(lab);neg[...,0]=cv2.GaussianBlur(.74-.28*(L-.72),(0,0),5);neg[...,1:]=cv2.GaussianBlur(-ab*1.35,(0,0),5)
gray=np.zeros_like(lab);gray[...,0]=.72+(L-.72)*.80
N=back(neg);G=back(gray)
cv2.imwrite('prev/leto.png',cv2.resize((np.hstack([im,N,G])[...,::-1]*255).astype(np.uint8),(1296,768),interpolation=cv2.INTER_AREA))
np.save('txt/leto_n.npy',(N*255).astype(np.uint8));np.save('txt/leto_g.npy',(G*255).astype(np.uint8));np.save('txt/leto_c.npy',(im*255).astype(np.uint8))
