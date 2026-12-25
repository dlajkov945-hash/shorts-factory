import sys;sys.path.insert(0,'src')
from sneg2 import *
from txt import layer
T=40.0
def foxhead(k,x,y,s,t,op=1):
    c=k.c;c.save();c.translate(x,y);c.scale(s,s);BK,OR=0x33201f,0xff7a1f
    for sd in(-1,1):
        c.save();c.translate(sd*140,-120);c.rotate(sd*.10+(.10*math.sin(t*9) if sd>0 and (t%2.4)<.5 else 0));c.move_to(-sd*78,60);c.curve_to(-sd*50,-70,sd*10,-170,sd*52,-205);c.curve_to(sd*92,-120,sd*104,-20,sd*82,90);c.close_path();k.lg(0,-200,0,80,[(0,BK),(.36,BK),(.44,0xd9520c),(1,OR)]);c.fill()
        c.move_to(-sd*34,50);c.curve_to(-sd*14,-40,sd*18,-100,sd*44,-128);c.curve_to(sd*66,-70,sd*70,0,sd*54,70);c.close_path();k.lg(0,-120,0,60,[(0,0x5a2a2a),(1,0xffc9b0)]);c.fill();c.restore()
    c.move_to(0,-180);c.curve_to(145,-190,245,-90,255,10);c.curve_to(215,70,115,140,0,212);c.curve_to(-115,140,-215,70,-255,10);c.curve_to(-245,-90,-145,-190,0,-180);c.close_path();k.lg(0,-180,0,210,[(0,0xff9238),(.55,OR),(1,0xf0691a)]);c.fill()
    for sd in(-1,1):
        c.move_to(0,50);c.curve_to(sd*60,-10,sd*170,-20,sd*255,8);c.curve_to(sd*215,75,sd*110,140,0,212);c.close_path();k.col(0xfff6ea);c.fill();eye(k,sd*112,-20,36,(0,0),op)
    k.ell(0,136,40,28,0x1d1216);k.col(BK);c.set_line_width(7);c.new_sub_path();c.arc(-22,182,22,.1,1.7);c.stroke();c.new_sub_path();c.arc(22,182,22,1.44,3.04);c.stroke();c.restore()
HC=[0xc93a32,0x2f7fd0,0x2f9a5a,0xe0a020,0x8a4fc0];SC_=[0x2f7fd0,0xc93a32,0xe0a020,0x2f9a5a,0xd9558a]
def crowd(seed,cols,rows,s0,s1,y0,y1,target,kind):
    r=random.Random(seed);o=[];i=0
    for j in range(rows):
        q=j/(rows-1);s=lerp(s0,s1,q);y=lerp(y0,y1,q);n=cols-(j%2)
        for a in range(n):
            x=(a+.5+(j%2)*.5)*1080/cols+r.uniform(-10,10);o.append(dict(x=x,y=y+r.uniform(-8,8),s=s*r.uniform(.95,1.05),hat=r.choice(HC),sc=r.choice(SC_),cap=r.choice([0,0,1]) and r.choice(HC),ph=r.uniform(0,9),i=i));i+=1
    return o
LV=[ # начало, длительность поиска, толпа, цель, вид
 (0.0,7.0,crowd(1,5,5,.50,.72,760,1800,0,0),12,'nose'),
 (9.2,8.0,crowd(2,6,7,.40,.58,700,1830,0,0),23,'sad'),
 (19.4,11.0,crowd(9,8,10,.31,.44,640,1850,0,0),39,'fox')]
def pos(k_):
    a,d,o,tg,kind=k_;q=o[tg];return q['x'],q['y'],q['s']
def frame(t,sc):
    k=K(sc);c=k.c;li=0
    for i,l in enumerate(LV):
        if t>=l[0]:li=i
    a,d,o,tg,kind=LV[li];u=t-a;rev=u-d
    k.lg(0,0,0,900,[(0,0x27489a),(.6,0x7d8ed8),(1,0xf2b9b4)]);c.paint();k.disc(880,250,70,0xfff6dc,.95);k.glow(880,250,220,0xfff0d0,.45)
    for x,s in((60,420),(210,330),(360,280),(520,240),(690,270),(850,330),(1010,440)):fir(k,x,600,s,1,0x2a5470)
    c.move_to(0,H);c.line_to(0,560)
    for x in range(0,W+12,12):c.line_to(x,570+12*math.sin(x/210+li))
    c.line_to(W,H);c.close_path();k.lg(0,560,0,H,[(0,0xe9f0ff),(1,0xa9bdec)]);c.fill()
    for q in o:
        i=q['i'];is_=i==tg;p=q['ph'];jump=0
        if rev>0:jump=abs(math.sin((rev)*6+p*0))*16*(rev<1.8)
        ent=easeb((u-.012*i)/.45) if li>0 else 1
        if ent<=0:continue
        nose=0 if(is_ and kind=='nose') else 1;mood=1
        if is_ and kind=='sad':mood=-1
        if is_ and kind=='fox':
            s=q['s'];pk=0
            for w in(2.2,5.0,7.4,9.6):pk=max(pk,sm(w,w+.22,u)*(1-sm(w+.75,w+.95,u)))
            if rev>0:pk=max(pk,1.25*sm(0,.35,rev))
            foxhead(k,q['x']+(6+(58 if rev<=0 else 78)*pk)*s,q['y']-(104+150*pk)*s,(.36+.10*(rev>0)*sm(0,.35,rev))*s,t,.1 if (t%2.7)<.12 else 1)
        lk=(.7*math.sin(t*.7+p),.2*math.cos(t*.9+p));op=.08 if ((t+p)%3.6)<.13 else 1
        if rev>.1 and not is_:tx,ty,_=pos(LV[li]);dx,dy=tx-q['x'],ty-q['y'];L=math.hypot(dx,dy)+1;lk=(dx/L,dy/L)
        c.save();c.translate(q['x'],q['y']);c.scale(1,ent);c.translate(-q['x'],-q['y'])
        snowman(k,q['x'],q['y']-(jump if is_ else 0),q['s'],lk,mood,op,0,.25+.25*math.sin(t*1.7+p),(),t+p,q['hat'],q['cap'],0,q['sc'],nose);c.restore()
    snowfall(k,t,110,.8)
    if rev>0: # показываем
        x,y,s=pos(LV[li]);x+=(46*s if kind=='fox' else 0);cy=y-(230 if kind!='fox' else 280)*s;R=lerp(900,(190 if kind!='fox' else 200)*s+20,easeb(rev/.45));al=.62*sm(0,.3,rev)
        c.save();c.rectangle(0,0,W,H);c.new_sub_path();c.arc_negative(x,cy,max(5,R),TAU,0);k.col(0x081230,al);c.fill();c.restore();k.col(0xffd24a);c.set_line_width(9);k.circ(x,cy,max(5,R));c.stroke()
        for i in range(26):
            an=i/26*TAU;q=sm(0,1.0,rev);k.disc(x+math.cos(an)*(R+230*q*(.6+FL[i][0])),cy+math.sin(an)*(R+230*q*(.6+FL[i][0])),7*(1-q)+.5,[0xffd24a,0xff6a5a,0x6fd0ff][i%3],1-q)
    # задание и таймер
    LAB[f'q{li}'].draw(k,540,170,1 if (li==0 and t<.02) else sm(0,.25,u)*(1-sm(d+1.7,d+1.95,u)) if li<2 else sm(0,.25,u)*(1-sm(d,d+.3,u)))
    if rev<0:
        q=u/d;k.col(0x081230,.35);k.rr(240,262,600,20,10);c.fill();k.col(mixc(0xffd24a,0xff4a3a,sm(.55,1,q)));w=max(20,600*(1-q));k.rr(240,262,w,20,10);c.fill()
    if li==2:LAB['e'].draw(k,540,170,sm(d+.5,d+.9,u))
    if li<2 and rev>1.9:k.col(0xffffff,sm(1.9,2.15,rev));c.paint()
    if li>0 and u<.3:k.col(0xffffff,1-sm(0,.3,u));c.paint()
    LAB['wm'].draw(k,950,1864,1)
    return np.frombuffer(k.s.get_data(),np.uint8).reshape(k.s.get_height(),k.s.get_stride()//4,4)[:,:k.s.get_width(),:3]
def easeb(t):t=min(1,max(0,t));s=1.4;t-=1;return t*t*((s+1)*t+s)+1
def labs2():
    LAB['q0']=Lab('fd_0','Найди снеговика без носа',52,700,shadow=255);LAB['q1']=Lab('fd_1','Теперь найди того, кто грустит',48,700,shadow=255);LAB['q2']=Lab('fd_2','А здесь спряталась лиса\nТолько не моргай',50,700,shadow=255);LAB['e']=Lab('fd_e','За сколько секунд\nты нашёл лису?',54,700,shadow=255)
if __name__=='__main__':
    labs();labs2()
    if sys.argv[1]=='p':
        im=[frame(float(x),.42).copy() for x in sys.argv[3:]];n=int(sys.argv[2]);cv2.imwrite('prev/fd.jpg',np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)]));sys.exit()
    a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];cv2.setNumThreads(1)
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -an -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -vf scale=out_color_matrix=bt709:out_range=tv -color_primaries bt709 -color_trc bt709 -colorspace bt709 -threads 2 {o}'.split(),stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(frame(i/30,1).tobytes())
    p.stdin.close();p.wait()
