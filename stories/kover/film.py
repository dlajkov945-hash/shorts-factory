"""Shorts «Сколько котов ляжет на ковёр?» (загадка со счётом, четвёртый заход после shoko, pirog, sahar). film.py --sheet s.png [t...] | --at t f.png | --seg a b file | --all out.mp4 | --mix out.m4a
Правило: кот занимает квадрат, соседние восемь пустые. 6x6 максимум 9, 7x7 максимум 16 (best() считает перебором по рядам)."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer
U, TY = 130, 400                                       # квадрат ковра и строка текста
OY = {6: 585, 7: 560}                                  # верх ковра 6x6 и 7x7
BAD = [(1,1),(1,4),(4,1),(4,4)]                        # четыре кота, после которых мест нет
GOOD = [(0,0),(0,5),(5,0),(5,5),(0,2),(2,0),(2,5),(5,2),(2,2)]   # девять: четверо съехали в углы, пятый..девятый легли
LAST = (2,2)                                           # рыжий на ковре 7x7 лежит там, откуда 16 ещё возможно
near = lambda a, b: max(abs(a[0]-b[0]), abs(a[1]-b[1])) <= 1
def best(n, must=None):
    R = [m for m in range(1 << n) if not m & (m >> 1)]; D = {0: 0}
    for r in range(n):
        E = {}
        for p, v in D.items():
            for m in R:
                if must and r == must[0] and not m >> must[1] & 1: continue
                if not (m & p or m & (p << 1) or m & (p >> 1)): E[m] = max(E.get(m, 0), v+bin(m).count('1'))
        D = E
    return max(D.values())
assert best(6) == 9 and best(7) == 16 and best(7, LAST) == 16 and best(6, BAD[0]) == 9
assert all(any(near((r, c), b) for b in BAD) for r in range(6) for c in range(6)) and not any(near(a, b) for i, a in enumerate(GOOD) for b in GOOD[:i]) and len(GOOD) == 9
# ---- время
RU = 2.02; T0, TL_ = 3.75, 5.0; STOP = T0+TL_; GR = STOP+.50; NO = GR+1.98; SH = NO+1.72; GO_ = SH+1.0
LAND = [-9, T0+.75, T0+1.45, T0+2.15]; C5 = [GO_+1.05+i*.40 for i in range(4)]; C5.append(C5[-1]+.85); N9 = C5[-1]+.18; BA = N9+1.25; UN = BA+3.02; Q2 = UN+.88; WR = Q2+1.42; DUR = round((WR+3.25)*30)/30
TL = [('n',.05,1.98,.02), ('n',2.29,4.50,RU), ('n',5.32,5.92,STOP), ('n',6.03,7.05,GR-.02), ('d',.05,.88,GR+1.12), ('d',.92,2.40,NO+.02), ('n',7.73,9.68,SH), ('n',10.36,11.04,N9), ('g',.05,2.68,BA+.14), ('n',11.58,12.72,Q2), ('g',4.05,5.08,WR), ('g',5.17,6.0,WR+1.75)]
GO, CY, RD = '#ffd23a', '#7ff0ff', '#ff3b30'
HISS = [(2.42, 3.02), (3.60, 4.20), (T0+3.35, T0+3.95)]
OUT = (900, 2060)
def cell(n, r, c): return 540-n*U/2+(c+.5)*U, OY[n]+(r+.5)*U
P6 = lambda r, c: cell(6, r, c)
WALK = [(-.9, 860, 1900), (1.5, 790, 1380), (2.32, *P6(1, 2)), (2.62, *P6(1, 2)), (3.02, *P6(3, 3)), (3.42, *P6(2, 2)), (3.82, *P6(2, 2)), (4.6, 760, 1620), (5.3, *OUT),
        (T0+2.3, 540, 2080), (T0+3.25, *P6(3, 2)), (T0+3.6, *P6(3, 2)), (T0+4.45, 300, 1640), (T0+5.2, 260, 2080)]
def line(c, F, tx, sz, co, u=1., y=TY, a=1.):
    c.save(); c.translate(540, y); c.scale(u, u); F.text(c, tx, 0, 0, sz, 'black', co, a, stroke='#2a120a', sw=sz*.2, shadow=1); c.restore()
def head(c, F, sh, lt, dur):
    T = sh.t+lt
    for a, b, tx, sz, co in [(-9, STOP, 'Сколько котов ляжет?', 76, '#ffffff'), (STOP, GR, 'Стоп!', 84, GO), (GR, GR+1.08, 'Запомни число', 76, '#ffffff'), (GR+1.08, NO, 'Четыре!', 84, GO), (NO, SH, 'Больше мест нет', 76, '#ffffff'), (SH, C5[0], 'А если к краю?', 76, GO), (UN+.3, WR, 'А теперь сколько?', 84, '#ffffff'), (WR, 99, 'Пиши число', 84, GO)]:
        if a <= T < b: line(c, F, tx, sz, co, back((T-a)/.2) if a > 0 else 1)
    if T < STOP: line(c, F, 'подсказка: не 4' if T < RU-.1 or T > 4.3 else 'рядом нельзя' if T < 3.15 else 'даже наискосок', 56, GO if T < RU-.1 or T > 4.3 else '#ff8a7a', 1, TY+78)
    if T >= Q2+.5: line(c, F, 'подсказка: не 10', 56, GO if T < WR else '#ffffff', back((T-Q2-.5)/.2), TY+78)
    if C5[0] <= T < BA:
        n = sum(1 for t in C5 if t <= T); q = clamp((T-C5[n-1])/.16); line(c, F, str(4+n), 92, GO, 1+.24*(1-q), TY+4); line(c, F, 'Девять!' if n == 5 and T > N9 else 'котов', 56, '#ffffff', 1, TY+78)
RUGS = {}
def rug(F, n):
    """Ковёр: плитки узора, рамка с зубцами, бахрома сверху и снизу. Рисуется один раз."""
    if n in RUGS: return RUGS[n]
    S, B, K = n*U, 30, 34; W, H = S+2*B, S+2*B+2*K; sf = skia.Surface(W, H); c = sf.getCanvas(); c.clear(0)
    L = lambda co, w, **k: skia.Paint(AntiAlias=True, Color=col(co), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, **k)
    for i in range(W//13+1):
        for y0, d in ((K+4, -1), (H-K-4, 1)):
            x = 6+i*13; c.drawLine(x, y0, x+5*(rnd(i, 1)-.5), y0+d*(K-5-5*rnd(i, 2)), L('#3a2016', 10)); c.drawLine(x, y0, x+5*(rnd(i, 1)-.5), y0+d*(K-7-5*rnd(i, 2)), L('#f0dfb8', 6))
    c.drawRect(skia.Rect.MakeXYWH(0, K, W, S+2*B), skia.Paint(AntiAlias=True, Color=col('#5a0f1c'))); m = (S+2*B)//20
    for i in range(m):
        q = (i+.5)*(S+2*B)/m
        for x, y in ((q, K+B/2), (q, K+S+1.5*B), (B/2, K+q), (S+1.5*B, K+q)):
            p = skia.Path(); p.addPoly([skia.Point(x, y-8), skia.Point(x+8, y), skia.Point(x, y+8), skia.Point(x-8, y)], True); c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#ecd9ac' if i % 2 else '#c9a04a')))
    c.drawRect(skia.Rect.MakeXYWH(2, K+2, W-4, S+2*B-4), L('#2a0a10', 5))
    for r in range(n):
        for q in range(n): c.drawImageRect(F.A.cut('t_'+'ab'[(r+q) % 2]), skia.Rect.MakeXYWH(B+q*U, K+B+r*U, U, U), MIP)
    for i in range(n+1): c.drawLine(B+i*U, K+B, B+i*U, K+B+S, L('#1c0a12', 5)); c.drawLine(B, K+B+i*U, B+S, K+B+i*U, L('#1c0a12', 5))
    RUGS[n] = (sf.makeImageSnapshot().withDefaultMipmaps(), B, K); return RUGS[n]
def lay(c, F, n, u=1.):
    im, B, K = rug(F, n); x, y = 540-n*U/2-B, OY[n]-B-K; W, H = im.width(), im.height(); h = H*u
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x-60, y-60, W+120, h+(120 if u >= 1 else 60)))
    c.drawRect(skia.Rect.MakeXYWH(x+10, y+K+18, W, H-2*K), skia.Paint(AntiAlias=True, Color=col('#1a0a02', .5), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))); c.drawImageRect(im, skia.Rect.MakeXYWH(x, y, W, H), MIP); c.restore()
    if u < 1:                                                            # рулон катится вниз
        R = 62*(1-.55*u); yy = y+h+R*.3; c.drawRoundRect(skia.Rect.MakeXYWH(x-4, yy-R+20, W+8, 2*R), R*.4, R, skia.Paint(AntiAlias=True, Color=col('#1a0a02', .45), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
        c.drawRoundRect(skia.Rect.MakeXYWH(x-4, yy-R, W+8, 2*R), R*.35, R, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([skia.Point(0, yy-R), skia.Point(0, yy+R)], [col('#8d2233'), col('#b8394a'), col('#3c0a14')], [0, .35, 1])))
        for i in range(12): X = x+40+i*(W-80)/11; c.drawLine(X, yy-R+6, X, yy+R-6, skia.Paint(AntiAlias=True, Color=col('#ecd9ac', .7), StrokeWidth=5))
        c.drawRoundRect(skia.Rect.MakeXYWH(x-4, yy-R, W+8, 2*R), R*.35, R, skia.Paint(AntiAlias=True, Color=col('#2a0a10'), Style=skia.Paint.kStroke_Style, StrokeWidth=5))
def zone(c, n, r, q, co, a, diag=None):
    for dr in (-1, 0, 1):
        for dq in (-1, 0, 1):
            if (dr, dq) == (0, 0) or not (0 <= r+dr < n and 0 <= q+dq < n): continue
            if diag is not None and (abs(dr)+abs(dq) == 2) != diag: continue
            x, y = cell(n, r+dr, q+dq); R = skia.Rect.MakeXYWH(x-U/2+4, y-U/2+4, U-8, U-8)
            c.drawRoundRect(R, 14, 14, skia.Paint(AntiAlias=True, Color=col(co, a*(.86 if co == RD else .55)))); c.drawRoundRect(R, 14, 14, skia.Paint(AntiAlias=True, Color=col(co, a), Style=skia.Paint.kStroke_Style, StrokeWidth=5))
            if co == RD:
                P = skia.Paint(AntiAlias=True, Color=col('#ffffff', a), StrokeWidth=11, StrokeCap=skia.Paint.kRound_Cap); c.drawLine(x-20, y-20, x+20, y+20, P); c.drawLine(x+20, y-20, x-20, y+20, P)
def zones(c, F, sh, lt, dur):
    T = sh.t+lt; pu = .78+.22*math.sin(T*14)
    if 2.30 < T < 4.25:
        zone(c, 6, 1, 1, RD, clamp((T-2.30)/.12)*clamp((4.25-T)/.2)*(pu if T < 3.2 else .6), False)
        if T > 3.35: zone(c, 6, 1, 1, RD, clamp((T-3.35)/.12)*clamp((4.25-T)/.2)*pu, True)
    for (r, q), t in zip(BAD[1:], LAND[1:]):                             # места вокруг нового кота гаснут
        if t+.12 < T < NO: zone(c, 6, r, q, '#120408', .42*clamp((T-t-.12)/.25))
    if T0+.2 < T < NO: zone(c, 6, 1, 1, '#120408', .42*clamp((T-T0-.2)/.25))
    if NO <= T < SH+.9:
        for i, (r, q) in enumerate(BAD): zone(c, 6, r, q, RD, clamp((T-NO-.05-i*.10)/.12)*clamp((SH+.9-T)/.25)*.85)
def halo(c, im, x, y, w, h, rot, a=1.):
    c.save(); c.translate(x, y); c.rotate(rot); z = 10; c.drawImageRect(im, skia.Rect.MakeXYWH(-w/2-z/2, -h/2-z/2, w+z, h+z), MIP, skia.Paint(AntiAlias=True, Alphaf=a, ColorFilter=skia.ColorFilters.Blend(col('#fff3d6'), skia.BlendMode.kSrcIn))); c.restore()
def cat(c, F, n, x, y, t, T, i, h=144, pose=None, rot=0.):
    """Кот клубком: падает (t), дышит"""
    q = T-t
    if q < 0: return
    u = clamp(q/.24); k = lerp(1.9, 1, eout(u)); sx = sy = 1
    if .24 < q < .55: z = math.sin((q-.24)/.31*math.pi); sx, sy = 1+.10*z, 1-.10*z
    b = 1+.014*math.sin(T*2.3+i*1.7); im = F.A.cut(pose or f'c{i}'); w = h*im.width()/im.height()
    c.save(); c.translate(x+(5+46*(1-u)), y+8+60*(1-u)); c.scale(k, k); c.drawOval(skia.Rect.MakeXYWH(-h*.5, -h*.48, h, h), skia.Paint(AntiAlias=True, Color=col('#0c0206', .55*u+.1), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))); c.restore()
    halo(c, im, x, y, w*k*sx*b, h*k*sy*b, rot, clamp(q/.15))
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k*sx*b, k*sy*b); c.drawImageRect(im, skia.Rect.MakeXYWH(-w/2, -h/2, w, h), MIP, skia.Paint(AntiAlias=True, Alphaf=clamp(q/.08))); c.restore()
def walker(c, F, T):
    W = WALK
    for p, r in zip(W, W[1:]):
        if p[0] <= T < r[0]:
            u = (T-p[0])/(r[0]-p[0]); mv = math.dist(p[1:], r[1:]) > 5; e = ease(u); x, y = lerp(p[1], r[1], e), lerp(p[2], r[2], e)
            if mv: F.wr = math.degrees(math.atan2(r[1]-p[1], p[2]-r[2]))
            else: k = W.index(p); z = W[k-1]; F.wr = math.degrees(math.atan2(p[1]-z[1], z[2]-p[2]))
            back_ = mv and r[2] > p[2] and W.index(p) > 1; im = F.A.cut('walk'); h = 265; w = h*im.width()/im.height(); s = math.sin(T*17)*(1 if mv else .12)
            j = 5*math.sin(T*60) if any(a < T < b for a, b in HISS) else 0
            c.save(); c.translate(x+j+8, y+14); c.rotate(F.wr); c.drawOval(skia.Rect.MakeXYWH(-w*.42, -h*.45, w*.84, h*.85), skia.Paint(AntiAlias=True, Color=col('#0c0206', .4), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))); c.restore()
            c.save(); c.translate(x+j, y); c.rotate(F.wr+5*s); c.skew(.07*s, 0); c.scale(1+.03*s, 1-.03*s); halo(c, im, 0, 0, w, h, 0); c.drawImageRect(im, skia.Rect.MakeXYWH(-w/2, -h/2, w, h), MIP, skia.Paint(AntiAlias=True)); c.restore(); return
def cats(c, F, sh, lt, dur):
    T = sh.t+lt
    if T < UN:
        if T < STOP+.5: walker(c, F, T)
        for i, (b, g) in enumerate(zip(BAD, GOOD)):
            t = LAND[i]; u = ease((T-GO_-i*.10)/.42); (x0, y0), (x1, y1) = P6(*b), P6(*g); x, y = lerp(x0, x1, u), lerp(y0, y1, u); hs = i == 0 and any(a < T < b_ for a, b_ in HISS)
            cat(c, F, 6, x+(4*math.sin(T*75) if hs else 0), y, t, T, i, 172 if hs else 144, 'hiss' if hs else None, 360*u*(1 if g[1] > 2 else -1))
        for j, g in enumerate(GOOD[4:]):
            i = j+4; cat(c, F, 6, *P6(*g), C5[j], T, i)
    else:
        for i, g in enumerate(GOOD):                                     # новый ковёр: коты врассыпную
            x, y = P6(*g); d = math.atan2(y-1000+.1, x-540+.1); q = clamp((T-UN)/.55)**1.6; 
            if q < 1: cat(c, F, 6, x+1300*q*math.cos(d), y+1300*q*math.sin(d), -9, T, i, 144, None, 500*q*(1 if x > 540 else -1))
        cat(c, F, 7, *cell(7, *LAST), Q2+.62, T, 0)
def rugs(c, F, sh, lt, dur):
    T = sh.t+lt; lay(c, F, 6)
    if T >= UN+.08:
        u = ease((T-UN-.08)/.62); lay(c, F, 7, u)
        a = clamp((T-Q2+.05)/.15)*clamp((WR+.1-T)/.3)
        if a > 0:                                                        # новый ряд и новый столбец
            p = .62+.38*math.sin(T*11)
            for k in range(13):
                r, q = (6, k) if k < 7 else (k-7, 6); x, y = cell(7, r, q); R = skia.Rect.MakeXYWH(x-U/2+4, y-U/2+4, U-8, U-8); c.drawRoundRect(R, 14, 14, skia.Paint(AntiAlias=True, Color=col(GO, .72*a*p))); c.drawRoundRect(R, 14, 14, skia.Paint(AntiAlias=True, Color=col(GO, a), Style=skia.Paint.kStroke_Style, StrokeWidth=6))
def timer(c, F, sh, lt, dur):
    T = sh.t+lt; x, y, R = 540, 1650, 74
    if T >= STOP+.05 or T < T0-.25: return
    u = clamp((T-T0)/TL_); n = max(1, math.ceil(TL_-(T-T0)-1e-6)) if T >= T0 else int(TL_); q = ((T-T0) % 1.) if T >= T0 else 1; k = (1+.10*max(0, 1-q/.2))*back((T-T0+.25)/.2); hot = GO if n > 2 else '#ff5a4a'
    c.save(); c.translate(x, y); c.scale(k, k); c.drawCircle(0, 0, R+10, skia.Paint(AntiAlias=True, Color=col('#2a120a', .92))); o = skia.Rect.MakeLTRB(-R, -R, R, R); c.drawArc(o, -90, 360*(1-u), False, skia.Paint(AntiAlias=True, Color=col(hot), Style=skia.Paint.kStroke_Style, StrokeWidth=13, StrokeCap=skia.Paint.kRound_Cap)); F.text(c, str(n), 0, 29, 82, 'black', '#ffffff'); c.restore()
def cap(tx, a, b, co=GO, y=TY/1920):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt
        if a <= T < b: line(c, F, tx, 60, co, back((T-a)/.16), F.H*y)
    return f
def folk(c, F, sh, lt, dur):
    T = sh.t+lt
    if NO+.15 <= T < GO_+1.9+1.0:                                        # пятый сидит под ковром и смотрит на зрителя
        F.sprite(c, Sp('sit', .5, 1.02, .21, enter='up', t=NO+.15-sh.t, shadow=False, calm=1.5, out=C5[-1]-.12-sh.t), T, lt, dur, 2)
    if T >= Q2+.75:
        q = WR-sh.t; F.sprite(c, Sp([(0, 'g_point')], .30, 1.05, .262, enter='up', t=Q2+.75-sh.t, talk=[(q, q+1.), (q+1.75, q+2.5)], shadow=False, calm=1.2), T, lt, dur, 3); F.sprite(c, Sp([(0, 'd_count'), (q+1.6, 'd_laugh')], .74, 1.05, .25, enter='up', t=Q2+1.1-sh.t, shadow=False), T, lt, dur, 5)
def mark(c, F, sh, lt, dur): F.text(c, 'лайков', F.W-34, 1590, 26, 'semi', a=.32, align='r')
S = []
def top(t, cam, **k): S.append(Shot(t, 'floor', cam, sp=[rugs, zones, cats], ui=[mark, timer, head, folk], vig=.30, **k))
A_ = (.5, .5, 1.)
Z_ = (.5, .4755, 1.12); Y_ = (.5, .4755, 1.14); top(0, (Z_, Y_)); top(NO, (Z_, Y_), trans='punch'); top(C5[0]-.1, (Y_, Y_), trans='cut'); top(UN, (A_, A_), trans='punch')
q = GR+1.10-GR
S.append(Shot(GR, 'room', ((.5, .42, 1.25), (.5, .42, 1.34)), sp=[Sp('d_count', .5, .83, .44, enter='up', t=-.2, shadow=False, out=q), Sp('d_shock', .5, .83, .36, t=q, shadow=False, talk=[(q, q+.8)])], ui=[head], vig=.45))
w = 2.45
S.append(Shot(BA, 'room', ((.5, .42, 1.22), (.5, .425, 1.32)), sp=[Sp([(0, 'g_carry'), (w, 'g_wink')], .56, .84, .46, enter='right', t=-.05, shadow=False, talk=[(.14, 2.6)], calm=1.4), Sp('cat_shock', .235, .85, .20, enter='up', t=.55, shadow=False)], ui=[cap('А у меня на ряд больше!', BA+.3, UN)], trans='punch', vig=.45))
S.sort(key=lambda s: s.t); S[-1].end = DUR
X = [(a, 'hiss', .75) for a, _ in HISS]+[(1.15, 'meow', .30)]+[(T0+i, 'tick', .5) for i in range(5)]+[(t+.16, 'tap0', .5) for t in LAND[1:]]+[(t+.16, f'k{i+2}', .45) for i, t in enumerate(LAND[1:])]
X += [(STOP, 'ding', .55), (GR, 'swish', .3), (NO, 'sting', .22), (NO+.15, 'boing', .25), (SH+.35, 'meow', .28), (GO_, 'whoosh_big', .3)]+[(t+.16, f'k{5+i*2}', .6) for i, t in enumerate(C5)]+[(t+.16, 'tap0', .45) for t in C5]
X += [(N9+.05, 'win', .32), (BA-.05, 'swish', .35), (BA+.55, 'boing', .22), (UN, 'whoosh_big', .45), (UN+.68, 'thud', .5), (Q2+.78, 'tap0', .5), (Q2+.75, 'pop', .3), (Q2+1.1, 'pop', .3)]+[(WR+.95+i*.5, 'tick', .4) for i in range(4)]
S[0].sfx = sorted(X)
A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920, fps=30, mark=None)
def SND(n): return next(p for p in (f'{HERE}/snd/{n}.mp3', f'{HERE}/../shoko/snd/{n}.mp3', f'{HERE}/../drob/snd/{n}.mp3', f'{ROOT}/assets/sfx/{n}.mp3') if os.path.exists(p))
def do_mix(o):
    film(); m = f'{ROOT}/assets/music/'
    mixer.mix(o, TL, {k: f'{HERE}/vo/{k}.mp3' for k in 'ngd'}, S, DUR, [(m+'sitcom.mp3', 0, 0, STOP, .5, .02, .05), (m+'sitcom.mp3', 9, SH, BA-.03, .5, .1, .05), (m+'quirky.mp3', 8, BA, UN, .5, .05, .05), (m+'sitcom.mp3', 0, UN+.7, DUR, .5, .05, .12)], SND, gain={'g': 1.05, 'd': .95})
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=16)
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] == '--at': film().still(float(v[2]), v[3], w=None)
    elif v[1] == '--sheet':
        f = film(); ts = [float(x) for x in v[3:]] or [x for s in S for x in (s.t+.12, s.t+(s.end-s.t)*.5, s.end-.08)]; im = Image.new('RGB', (8*270, ((len(ts)+7)//8)*480))
        for i, t in enumerate(ts): im.paste(f.still(t, w=270), (i%8*270, i//8*480))
        im.save(v[2]); print('DUR', DUR, dict(STOP=STOP, GR=GR, NO=NO, SH=SH, GO=GO_, C5=C5, BA=BA, UN=UN, Q2=Q2, WR=WR))
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=4, seg=4.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]]); [os.remove(v[2]+e) for e in ('.v.mp4', '.v.mp4.txt', '.m4a')]
