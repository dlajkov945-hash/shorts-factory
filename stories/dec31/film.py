"""«Что, если бы 31 декабря повторялось каждый день?» Запуск: film.py --mix | --still t file | --seg a b file | --all out.mp4"""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'engine'))
from story import *
D = os.environ.get('STORY_DIR', HERE); WHJ = json.load(open(f'{D}/vo/wh.json'))
# ---------- монтаж голоса: (трек, начало, конец, пауза после)
CL = [('n1',0,32.24,2.7),('n2',0,64.56,3.6),('n3',0,81.68,.6),
 ('n4',0,66.65,.25),('al',0,2.62,.6),('n4',67.0,74.2,2.6),('n4',75.75,79.0,.1),('al',4.2,7.68,.7),('n4',79.5,94.48,1.2),
 ('n5',0,48.65,.5),('dad',0,3.45,.35),('n5',49.85,52.35,.4),('dad',4.45,9.2,.5),('n5',53.45,71.25,2.4),('n5',71.55,76.05,1.0),('n5',76.4,97.6,1.5),
 ('n6',0,12.05,.3),('dad',10.15,12.6,.4),('n6',12.6,25.1,.3),('dad',13.15,17.4,.7),('n6',25.7,40.75,.35),('dad',18.35,26.3,1.1),('n6',41.3,54.25,.5),('dad',26.95,35.6,.9),('n6',54.85,67.36,1.4),
 ('n7',0,5.6,.35),('dad',36.3,38.55,.6),('n7',6.25,34.95,.6),('dad',39.1,51.95,1.3),('n7',35.5,57.12,2.5),
 ('n8',0,6.8,.2),('dad',52.7,56.2,.6),('n8',8.1,24.75,.5),('dad',56.95,61.0,1.3),('n8',25.85,41.5,1.2),('n8',42.5,59.9,.9),('dad',61.8,63.36,.8),('n8',60.8,72.4,1.5),('n8',72.9,88.0,9.0)]
TL = []; _t = .25
for s_, i_, o_, g_ in CL: TL.append((s_, i_, o_, _t)); _t += o_-i_+g_
DUR = _t
def a(src, x):
    for s, i, o, t in TL:
        if s == src and i-.6 <= x <= o+.05: return t+x-i
    for s, i, o, t in reversed(TL):
        if s == src and x > i: return t+x-i
    raise ValueError((src, x))
def w(src, sub_, after=0.):
    for t, b, e in WHJ[src]:
        if b >= after and sub_ in t.lower(): return a(src, b)
    raise ValueError((src, sub_, after))
def talk(src, i, o, lt0): return [(a(src,i)-lt0, a(src,o)-lt0)]
# ---------- рисунки поверх
NAVY = '#7f8fd0'; WARM = '#ffdcb4'; COLD = '#c9d4ec'; NIGHT = '#8d93c8'
def rr(c, x, y, ww, h, r, color, al=1.): c.drawRoundRect(skia.Rect.MakeXYWH(x,y,ww,h), r, r, skia.Paint(AntiAlias=True, Color=col(color, al)))
def phone(mode='call', t_dec=99., name='Папа', clock='14:20', extra=None):
    X, Y, PW, PH = 770, 152, 372, 738
    def f(c, F, sh, lt, dur):
        T = sh.t+lt; cx = X+PW/2; c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(X,Y,PW,PH), 26, 26), doAntiAlias=True)
        if mode in ('call','talk'):
            dec = lt > t_dec; c.drawColor(col('#141d3a' if not dec else '#3a1018')); F.glow(c, cx, Y+250, 330, '#4a6cff' if not dec else '#ff3030', .45, True)
            if not dec and mode == 'call':
                for k in range(3): q = (T*.8+k/3) % 1; c.drawCircle(cx, Y+250, 70+120*q, skia.Paint(AntiAlias=True, Color=col('#8fb0ff', .5*(1-q)), Style=skia.Paint.kStroke_Style, StrokeWidth=4))
            c.drawCircle(cx, Y+250, 72, skia.Paint(AntiAlias=True, Color=col('#e8ecff'))); c.drawCircle(cx, Y+232, 26, skia.Paint(AntiAlias=True, Color=col('#5a6ab0')))
            c.save(); c.clipRect(skia.Rect.MakeXYWH(cx-80,Y+200,160,108)); c.drawOval(skia.Rect.MakeXYWH(cx-46,Y+264,92,90), skia.Paint(AntiAlias=True, Color=col('#5a6ab0'))); c.restore()
            F.text(c, name, cx, Y+410, 76, 'bold'); F.text(c, 'звонок отклонён' if dec else ('входящий звонок' if mode == 'call' else f'00:0{int(min(9,lt+1))}'), cx, Y+462, 28, 'semi', '#b9c4f0')
            if mode == 'call':
                for dx, cc, an in ((-92,'#ff3b3b',135),(92,'#2fd264',0)):
                    j = 1+(.07*math.sin(T*9) if not dec else 0); 
                    if dec and dx > 0: continue
                    c.drawCircle(cx+dx, Y+625, 50*j*(1.15 if dec else 1), skia.Paint(AntiAlias=True, Color=col(cc))); c.save(); c.translate(cx+dx, Y+625); c.rotate(an); c.drawArc(skia.Rect.MakeXYWH(-22,-22,44,44), 100, 160, False, skia.Paint(AntiAlias=True, Color=col('#ffffff'), Style=skia.Paint.kStroke_Style, StrokeWidth=13, StrokeCap=skia.Paint.kRound_Cap)); c.restore()
        elif mode == 'date':
            F.glow(c, cx, Y+300, 420, '#4060d0', .5); F.text(c, clock, cx, Y+230, 104, 'bold'); F.text(c, '31 декабря', cx, Y+300, 46, 'semi', '#d6deff')
        elif mode == 'bank':
            c.drawColor(col('#0f3d2e')); u = eout((lt-.35)/.8); F.text(c, 'На карте', cx, Y+230, 38, 'semi', '#a9e6c8'); F.text(c, f'{int(8340*u):,}'.replace(',', ' '), cx, Y+320, 88, 'bold')
        elif mode == 'bunny':
            c.drawColor(col('#ffd9e6')); u = back((lt-.1)/.4); c.save(); c.translate(cx, Y+330); c.scale(u, u); P = skia.Paint(AntiAlias=True, Color=col('#ffffff')); K = skia.Paint(AntiAlias=True, Color=col('#4a3550'), Style=skia.Paint.kStroke_Style, StrokeWidth=6); R = skia.Paint(AntiAlias=True, Color=col('#ff9ab8'))
            for sx in (-1, 1):
                c.save(); c.translate(sx*38, -90); c.rotate(sx*(10+5*math.sin(T*5))); o = skia.Rect.MakeXYWH(-22,-120,44,140); c.drawOval(o, P); c.drawOval(o, K); c.drawOval(skia.Rect.MakeXYWH(-10,-100,20,95), R); c.restore()
            c.drawCircle(0, 0, 105, P); c.drawCircle(0, 0, 105, K)
            for sx in (-1, 1): c.drawCircle(sx*38, -14, 11, skia.Paint(AntiAlias=True, Color=col('#4a3550'))); c.drawCircle(sx*62, 24, 17, R)
            c.drawOval(skia.Rect.MakeXYWH(-13,8,26,18), R); c.drawArc(skia.Rect.MakeXYWH(-26,14,52,40), 20, 140, False, K); c.restore()
            F.text(c, 'С праздником!', cx, Y+560, 50, 'bold', '#b03060')
        elif mode == 'missed':
            u = eout(lt/1.6); F.text(c, 'Папа', cx, Y+200, 60, 'bold'); F.text(c, 'отклонено', cx, Y+250, 32, 'semi', '#ff9a9a'); F.text(c, f'{int(1000*u)}', cx, Y+420, 140, 'black', '#ff5a5a'); F.text(c, 'раз', cx, Y+490, 48, 'bold', '#ff9a9a')
        c.restore(); F.glow(c, cx, Y+PH/2, 700, '#3050c0', .16)
    return f
def lottery(c, F, sh, lt, dur):
    c.save(); X, Y, w_, h_ = 616, 78, 705, 430; c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(X,Y,w_,h_), 34, 34), doAntiAlias=True); c.drawColor(col('#5a1fa8')); F.glow(c, X+w_/2, Y+160, 420, '#ff60d0', .6)
    F.text(c, 'НОВОГОДНЯЯ ЛОТЕРЕЯ', X+w_/2, Y+90, 46, 'black', '#ffe27a')
    for i, n in enumerate((7, 12, 23, 31, 40, 45)):
        q = lt-.35-i*.32
        if q < 0: continue
        cx = X+75+i*111; cy = Y+240-(1-min(1,q/.3))**2*260+abs(math.sin(min(q,.9)*8))*26*max(0,1-q); c.drawCircle(cx, cy, 48, skia.Paint(AntiAlias=True, Color=col('#ffffff'))); c.drawCircle(cx, cy, 48, skia.Paint(AntiAlias=True, Color=col('#ff9a2a'), Style=skia.Paint.kStroke_Style, StrokeWidth=8)); F.text(c, str(n), cx, cy+18, 52, 'black', '#2a1240')
    F.text(c, 'ДЖЕКПОТ 100 000 000', X+w_/2, Y+375, 44, 'black', '#ffffff', .6+.4*math.sin(lt*8)); c.restore(); F.glow(c, 960, 700, 900, '#a050ff', .22+.05*math.sin(lt*11))
def tvshow(c, F, sh, lt, dur):
    c.save(); X, Y, w_, h_ = 616, 78, 705, 430; T = sh.t+lt; c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(X,Y,w_,h_), 34, 34), doAntiAlias=True); c.drawColor(col('#2338a0'))
    for i in range(5): F.glow(c, X+80+i*140, Y+90+40*math.sin(T*2+i), 190, ['#ff60a0','#ffd060','#60c0ff'][i%3], .7)
    P = skia.Paint(AntiAlias=True, Color=col('#0c1130'))
    for i in range(7): hx = X+50+i*102; b = 16*abs(math.sin(T*4+i*.9)); c.drawCircle(hx, Y+320-b, 34, P); c.drawRoundRect(skia.Rect.MakeXYWH(hx-46, Y+350-b, 92, 200), 40, 40, P)
    c.restore(); F.glow(c, 960, 720, 900, '#5070ff', .22+.06*math.sin(T*8))
def fridgebowl(t_in, t_out):
    def f(c, F, sh, lt, dur):
        if lt < t_in: return
        A_ = ease((lt-t_in)/.7)*(1-ease((lt-t_out)/.5)); im = F.A.cut('bowl'); y = 632; hh = 235; ww = im.width()*hh/im.height(); F.glow(c, 1000, y-110, 420, '#ffd070', .6*A_); c.drawImageRect(im, skia.Rect.MakeXYWH(990-ww/2, y-hh, ww, hh), MIP, skia.Paint(AntiAlias=True, Alphaf=A_))
    return f
def icicle(t):
    def f(c, F, sh, lt, dur):
        q = lt-t; x = 1490; y0 = 150; y = y0 if q < 0 else y0+min(1, (q/.42)**2)*690
        if q < .42:
            P = skia.Path(); P.moveTo(x-20, y); P.lineTo(x+20, y); P.lineTo(x+math.sin(sh.t+lt)*0, y+150); P.close(); c.drawPath(P, skia.Paint(AntiAlias=True, Color=col('#d8f0ff'))); c.drawPath(P, skia.Paint(AntiAlias=True, Color=col('#5a86b8'), Style=skia.Paint.kStroke_Style, StrokeWidth=5))
        else:
            for i in range(22): v = q-.42; an = rnd(i,1)*math.pi; sp = 250+500*rnd(i,2); c.drawCircle(x+math.cos(an)*sp*v, 985-math.sin(an)*sp*v+900*v*v, 14*rnd(i,3)*max(0,1-v/1.1)+1, skia.Paint(AntiAlias=True, Color=col('#d8f0ff', max(0,1-v/1.1))))
    return f
def medtext(c, F, sh, lt, dur):
    c.save(); c.translate(1035, 520); c.rotate(8)
    for i, (tx, s, cc) in enumerate((('НАПРАВЛЕНИЕ',58,'#26304e'),('Операция на сердце',56,'#b02a2a'),('9 января',84,'#26304e'))):
        A_ = ease((lt-.3-[0, a('n6',51.6)-a('n6',50.05), a('n6',53.1)-a('n6',50.05)][i])/.3); F.text(c, tx, 0, [-150,-20,110][i], s, 'bold', cc, A_)
    for i in range(4): c.drawLine(-190, 180+i*32, 190-60*(i==3), 180+i*32, skia.Paint(Color=col('#8a8f9c', .5), StrokeWidth=5))
    c.restore()
def deadbulb(fix=None):
    """Одна лампочка гирлянды не горит; fix = секунда, когда загорится"""
    def f(c, F, sh, lt, dur):
        X, Y = 1047, 513
        if fix is None or lt < fix:
            c.drawCircle(X, Y, 53, skia.Paint(AntiAlias=True, Color=col('#4a4c52'))); c.drawCircle(X-15, Y-17, 13, skia.Paint(AntiAlias=True, Color=col('#a0a4ac', .55))); c.drawCircle(X, Y, 53, skia.Paint(AntiAlias=True, Color=col('#1c1d22'), Style=skia.Paint.kStroke_Style, StrokeWidth=5))
        else: u = lt-fix; F.glow(c, X, Y, 150+500*max(0,.4-u), '#60a0ff', .9)
        for i, (x, y, cc) in enumerate(((567,413,'#ff4030'),(688,453,'#ffc030'),(846,510,'#40ff70'),(1203,507,'#ff4030'),(1328,472,'#ffc030'),(1616,560,'#40ff70'),(1810,655,'#4090ff'))): F.glow(c, x, y, 120, cc, .35+.25*math.sin((sh.t+lt)*2.3+i*1.9))
    return f
def rolling(c, F, sh, lt, dur):
    im = F.A.cut('mand')
    for i in range(5):
        q = lt-i*.16
        if q < 0: continue
        u = 1-math.exp(-q*1.0); x = lerp(590, (300,700,980,1180,480)[i], u); y = lerp(740, (985,1000,900,1010,880)[i], u)-abs(math.sin(q*6))*26*max(0,1-q*1.2); r = lerp(18, (44,58,38,52,34)[i], u)
        p = skia.Paint(AntiAlias=True, Alphaf=.35); p.setColorFilter(skia.ColorFilters.Blend(skia.ColorBLACK, skia.BlendMode.kSrcIn)); c.drawImageRect(F.glow_, skia.Rect.MakeXYWH(x-r*1.3, y+r*.55, r*2.6, r*.9), LIN, p)
        c.save(); c.translate(x, y); c.rotate((x-590)*1.1+q*20); c.drawImageRect(im, skia.Rect.MakeXYWH(-r, -r, 2*r, 2*r), MIP, skia.Paint(AntiAlias=True)); c.restore()
def hello(c, F, sh, lt, dur):
    for i, (tx, x, y, cc) in enumerate((('Hello!',.17,.27,'#5ad1ff'),('¡Hola!',.8,.24,'#ffcf3a'),('Bonjour!',.14,.55,'#ff8af0'),('Ciao!',.85,.52,'#7cff8a'),('Hallo!',.5,.13,'#ff9a5a'))): big(tx, t=.15+i*.28, x=x, y=y, size=92, color=cc)(c, F, sh, lt, dur)
def count12(times):
    def f(c, F, sh, lt, dur):
        for n, tt in times:
            q = sh.t+lt-tt
            if 0 <= q < .85: u = eout(q/.25); k = F.H/1080; F.text(c, str(n), F.W/2, F.H*.30, 250*k*(1.25-.25*u), 'black', '#ffe9b8', 1-ease((q-.5)/.35), shadow=1)
    return f
def burst(ts):
    def f(c, F, sh, lt, dur):
        for i, tt in enumerate(ts):
            q = sh.t+lt-tt
            if 0 <= q < 1.5:
                x, y = (.18+.64*rnd(i,5))*WW, (.12+.2*rnd(i,6))*WH; cc = ['#ff6090','#60d0ff','#ffd060','#a0ff80'][i%4]; F.glow(c, x, y, 500*(1-q/1.5), cc, .5*(1-q/1.5))
                for k in range(30): an = k/30*6.283; r = 330*eout(q/1.1)*(.6+.4*rnd(k,i)); F.glow(c, x+math.cos(an)*r, y+math.sin(an)*r+90*q*q, 17*(1-q/1.6), cc, 1.)
    return f
def steam(x, y, k=1.):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt
        for i in range(7): q = (T*.45+i/7) % 1; F.glow(c, x*WW+30*math.sin(T*1.3+i*2)*q, y*WH-190*k*q, (26+60*q)*k, '#ffffff', .2*(1-q))
    return f
def winflash(c, F, sh, lt, dur): 
    if ((sh.t+lt)*2.2) % 1 < .5: F.glow(c, 860, 520, 600, '#ff8a20', .42)
# ---------- готовые постановки
def tbl(y=1.03, tint=None): return Sp('table_1', .5, y+.17, .72, tint=tint, shadow=False, calm=0)
def clockshot(t, h, m, dy=None, ring=True, trans='flash', sfx=True, ui=(), z=(1.05,1.2), speed=0.):
    return Shot(t, 'in_alarm', ((.4875,.5,z[0]),(.4875,.5,z[1])), fx=[hands(.4875,.505,300,h,m,shake=9 if ring else 0,speed=speed)], ui=([day(dy)] if dy else [])+list(ui), trans=trans, shake=1.6 if ring else 0, sfx=[(0,'clock',.55)] if ring and sfx else [])
def twos(lh='hero_med_4', rh='dad_home_1', **k):
    o = dict(lt=(), rt=(), tint=WARM); o.update(k)
    return [Sp(lh, .25, 1.0, .74, shadow=False, tint=o['tint'], talk=o['lt'], blink=None), Sp(rh, .75, 1.0, .76, shadow=False, tint=o['tint'], talk=o['rt'], flip=False), tbl()]
NL = [tree(.0,.08,.23,.86), lamp(.935,.42,.3), lamp(.62,.86,.2,'#ffb050',.3,.6)]
YL = [(.745,.62),(.955,.64)]
S = []
def add(t, *p, **k): S.append(Shot(t, *p, **k)); return S[-1]
# ===== 1. Холодное начало
add(0, 'in_paper', ((.5,.5,1.0),(.5,.52,1.22)), fx=[lamp(.79,.1,.3)], ui=[fadein(.5), chip('23:59', t=.35), dust(20)], sfx=[(0,'tick',.5)], fxv=.5)
t = a('n1',6.75); add(t, 'bg_night', ((.34,.55,1.3),(.30,.57,1.5)), sp=[Sp('hero_med_3', .30, 1.0, .78, shadow=False, tint=WARM), tbl()], fx=NL, ui=[dust(16)], fxv=.3)
t = a('n1',10.45); add(t, 'in_burn', ((.5,.4,1.05),(.52,.32,1.3)), fx=[lamp(.53,.18,.25,'#ff9030',.5,.7)], sfx=[(.1,'match',.6)], ui=[dust(24,'#ffb060')], fxv=.52)
t = a('n1',13.2); add(t, 'bg_night', ((.5,.55,1.05),(.58,.56,1.25)), sp=[Sp('hero_med_4', .25, 1.0, .74, shadow=False, tint=WARM), Sp('dad_home_1', .75, 1.0, .76, shadow=False, tint='#120c14'), tbl()], fx=NL, fxv=.7)
t = a('n1',16.7); add(t, 'bg_night', ((.745,.80,2.2),(.745,.82,2.5)), sp=[Sp('dad_home_1', .75, 1.02, .76, shadow=False, tint=WARM)], fx=[lamp(.62,.86,.3,'#ffb050',.35,.6)], fxv=.745)
t = a('n1',19.35); add(t, 'in_alarm', ((.4875,.5,1.2),(.4875,.5,1.02)), fx=[hands(.4875,.505,300,3,0,speed=500)], ui=[day(1462, 1, d=2.6)], sfx=[(0,'riser',.35)])
t = a('n1',23.4); add(t, 'bg_night', ((.5,.42,1.5),(.5,.40,1.85)), sp=[Sp('hero_face_1', .5, 1.12, 1.0, shadow=False, tint='#d8b8a8', blink='hero_face_2')], fx=[lamp(.62,.95,.3,'#ffb050',.3,.7)], sfx=[(0,'heart',.6)], grade='#8a7a90')
t = a('n1',26.6)
for i, (b, sp_, ex) in enumerate((('bg_yard',[Sp('hero_full2_5',.6,.93,.5,move=[(0,.55,.93),(1,.66,.93)],walk=True)],[]),('bg_market',[Sp('hero_full2_4',.5,.95,.62)],[]),('bg_play',[Sp('hero_full1_7',.62,.93,.55)],[]),('bg_roof',[Sp('hero_full2_7',.5,.95,.55,tint=NIGHT)],[]),('bg_room',[Sp('hero_full2_1',.5,.95,.6)],[]),('bg_night',[Sp('hero_full1_3',.5,.95,.68)],[]))):
    add(t+i*.62, b, ((.5,.5,1.05),(.5,.5,1.13)), sp=sp_, ui=[chip('31','ДЕКАБРЯ')], trans='flash' if not i else 'punch', sfx=[(0,'swish',.4)])
t = a('n1',30.45); add(t, 'bg_room', ((.5,.45,1.25),(.5,.38,1.7)), sp=[Sp('hero_full1_2',.5,1.0,.78,tint=COLD)], trans='punch')
t = a('n1',32.24)+.15; add(t, '#0b1024', ui=[snow(140,.2), big('31 ДЕКАБРЯ', .05, size=190, y=.5, color='#ffffff'), big('каждый день', .65, size=92, y=.66, color='#ffcf6a')], sfx=[(0,'bell',.9)], vig=.3)
# ===== 2. Первый день
t = a('n2',-.1); add(t, 'bg_yard', ((.5,.55,1.0),(.42,.42,1.35)), ui=[snow(130), fadein(.5)], sfx=[(0,'whoosh_big',.3)])
t = a('n2',2.75); add(t, 'bg_room', ((.52,.55,1.05),(.5,.5,1.25)), sp=[Sp('hero_full1_5',.52,.96,.68,tint=COLD)], ui=[day(1), dust(18,'#c8d8ff',.35)])
t = a('n2',7.6); add(t, 'bg_room', ((.16,.6,1.5),(.13,.55,1.85)), fxv=.14)
t = a('n2',10.7); S.append(clockshot(t, 7, 0, 1, ui=()))
t = a('n2',12.75); add(t, 'bg_room', ((.5,.45,1.1),(.5,.4,1.3)), sp=[Sp([(0,'hero_full1_1'),(1.0,'hero_full1_8')],.45,.96,.7,tint=COLD)], ui=[chip('9:00')], shake=lambda q: 5*max(0,1-abs(q-1.15)*2.4) if q>.95 else 0, sfx=[(1.0,'thud',1.)])
t = a('n2',16.0); add(t, 'bg_yard', ((.73,.60,1.4),(.78,.62,1.8)), sp=[Sp('dad_out1_2',.41,.665,.27,tint='#d4daf0',shadow=False)], fx=[carlights(YL)], ui=[snow(90), chip('14:20')], sfx=[(.6,'alarmcar',.35)], fxv=.72)
t = a('n2',21.3); add(t, 'in_phone', ((.5,.5,1.0),(.5,.5,1.15)), fx=[phone('call','x' and 99)], sfx=[(0,'phone',.7)], ui=[chip('14:20')], trans='punch')
t = a('n2',23.9); add(t, 'in_phone', ((.5,.5,1.5),(.5,.5,1.9)), fx=[phone('call')])
t = a('n2',26.5); add(t, 'bg_room', ((.5,.42,1.5),(.5,.4,1.7)), sp=[Sp('hero_face_1',.5,1.15,1.0,shadow=False,tint=COLD,blink='hero_face_2')], fx=[lamp(.5,1.05,.3,'#5080ff',.35,.4)])
t = w('n2','сбрас'); add(t, 'in_phone', ((.5,.55,1.3),(.5,.5,1.15)), fx=[phone('call', .35)], sfx=[(.35,'notify',.5)])
t = a('n2',31.0); add(t, 'in_quarrel', ((.45,.5,1.05),(.36,.42,1.35)), trans='fade', ui=[dust(14,'#ffb080',.4)], fxv=.3, gain=1.55)
t = a('n2',36.2); add(t, 'in_quarrel', ((.25,.38,2.2),(.25,.36,2.6)), ui=[sub('Уедешь, можешь не возвращаться', .1)], fxv=.25, gain=1.55)
t = w('n2','вернул'); t = a('n2',38.55); add(t, 'in_quarrel', ((.66,.4,1.4),(.8,.4,1.6)), fxv=.72, gain=1.55)
t = a('n2',40.1); add(t, 'in_fridge', ((.5,.45,1.05),(.38,.45,1.7)), trans='fade', fxv=.38)
t = w('n2','включа',41); add(t, 'in_tv', ((.5,.5,1.0),(.5,.35,1.35)), fx=[tvshow, tree(.03,.27,.22,.72,16,3,14)])
t = a('n2',48.1); add(t, 'in_flash', ((.5,.5,1.05),(.55,.5,1.4)), fx=[tree(.0,.02,1.,.5,20,9,18)], ui=[chip('23:59'), dust(20)], trans='fade', fxv=.6)
t = w('n2','пишешь',50); add(t, 'in_paper', ((.5,.55,1.25),(.5,.55,1.5)), fx=[lamp(.79,.1,.3), hand(['пусть зав... не н...'],945,None and 0 or .55,96,-11,t=.05,d=.9,blot=9) if False else hand(['~~~~~ ~~~~~~','~~ ~~~~~~~~'],.49,.54,110,-11,t=.05,d=.9,blot=5)], sfx=[(0,'pencil',.8)], fxv=.5)
t = w('n2','сжига',51); add(t, 'in_burn', ((.5,.35,1.2),(.52,.5,1.35)), fx=[lamp(.53,.18,.25,'#ff9030',.5,.7)], ui=[dust(26,'#ffb060')], sfx=[(0,'match',.8)], fxv=.52)
t = w('n2','выпива',53); add(t, 'bg_night', ((.5,.5,1.15),(.5,.45,1.35)), sp=[Sp('hero_face_1',.5,1.1,.85,shadow=False,tint=WARM,blink='hero_face_2'), tbl(1.12)], fx=NL)
t = a('n2',58.4); add(t, 'in_burn', ((.52,.62,1.5),(.52,.72,1.9)), fx=[lamp(.53,.2,.2,'#ff9030',.3,.7)], ui=[dust(26,'#ffb060')], fxv=.52)
M1 = a('n2',64.56)+.25
add(M1, 'bg_night', ((.6,.4,1.2),(.84,.27,3.2)), fx=NL, ui=[chip('00:00', color='#ffd27a')], sfx=[(0,'bell',1.),(1.35,'rewind',.7)], fxv=.84)
add(M1+1.75, 'in_alarm', ((.4875,.5,1.7),(.4875,.5,1.25)), fx=[hands(.4875,.505,300,24,0,speed=-520)], trans='flash')
S.append(clockshot(M1+2.75, 7, 0, 2))
# ===== 3. Петля и веселье
t = a('n3',2.35); add(t, 'bg_room', ((.5,.55,1.1),(.4,.5,1.3)), sp=[Sp('hero_full1_1',.6,.96,.7,flip=True,tint=COLD,move=[(0,.62,.96),(3.2,.36,.96)],walk=True)], ui=[day(2)])
t = a('n3',5.75); add(t, 'in_fridge', ((.5,.45,1.0),(.38,.42,1.55)), trans='punch', sfx=[(0,'pop',.4)], fxv=.38)
t = a('n3',9.2); add(t, 'in_phone', ((.5,.45,1.15),(.5,.42,1.5)), fx=[phone('date',clock='07:02')], trans='punch', sfx=[(0,'notify',.4)])
t = a('n3',12.05); add(t, 'bg_room', ((.5,.45,1.2),(.5,.42,1.25)), sp=[Sp('hero_full1_8',.45,.98,.75,tint=COLD)], ui=[chip('9:00')], shake=lambda q: 5*max(0,1-q*1.6), sfx=[(0,'thud',1.)], trans='punch')
t = w('n3','14',13); add(t, 'bg_yard', ((.71,.6,1.45),(.76,.62,1.7)), sp=[Sp('dad_out1_2',.405,.665,.27,tint='#d4daf0',shadow=False)], fx=[carlights(YL)], ui=[snow(80), chip('14:20')], sfx=[(0,'alarmcar',.35)], trans='punch', fxv=.74)
t = w('n3','звонит',14); add(t, 'in_phone', ((.5,.5,1.3),(.5,.5,1.4)), fx=[phone('call',.75)], sfx=[(0,'phone',.6)], trans='punch')
t = w('n3','полночь',15); add(t, 'bg_night', ((.84,.27,2.2),(.84,.27,3.)), fx=NL, ui=[chip('00:00',color='#ffd27a')], sfx=[(0,'bell',.9)], trans='punch', fxv=.84)
t = w('n3','снова',17); S.append(clockshot(t, 7, 0, 3))
t = a('n3',21.4); add(t, 'bg_night', ((.5,.55,1.1),(.62,.55,1.35)), sp=[Sp('hero_full1_6',.52,.97,.5,tint='#c0a8c0')], fx=NL, ui=[day(3)], grade='#8f86b4')
t = a('n3',25.8); add(t, 'in_alarm', ((.4875,.5,1.25),(.4875,.5,1.4)), fx=[hands(.4875,.505,300,23,58,speed=.52)], grade='#6a70a8', ui=[chip('23:58',out=2.0), chip('23:59',t=2.0)], sfx=[(0,'tick',.7)])
t = a('n3',29.1); add(t, 'bg_night', ((.5,.38,2.),(.5,.38,2.2)), sp=[Sp([(0,'hero_face_1'),(.75,'hero_face_2')],.5,1.12,1.,shadow=False,tint='#d8b8c8')], ui=[darken(1,t0=.95,d=.12)], grade='#8f86b4', sfx=[(.6,'rewind',.6)])
S.append(clockshot(a('n3',30.55), 7, 0, 4))
t = a('n3',31.75); add(t, 'bg_room', ((.5,.42,1.4),(.5,.4,1.8)), sp=[Sp([(0,'hero_face_1'),(1.6,'hero_face_3')],.5,1.12,1.,shadow=False,tint=COLD)], ui=[day(5)], sfx=[(1.6,'ding',.4)])
t = a('n3',34.15); add(t, '#0b1024', ui=[snow(110), big('ЗАВТРА', .05, size=230, y=.56), lambda c,F,sh,lt,dur: c.drawLine(F.W*.22, F.H*.5, F.W*(.22+.56*eout((lt-.75)/.35)), F.H*.5, skia.Paint(AntiAlias=True, Color=col('#ff4040'), StrokeWidth=22*F.H/1080, StrokeCap=skia.Paint.kRound_Cap)) if lt > .75 else None], sfx=[(0,'pop',.5),(.75,'scratch',.4)], vig=.3)
t = a('n3',36.15); add(t, 'bg_room', ((.5,.5,1.1),(.5,.45,1.3)), sp=[Sp([(0,'hero_full1_1'),(.7,'hero_full1_3')],.5,.97,.74,tint='#eef0ff')], ui=[confetti(80,.7)], trans='punch', sfx=[(.7,'boing',.4)])
t = w('n3','снима',37); add(t, 'in_phone', ((.5,.45,1.2),(.5,.42,1.35)), fx=[phone('bank')], trans='punch', sfx=[(.2,'cash',.4)])
t = w('n3','покуп',38); add(t, 'bg_room', ((.5,.62,1.2),(.5,.62,1.6)), sp=[Sp('hero_full2_3',.5,.97,.62,enter='pop',shake=.0012)], trans='punch', sfx=[(0,'pop',.5)])
t = w('n3','утром',41); add(t, 'in_phone', ((.5,.45,1.3),(.5,.42,1.4)), fx=[phone('bank')], trans='flash', ui=[chip('7:00')], sfx=[(.2,'cash',.5)])
t = w('n3','торт',44); add(t, 'bg_market', ((.5,.55,1.3),(.5,.6,1.7)), sp=[Sp('cake',.5,.86,.42,enter='pop')], sfx=[(0,'ding',.5)])
t = w('n3','звонишь',46); add(t, 'bg_street', ((.5,.5,1.1),(.5,.5,1.2)), sp=[lambda c,F,sh,lt,dur: (c.drawColor(col('#243a7a')), c.save(), c.clipPath(skia.Path().addPoly([skia.Point(1010,0),skia.Point(1920,0),skia.Point(1920,1080),skia.Point(910,1080)], True), doAntiAlias=True), c.drawColor(col('#8a1f1f')), [F.glow(c, 1450, 480, 500, '#ff6030', .5)], c.restore(), c.drawLine(1010,0,910,1080, skia.Paint(AntiAlias=True, Color=col('#ffffff'), StrokeWidth=10))), Sp([(0,'hero_med_1'),(1.0,'hero_med_2')],.24,1.02,.86,shadow=False,enter='left',talk=[(.3,3.5)]), Sp('extras_5',.76,.99,.86,shadow=False,enter='right',flip=True,shake=.002,talk=[(.8,4)])], trans='punch', sfx=[(0,'whoosh_big',.4)], vig=.3, fxv=.24)
t = w('n3','утром',49); add(t, 'in_phone', ((.5,.45,1.2),(.5,.43,1.4)), fx=[phone('bunny')], trans='flash', sfx=[(.1,'ding',.5)])
t = w('n3','девять',52); add(t, 'in_tv', ((.5,.4,1.1),(.5,.3,1.5)), fx=[lottery, tree(.03,.27,.22,.72,16,3,14)], ui=[chip('21:00')], trans='punch', sfx=[(.2,'win',.35)])
t = w('n3','следую',56); add(t, 'bg_street', ((.55,.6,1.3),(.55,.6,1.5)), sp=[Sp('hero_full2_5',.5,.95,.62,tint=NIGHT,move=[(0,.42,.95),(2.2,.62,.95)],walk=True)], ui=[snow(90)], fxv=.52)
t = w('n3','100',58); add(t, 'bg_street', ((.5,.5,1.15),(.5,.45,1.4)), sp=[Sp('hero_full2_6',.5,.98,.72,enter='pop')], fx=[lamp(.5,.5,.5,'#ffd060',.16,.2)], ui=[big('100 000 000', .1, size=170, y=.22, color='#ffdc50'), confetti(130)], trans='flash', sfx=[(0,'win',.8),(.4,'cash',.5)])
t = a('n3',67.05); add(t, 'in_alarm', ((.4875,.5,1.1),(.4875,.5,1.3)), fx=[hands(.4875,.505,300,21,0,speed=30)], ui=[chip('21:00','ОСТАЛОСЬ 3 ЧАСА')], sfx=[(0,'tick',.7)])
t = a('n3',69.9); add(t, 'bg_street', ((.25,.45,1.6),(.55,.45,1.6)), ui=[snow(110)], fxv=.3)
t = w('n3','кроме',73); t = a('n3',74.25); add(t, 'bg_street', ((.7,.5,1.4),(.9,.45,2.3)), fx=[lamp(.89,.45,.25,'#ff9a30',.45,.4)], ui=[snow(80)], trans='punch', sfx=[(0,'ding',.6)], fxv=.88)
t = w('n3','становишься',75); add(t, 'bg_street', ((.6,.55,1.15),(.68,.55,1.4)), sp=[Sp('hero_full2_6',.62,.97,.62,tint='#d8c8e0')], fx=[lamp(.89,.45,.25,'#ff9a30',.4,.4)], ui=[snow(90)], fxv=.72)
t = w('n3','зато',79); add(t, 'bg_street', ((.9,.45,2.5),(.9,.44,2.9)), fx=[lamp(.89,.45,.2,'#ff9a30',.5,.4)], ui=[big('ДВОЙНОЕ МЯСО', .2, size=150, y=.82, color='#ffcf3a')], trans='punch', sfx=[(.2,'cash',.6)], fxv=.9)
# ===== 4. Лучшая версия дня, Алина
t = a('n4',-.2); add(t, 'bg_room', ((.5,.6,1.15),(.5,.62,1.4)), sp=[Sp('hero_full2_1',.5,.97,.62,talk=[(0,3)])], ui=[day(100,5)], sfx=[(0,'riser',.25)])
t = a('n4',2.75); add(t, 'bg_room', ((.5,.45,1.2),(.5,.43,1.35)), sp=[Sp('hero_face_4',.5,1.1,.95,shadow=False,talk=[(0,3)])], ui=[day(300,100), hello], trans='punch', sfx=[(.15,'pop',.4),(.43,'pop',.4),(.71,'pop',.4),(1.,'pop',.4),(1.28,'pop',.4)])
t = a('n4',5.65); add(t, 'bg_room', ((.5,.42,1.6),(.5,.38,2.)), sp=[Sp('hero_face_1',.5,1.12,1.,shadow=False,blink='hero_face_2',tint=COLD)])
t = a('n4',9.45); add(t, 'bg_yard', ((.5,.5,1.0),(.5,.55,1.2)), sp=[Sp('hero_full2_4',.68,.95,.55)], ui=[snow(100)])
t = a('n4',12.1); add(t, 'bg_play', ((.3,.4,1.25),(.42,.55,1.3)), sp=[Sp('extras_1',.2,.4,.26,shadow=False,move=[(0,.17,.36),(1.3,.2,.38),(2.9,.47,.80)]), Sp('hero_full1_7',.56,.95,.56,enter='right',t=1.3,flip=True)], ui=[chip('9:12')], sfx=[(1.4,'swish',.5)], fxv=.4)
t = w('n4','ловишь',14); add(t, 'bg_play', ((.5,.55,1.3),(.5,.52,1.45)), sp=[Sp('hero_full1_3',.43,.96,.6), Sp('extras_2',.6,.96,.42,enter='pop')], trans='punch', sfx=[(0,'boing',.4),(.1,'ding',.4)])
t = a('n4',18.15); TI = w('n4','сосулька',23)-t; add(t, 'bg_play', ((.72,.4,1.3),(.72,.58,1.3)), sp=[Sp('extras_3',.6,.95,.46,move=[(0,.38,.95),(4.2,.60,.95)],walk=True), Sp('hero_full2_4',.9,.96,.56,flip=True,enter='right',t=2.4)], fx=[icicle(TI)], ui=[chip('11:40')], shake=lambda q, T_=TI: 4*max(0,1-abs(q-T_-.42)*3) if q > T_+.4 else 0, sfx=[(TI+.35,'icicle',.9)], fxv=.74)
t = w('n4','двенадцать',28); add(t, 'bg_stairs', ((.6,.5,1.1),(.72,.5,1.4)), sp=[Sp('extras_4',.84,.95,.56,enter='pop',t=1.3), Sp('hero_full1_7',.56,.96,.62)], ui=[chip('12:30'), lambda c,F,sh,lt,dur: c.drawColor(skia.Color(0,0,10,130 if .5<lt<1.25 or 1.4<lt<1.5 else 0))], sfx=[(.5,'glitch',.5)], fxv=.7)
t = w('n4','тех',36); add(t, 'bg_stairs', ((.75,.55,1.5),(.78,.55,1.7)), sp=[Sp('extras_4',.84,.95,.56,talk=[(0,3)]), Sp('hero_full1_3',.62,.96,.62)], trans='punch', sfx=[(0,'ding',.4)], fxv=.78)
t = a('n4',39.5); add(t, 'in_mandarin', ((.77,.32,2.6),(.8,.32,2.9)), ui=[snow(70)], trans='punch', sfx=[(0,'swish',.4)], fxv=.77)
t = a('n4',41.85); add(t, 'bg_yard', ((.3,.62,2.),(.3,.62,2.2)), sp=[Sp('extras_6',.27,.74,.16,enter='up')], ui=[snow(70)], trans='punch', sfx=[(.2,'meow',.5)], fxv=.28)
t = a('n4',44.05); add(t, 'bg_yard', ((.5,.58,1.25),(.47,.55,1.7)), sp=[Sp('dad_out1_2',.462,.695,.31,tint='#dfe4f4',shadow=False), Sp('hero_full2_5',.3,1.02,.66,move=[(0,.02,1.02),(5.4,1.1,1.02)],walk=True)], ui=[snow(110)], trans='punch', fxv=.47)
t = a('n4',50.); add(t, 'bg_market', ((.5,.55,1.15),(.5,.5,1.35)), sp=[Sp('alina_2',.66,1.02,.82,flip=False), Sp('hero_full2_4',.33,1.0,.74)], ui=[day(240)], trans='fade', sfx=[(0,'heart',.35)], fxv=.6)
t = a('n4',54.8); add(t, 'bg_market', ((.55,.4,1.4),(.57,.36,1.7)), sp=[Sp([(0,'alina_4'),(w('n4','смеётся',56)-t,'alina_1')],.55,1.12,1.1)], ui=[dust(24,'#ffe6b0',.5)], fxv=.55)
t = a('n4',60.9); add(t, 'bg_street', ((.5,.55,1.15),(.5,.52,1.3)), sp=[Sp('alina_2',.62,.99,.72,tint='#cfc8e4'), Sp('hero_full2_4',.38,.99,.66,tint='#c8c8e4')], fx=[lamp(.89,.45,.25,'#ff9a30',.35,.4)], ui=[snow(130,.15)], fxv=.55)
t = a('al',0); add(t-.1, 'bg_street', ((.6,.38,1.6),(.6,.36,1.75)), sp=[Sp('alina_1',.6,1.12,1.05,tint='#dcd2ea',talk=[(.3,2.7)])], ui=[snow(110,.15), sub('Ты откуда всё это про меня знаешь?', .4)], trans='punch', fxv=.6)
t = a('n4',66.95); TW = [(10,w('n4','десять',70)),(11,w('n4','одиннадцать',70)),(12,w('n4','двенадцать',72))]
add(t, 'bg_roof', ((.5,.55,1.05),(.5,.5,1.3)), sp=[Sp('hero_full2_7',.42,.97,.6,tint=NIGHT), Sp('alina_2',.56,1.0,.66,tint='#b8b4e0')], fx=[burst([t+.4+i*.55 for i in range(17)])], ui=[count12(TW), snow(60)], trans='fade', sfx=[(.2,'fireworks',.45),(4.6,'fireworks',.45)]+[(tt-t,'bell',.45) for _,tt in TW], fxv=.5)
R2 = TW[2][1]+1.35
add(R2, 'in_alarm', ((.4875,.5,1.7),(.4875,.5,1.3)), fx=[hands(.4875,.505,300,24,0,speed=-560)], trans='flash', sfx=[(-.25,'rewind',.7)])
S.append(clockshot(a('n4',75.75)-.25, 7, 0, 241))
t = a('n4',77.); add(t, 'bg_market', ((.5,.5,1.2),(.58,.42,1.5)), sp=[Sp('alina_3',.64,1.03,.84), Sp('hero_full2_4',.3,1.0,.74)], fxv=.62)
t = a('al',4.2); add(t, 'bg_market', ((.62,.38,1.7),(.62,.36,1.85)), sp=[Sp('alina_3',.62,1.12,1.06,talk=[(.05,3.4)])], ui=[sub('Извините. Вы не подскажете, где тут горошек?', .05)], fxv=.62)
t = a('n4',79.4); add(t, 'bg_market', ((.5,.5,1.1),(.5,.5,1.2)), sp=[Sp('alina_4',.66,1.02,.82), Sp('hero_full2_4',.33,1.0,.74)], ui=[big('111', .1, size=330, y=.45, color='#ffffff', a=.92), big('раз познакомились', .5, size=70, y=.56, color='#ffcf6a')], trans='punch', sfx=[(0,'swish',.4)])
t = a('n4',82.35); add(t, 'bg_market', ((.45,.55,1.15),(.35,.5,1.35)), sp=[Sp('alina_3',.7,1.02,.8), Sp('hero_full2_5',.3,1.0,.74,flip=True,move=[(0,.5,1.0),(4.2,.05,1.0)],walk=True)], fxv=.5)
t = a('n4',86.6); add(t, 'bg_night', ((.5,.5,1.05),(.5,.55,1.35)), sp=[Sp('hero_full1_6',.5,.98,.52,tint='#a8a0cc')], fx=NL, grade='#7a78b0', trans='fade')
t = a('n4',89.15); add(t, 'bg_night', ((.5,.42,1.7),(.5,.4,2.1)), sp=[Sp('hero_face_1',.5,1.15,1.02,shadow=False,tint='#b0a4cc',blink='hero_face_2')], grade='#6a68a0', ui=[fadeout(1.1)])
# ===== 5. Дно и звонок
t = a('n5',-.2); add(t, 'bg_play', ((.5,.55,1.1),(.5,.58,1.25)), sp=[Sp([(0,'extras_1'),(3.35,'extras_2')],.5,.95,.34,move=[(0,.3,.5),(2.6,.36,.55),(3.3,.5,.95)])], ui=[day(700,241), snow(80)], grade='#a8b0c8', sfx=[(3.3,'swish',.4)], trans='fade')
t = a('n5',6.3); add(t, 'bg_room', ((.5,.55,1.05),(.5,.6,1.25)), sp=[Sp('hero_full1_6',.5,.97,.48,tint='#a8b0c8')], ui=[day(900,700)], grade='#a6aec6')
t = a('n5',9.25); add(t, 'bg_room', ((.62,.62,1.15),(.72,.62,1.45)), sp=[Sp('hero_full2_8',.80,.80,.25,tint='#a8b0c8',shadow=False,flip=True)], ui=[day(1000,900)], grade='#a6aec6', fxv=.78)
t = a('n5',11.95); add(t, 'bg_room', ((.5,.4,1.6),(.5,.38,1.8)), sp=[Sp('hero_face_1',.5,1.14,1.02,shadow=False,tint='#a8b0cc',blink='hero_face_2')], grade='#a6aec6')
t = a('n5',16.8); add(t, 'in_fridge', ((.5,.45,1.05),(.52,.42,1.6)), fx=[fridgebowl(.1, a('n5',25.9)-t)], ui=[dust(24,'#ffe0a0',.5)], trans='fade', sfx=[(0,'ding',.25)], fxv=.52)
t0 = w('n5','достать',19); add(t0, 'in_fridge', ((.515,.48,2.3),(.515,.47,3.)), fx=[fridgebowl(-1, a('n5',25.9)-t0)], ui=[dust(24,'#ffe0a0',.5)], trans='punch', fxv=.515)
t = a('n5',24.0); add(t, 'in_fridge', ((.515,.46,1.7),(.5,.45,1.1)), fx=[fridgebowl(-1, a('n5',25.6)-t)], fxv=.5, sfx=[(1.6,'rewind',.35)])
t = a('n5',27.5); add(t, 'bg_room', ((.62,.6,1.2),(.7,.6,1.35)), sp=[Sp('hero_full2_8',.80,.80,.25,tint='#a8b0c8',shadow=False,flip=True)], ui=[chip('9:00')], grade='#a6aec6', shake=lambda q: 5*max(0,1-abs(q-1.3)*2.2) if q > 1.15 else 0, sfx=[(1.2,'thud',.9)], fxv=.78)
t = a('n5',30.8); add(t, 'bg_yard', ((.6,.6,1.3),(.66,.6,1.45)), sp=[Sp('dad_out1_1',.455,.68,.29,tint='#c0c8e0',shadow=False)], fx=[carlights(YL)], ui=[snow(80), chip('14:20')], sfx=[(.9,'alarmcar',.3)], grade='#b0b8d0', fxv=.6)
t = a('n5',33.5); add(t, 'in_phone', ((.5,.5,1.1),(.5,.5,1.3)), fx=[phone('call')], sfx=[(0,'phone',.7)], trans='punch')
t = a('n5',35.4); add(t, 'in_phone', ((.5,.5,1.35),(.5,.5,1.55)), fx=[phone('missed')], sfx=[(0,'tick',.4)])
t = a('n5',38.); add(t, 'bg_room', ((.78,.68,1.7),(.8,.68,2.1)), sp=[Sp('hero_full2_8',.80,.80,.25,tint='#a8b0c8',shadow=False,flip=True)], grade='#a6aec6', fx=[lamp(.8,.72,.12,'#5080ff',.5,.8)], sfx=[(0,'phone',.55)], fxv=.8)
t = a('n5',43.8); add(t, 'in_phone', ((.5,.5,1.2),(.5,.5,1.8)), fx=[phone('call')], sfx=[(0,'phone',.6)])
t = a('n5',47.5); add(t, 'bg_room', ((.5,.45,1.35),(.5,.42,1.5)), sp=[Sp('hero_med_1',.5,1.04,.92,shadow=False,tint='#c0c8dc',enter='up')], grade='#a6aec6')
t = a('dad',0)-.05; add(t, 'in_phone', ((.5,.5,1.25),(.5,.5,1.4)), fx=[phone('talk')], ui=[sub('Ой... Взял. Сынок, ты дома?', .1)], sfx=[(0,'alarmcar_ph',.10)])
t = a('n5',49.85)-.1; add(t, 'bg_room', ((.5,.42,1.5),(.5,.4,1.6)), sp=[Sp('hero_med_1',.5,1.04,.92,shadow=False,tint='#c0c8dc')], grade='#a6aec6')
t = a('dad',4.45)-.1; add(t, 'in_phone', ((.5,.5,1.4),(.5,.48,1.7)), fx=[phone('talk')], ui=[sub('Да нет, ничего. Просто так', .1, 2.75), sub('С наступающим тебя', 2.95)], sfx=[(0,'alarmcar_ph',.22)])
t = a('n5',53.4); add(t, 'bg_room', ((.5,.42,1.6),(.5,.38,2.3)), sp=[Sp([(0,'hero_med_1'),(1.7,'hero_med_2')],.5,1.04,.92,shadow=False,tint='#c0c8dc')], grade='#a6aec6', sfx=[(0,'alarmcar_ph',.3)])
t = w('n5','самая',56); add(t, 'bg_room', ((.5,.4,1.3),(.45,.33,2.4)), sp=[winflash, Sp('hero_full2_7',.5,.98,.66,tint='#a0a8c4')], grade='#a6aec6', sfx=[(0,'alarmcar',.22)], fxv=.46)
t = a('n5',62.5); add(t, 'bg_room', ((.45,.4,1.8),(.45,.32,2.6)), sp=[winflash, Sp('hero_full2_7',.45,1.1,.95,tint='#8a92b0',move=[(0,.47,1.12),(1.6,.45,1.2)],walk=True)], grade='#a0a8c0', fxv=.45, sfx=[(0,'heart',.6)])
t = a('n5',64.25); add(t, 'in_top', ((.29,.4,2.3),(.31,.42,2.4)), fx=[carlights([(.345,.51),(.455,.455)],.03)], ui=[snow(60)], sfx=[(0,'alarmcar',.35)], fxv=.36)
t = a('n5',65.7); add(t, 'in_top', ((.42,.72,2.1),(.44,.7,2.2)), ui=[snow(60)], fxv=.43)
t = a('n5',66.65); add(t, 'bg_yard', ((.47,.70,3.6),(.465,.66,3.9)), sp=[Sp('dad_out1_1',.455,.69,.33,tint='#dfe4f4',shadow=False,flip=True)], ui=[snow(60)], fxv=.465)
t = a('n5',67.8); add(t, 'in_top', ((.62,.4,2.4),(.595,.35,4.2)), ui=[snow(60)], sfx=[(1.6,'heart',.7),(2.6,'heart',.7)], fxv=.595)
t = a('n5',71.25)+.15; add(t, 'bg_yard', ((.5,.42,1.5),(.5,.4,1.9)), sp=[Sp([(0,'dad_med_1'),(1.35,'dad_med_3')],.5,1.05,.95,shadow=False)], ui=[snow(90)], trans='punch')
t = a('n5',71.5); add(t, 'in_run', ((.4,.35,1.2),(.42,.42,1.5)), shake=2.2, trans='punch', sfx=[(0,'run',.9),(0,'whoosh_big',.5)], ui=[chip('4','ЭТАЖ',t=a('n5',73.0)-t,out=a('n5',73.95)-t), chip('3','ЭТАЖ',t=a('n5',73.95)-t,out=a('n5',74.6)-t), chip('2','ЭТАЖ',t=a('n5',74.6)-t)], fxv=.4)
t = w('n5','дверь',74); add(t, 'bg_yard', ((.3,.5,1.7),(.44,.6,1.5)), sp=[Sp('hero_full1_4',.18,.93,.5,move=[(0,.05,.93),(.75,.30,.93)],walk=True)], trans='flash', ui=[snow(110)], shake=lambda q: 2*max(0,1-q), fxv=.4)
t = a('n5',76.35); add(t, 'bg_yard', ((.46,.62,1.7),(.465,.62,2.1)), ui=[snow(130)], fxv=.465)
t = a('n5',77.85); add(t, 'in_mandarin', ((.77,.32,2.6),(.72,.34,2.1)), ui=[snow(110)], sfx=[(0,'bus',.7)], fxv=.77)
t = w('n5','снегу',79); add(t-.25, 'in_mandarin', ((.4,.7,1.7),(.35,.76,2.5)), ui=[snow(110)], fxv=.35)
t = a('n5',82.45); add(t, 'in_train', ((.5,.5,1.05),(.42,.42,1.35)), ui=[snow(20,.8,.3)], trans='fade', sfx=[(0,'train',.5)], fxv=.36)
t = a('n5',86.2); add(t, 'bg_yard', ((.5,.55,1.5),(.47,.55,1.9)), sp=[Sp('dad_out1_1',.455,.69,.33,tint='#dfe4f4',shadow=False)], ui=[snow(110)], fxv=.465)
t = w('n5','слышал',87); add(t, 'bg_yard', ((.5,.42,1.6),(.5,.4,1.8)), sp=[Sp([(0,'dad_med_2'),(.9,'dad_med_3')],.5,1.05,.95,shadow=False)], ui=[snow(90)])
t = w('n5','ехал',89); add(t-.15, 'bg_yard', ((.6,.6,1.1),(.7,.6,1.2)), sp=[Sp('dad_out1_5',.6,.93,.5,move=[(0,.52,.93),(3,.85,.93)],walk=True)], ui=[snow(120)], fxv=.66)
t = a('n5',91.5); add(t, 'bg_yard', ((.5,.58,1.2),(.48,.56,1.55)), sp=[Sp('dad_out1_2',.462,.695,.31,tint='#dfe4f4',shadow=False), Sp('hero_full2_5',.3,1.02,.66,move=[(0,.02,1.02),(6,1.15,1.02)],walk=True)], ui=[snow(130), day(1000,1,t=.4,d=4.2)], grade='#c0c6dc', fxv=.47)
t = a('n5',97.6)-.05; add(t, 'bg_yard', ((.47,.62,1.6),(.465,.62,1.8)), sp=[Sp('hero_full1_6',.465,.90,.36,tint='#d0d6ea')], ui=[snow(150), fadeout(.7)], grade='#b4bcd4', fxv=.465)
# ===== 6. Встреча
t = a('n6',-.15); add(t, 'bg_room', ((.5,.42,1.5),(.5,.4,1.75)), sp=[Sp('hero_face_1',.5,1.14,1.02,shadow=False,tint=COLD,blink='hero_face_2')], ui=[day(1001), fadein(.5)], fx=[lamp(.45,.2,.5,'#ffd090',.3,.1)])
t = a('n6',3.7); add(t, 'bg_yard', ((.5,.58,1.15),(.5,.56,1.4)), sp=[Sp('dad_out1_2',.45,.70,.33,shadow=False), Sp('hero_full1_1',.63,.90,.52,flip=True)], ui=[snow(110), chip('14:19')], sfx=[(0,'heart',.5)], fxv=.53)
t = a('n6',7.1); add(t, 'in_roll', ((.32,.25,1.9),(.3,.24,2.2)), ui=[snow(60)], fxv=.29)
t = a('n6',8.75); add(t, 'in_roll', ((.35,.45,1.35),(.42,.62,1.2)), fx=[rolling], ui=[snow(70)], trans='punch', sfx=[(0,'pop',.3)], fxv=.38)
t = a('dad',10.15)-.1; add(t, 'bg_yard', ((.5,.42,1.55),(.5,.4,1.75)), sp=[Sp('dad_med_4',.5,1.05,.95,shadow=False,talk=[(.1,2.3)])], ui=[snow(80), sub('А я тут... мимо ехал', .1)], fxv=.5)
t = a('n6',12.55); add(t, 'bg_yard', ((.5,.55,1.2),(.5,.5,1.6)), sp=[Sp('duo_1',.5,.95,.66)], ui=[snow(120), dust(24,'#ffe0b0',.4)], trans='fade', fxv=.5)
t = a('n6',16.75); add(t, 'in_garland', ((.5,.4,1.05),(.52,.42,1.4)), fx=[deadbulb()], trans='fade', fxv=.52)
t = w('n6','вместе',19); add(t, 'in_flash', ((.5,.5,1.1),(.52,.45,1.35)), fx=[tree(.0,.02,1.,.5,20,9,18)], ui=[dust(20)], trans='fade', fxv=.6)
t = a('n6',22.75); add(t, 'in_garland', ((.53,.46,2.),(.545,.475,3.)), fx=[deadbulb()], fxv=.545)
t = a('dad',13.15)-.1; add(t, 'bg_night', ((.6,.45,1.35),(.62,.42,1.55)), sp=[Sp('dad_home_3',.62,1.0,.86,shadow=False,tint=WARM,talk=[(.1,4.2)]), tbl(1.1)], fx=NL, ui=[sub('Всё хотел починить. А потом думаю, приеду, вместе починим', .1)], fxv=.62)
t = a('n6',25.65); add(t, 'bg_yard', ((.5,.58,1.1),(.5,.56,1.25)), sp=[Sp('dad_out1_6',.42,.9,.52), Sp('hero_full1_3',.62,.92,.54)], ui=[snow(110), chip('14:19'), day(1100,1002) if False else snow(1)], trans='punch', sfx=[(0,'swish',.3)])
t = w('n6','никогда',29); add(t-.7, 'bg_night', ((.5,.5,1.1),(.5,.48,1.25)), sp=twos('hero_med_4','dad_home_2'), fx=NL, ui=[dust(18)])
t = a('n6',32.7); add(t, 'in_cook', ((.4,.45,1.1),(.38,.42,1.35)), fx=[lamp(.5,.12,.3,'#ffc060',.3,.2)], trans='punch', fxv=.35)
t = w('n6','молодости',34); add(t-.2, 'in_pilot', ((.45,.45,1.05),(.62,.35,1.3)), ui=[dust(20)], trans='fade', fxv=.45)
t = a('n6',37.4); add(t, 'bg_night', ((.62,.42,1.5),(.62,.4,1.7)), sp=[Sp('dad_home_3',.62,1.0,.88,shadow=False,tint='#e8c8a8')], fx=NL, fxv=.62, trans='fade')
t = a('dad',18.35)-.1; k = a('dad',18.35); add(t, 'bg_night', ((.6,.4,1.7),(.6,.37,2.1)), sp=[Sp('dad_home_3',.6,1.02,.92,shadow=False,tint=WARM,talk=[(.1,2.9),(4.7,7.8)])], ui=[sub('Я ведь тогда одно слово лишнее сказал', .1, 3.4), sub('«Не»', 3.5, 4.6), sub('Надо было как? Уедешь, можешь возвращаться', 4.75)], fxv=.6)
t = a('dad',26.3)+.05; add(t, 'bg_night', ((.42,.42,1.6),(.42,.4,1.8)), sp=[Sp('hero_face_4',.42,1.12,1.,shadow=False,tint=WARM)], fx=NL, fxv=.42)
t = a('n6',41.25); add(t, 'in_cook', ((.5,.5,1.1),(.5,.48,1.2)), trans='punch', ui=[day(1100,1002,d=.8)], sfx=[(0,'swish',.3)], fxv=.4)
t = a('n6',42.55); add(t, 'bg_night', ((.5,.5,1.1),(.5,.48,1.2)), sp=twos('hero_med_4','dad_home_2'), fx=NL, ui=[day(1200,1100,d=.7)], trans='punch', sfx=[(0,'swish',.3)])
t = a('n6',43.6); add(t, 'bg_yard', ((.47,.58,1.5),(.47,.56,1.6)), sp=[Sp('duo_3',.465,.75,.36,shadow=False)], ui=[snow(110), day(1400,1200,d=.7)], trans='punch', sfx=[(0,'swish',.3)], fxv=.465)
t = a('n6',44.85); add(t, 'bg_roof', ((.5,.55,1.1),(.5,.5,1.35)), sp=[Sp('duo_3',.5,.97,.56,tint='#b4b4e0')], fx=[burst([t+.2+i*.5 for i in range(5)])], ui=[snow(70)], trans='punch', sfx=[(.1,'fireworks',.4)])
t = a('n6',47.25); add(t, 'in_med', ((.5,.5,1.05),(.54,.48,1.35)), fx=[medtext], ui=[], trans='cut', sfx=[(0,'whoosh_big',.4),(2.6,'heart',.7)], fxv=.55); S[-1].t0med = t
t = a('dad',26.95)-.1; add(t, 'bg_night', ((.6,.42,1.45),(.6,.38,1.9)), sp=[Sp([(0,'dad_home_4'),(3.9,'dad_home_3')],.6,1.02,.9,shadow=False,tint=WARM,talk=[(.1,3.3),(4.1,6.),(6.6,8.6)])], fx=NL, ui=[sub('Да ерунда. Врач говорит, пятьдесят на пятьдесят', .1, 3.6), sub('Вот я и подумал: съезжу', 4.1, 6.3), sub('А то вдруг последний Новый год', 6.5)], fxv=.6)
t = a('n6',54.8); add(t, 'bg_night', ((.4,.42,1.5),(.4,.4,1.9)), sp=[Sp('hero_face_1',.4,1.12,1.,shadow=False,tint='#d8b8b0',blink='hero_face_2')], grade='#a090a8', sfx=[(0,'heart',.5)], fxv=.4)
t = a('n6',57.95); add(t, '#0b1024', ui=[snow(110), big('9 ЯНВАРЯ', .05, size=210, y=.56), lambda c,F,sh,lt,dur: c.drawLine(F.W*.2, F.H*.5, F.W*(.2+.6*eout((lt-.9)/.35)), F.H*.5, skia.Paint(AntiAlias=True, Color=col('#ff4040'), StrokeWidth=22*F.H/1080, StrokeCap=skia.Paint.kRound_Cap)) if lt > .9 else None], vig=.3)
t = a('n6',60.); add(t, 'bg_night', ((.5,.52,1.05),(.5,.5,1.3)), sp=twos('hero_med_4','dad_home_2'), fx=NL, ui=[dust(26)], trans='fade')
t = a('n6',64.2); add(t, 'bg_night', ((.25,.45,1.6),(.25,.42,2.)), sp=twos('hero_med_4','dad_home_1'), fx=NL, ui=[fadeout(1.2)], fxv=.25)
# ===== 7. Бумажка и куранты
t = a('n7',-.2); add(t, 'in_paper', ((.5,.5,1.05),(.5,.55,1.35)), fx=[lamp(.79,.1,.3)], ui=[chip('23:59'), fadein(.5)], sfx=[(2.8,'scratch',.3)])
t = a('dad',36.3)-.1; add(t, 'bg_night', ((.62,.45,1.4),(.62,.42,1.55)), sp=[Sp('dad_home_2',.62,1.0,.88,shadow=False,tint=WARM,talk=[(.1,2.2)]), tbl(1.1)], fx=NL, ui=[sub('Ну что, сын. Давай по старинке?', .1)], fxv=.62)
t = a('n7',6.2); add(t, 'bg_night', ((.38,.42,1.5),(.38,.4,1.75)), sp=[Sp([(0,'hero_med_4'),(1.2,'hero_face_3')],.38,1.1,.96,shadow=False,tint=WARM)], fx=NL, sfx=[(1.2,'ding',.4)], fxv=.38)
t = a('n7',8.05); add(t, 'bg_night', ((.5,.5,1.3),(.45,.5,1.1)), sp=[Sp('hero_med_3',.4,1.0,.78,shadow=False,tint='#8890b0'), tbl(tint='#8a92b8')], grade='#6a74a0', trans='fade', ui=[day(1)], sfx=[(0,'rewind',.4)], fxv=.4)
t = a('n7',12.45); add(t, 'in_paper', ((.5,.55,1.2),(.5,.55,1.55)), fx=[hand(['Пусть завтра','не наступает'],.49,.54,118,-11,t=a('n7',16.4)-t,d=2.0)], grade='#a8b0d0', sfx=[(a('n7',16.4)-t,'pencil',.8)])
t = a('n7',19.05); add(t, 'in_paper', ((.74,.55,2.),(.75,.55,2.6)), fx=[lamp(.76,.55,.12,'#ffd070',.6,.3)], sfx=[(.2,'riser',.3)], fxv=.75)
t = a('n7',23.2); add(t, 'bg_night', ((.84,.27,3.2),(.84,.27,2.6)), fx=NL, ui=[chip('23:59')], sfx=[(0,'tick',.7)], fxv=.84)
t = a('n7',25.4); add(t, 'in_paper', ((.5,.5,1.1),(.42,.55,1.3)), fx=[lamp(.79,.1,.3)])
t = a('n7',27.7); add(t, 'bg_night', ((.745,.78,1.9),(.74,.6,1.5)), sp=[Sp('dad_home_1',.75,1.02,.76,shadow=False,tint=WARM)], fx=NL, fxv=.745)
t = a('n7',30.4); add(t, 'bg_night', ((.3,.45,1.4),(.28,.42,1.6)), sp=twos('hero_med_4','dad_home_1'), fx=NL, fxv=.26)
t = a('dad',39.1)-.1; add(t, 'bg_night', ((.62,.45,1.3),(.62,.4,1.6)), sp=[Sp('dad_home_3',.62,1.02,.9,shadow=False,tint=WARM,talk=[(.1,2.4),(2.9,6.2)]), tbl(1.12)], fx=NL, ui=[sub('Не... Вечер у нас уже есть', .1, 2.65), sub('Мне бы утро', 2.75, 4.0), sub('Проснуться, чайник поставить, салат вчерашний доесть', 4.1)], fxv=.62)
t = a('dad',47.75)-.1; add(t, 'bg_night', ((.6,.38,1.8),(.6,.36,2.1)), sp=[Sp('dad_home_4',.6,1.04,.95,shadow=False,tint=WARM,talk=[(.1,1.9),(2.5,4.1)])], ui=[sub('Я же не ради вечера ехал', .1, 2.3), sub('Я завтра с тобой хотел', 2.45)], fxv=.6)
t = a('dad',51.95)+.05; add(t, 'bg_night', ((.38,.42,1.7),(.38,.4,1.9)), sp=[Sp('hero_face_4',.38,1.12,1.,shadow=False,tint=WARM)], fx=NL, fxv=.38)
B = [(1,w('n7','раз',37)),(2,w('n7','два',38)),(3,w('n7','три',39)),(4,w('n7','четыре',41)),(5,w('n7','пять',42)),(6,w('n7','шесть',43)),(7,w('n7','семь',45)),(8,w('n7','восемь',46)),(9,w('n7','девятом',46)),(10,w('n7','десять',52)),(11,w('n7','одиннадцать',53)),(12,w('n7','двенадцать',55))]
t = a('n7',35.45); add(t, 'bg_night', ((.6,.4,1.2),(.84,.27,3.2)), fx=NL, ui=[count12(B)], sfx=[(tt-t,'bell',.75) for n,tt in B[:3]], fxv=.84)
t = a('n7',40.2); add(t, 'bg_night', ((.75,.6,1.5),(.75,.68,1.8)), sp=twos('hero_med_3','dad_home_1'), fx=NL, ui=[count12(B)], sfx=[(.2,'pencil',.7)]+[(tt-t,'bell',.75) for n,tt in B[3:6]], fxv=.75)
t = a('n7',44.5); add(t, 'bg_night', ((.25,.6,1.5),(.25,.66,1.9)), sp=[Sp('hero_med_3',.25,1.0,.76,shadow=False,tint=WARM,shake=.0014), tbl()], fx=NL, ui=[count12(B)], sfx=[(tt-t,'bell',.8) for n,tt in B[6:8]]+[(0,'heart',.8),(1,'heart',.8)], fxv=.25)
t = a('n7',47.55); add(t, 'in_paper', ((.5,.55,1.3),(.49,.55,1.9)), fx=[lamp(.79,.1,.3), hand(['Завтра'],.49,.54,190,-11,t=a('n7',50.35)-t-.25,d=.8)], ui=[count12(B)], sfx=[(B[8][1]-t,'bell',.8),(a('n7',50.35)-t-.25,'pencil',1.)])
t = a('n7',51.5); add(t, 'in_burn', ((.5,.35,1.2),(.52,.3,1.6)), fx=[lamp(.53,.18,.28,'#ff9030',.6,.8)], ui=[count12(B), dust(30,'#ffb060',.8)], trans='punch', sfx=[(0,'match',1.)]+[(tt-t,'bell',.8) for n,tt in B[9:11]], fxv=.52)
t = w('n7','глоток',54)-.75; add(t, 'bg_night', ((.4,.42,1.7),(.4,.4,1.9)), sp=[Sp('hero_face_2',.4,1.12,1.,shadow=False,tint=WARM)], fx=NL, trans='punch', fxv=.4)
t = B[11][1]-.05; add(t, 'bg_night', ((.84,.27,2.8),(.84,.27,3.6)), fx=NL, ui=[count12(B), darken(1,'#ffffff',t0=.7,d=1.3)], sfx=[(0.05,'bell',1.)], fxv=.84)
# ===== 8. Утро
t = a('n8',-.6); add(t, '#000000', ui=[darken(1), lambda c,F,sh,lt,dur: c.drawColor(col('#ffffff', 1-ease(lt/.5)))], vig=0)
t = a('n8',2.5); add(t, 'in_wake', ((.38,.45,1.9),(.36,.42,1.6)), ui=[fadein(1.6), dust(30)], fxv=.34)
t = a('n8',4.4); add(t, 'in_kettle', ((.75,.5,2.2),(.62,.45,1.4)), fx=[steam(.80,.45,1.1), lamp(.3,.3,.4,'#ffd080',.35,.1)], ui=[dust(24)], sfx=[(-.2,'kettle',.55)], fxv=.7)
t = a('dad',52.7)-.1; add(t, 'in_kettle', ((.62,.32,1.9),(.61,.3,2.1)), fx=[steam(.80,.45,1.1), lamp(.3,.3,.4,'#ffd080',.35,.1)], ui=[sub('Вставай, соня! Десять утра. Я салат достал', .1), dust(20)], fxv=.62)
t = a('dad',56.2)+.1; add(t, 'in_wake', ((.36,.42,1.4),(.36,.42,1.6)), ui=[big('1 ЯНВАРЯ', .15, size=170, y=.85, color='#fff3c8'), dust(30)], trans='flash', sfx=[(.1,'ding',.6)], fxv=.34)
t = a('n8',8.8); add(t, 'in_eat', ((.5,.5,1.05),(.5,.45,1.4)), fx=[steam(.08,.5,.6), steam(.9,.52,.6)], ui=[dust(26)], trans='fade', fxv=.5)
t = a('n8',16.6); add(t, 'in_paper', ((.5,.5,1.05),(.49,.55,1.5)), fx=[hand(['Чтобы сын','взял трубку,','пожалуйста'],.49,.54,112,-11,t=a('n8',22.1)-t,d=2.2,color='#3a3f4c')], sfx=[(a('n8',22.1)-t,'pencil',.6)], ui=[dust(16)])
t = a('dad',56.95)-.1; add(t, 'in_kettle', ((.25,.36,2.0),(.25,.34,2.2)), sp=[Sp([(0,'dad_home_3'),(2.4,'dad_home_2')],.27,.74,.6,shadow=False,talk=[(.1,2.1),(2.6,4.)])], ui=[sub('Каждый год одно и то же пишу', .1, 2.4), sub('Видишь, сбылось', 2.55), dust(24)], fxv=.6)
t = a('n8',25.75); add(t, 'bg_hosp', ((.5,.55,1.0),(.45,.52,1.2)), sp=[Sp('hero_full1_6',.2,.86,.36,tint='#a8bcd8')], ui=[chip('9','ЯНВАРЯ')], fx=[lamp(.48,.29,.08,'#ff3030',.7,.3)], trans='fade', fxv=.3)
t = a('n8',28.9); add(t, 'in_alarm', ((.4875,.5,1.15),(.4875,.5,1.3)), fx=[hands(.4875,.505,300,10,0,speed=100)], grade='#a8b8d8', sfx=[(0,'tick',.6)])
t = a('n8',31.65); add(t, 'bg_hosp', ((.3,.62,1.5),(.25,.62,1.9)), sp=[Sp('hero_full1_6',.2,.86,.36,tint='#a8bcd8')], fx=[lamp(.48,.29,.08,'#ff3030',.7,.3)], fxv=.22)
t = a('n8',35.7); add(t, 'bg_hosp', ((.5,.42,1.6),(.5,.4,1.8)), sp=[Sp('hero_face_1',.5,1.14,1.02,shadow=False,tint='#a8bcd8',blink='hero_face_2')], sfx=[(0,'heart',.7),(1.2,'heart',.7),(2.4,'heart',.7)])
t = a('n8',38.6); add(t, 'bg_hosp', ((.49,.42,1.8),(.49,.4,2.4)), sp=[Sp('extras_7',.49,.72,.38,tint='#c8d4ec',enter='fade')], fx=[], sfx=[(0,'heart',.6)], fxv=.49)
t = a('n8',42.6)-.95; add(t, 'bg_hosp', ((.49,.34,3.),(.49,.33,3.4)), sp=[Sp([(0,'extras_7'),(.95,'extras_8')],.49,.86,.62,tint='#e0e8f8')], fx=[], ui=[lambda c,F,sh,lt,dur: c.drawColor(col('#ffdca0', .16*ease((lt-.95)/.6)))], sfx=[(.95,'ding',.5)], fxv=.49)
t = a('n8',43.55); add(t, 'bg_hosp', ((.5,.42,1.5),(.5,.4,1.7)), sp=[Sp('hero_face_4',.5,1.12,1.02,shadow=False)], ui=[dust(24)], grade='#fff0e0')
t = a('n8',44.6); add(t, 'bg_yard', ((.5,.45,1.25),(.45,.4,1.0)), ui=[snow(140), big('ЧЕРЕЗ ГОД', .1, size=130, y=.5)], trans='fade')
t = a('n8',47.1); add(t, 'in_alina', ((.45,.45,1.05),(.38,.4,1.35)), ui=[dust(20)], trans='fade', fxv=.32)
t = a('n8',52.0); add(t, 'in_alina', ((.5,.42,1.5),(.62,.4,1.6)), ui=[dust(20)], fxv=.6)
t = a('n8',54.5); add(t, 'in_top2', ((.3,.3,2.),(.32,.3,2.2)), fx=[carlights([(.2,.36),(.27,.42)],.03)], ui=[chip('14:20'), snow(50)], sfx=[(1.2,'alarmcar',.28)], fxv=.3)
t = a('n8',57.95); add(t, 'in_phone', ((.5,.5,1.1),(.5,.5,1.4)), fx=[phone('call')], sfx=[(0,'phone',.7)], trans='punch')
t = a('dad',61.8)-.1; add(t, 'in_phone', ((.5,.5,1.3),(.5,.5,1.4)), fx=[phone('talk')], ui=[sub('Сынок, ты дома?', .1)])
t = a('n8',60.7); add(t, 'in_top2', ((.5,.5,1.05),(.6,.48,1.9)), ui=[snow(60), dust(18)], fx=[carlights([(.2,.36),(.27,.42)],.03)], fxv=.62)
t = a('n8',66.); add(t, 'bg_yard', ((.5,.42,1.5),(.5,.4,1.75)), sp=[Sp('dad_med_1',.5,1.05,.95,shadow=False)], ui=[snow(90), dust(20)], grade='#fff0e0', fxv=.5)
t = a('n8',70.); add(t, 'bg_room', ((.42,.42,1.4),(.42,.4,1.6)), sp=[Sp('hero_face_4',.42,1.12,1.,shadow=False,talk=[(0,2)])], ui=[dust(24)], gain=1.3, grade='#fff0dc', fxv=.42)
t = a('n8',72.4)+.3; add(t, 'in_garland', ((.5,.45,1.15),(.53,.46,1.7)), fx=[deadbulb(a('n8',78.)-t)], trans='fade', sfx=[(a('n8',78.)-t,'ding',.7)], ui=[dust(24)], fxv=.545)
t = a('n8',80.6); add(t, 'bg_yard', ((.47,.56,1.7),(.48,.52,1.15)), sp=[Sp('duo_3',.465,.75,.36,shadow=False)], ui=[snow(150)], trans='fade', grade='#ffe6d0', fxv=.465)
t = a('n8',86.7); add(t, 'bg_roof', ((.5,.55,1.05),(.5,.45,1.15)), sp=[Sp('duo_3',.5,.97,.56,tint='#c4c4ea')], fx=[burst([t+.3+i*.6 for i in range(20)])], ui=[snow(110), big('С наступающим', .1, size=150, y=.2, color='#fff3c8', out=5.5), fadeout(1.2)], trans='fade', sfx=[(.2,'fireworks',.4),(4.4,'fireworks',.35)])
A = Assets(f'{D}/bg', f'{D}/cut')
S.sort(key=lambda q: q.t); S[-1].end = DUR
def film(**k): return Film(S, A, **k)
# ---------- звук: музыка (имя, с какой секунды трека, начало, конец, громкость, вход, выход)
MU = [('m_midnight',0,.0,a('n1',32.2),.8,1.,.6), ('m_mystery',12,a('n2',0),a('n2',62),.8,1.5,2.), ('m_mystery',30,a('n3',2.3),a('n3',36.),.75,1.,.5),
 ('m_fun',8,a('n3',36.1),a('n3',36.1)+79,.8,.3,1.5), ('m_fun',20,a('n3',36.1)+78,a('n4',49.9),.75,1.5,1.5), ('m_love',0,a('n4',50.),a('n4',50.)+43,.95,.5,2.),
 ('m_lonely',4,a('n4',82.),a('n5',47.5),.95,2.,2.), ('m_reveal',0,a('n5',71.5)-24,a('n5',75.9),.9,.1,.35), ('m_lonely',10,a('n5',79.7),a('n5',97.6)+1.,1.,1.5,1.5),
 ('m_dad',0,a('n6',.3),a('n6',47.1),.85,2.,.5), ('m_lonely',14,a('n6',50.),a('n7',5.),.9,2.,2.), ('m_midnight',0,B[11][1]-55.5,B[11][1]+.6,.95,3.,.4),
 ('m_finale',0,a('n8',4.6),a('dad',61.),.9,.5,2.5), ('m_lonely',4,a('n8',26.),a('n8',41.4),.8,1.5,1.2), ('m_finale',9.5,a('n8',42.55),DUR,.95,.3,1.)]
def snd(n):
    for f in (f'{D}/snd/{n}.mp3', os.path.join(HERE,'..','..','assets','music','story',n+'.mp3'), os.path.join(HERE,'..','..','assets','sfx',n+'.mp3')):
        if os.path.exists(f): return f
    raise FileNotFoundError(n)
def dec(p, sr=48000):
    x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(sr),'-f','f32le','-'], capture_output=True).stdout, np.float32); return x.reshape(-1,2).copy()
def mix(out, t0=0., t1=None):
    film(); sr = 48000; N = int((DUR+.5)*sr); V = np.zeros((N,2),np.float32); X = np.zeros((N,2),np.float32); M = np.zeros((N,2),np.float32)
    G = {'dad':1.12, 'al':1.0, 'n5':1.12, 'n7':1.12, 'n3':.9}; os.makedirs(f'{D}/tmp', exist_ok=True)
    src = {}
    for n in {c[0] for c in CL}:
        subprocess.check_call(['ffmpeg','-y','-v','error','-i',f'{D}/vo/{n}.mp3','-af','highpass=f=70,acompressor=threshold=-24dB:ratio=2.6:attack=8:release=160:makeup=2,equalizer=f=3200:t=q:w=1.2:g=1.5,loudnorm=I=-17:TP=-2:LRA=9','-ar','48000',f'{D}/tmp/{n}.wav']); src[n] = dec(f'{D}/tmp/{n}.wav')
    subprocess.check_call(['ffmpeg','-y','-v','error','-i',f'{D}/tmp/dad.wav','-af','highpass=f=420,lowpass=f=3300,acompressor=threshold=-22dB:ratio=4:makeup=3','-ar','48000',f'{D}/tmp/dadph.wav']); src['dadph'] = dec(f'{D}/tmp/dadph.wav')
    for s_, i_, o_, t in TL:
        k = 'dadph' if s_ == 'dad' and (i_ < 9 or i_ > 61) else s_; q = src[k][int(i_*sr):int(o_*sr)]*G.get(s_,1.); f = int(.02*sr); q[:f] *= np.linspace(0,1,f)[:,None]; q[-f:] *= np.linspace(1,0,f)[:,None]; p = int(t*sr); V[p:p+len(q)] += q
    env = np.abs(V).max(1); b = 480; e = env[:len(env)//b*b].reshape(-1,b).max(1); act = (e > .02).astype(np.float32); k = np.ones(35)/35; act = np.convolve(np.maximum.reduce([np.roll(act, j) for j in range(-12, 30)]), k, 'same'); duck = np.repeat(1-.64*act, b); duck = np.pad(duck, (0, N-len(duck)), 'edge')
    for n, off, t, t2, v, fi, fo in MU:
        x = dec(snd(n))[int(off*sr):]; L = min(len(x), int((t2-t)*sr)); x = x[:L]*v*.5; a1, a2 = int(fi*sr), int(fo*sr); x[:a1] *= np.linspace(0,1,a1)[:,None]; x[-a2:] *= np.linspace(1,0,a2)[:,None]; p = max(0, int(t*sr)); L = min(L, N-p); M[p:p+L] += x[:L]
    M *= duck[:,None]; C = {}
    for sh in S:
        for q, n, v in sh.sfx:
            if n not in C:
                b_ = n.replace('_ph',''); f = snd(b_)
                if n.endswith('_ph'): subprocess.check_call(['ffmpeg','-y','-v','error','-i',f,'-af','highpass=f=500,lowpass=f=3000',f'{D}/tmp/{n}.wav']); f = f'{D}/tmp/{n}.wav'
                x = dec(f); C[n] = x/max(1e-4, np.abs(x).max())
            x = C[n]*v*.42; end = sh.end+(1.6 if n in ('bell','fireworks','icicle','ding','win','thud') else .25) if n in ('phone','alarmcar','alarmcar_ph','clock','train','kettle','run','tick') else 1e9
            p = int((sh.t+q)*sr); L = min(len(x), N-p, int((end-sh.t-q)*sr)); y = x[:L].copy(); f = min(L, int(.12*sr)); y[-f:] *= np.linspace(1,0,f)[:,None]; X[max(p,0):max(p,0)+L] += y
    Y = V+M+X*np.repeat(1-.25*act, b).reshape(-1)[:N].__array__()[:, None] if len(act)*b == N else V+M+X
    t1 = t1 or DUR; raw = Y[int(t0*sr):int(t1*sr)].astype(np.float32).tobytes(); I = ['ffmpeg','-y','-hide_banner','-f','f32le','-ar','48000','-ac','2','-i','-']
    r = subprocess.run(I+['-af','ebur128','-f','null','-'], input=raw, capture_output=True).stderr.decode(); lu = float([l for l in r.splitlines() if 'I:' in l][-1].split()[1]); g = -14.2-lu
    subprocess.run(I+['-af',f'volume={g}dB,alimiter=limit=0.84:attack=4:release=90:level=disabled','-ar','48000','-c:a','aac','-b:a','192k',out], input=raw, capture_output=True, check=True)
    print('voice', 20*np.log10(np.sqrt((V[env>.02]**2).mean())), 'music under voice', 20*np.log10(np.sqrt((M[env>.02]**2).mean())), 'music gaps', 20*np.log10(np.sqrt((M[env<=.02]**2).mean())))
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]))
    elif v[1] == '--still': film().still(float(v[2]), v[3], w=None)
    elif v[1] == '--info': print(round(DUR,2), len(S), 'shots, avg', round(DUR/len(S),2)); [print('SHORT', round(p.t,2), round(q.t-p.t,2), p.bg) for p, q in zip(S, S[1:]) if q.t-p.t < .55 or q.t-p.t > 7]
    elif v[1] == '--sheet':
        from PIL import ImageDraw
        a0, b0 = float(v[3]), float(v[4]); f = film(); ts = [(s.t+min((s.end-s.t)*.62, s.end-s.t-.05)) for s in S if a0 <= s.t < b0]; W_ = 5; w_ = 380; h_ = 214; im = Image.new('RGB', (W_*w_, ((len(ts)+W_-1)//W_)*h_)); d = ImageDraw.Draw(im)
        for i, t in enumerate(ts): im.paste(f.still(t, w=w_), (i%W_*w_, i//W_*h_)); d.text((i%W_*w_+5, i//W_*h_+198), f'{t:.1f}', fill='yellow')
        im.save(v[2])
    elif v[1] == '--mix': mix(v[2])
    elif v[1] == '--all': render_parallel(os.path.abspath(__file__), DUR, v[2])
