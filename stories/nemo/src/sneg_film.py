import sys;sys.path.insert(0,'src')
from sneg import *
T=48.5
def bob(t,a=1):return a*math.sin(t*2.1)
def wink(t,ph=0):return .08 if ((t+ph)%3.3)<.13 else 1
def persona(age,kind,y0,extra=None,hat=False,mood=1,mouth=0,r=150,x=440,look=(-.55,.55),before=None):
    def f(k,t,pop):
        y=lerp(1500,y0,pop)+bob(t,5)
        if before:before(k,t,y,pop)
        bust(k,x,y,r,kind,t);head(k,x,y,r,age,look,wink(t,.7),mood,hat,.03*math.sin(t*1.7),mouth=mouth(t) if callable(mouth) else mouth)
        if extra:extra(k,t,y)
    return f
def ex_cone(k,t,y):cone(k,640,y+190+8*math.sin(t*3),1.35);k.ell(640,y+268+8*math.sin(t*3),34,26,0xf0bd96)
def ex_git(k,t,y):guitar(k,500,y+440,1.05,.95+.03*math.sin(t*8));k.ell(505,y+400+11*math.sin(t*9),34,26,0xf0bd96);k.ell(712,y+262,32,24,0xf0bd96)
def bf_bride(k,t,y,pop):yy=lerp(1500,820,pop)+bob(t+1,5);bust(k,690,yy+30,128,'fata');head(k,690,yy+30,128,25,(-.6,.5),wink(t,1.9),1,False,-.05,bride=True)
def ex_baby(k,t,y):baby(k,600,y+330,1.35,t);k.ell(700,y+372,36,27,0xf0bd96)
OPEN=[ # t0,t1,год,персонаж,сезон,кухня
 (9.7,12.5,'Июль 1975',persona(7,'majka',1010,ex_cone,mouth=lambda t:.5*max(0,math.sin(t*5))),'summer',0),
 (17.2,19.0,'1980',persona(12,'shkola',960),'autumn',0),
 (19.2,21.1,'1985',persona(17,'dzhins',890,ex_git,mouth=lambda t:.6*abs(math.sin(t*4))),'spring',1),
 (21.3,23.3,'1993',persona(25,'kostyum',800,before=bf_bride,x=400,r=140),'summer',2),
 (23.5,25.5,'2003',persona(35,'sviter',800,ex_baby),'winter',3),
 (25.7,28.0,'2018',persona(50,'kofta',780,look=(-.55,.5)),'autumn',4)]
def girl_scene(k,t,tt):
    pop=easeb(tt/.5);y=lerp(1500,1010,pop)+bob(t,4);gx=lerp(520,650,sm(2.2,2.9,tt))
    g=sm(2.0,2.9,tt)
    if g>0:yy=lerp(1500,770,g)+bob(t+.5,3);bust(k,390,yy,150,'kofta');head(k,390,yy,150,60,(-.45,.6),wink(t,.4) if tt<4.2 else .1 if tt<4.5 else 1,1,False,.03)
    if g>0 and tt>3.3:
        p=(tt-3.3)/1.1
        if p<1:yy=770+bob(t+.5,3);k.ell(390-54,yy+34+60*p,8,12,0x8fd0ff,.95*(1-sm(.8,1,p)))
    lx=-.7 if tt<1.4 else .5 if tt<2.3 else -.7
    bust(k,gx,y,138,'platye');head(k,gx,y,138,7,(lx,.5 if tt<1.4 else -.4 if tt<2.3 else .5),1,1,False,.05*math.sin(t*2),girl=True,mouth=.95*(sm(.35,.55,tt)*(1-sm(2.6,2.9,tt))) if tt<2.9 else 0)
def easeb(t):t=min(1,max(0,t));s=1.4;t-=1;return t*t*((s+1)*t+s)+1
def door(t,a,b,d=.28):return sm(a,a+d,t)*(1-sm(b-d,b,t))
def cam(k,z,cx,cy):
    cx=min(1080-540/z,max(540/z,cx));cy=min(1920-960/z,max(960/z,cy));k.c.translate(540,960);k.c.scale(z,z);k.c.translate(-cx,-cy)
def frame(t,sc):
    k=K(sc);c=k.c;lab=[]
    if t<5.0:
        c.save();z=1+.05*t/5;cam(k,z,540+10*t,960+14*t);yard(k,t,'spring')
        idea=sm(3.0,3.2,t);j=abs(math.sin((t-3.1)*7))*46*(t>3.1)*(1-sm(3.9,4.2,t))
        snowman(k,640,1580,1.52,(-.7,.1),-1 if t<3.7 else 1,wink(t),.35+.35*sm(0,3,t),.0+.8*sm(3.6,3.9,t),(),t,tear=((t*.8)%1.25 if t<3 else 0))
        bx=lerp(286,300,sm(0,2,t));kid_body(k,bx,1660-j,1.78,t);head(k,bx,1258-j+3*math.sin(t*2),120,7,(.85,.05) if t>1.2 else (.6+.3*t,.5-.4*t),wink(t,1.2),-1 if t<3.05 else 1,True,.05*math.sin(t*1.6),mouth=.9*idea*(1-sm(4.0,4.3,t)))
        if 3.05<t<4.3:
            a=1-sm(4.0,4.3,t)
            for i in range(5):an=-math.pi/2+(i-2)*.42;q=sm(3.05,3.25,t);k.line([(bx+170*math.cos(an),1190-j+175*math.sin(an)),(bx+(170+58*q)*math.cos(an),1190-j+(175+58*q)*math.sin(an))],11,0xffe066,a)
        c.restore();lab.append(('Март 1975',sm(.0,.01,t)*(1-sm(2.4,2.8,t))))
    elif t<6.9: # бегут домой
        q=(t-5)/1.9;c.save();x=lerp(150,900,q);cam(k,1.12,540+40*q,1010);yard(k,t,'spring');h_=abs(math.sin(t*11))*34;z=lerp(1.75,1.15,q);y=lerp(1690,1420,q)
        snowman(k,x+95*z,y-70*z-h_,.80*z,(.6,-.1),1,1,.75,1,(),t)
        kid_body(k,x,y-h_,z,t,walk=t*1.7);head(k,x+8,y-226*z-h_,68*z,7,(.9,0),1,1,True,.10,mouth=.6)
        for i in range(7):
            p=(t*2.3+i*.17)%1;k.disc(x-40*z-90*p*(1+i*.1),y-10-60*math.sin(p*math.pi)*(.4+i*.12),7*(1-p)+2,0x9fd0f2,.9*(1-p))
        c.restore()
        if t>6.72:k.col(0x050b16,sm(6.72,6.9,t));c.paint()
    elif t<13.0 or 17.0<=t<28.6:
        op=0;yr=None;per=lambda k:None;sea,st='summer',0;kw=dict(x=330,y=1590,s=1.35,look=(.35*math.sin(t*1.1),-.25),mood=0,op=wink(t),t=t,arm=0)
        if t<9.3: # кладёт в морозилку
            u=t-6.9;op=1-sm(1.95,2.3,u) if u>.3 else sm(0,.25,u);pop=easeb((u-.05)/.4);sea='spring';md=lerp(.75,0,sm(.9,1.9,u));p=sm(.35,.95,u)
            def per(k,u=u,pop=pop):y=lerp(1500,980,pop)+bob(t,4);bust(k,440,y,150,'majka');head(k,440,y,150,7,(-.5,.5),wink(t),1,True,.04,mouth=.5*sm(1.1,1.3,u)*(1-sm(1.6,1.8,u)))
            kw.update(x=lerp(470,330,p),y=lerp(1330,1590,p)-120*math.sin(p*math.pi)*(p<1),s=lerp(1.0,1.35,p),melt=md,mood=1 if u>.8 else 0,arm=.9*sm(1.2,1.5,u)*(1-sm(1.9,2.1,u)),look=(.4,-.6) if u<2.1 else(.3,-.1))
            if u<.35:kw['s']=.001
        for a,b,y_,f,se,sti in OPEN:
            if a-.02<=t<b:
                op=door(t,a,b);yr=(y_,sm(a+.12,a+.3,t)*(1-sm(b-.25,b-.1,t)));pp=easeb((t-a-.05)/.42);per=lambda k,f=f,pp=pp:f(k,t,pp);sea,st=se,sti;kw.update(look=(.45,-.65),mood=1,arm=.9*sm(a+.2,a+.45,t)*(.75+.25*math.sin(t*9)),op=1)
            elif t>=b:st=max(st,sti)
        fridge_freezer(k,t,'',op,kw,per,sea,.12*sm(17,28,t),st)
        if yr:lab.append(yr)
    elif t<17.0: # декабрь, гуляют
        u=t-13;c.save();cam(k,1.02+.05*u/4,540,1000);yard(k,t,'winter');ha=abs(math.sin(u*4.4));hb=abs(math.sin(u*4.4+1.1))
        snowman(k,720,1600-46*hb*(u<3.4),1.45,(-.6,0),1,1,0,.75+.25*math.sin(u*8),(),t)
        kid_body(k,320,1650-70*ha*(u<3.4),1.78,t);head(k,320,1248-70*ha*(u<3.4),120,7,(.8,.05),wink(t),1,True,.09*math.sin(u*4.4),mouth=.85*(u<3.3))
        snowfall(k,t,150);c.restore();lab.append(('Декабрь 1975',sm(.15,.4,u)*(1-sm(2.6,2.9,u))))
        if u<.3:k.col(0x050b16,1-sm(0,.3,u));c.paint()
        if u>3.75:k.col(0x050b16,sm(3.75,4,u));c.paint()
    elif t<33.4: # дверь больше не открывают
        u=t-28.6;ey=1-.92*sm(3.2,4.4,u);lk=(.4*math.sin(u*1.6),-.3+.5*sm(2,3.5,u));kw=dict(x=330,y=1590,s=1.35,look=lk,mood=-1 if u>1.4 else 0,op=wink(t) if u<3.2 else max(.05,ey),t=t*.4,arm=0)
        fridge_freezer(k,t,'',0,kw,lambda k:None,'night',.12+.75*sm(0,4.5,u),4)
        for i in range(60):
            a,b,z,q=FL[i];k.disc(a*1080,((b*1900+u*24*(z+.4))%1900),2+3*z,0xbfd8ff,.28*sm(.3,1.5,u))
    elif t<39.4: # открыла внучка
        u=t-33.4;op=sm(0,.35,u)*(1-sm(5.75,6.0,u));kw=dict(x=330,y=1590,s=1.35,look=(.6,-.5) if u<2.3 else(.1,-.75),mood=0 if u<1.0 else 1,op=.05 if u<.5 else 1,t=t,arm=.95*sm(2.8,3.2,u)*(.8+.2*math.sin(t*9)),tear=max(0,(u-3.6)/1.1) if 3.6<u<4.7 else 0)
        fridge_freezer(k,t,'',op,kw,lambda k:girl_scene(k,t,u-.1),'winter',.87,4);lab.append(('2025',sm(.5,.8,u)*(1-sm(2.4,2.7,u))))
    else: # снова вместе
        u=t-39.4;c.save();z=1.0+.13*sm(0,8.5,u);cam(k,z,540,1000+60*sm(0,8.5,u));yard(k,t,'winter')
        # дед
        put=sm(2.2,3.0,u);kid_body(k,250,1690,2.45,t,0x4c5666);k.line([(214,1236),(258,1262),(306,1240)],40,0xb9474a)
        tl=.10*sm(3.2,4,u);head(k,252,1138+3*math.sin(t*1.5),128,60,(.75,.35),wink(t) if u<5 else .1 if u<6.4 else 1,1,put<.02,tl)
        # шапка летит к снеговику
        sx,sy,ss=585,1640,1.5
        snowman(k,sx,sy,ss,(-.6,-.35) if u<3.4 else ((-.5,-.2) if u<5.2 else(.5,-.1)),1,1 if (u%2.9)>.12 else .1,0,.35+.5*sm(3,3.4,u)*(u<4.6)+.35*(u>=4.6),(),t,cap=1 if put>=1 else 0,tear=max(0,(u-3.6)/1.3) if 3.6<u<4.9 else 0) if put<=0 or put>=1 else snowman(k,sx,sy,ss,(-.6,-.5),1,1,0,.35,(),t,cap=1 if put>.93 else 0)
        if 0<put<.93:
            hx=lerp(252,sx,put);hy=lerp(1080,sy-332*ss,put)-190*math.sin(put*math.pi);c.save();c.translate(hx,hy);c.rotate(.5*math.sin(put*math.pi));pomhat(k,0,0,lerp(136,93,put));c.restore()
        # внучка
        kid_body(k,880,1680,1.72,t,0xd9486e);jh=abs(math.sin(u*5))*24*(3.0<u<4.6);head(k,880,1290-jh,114,7,(-.8,0),wink(t,.9),1,False,-.06,girl=True,mouth=.8*sm(3.0,3.2,u)*(1-sm(4.4,4.7,u)))
        k.lg(770,1190,990,1240,[(0,0xffffff),(1,0xdfe8f5)]);k.rr(772,1196-jh,216,44,20);c.fill();k.col(0x5aa7e0);c.move_to(778,1204-jh);c.curve_to(782,1090-jh,978,1090-jh,982,1204-jh);c.close_path();c.fill();k.disc(880,1108-jh,27,0xffffff)
        snowfall(k,t,190);c.restore()
        if u<.35:k.col(0xffffff,1-sm(0,.35,u));c.paint()
        lab.append(('end',sm(5.4,6.0,u)))
        if u>8.8:k.col(0x050b16,.0);
    # надписи
    for n,a in lab:LAB[n].draw(k,540,205,a)
    LAB['wm'].draw(k,950,1864,1)
    a=np.frombuffer(k.s.get_data(),np.uint8).reshape(k.s.get_height(),k.s.get_stride()//4,4)[:,:k.s.get_width(),:3]
    b=cv2.resize(a,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(b,(0,0),9*sc);b=cv2.resize(b,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)
    o=cv2.addWeighted(a,.93,b,.14,-2)
    return o
VG=None
def fin(o,sc):
    global VG
    if VG is None or VG.shape[:2]!=o.shape[:2]:
        y,x=np.mgrid[0:o.shape[0],0:o.shape[1]];v=1-.30*(((x/o.shape[1]-.5)*1.5)**2+((y/o.shape[0]-.5)*1.5)**2);VG=np.repeat((v*255).astype(np.uint8)[...,None],3,2)
    return cv2.multiply(o,VG,scale=1/255)
if __name__=='__main__':
    labs()
    if sys.argv[1]=='p':
        ts=[float(x) for x in sys.argv[3:]];im=[fin(frame(t,.36),.36) for t in ts];n=int(sys.argv[2])
        while len(im)%n:im.append(np.zeros_like(im[0]))
        cv2.imwrite('prev/snf.jpg',np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)]));sys.exit()
    a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];cv2.setNumThreads(1)
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -an -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p -vf scale=out_color_matrix=bt709:out_range=tv -color_primaries bt709 -color_trc bt709 -colorspace bt709 -threads 2 {o}'.split(),stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(fin(frame(i/30,1),1).tobytes())
    p.stdin.close();p.wait()
