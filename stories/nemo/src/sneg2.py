import cairocffi as C,numpy as np,math,random,struct,subprocess,sys,cv2
sys.path.insert(0,'lib')
W,H=1080,1920;FPS=30;TAU=2*math.pi
def h(x):return x if isinstance(x,tuple) else (((x>>16)&255)/255,((x>>8)&255)/255,(x&255)/255)
def sm(a,b,x):t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def lerp(a,b,t):return a+(b-a)*t
def mixc(a,b,t):A,B=h(a),h(b);return tuple(lerp(p,q,t) for p,q in zip(A,B))
class K:
    def __init__(s,scale=1):
        s.sc=scale;s.s=C.ImageSurface(C.FORMAT_RGB24,int(W*scale),int(H*scale));s.c=C.Context(s.s);s.c.scale(scale,scale);s.c.set_line_cap(C.LINE_CAP_ROUND);s.c.set_line_join(C.LINE_JOIN_ROUND)
    def col(s,x,a=1):
        r=h(x) if isinstance(x,int) else x;s.c.set_source_rgba(*r,a)
    def lg(s,x0,y0,x1,y1,st):
        g=C.LinearGradient(x0,y0,x1,y1)
        for o,x,*a in st:g.add_color_stop_rgba(o,*(h(x) if isinstance(x,int) else x),a[0] if a else 1)
        s.c.set_source(g)
    def rg(s,x,y,r,st,fx=0,fy=0,r0=0):
        g=C.RadialGradient(x+fx,y+fy,r0,x,y,r)
        for o,q,*a in st:g.add_color_stop_rgba(o,*(h(q) if isinstance(q,int) else q),a[0] if a else 1)
        s.c.set_source(g)
    def circ(s,x,y,r):s.c.new_sub_path();s.c.arc(x,y,r,0,TAU)
    def disc(s,x,y,r,q,a=1):s.col(q,a);s.circ(x,y,r);s.c.fill()
    def ell(s,x,y,rx,ry,q=None,a=1,rot=0):
        s.c.save();s.c.translate(x,y);s.c.rotate(rot);s.c.scale(rx,ry);s.c.new_sub_path();s.c.arc(0,0,1,0,TAU);s.c.restore()
        if q is not None:s.col(q,a);s.c.fill()
    def rr(s,x,y,w,hh,r):
        c=s.c;c.new_sub_path();c.arc(x+w-r,y+r,r,-TAU/4,0);c.arc(x+w-r,y+hh-r,r,0,TAU/4);c.arc(x+r,y+hh-r,r,TAU/4,TAU/2);c.arc(x+r,y+r,r,TAU/2,TAU*.75);c.close_path()
    def line(s,pts,w,q,a=1):
        s.col(q,a);s.c.set_line_width(w);s.c.move_to(*pts[0])
        for p in pts[1:]:s.c.line_to(*p)
        s.c.stroke()
    def glow(s,x,y,r,q,a):s.rg(x,y,r,[(0,q,a),(1,q,0)]);s.circ(x,y,r);s.c.fill()
# ---------- герои
def eye(k,x,y,r,look,op,col=0x231a18):
    if op<.15:
        k.col(col);k.c.set_line_width(r*.34);k.c.new_sub_path();k.c.arc(x,y-r*.35,r*.95,.45,math.pi-.45);k.c.stroke();return
    k.c.save();k.c.translate(x+look[0]*r*.28,y+look[1]*r*.28);k.c.scale(1,op);k.disc(0,0,r,col);k.disc(-r*.30,-r*.38,r*.34,0xffffff);k.disc(r*.30,r*.34,r*.16,0xffffff,.8);k.c.restore()
def snowman(k,x,y,s,look=(0,0),mood=1,op=1,melt=0,arm=0,drops=(),t=0,hat=0xc93a32,cap=0,tear=0,sc=0x2f7fd0,nose=1):
    """y = низ. mood 1 рад, 0 спокоен, -1 грустит"""
    c=k.c;c.save();c.translate(x,y);c.scale(s,s*(1-.10*melt))
    k.ell(0,2,120+50*melt,20,0x31507f,.28)
    if melt>0:k.ell(6,6,150*melt+70,24*melt+6,0x8fc4ee,.75);k.ell(-20,2,70*melt+20,9,0xffffff,.45)
    def ball(bx,by,r):
        k.rg(bx,by,r,[(0,0xffffff),(.6,0xf1f7ff),(1,0xb4cdee)],-r*.35,-r*.45);k.ell(bx,by,r*(1+.06*melt),r);c.fill()
        k.ell(bx-r*.36,by-r*.52,r*.26,r*.14,0xffffff,.9,-.5)
    # руки
    for sd in(-1,1):
        a=.35+arm*(.95 if sd>0 else .5)+.05*math.sin(t*2.3+sd)-.55*max(0,-mood);ax,ay=sd*62,-168;bx,by=ax+sd*88*math.cos(a),ay-88*math.sin(a)
        k.line([(ax,ay),(bx,by)],9,0x6b4526);k.line([(bx-sd*20*math.cos(a),by+20*math.sin(a)),(bx+sd*6,by-26)],6,0x6b4526);k.line([(bx,by),(bx+sd*26,by-4)],6,0x6b4526)
    ball(0,-82,92);ball(0,-196,66)
    for yy in(-222,-196,-100):k.disc(0,yy+22,6.5,0x2a2220)
    ball(0,-292,56)
    # шарф
    k.col(sc);c.set_line_width(24);c.move_to(-46,-250);c.curve_to(-20,-228,20,-228,46,-250);c.stroke()
    k.col(mixc(sc,0,.14));c.set_line_width(22);c.move_to(34,-240);c.line_to(46,-190+4*math.sin(t*2));c.stroke();k.line([(-40,-245),(-34,-240)],5,0xffffff,.8);k.line([(-6,-232),(0,-231)],5,0xffffff,.8);k.line([(26,-238),(32,-241)],5,0xffffff,.8)
    # лицо
    for sd in(-1,1):eye(k,sd*22,-302,9.5,look,op)
    for sd in(-1,1):
        q=max(0,-mood);k.line([(sd*34,-322+9*q),(sd*14,-324-7*q)],5,0x3a2c28)
        k.glow(sd*36,-282,15,0xff9a9a,.55)
    k.lg(0,-290,46,-282,[(0,0xffa03a),(1,0xe5681c)])
    if nose:c.move_to(-4+look[0]*4,-297);c.line_to(46+look[0]*8,-284+look[1]*4+6*melt);c.line_to(-4+look[0]*4,-279);c.close_path();c.fill()
    c.new_path();k.col(0x2a2220);c.set_line_width(5.5)
    if mood>=0:c.new_sub_path();c.arc(0,-280,19+3*mood,.35,math.pi-.35)
    else:c.new_sub_path();c.arc(0,-250,15,math.pi+.45,TAU-.45)
    c.stroke()
    if tear>0:k.ell(-24,-286+34*tear,5,7,0x6fc0ff,.95*(1-sm(.8,1,tear)))
    if cap:pomhat(k,0,-332,62,cap)
    else:
        k.lg(-40,-370,40,-370,[(0,hat),(.45,mixc(hat,0xffffff,.25)),(1,mixc(hat,0,.25))]);c.move_to(-42,-334);c.line_to(-32,-392);c.line_to(34,-388);c.line_to(44,-332);c.close_path();c.fill();k.ell(1,-390,33,8,mixc(hat,0,.35))
        k.col(0x8a8f98);c.set_line_width(4);c.new_sub_path();c.arc(0,-388,40,math.pi*1.12,math.pi*1.88);c.stroke()
    if melt>.2:
        for i,(px,py,sp) in enumerate(((44+8,-282,1.1),(-60,-190,.8),(74,-90,.95),(-20,-240,.7))):
            p=(t*sp+i*.37)%1.3
            if p<1:k.ell(px,py+p*p*150,5,8,0x7cc4f5,.9*(1-p*.4))
    c.restore()
def pomhat(k,x,y,r,q=1):
    q=0xe0463c if q in(1,True) else q;c=k.c;k.lg(x-r,y-r,x+r,y,[(0,q),(1,mixc(q,0,.25))]);c.move_to(x-r,y+4);c.curve_to(x-r,y-r*1.25,x+r,y-r*1.25,x+r,y+4);c.close_path();c.fill()
    k.col(0xffffff);k.rr(x-r*1.10,y-r*.20,r*2.2,r*.44,r*.2);c.fill();k.col(0xd9e4f2);c.set_line_width(3)
    for i in range(9):c.move_to(x-r*.96+i*r*.24,y-r*.12);c.line_to(x-r*.96+i*r*.24,y+r*.16);c.stroke()
    k.rg(x,y-r*1.02,r*.32,[(0,0xffffff),(1,0xcfdcee)],-4,-6);k.circ(x,y-r*1.02,r*.32);c.fill()
def head(k,x,y,r,age,look=(0,0),op=1,mood=1,hat=False,tilt=0,girl=False,mouth=0,bride=False):
    c=k.c;c.save();c.translate(x,y);c.rotate(tilt);c.scale(r/100,r/100)
    skin=0xf8c9a4 if not girl else 0xfbd2b2;hair={7:0x6a4023,12:0x5f3a20,17:0x553319,25:0x4a2c17,35:0x45301f,50:0x8b8580,60:0xdfe3e8}.get(age,0x6a4023)
    if girl:hair=0xb9702f
    if bride:hair=0x8a4f24
    # волосы сзади
    if age==17 and not girl:k.col(hair);c.move_to(-108,-20);c.curve_to(-122,60,-112,104,-88,112);c.line_to(88,112);c.curve_to(112,104,122,60,108,-20);c.close_path();c.fill()
    if bride:k.col(hair);k.ell(0,-14,112,112,hair);k.ell(-86,60,30,58,hair);k.ell(86,60,30,58,hair)
    if girl:
        for sd in(-1,1):k.ell(sd*122,34,30,56,hair,1,sd*-.35);k.disc(sd*104,-8,15,0xe5466a)
    for sd in(-1,1):k.ell(sd*98,8,20,26,mixc(skin,0xd98c66,.35));k.ell(sd*98,8,10,14,mixc(skin,0xc96f4c,.5))
    k.rg(0,0,106,[(0,mixc(skin,0xffffff,.25)),(.7,skin),(1,mixc(skin,0xd58a64,.45))],-30,-38);c.move_to(-98,-10);c.curve_to(-100,-118,100,-118,98,-10);c.curve_to(98,62,52,102,0,102);c.curve_to(-52,102,-98,62,-98,-10);c.close_path();c.fill()
    for sd in(-1,1):k.glow(sd*56,40,30,0xff7f6a,.42)
    # борода
    if age>=50:
        k.col(hair);c.move_to(-99,-6);c.curve_to(-104,96,-56,142,0,146);c.curve_to(56,142,104,96,99,-6);c.curve_to(84,40,56,38,34,34);c.curve_to(14,26,-14,26,-34,34);c.curve_to(-56,38,-84,40,-99,-6);c.close_path();c.fill()
        k.col(mixc(hair,0xffffff,.35));c.set_line_width(5)
        for q in(-40,-14,14,40):c.move_to(q,78);c.curve_to(q-4,98,q+4,112,q,126);c.stroke()
    lk=(look[0],look[1])
    for sd in(-1,1):eye(k,sd*36,-2,15 if age<20 or girl or bride else 13,lk,op)
    if girl or bride:
        for sd in(-1,1):k.line([(sd*50,-12),(sd*60,-20)],4,0x231a18)
    for sd in(-1,1):k.line([(sd*54,-34-(4*mood if mood>0 else 0)),(sd*22,-34-(-8*mood if mood<0 else 6))],8 if not(girl or bride) else 5,mixc(hair,0,.25) if age<50 else hair)
    k.ell(0,24,13 if age<35 else 16,10 if age<35 else 13,mixc(skin,0xd9785a,.42))
    # рот
    my=56 if age<50 else 58
    if mouth>.05:k.col(0x8b2b2b);k.ell(0,my,20,17*mouth+3);c.fill();k.ell(0,my+9*mouth,11,6*mouth,0xe87878)
    else:
        k.col(0x8b3a30);c.set_line_width(6.5)
        if mood>=0:c.new_sub_path();c.arc(0,my-18,27,.5,math.pi-.5)
        else:c.new_sub_path();c.arc(0,my+20,20,math.pi+.55,TAU-.55)
        c.stroke()
    if age==35:k.col(hair);c.move_to(0,36);c.curve_to(-20,32,-46,40,-52,56);c.curve_to(-34,58,-14,54,0,46);c.curve_to(14,54,34,58,52,56);c.curve_to(46,40,20,32,0,36);c.close_path();c.fill()
    # волосы
    if hat:pomhat(k,0,-46,106)
    elif girl:k.col(hair);c.move_to(-102,0);c.curve_to(-112,-128,112,-128,102,0);c.curve_to(82,-48,40,-66,0,-60);c.curve_to(-40,-66,-82,-48,-102,0);c.close_path();c.fill()
    elif bride:
        k.col(hair);c.move_to(-102,8);c.curve_to(-114,-126,114,-126,102,8);c.curve_to(92,-40,40,-72,-10,-64);c.curve_to(-54,-56,-88,-40,-102,8);c.close_path();c.fill()
        for i in range(7):k.disc(-66+i*22,-88+abs(i-3)*7,12,0xffffff);k.disc(-66+i*22,-88+abs(i-3)*7,4.5,0xffd76a)
    elif age in(7,12):
        k.col(hair);c.move_to(-104,-4);c.curve_to(-118,-130,118,-130,104,-4);c.curve_to(96,-40,80,-58,62,-62);c.line_to(44,-40);c.line_to(24,-64);c.line_to(4,-40);c.line_to(-20,-64);c.line_to(-44,-42);c.line_to(-62,-62);c.curve_to(-82,-54,-96,-36,-104,-4);c.close_path();c.fill()
        k.line([(6,-106),(22,-128),(12,-140)],10,hair)
    elif age==17:k.col(hair);c.move_to(-110,40);c.curve_to(-126,-136,126,-136,110,40);c.curve_to(100,-20,70,-56,20,-66);c.curve_to(-10,-40,-60,-34,-88,-20);c.curve_to(-98,0,-102,20,-110,40);c.close_path();c.fill()
    elif age==25:k.col(hair);c.move_to(-102,-6);c.curve_to(-118,-128,100,-142,104,-8);c.curve_to(94,-48,60,-66,10,-62);c.curve_to(-40,-62,-80,-60,-102,-6);c.close_path();c.fill()
    elif age==35:k.col(hair);c.move_to(-102,0);c.curve_to(-112,-120,112,-120,102,0);c.curve_to(94,-50,60,-76,0,-76);c.curve_to(-60,-76,-94,-50,-102,0);c.close_path();c.fill()
    else:
        k.col(hair);c.move_to(-102,8);c.curve_to(-112,-70,-84,-104,-60,-96);c.curve_to(-78,-70,-88,-40,-92,2);c.close_path();c.fill();c.move_to(102,8);c.curve_to(112,-70,84,-104,60,-96);c.curve_to(78,-70,88,-40,92,2);c.close_path();c.fill()
        if age==50:k.col(hair);c.move_to(-76,-80);c.curve_to(-40,-122,40,-122,76,-80);c.curve_to(40,-92,-40,-92,-76,-80);c.close_path();c.fill()
    if age in(12,50,60) and not girl:
        k.col(0x3a3230);c.set_line_width(5);
        for sd in(-1,1):k.circ(sd*36,-2,27);c.stroke()
        k.line([(-9,-4),(9,-4)],5,0x3a3230);k.col(0xffffff,.16);k.circ(-36,-2,25);c.fill();k.circ(36,-2,25);c.fill()
    c.restore()
def bust(k,x,y,r,kind,t=0):
    c=k.c;c.save();c.translate(x,y);c.scale(r/100,r/100);sk=0xf0bd96
    def sh(w,q0,q1,top=104):k.lg(0,top,0,top+300,[(0,q0),(1,q1)]);c.move_to(-34,top-8);c.curve_to(-60,top+22,-w,top+22,-w-8,top+110);c.line_to(-w-14,top+620);c.line_to(w+14,top+620);c.line_to(w+8,top+110);c.curve_to(w,top+22,60,top+22,34,top-8);c.close_path();c.fill()
    k.col(sk);k.rr(-32,60,64,80,20);c.fill()
    if kind=='majka':
        sh(118,sk,0xe5ad84);k.col(0xffffff);c.move_to(-74,122);c.line_to(-48,118);c.curve_to(-40,176,40,176,48,118);c.line_to(74,122);c.curve_to(70,170,92,200,104,216);c.line_to(108,760);c.line_to(-108,760);c.line_to(-104,216);c.curve_to(-92,200,-70,170,-74,122);c.close_path();c.fill()
        for i in range(12):k.line([(-103,226+i*36),(103,226+i*36)],11,0x2f6fc0)
    elif kind=='shkola':
        sh(124,0x2c4376,0x1f2f57);k.col(0xffffff);c.move_to(-44,102);c.line_to(0,170);c.line_to(44,102);c.close_path();c.fill();k.col(0xe02b26);c.move_to(-50,104);c.line_to(0,164);c.line_to(50,104);c.line_to(58,124);c.line_to(12,182);c.line_to(44,262);c.line_to(8,236);c.line_to(-22,268);c.line_to(-12,182);c.line_to(-58,124);c.close_path();c.fill();k.disc(0,176,13,0xc02320)
    elif kind=='dzhins':
        sh(140,0x5d86bd,0x3d659c);k.col(0xf2f2ee);c.move_to(-40,104);c.line_to(0,240);c.line_to(40,104);c.close_path();c.fill();k.line([(-40,106),(-6,246),(-6,700)],5,0xe2b35a);k.line([(40,106),(6,246),(6,700)],5,0xe2b35a)
    elif kind=='kostyum':
        sh(144,0x2b2f3d,0x191c27);k.col(0xffffff);c.move_to(-42,102);c.line_to(0,300);c.line_to(42,102);c.close_path();c.fill();k.col(0x8d2231);c.move_to(-26,132);c.line_to(0,146);c.line_to(26,132);c.line_to(26,166);c.line_to(0,152);c.line_to(-26,166);c.close_path();c.fill();k.disc(-84,190,15,0xffffff);k.disc(-84,190,6,0xffcf4a)
    elif kind=='sviter':
        sh(148,0x4f8a6a,0x35664d);k.line([(-40,110),(0,138),(40,110)],20,0x3f7257)
        for i in range(8):k.line([(-120+i*34,214),(-103+i*34,234),(-86+i*34,214)],7,0xf1e7cf,.9)
    elif kind=='kofta':
        sh(150,0x8a5a48,0x603b2f);k.col(0xdfe8f2);c.move_to(-44,102);c.line_to(0,290);c.line_to(44,102);c.close_path();c.fill();k.line([(-44,104),(0,292),(0,700)],9,0x5a382c);k.line([(44,104),(0,292)],9,0x5a382c)
    elif kind=='fata':
        k.col(0xffffff,.6);c.move_to(-120,-60);c.curve_to(-190,120,-190,400,-200,760);c.line_to(200,760);c.curve_to(190,400,190,120,120,-60);c.close_path();c.fill();sh(98,0xffffff,0xe6ebf5,112);k.col(0xffffff)
        for i in range(9):k.disc(-46+i*11.5,136+18*math.sin(i/8*math.pi),5,0xf3ead2)
    elif kind=='platye':
        sh(98,0xf0688a,0xd1446c,112)
        for i in range(14):k.disc(-80+((i*61)%170),190+((i*47)%210),8,0xffffff,.9)
    elif kind=='palto':sh(150,0x5b6472,0x3b434f);k.line([(-70,112),(0,132),(70,112)],38,0xb9474a);k.line([(34,130),(40,250)],34,0xa33c40)
    c.restore()
def baby(k,x,y,s,t):
    c=k.c;c.save();c.translate(x,y);c.rotate(-.28);c.scale(s,s);k.lg(-90,-40,90,60,[(0,0xfff0c9),(1,0xf4c987)]);k.ell(0,0,108,62);c.fill();k.disc(-52,-10,40,0xfbd2b2);eye(k,-66,-10,5,(0,0),1 if (t%2)>.2 else .1);eye(k,-40,-10,5,(0,0),1 if (t%2)>.2 else .1);k.disc(-53,4,4,0xe89a80);k.col(0x9a4a3c);c.set_line_width(3);c.new_sub_path();c.arc(-53,8,8,.4,math.pi-.4);c.stroke();k.line([(-10,-52),(20,60)],8,0xe89a4a);k.line([(40,-50),(60,46)],8,0xe89a4a);c.restore()
def guitar(k,x,y,s,r):
    c=k.c;c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);k.lg(-80,-80,80,80,[(0,0xe59a45),(1,0xa85a1e)]);k.ell(0,60,96,84);c.fill();k.lg(-80,-80,80,80,[(0,0xe59a45),(1,0xb0621f)]);k.ell(0,-52,72,64);c.fill();k.disc(0,6,28,0x3a2010);k.col(0x4a2c17);c.rectangle(-15,-330,30,330);c.fill();k.rr(-23,-392,46,72,10);c.fill();k.col(0x3a2010);c.rectangle(-32,84,64,12);c.fill()
    for i in range(-2,3):k.line([(i*5,-330),(i*5,88)],1.6,0xf4ead0)
    c.restore()
def cone(k,x,y,s):
    c=k.c;c.save();c.translate(x,y);c.rotate(.12);c.scale(s,s);k.lg(-30,0,30,0,[(0,0xe8b36a),(1,0xc98a42)]);c.move_to(-34,0);c.line_to(34,0);c.line_to(16,96);c.line_to(-16,96);c.close_path();c.fill();k.rg(0,-22,48,[(0,0xffffff),(1,0xf1e2c4)],-10,-14);k.circ(0,-22,44);c.fill();k.disc(0,-62,24,0xffffff);c.restore()
# ---------- места
rnd=random.Random(3)
FL=[(rnd.random(),rnd.random(),rnd.random(),rnd.random()) for _ in range(260)]
def snowfall(k,t,n,a=1,wind=0,layer=0):
    for i in range(n):
        u,v,z,q=FL[i%260];z=.4+z*.9;x=(u*1180+wind*t*z+26*math.sin(t*z+i))%1180-50;y=(v*2000+t*(90+90*q)*z)%2000-40;k.disc(x,y,2+3.8*z*z*.7,0xffffff,a*(.35+.4*z))
def fir(k,x,y,s,snow=1,col=0x2c6a58):
    c=k.c
    for i in range(4):
        yy=y-s*.22*i;w=s*.32*(1-i*.2);k.col(mixc(col,0,.12*(3-i)*.4));c.move_to(x-w,yy);c.curve_to(x-w*.3,yy-s*.12,x-w*.1,yy-s*.22,x,yy-s*.38);c.curve_to(x+w*.1,yy-s*.22,x+w*.3,yy-s*.12,x+w,yy);c.curve_to(x+w*.3,yy+s*.03,x-w*.3,yy+s*.03,x-w,yy);c.fill()
        if snow:k.col(0xf4f9ff,.95*snow);c.move_to(x-w,yy);c.curve_to(x-w*.3,yy-s*.12,x-w*.1,yy-s*.22,x,yy-s*.38);c.curve_to(x-w*.02,yy-s*.2,x-w*.2,yy-s*.07,x-w*.35,yy-s*.02);c.close_path();c.fill()
def yard(k,t,season,cam=0):
    c=k.c;w=season=='winter'
    if w:k.lg(0,0,0,1350,[(0,0x2b4f9c),(.5,0x7c8fd6),(.85,0xf0b3b4),(1,0xffd9b0)])
    else:k.lg(0,0,0,1300,[(0,0x3f9ff0),(.7,0xa9dcff),(1,0xe9f7ff)])
    c.paint()
    if not w:
        k.glow(850,330,420,0xfff0a0,.8);k.disc(850,330,105,0xffe15a);k.disc(850,330,88,0xfff09a)
        for x,y,s in((190,300,1),(520,180,.7),(980,620,.6)):
            for dx,dy,q in((-70,10,46),(-20,-18,60),(46,-6,54),(92,14,38)):k.disc(x+dx*s+t*6,y+dy*s,q*s,0xffffff,.92)
    else:
        k.disc(230,360,74,0xfff6dc,.95);k.glow(230,360,240,0xfff0d0,.45)
    # дом
    hx,hy=640,1210;k.col(0xb98d68 if not w else 0x8e7f92);c.rectangle(hx,hy-420,520,460);c.fill()
    for i in range(1,11):k.line([(hx,hy-420+i*42),(1100,hy-420+i*42)],3,0x7a5a40 if not w else 0x6b6078,.5)
    k.col(0x8e4433 if not w else 0xf1f6ff);c.move_to(hx-50,hy-410);c.line_to(hx+240,hy-610);c.line_to(1140,hy-610);c.line_to(1140,hy-410);c.close_path();c.fill()
    if w:k.col(0xcfdcf2);c.rectangle(hx-50,hy-418,600,16);c.fill()
    for x in(700,900):
        k.col(0xf6efe2);k.rr(x-12,hy-330,144,190,8);c.fill()
        if w:k.lg(x,hy-318,x,hy-150,[(0,0xffd27a),(1,0xffa64a)])
        else:k.lg(x,hy-318,x,hy-150,[(0,0x9fd4f2),(1,0x5a94c4)])
        c.rectangle(x,hy-318,120,166);c.fill();k.col(0xf6efe2);c.rectangle(x+55,hy-318,10,166);c.fill();c.rectangle(x,hy-262,120,9);c.fill()
        if w:k.glow(x+60,hy-235,170,0xffb050,.35)
    if not w: # сосульки капают
        for i in range(9):
            x=hx-30+i*58;L=34+22*((i*7)%5)/4;k.col(0xe6f5ff,.95);c.move_to(x-9,hy-410);c.line_to(x,hy-410+L);c.line_to(x+9,hy-410);c.close_path();c.fill();p=(t*.9+i*.31)%1.2;
            if p<1:k.ell(x,hy-405+L+p*p*430,4,7,0xbfe6ff,.9)
    for x,y,s in((40,1235,430),(150,1222,270),(432,1218,250),(500,1222,330)):fir(k,x,y,s,1 if w else .18,0x2c6a58 if not w else 0x2a5470)
    # земля
    def hill(y0,a,ph,st):
        c.move_to(0,H);c.line_to(0,y0)
        for x in range(0,W+12,12):c.line_to(x,y0+a*math.sin(x/240+ph))
        c.line_to(W,H);c.close_path();k.lg(0,y0-a,0,H,st);c.fill()
    if w:hill(1220,16,.4,[(0,0xe9f0ff),(1,0x9fb4e6)]);hill(1400,20,2,[(0,0xffffff),(.6,0xcddaf8),(1,0x9db3ea)])
    else:
        hill(1220,14,.4,[(0,0xcfe2c0),(1,0x8a9a62)]);hill(1390,20,2,[(0,0x9aa866),(.5,0x7f8a50),(1,0x646c3e)])
        for x,y,rx,ry in((150,1470,190,34),(880,1520,240,40),(420,1700,300,50),(960,1800,230,44)):k.ell(x,y,rx,ry,0xf2f7ff,.97);k.ell(x+14,y+9,rx*.95,ry*.8,0xd4e2f4,.6);k.ell(x,y-3,rx*.9,ry*.75,0xffffff,.95)
        for x,y,rx in((640,1600,130),(130,1640,110),(760,1760,120)):
            k.ell(x,y,rx,rx*.17,0x79b7e8,.85);k.ell(x-10,y-3,rx*.6,rx*.07,0xffffff,.45);p=(t*.8+x*.01)%1;k.col(0xffffff,.6*(1-p));c.set_line_width(3);k.ell(x+20,y,rx*.7*p,rx*.12*p);c.stroke()
        for i in range(12):
            x=40+i*92+17*((i*5)%3);y=1580+((i*137)%260);k.line([(x,y),(x-3,y-26)],4,0x4f9a3a);k.disc(x-3,y-32,9,0xffffff);k.disc(x-3,y-32,4,0xffd23c)
def kid_body(k,x,y,s,t,coat=0xc23a32,arms=0,legs=True,walk=0):
    c=k.c;c.save();c.translate(x,y);c.scale(s,s);k.ell(0,2,74,12,0x2b3f66,.28)
    for sd in(-1,1):
        o=10*math.sin(walk*6+sd*1.57)*(walk>0);k.col(0x33415c);k.rr(sd*24-17,-74+o*.3,34,70,12);c.fill();k.col(0x5a3b26);k.rr(sd*26-24,-22+min(0,o),48,24,11);c.fill()
    k.lg(-70,-200,70,-60,[(0,mixc(coat,0xffffff,.12)),(1,mixc(coat,0,.22))]);c.move_to(-54,-58);c.curve_to(-74,-150,-50,-206,0,-208);c.curve_to(50,-206,74,-150,54,-58);c.close_path();c.fill()
    k.line([(0,-204),(0,-62)],4,mixc(coat,0,.4),.7)
    for yy in(-170,-130,-90):k.disc(9,yy,6,0xffe0a0)
    c.restore()
def fridge_freezer(k,t,year,op,snow_kw,person,season,frost=0,stuff=0):
    """вид изнутри морозилки. op 0..1 дверь открыта"""
    c=k.c;k.col(0x0a1526);c.paint()
    X0,Y0,X1,Y1=170,330,910,1330  # проём
    # снаружи: кухня
    if op>.01:
        c.save();c.rectangle(X0,Y0,X1-X0,Y1-Y0);c.clip()
        wall={0:0xe9d9a8,1:0xd9e4c8,2:0xf0d9c0,3:0xdfe6ee,4:0xe8e2d4}[stuff];k.lg(0,Y0,0,Y1,[(0,mixc(wall,0xffffff,.35)),(1,wall)]);c.paint()
        # окно с временем года
        wx,wy=600,430;k.col(0xffffff);k.rr(wx-16,wy-16,292,392,10);c.fill();sk={'summer':(0x4fb0f5,0xc8ecff),'autumn':(0x9aa6b8,0xe0c9a8),'winter':(0x6f86c8,0xe7ecff),'spring':(0x7cc6f5,0xe6f7ff),'night':(0x131f4a,0x31407c)}[season]
        k.lg(0,wy,0,wy+360,[(0,sk[0]),(1,sk[1])]);c.rectangle(wx,wy,260,360);c.fill();c.save();c.rectangle(wx,wy,260,360);c.clip()
        tc={'summer':0x4aa83c,'autumn':0xe0862a,'winter':0xf3f8ff,'spring':0x9fd46a,'night':0x2a3a66}[season];k.line([(wx+150,wy+380),(wx+146,wy+220)],20,0x6a4a30)
        for dx,dy,q in((90,150,64),(190,140,70),(140,90,74),(150,200,66)):k.disc(wx+dx,wy+dy,q,tc);
        if season in('summer','spring'):k.disc(wx+40,wy+50,30,0xffe36a)
        if season in('winter','night'):
            for i in range(26):u,v,z,q=FL[i];k.disc(wx+u*260,wy+(v*400+t*70)%380,3+3*z,0xffffff,.9)
        if season=='autumn':
            for i in range(8):u,v,z,q=FL[i];yy=(v*400+t*80)%400;k.ell(wx+u*260+16*math.sin(t*2+i),wy+yy,8,5,0xe0862a,1,t*2+i)
        c.restore();k.col(0xffffff);c.rectangle(wx+124,wy,12,360);c.fill();c.rectangle(wx,wy+130,260,10);c.fill()
        person(k)
        c.restore()
    # дверь
    if op<.99:
        w=(X1-X0)*(1-op);k.lg(X1-w,0,X1,0,[(0,0xb9c9dc),(1,0x7d92ae)]);c.rectangle(X1-w,Y0,w,Y1-Y0);c.fill()
        if op<.02:k.col(0x050b16,.93);c.rectangle(X0,Y0,X1-X0,Y1-Y0);c.fill();k.glow(540,830,520,0x2a4c86,.22)
    li=.12+.88*sm(0,.8,op)
    # стенки
    def quad(p,q0,q1):c.move_to(*p[0]);[c.line_to(*z) for z in p[1:]];c.close_path();k.lg(p[0][0],p[0][1],p[2][0],p[2][1],[(0,q0),(1,q1)]);c.fill()
    sh=lambda q:mixc(0x0a1730,q,li)
    quad([(0,0),(W,0),(X1,Y0),(X0,Y0)],sh(0x8fb2d8),sh(0xd4e6f8));quad([(0,0),(X0,Y0),(X0,Y1),(0,H)],sh(0x7fa4cf),sh(0xbcd6f0));quad([(W,0),(X1,Y0),(X1,Y1),(W,H)],sh(0x7fa4cf),sh(0xbcd6f0));quad([(0,H),(W,H),(X1,Y1),(X0,Y1)],sh(0xeaf4ff),sh(0xc4daf2))
    # иней
    r=random.Random(5)
    for i in range(90):
        a=r.random()*TAU;x=540+math.cos(a)*(400+r.random()*260);y=840+math.sin(a)*(560+r.random()*520)
        if X0+6<x<X1-6 and Y0+6<y<Y1-6:continue
        q=14+r.random()*46;k.rg(x,y,q,[(0,sh(0xffffff),.75),(1,sh(0xffffff),0)]);k.circ(x,y,q);c.fill()
    k.col(sh(0xffffff));c.set_line_width(20+34*frost);c.rectangle(X0-6,Y0-6,X1-X0+12,Y1-Y0+12);c.stroke()
    if frost>0:
        for i in range(70):
            a=i/70*TAU;x=540+math.cos(a)*(X1-X0)*.52;y=830+math.sin(a)*(Y1-Y0)*.52;x=min(X1,max(X0,540+math.cos(a)*620));y=min(Y1,max(Y0,830+math.sin(a)*800));k.disc(x,y,frost*(26+22*((i*7)%5)/4),sh(0xffffff),.95)
    # сияние от двери
    if op>.05:k.rg(540,830,900,[(0,0xfff2cc,.07*op),(1,0xfff2cc,0)]);c.paint()
    # припасы
    c.save();bx,by=842,1560;k.ell(bx,by+10,150,26,0x34507f,.3*li);q={0:0x3a7bc8,1:0x3a7bc8,2:0xc8473a,3:0x4a9a48,4:0x7a4ac0}[stuff];k.lg(bx-120,by-240,bx+120,by,[(0,sh(mixc(q,0xffffff,.2))),(1,sh(q))]);k.rr(bx-125,by-236,250,240,18);c.fill();k.col(sh(0xffffff));k.rr(bx-104,by-206,208,70,10);c.fill()
    for i in range(3):k.ell(bx-64+i*64,by-70,34,27,sh(0xf6e6c4));k.col(sh(0xd9c094));c.set_line_width(4);c.new_sub_path();c.arc(bx-64+i*64,by-66,19,math.pi,TAU);c.stroke()
    k.put=1;c.restore();LAB['pel'].draw(k,bx,by-171,li)
    snowman(k,**snow_kw)
    if op<.9:k.col(0x050c1c,.47*(1-sm(0,.8,op)));c.paint()
    # глаза видны в темноте
    if op<.5:
        sx,sy,ss=snow_kw['x'],snow_kw['y'],snow_kw['s'];a=1-sm(0,.5,op)
        for sd in(-1,1):
            if snow_kw.get('op',1)>.15:k.disc(sx+sd*22*ss+snow_kw['look'][0]*3,sy-302*ss,11*ss,0xffffff,.95*a);k.disc(sx+sd*22*ss+snow_kw['look'][0]*5*ss,sy-302*ss+snow_kw['look'][1]*4,6*ss,0x10182c,a)
class Lab:
    def __init__(s,name,*a,**kw):
        from txt import layer;layer(name,*a,**kw);b=open(f'txt/{name}.l','rb').read();w,hh=struct.unpack('ii',b[:8]);d=np.frombuffer(b[8:],np.uint8).reshape(hh,w,4).astype(np.float32);o=np.zeros_like(d);al=d[...,3:]/255;o[...,:3]=d[...,2::-1]*al;o[...,3]=d[...,3];s.buf=bytearray(o.astype(np.uint8).tobytes());s.w,s.h=w,hh;s.s=C.ImageSurface(C.FORMAT_ARGB32,w,hh,s.buf,w*4)
    def draw(s,k,x,y,a=1):
        if a<=.003:return
        k.c.save();k.c.set_source_surface(s.s,int(x-s.w/2),int(y-s.h/2));k.c.paint_with_alpha(min(1,a));k.c.restore()
LAB={}
def labs():
    LAB['pel']=Lab('sn_pel','ПЕЛЬМЕНИ',30,800,color=(40,60,110),shadow=0);LAB['wm']=Lab('wm','лайков',30,500,alpha=95,shadow=40)
    for y in('Март 1975','Июль 1975','Декабрь 1975','1980','1985','1993','2003','2018','2025'):LAB[y]=Lab('sn_'+y.replace(' ','_'),y,58,700,shadow=255)
    LAB['end']=Lab('sn_end','Кто тебя ждёт?',58,700,shadow=255)
