"""Shorts «Сколько кубиков сахара в горке?» (загадка со счётом в 3D, третий заход после stories/shoko). film.py --sheet s.png [t..] | --at t f.png | --seg a b file | --all out.mp4 | --mix out.m4a
Горка: угловая лесенка 4 этажа, настоящие кубики в ортогональной проекции, блюдце поворачивается по-настоящему. Всего 20, спереди видно 10. Дед съел 3 и подложил игральные кости туда, где спереди их не видно: сахара 17."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer
TY = 452; E_, YC, CC = 130, 1135, 1.8; SE, CE = math.sqrt(1/3), math.sqrt(2/3)
CUB = [(i, j, k) for k in range(4) for i in range(4) for j in range(4) if i+j+k < 4]
hid = lambda q: all((q[0]+a, q[1]+b, q[2]+c) in CUB for a, b, c in ((1,0,0),(0,1,0),(0,0,1)))   # спереди закрыты все три грани
DICE = {(0,0,2): (1,5,4), (2,0,0): (3,6,2), (0,1,0): (5,2,6)}         # место: число на гранях -x, -y, верх
LAY = {n: [q for q in CUB if q[2] == 3-n] for n in range(4)}           # этаж 0 = верхний
assert len(CUB) == 20 and sum(not hid(q) for q in CUB) == 10 and [len(LAY[n]) for n in range(4)] == [1,3,6,10] and all(hid(q) and (q[0] == 0 or q[1] == 0) for q in DICE)
# ---- время
T0, TL_ = .95, 6.0; STOP = T0+TL_; CNT = STOP+1.55
B = [CNT+1.12, CNT+1.98, CNT+3.08, CNT+4.18]; G20 = CNT+6.05
CT = [[B[0]+.05], [B[1]+.12+i*.17 for i in range(3)], [B[2]+.10+i*.12 for i in range(6)], [B[3]+.36+i*.115 for i in range(10)]]; ALL = sum(CT, [])
ST = G20+1.0; CR = [ST+.42+i*.40 for i in range(3)]; CH = CR[2]+.50; DS = CH+.18; RP = DS+.72; GN = RP+1.08; BK = GN+1.32
RV = BK+1.35; A2 = RV+.12; QS = A2+2.18; WR = QS+1.46; OUT = WR+1.72; DUR = round((OUT+.95)*30)/30
TL = [('n',.05,1.36,.03), ('g',.05,.70,T0+3.76), ('n',2.80,3.26,STOP), ('n',3.52,4.58,STOP+.48), ('n',5.66,6.78,CNT+.02), ('n',7.02,7.74,B[0]), ('n',8.40,9.24,B[1]), ('n',9.86,10.48,B[2]), ('n',10.98,12.60,B[3]), ('n',13.66,14.64,G20),
      ('g',1.95,2.76,DS), ('p',.15,1.26,RP), ('g',4.38,5.72,GN), ('p',2.36,5.02,A2), ('n',15.68,17.16,QS), ('g',7.30,9.62,WR)]
GO, CY = '#ffd23a', '#7ff0ff'; INK = '#2a120a'
def line(c, F, tx, sz, co, u=1., y=TY, a=1.):
    c.save(); c.translate(540, y); c.scale(u, u); F.text(c, tx, 0, 0, sz, 'black', co, a, stroke=INK, sw=sz*.2, shadow=1); c.restore()
def head(c, F, sh, lt, dur):
    T = sh.t+lt
    H = [(-9, STOP, 'Сколько кубиков?', 84, '#ffffff'), (STOP, STOP+.48, 'Стоп!', 84, GO), (STOP+.48, CNT, 'Запомни число', 76, '#ffffff'), (CNT, B[0]-.02, 'Снимаем по этажу', 72, '#ffffff'), (RV, QS-.04, 'Белые же!', 76, GO), (QS-.04, WR-.04, 'Сколько сахара осталось?', 66, '#ffffff'), (WR-.04, OUT+.35, 'Пиши: было и стало', 76, GO)]
    for a, b, tx, sz, co in H:
        if a <= T < b: line(c, F, tx, sz, co, back((T-a)/.2) if a > 0 else 1, TY-66 if a < 0 else TY-20)
    z = clamp((T-OUT-.35)/.2)                                            # к стыку заголовок возвращается на место
    if z: line(c, F, 'Сколько кубиков?', 84, '#ffffff', 1, TY-66, z)
    if T < STOP or z: line(c, F, 'подсказка: не 10', 54, GO, 1, TY+10, 1 if T < STOP else z)
def count(c, F, sh, lt, dur):
    T = sh.t+lt; n = sum(1 for t in ALL if t <= T)
    if T < B[0] or T >= CH or not n: return
    q = clamp((T-ALL[n-1])/.16); line(c, F, str(n), 92, GO if n > 10 or T > G20 else '#ffffff', 1+.22*(1-q), TY-62)
    for a, b, tx, co in ((B[0], B[1], 'верхний этаж', '#ffffff'), (B[1], G20, 'голубые прятались', CY), (G20, CH, 'Двадцать!', GO)):
        if a <= T < b: line(c, F, tx, 54, co, back((T-a)/.18), TY+18)
# ---- грани кубиков
def sk(a): return skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
def face(kind, seed=0, N=256):
    sf = skia.Surface.MakeRasterN32Premul(N, N)
    with sf as c:
        c.drawColor(col('#4b2a34')); P = lambda h, a=1.: skia.Paint(AntiAlias=True, Color=col(h, a)); g = 7
        if kind == 0:
            c.drawRoundRect(skia.Rect.MakeLTRB(g, g, N-g, N-g), 26, 26, P('#e6e6ee')); c.drawRoundRect(skia.Rect.MakeLTRB(g+12, g+12, N-g-12, N-g-12), 20, 20, P('#ffffff'))
            r = np.random.RandomState(seed)
            for _ in range(190):
                x, y, w = r.randint(g+12, N-g-12), r.randint(g+12, N-g-12), r.uniform(1.6, 5.2); c.drawRect(skia.Rect.MakeXYWH(x, y, w, w*r.uniform(.7, 1.3)), P(['#d9dbe8', '#c9cde0', '#eceaf2'][r.randint(3)]))
        else:
            c.drawRoundRect(skia.Rect.MakeLTRB(g, g, N-g, N-g), 58, 58, P('#e4dccb')); c.drawRoundRect(skia.Rect.MakeLTRB(g+9, g+9, N-g-9, N-g-9), 52, 52, P('#fffaf0'))
            a, m, b = .26, .5, .74; pp = {1: [(m,m)], 2: [(a,a),(b,b)], 3: [(a,a),(m,m),(b,b)], 4: [(a,a),(a,b),(b,a),(b,b)], 5: [(a,a),(a,b),(b,a),(b,b),(m,m)], 6: [(a,a),(a,m),(a,b),(b,a),(b,m),(b,b)]}[kind]
            for x, y in pp: c.drawCircle(x*N, y*N, 36 if kind == 1 else 25, P('#d3202a' if kind == 1 else '#1c1420'))
    return sf.makeImageSnapshot().withDefaultMipmaps()
SUG = [face(0, s) for s in range(5)]; DIE = {n: face(n) for n in range(1, 7)}
def yc(T): e = ease((T-BK)/1.35)-ease((T-OUT)/.85); return e
def ang(T): return math.pi*(ease((T-BK-.05)/1.25)+ease((T-OUT)/.85)) if T > BK else 0.
def proj(x, y, z, th):
    x, y = x-CC, y-CC; x, y = x*math.cos(th)-y*math.sin(th), x*math.sin(th)+y*math.cos(th)
    return 540+E_*(x-y)*.70711, YC+E_*((x+y)*.70711*SE-z*CE), (x+y)*.70711*CE+z*SE
NRM = {'x+': (1,0), 'y+': (0,1), 'x-': (-1,0), 'y-': (0,-1)}
def quad(q, f):
    i, j, k = q
    return {'z': ((i,j,k+1),(i+1,j,k+1),(i,j+1,k+1)), 'x+': ((i+1,j,k+1),(i+1,j+1,k+1),(i+1,j,k)), 'x-': ((i,j+1,k+1),(i,j,k+1),(i,j+1,k)), 'y+': ((i+1,j+1,k+1),(i,j+1,k+1),(i+1,j+1,k)), 'y-': ((i,j,k+1),(i+1,j,k+1),(i,j,k))}[f]
def cube(c, q, th, dz=0., al=1., hl=None, die=None, dx=0.):
    for f in ('x+', 'x-', 'y+', 'y-', 'z'):
        if f == 'z': s = 1.; tint = (1., 1., 1.)
        else:
            nx, ny = NRM[f]; rx, ry = nx*math.cos(th)-ny*math.sin(th), nx*math.sin(th)+ny*math.cos(th)
            if rx+ry <= 1e-3: continue
            s = .80-.13*(rx-ry)*.7071; tint = (s*.985, s*.97, min(1, s*1.10))
        o, a, b = (proj(*p, th) for p in quad(q, f)); m = skia.Matrix(); m.setAll((a[0]-o[0])/256, (b[0]-o[0])/256, o[0]+dx, (a[1]-o[1])/256, (b[1]-o[1])/256, o[1]+dz, 0, 0, 1)
        im = SUG[(q[0]*3+q[1]*5+q[2]*7) % 5]
        if die: im = DIE[{'x-': die[0], 'y-': die[1], 'z': die[2], 'x+': 7-die[0], 'y+': 7-die[1]}[f]]
        c.save(); c.concat(m); p = skia.Paint(AntiAlias=True, Alphaf=al); p.setColorFilter(skia.ColorFilters.Matrix([tint[0],0,0,0,0, 0,tint[1],0,0,0, 0,0,tint[2],0,0, 0,0,0,1,0])); c.drawImageRect(im, skia.Rect.MakeLTRB(-.6, -.6, 256.6, 256.6), MIP, p)
        if hl:
            co, a_ = hl; c.drawRoundRect(skia.Rect.MakeLTRB(7, 7, 249, 249), 24, 24, skia.Paint(AntiAlias=True, Color=col(co, a_*al)))
        c.restore()
# ---- блюдце
def ell(R, z): x, y = 540, YC-E_*z*CE; return skia.Rect.MakeLTRB(x-R*E_, y-R*E_*SE, x+R*E_, y+R*E_*SE)
def saucer(c, F, sh, lt, dur):
    T = sh.t+lt; th = ang(T); P = lambda h, a=1., **k: skia.Paint(AntiAlias=True, Color=col(h, a), **k); L = lambda h, w, a=1.: P(h, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w)
    r = ell(3.85, -.42); r.offset(18, 20); c.drawOval(r, P('#1a0206', .55, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)))
    c.drawOval(ell(2.9, -.22), P('#8c93b8')); c.drawOval(ell(2.9, -.22), L(INK, 6)); c.drawOval(ell(3.78, .12), P('#c3c8e2')); c.drawOval(ell(3.78, .12), L(INK, 7)); c.drawOval(ell(3.76, .20), P('#f6f3f0')); c.drawOval(ell(3.68, .20), L('#d9a02c', 9))
    for n in range(20):                                                  # синие лепестки по краю, едут вместе с блюдцем
        a = th+n*math.pi/10+.1; pt = lambda R, d: (540+R*E_*math.cos(a+d), YC-E_*.20*CE+R*E_*SE*math.sin(a+d))
        x, y = pt(3.38, 0); c.drawOval(skia.Rect.MakeLTRB(x-21, y-13, x+21, y+13), P('#2f57b8')); c.drawOval(skia.Rect.MakeLTRB(x-8, y-5, x+8, y+5), P('#f6f3f0')); c.drawCircle(*pt(3.38, .157), 6, P('#d9a02c'))
    c.drawOval(ell(3.08, .06), P('#dcdcea')); c.drawOval(ell(3.0, .0), P('#eceaf2')); c.drawOval(ell(3.08, .06), L('#8f93b4', 4))
def pile(c, F, sh, lt, dur, front=True):
    T = sh.t+lt; th = ang(T); sw = T > CR[0]; jig = 0
    for t in CR+[T0+3.76]: jig += 5*math.sin((T-t)*75)*max(0, 1-(T-t)/.22) if T > t else 0
    order = sorted(CUB, key=lambda q: proj(q[0]+.5, q[1]+.5, q[2]+.5, th)[2])
    pr = [proj(*p, th)[:2] for p in ((0,0,0),(4,0,0),(4,1,0),(3,2,0),(2,3,0),(1,4,0),(0,4,0))]; sp = skia.Path(); sp.addPoly([skia.Point(x+14, y+16) for x, y in pr], True); c.drawPath(sp, skia.Paint(AntiAlias=True, Color=col('#4a4668', .45), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12)))
    for q in order:
        n = 3-q[2]; dz, al, hl = 0., 1., None
        if n < 3 and B[n+1]-.32 < T < G20+.6:                            # этаж улетает вверх, потом возвращается со стуком
            u = clamp((T-B[n+1]+.32)/.34)**2; v = clamp((T-G20+.12-(2-n)*.13)/.26)**2; u = u*(1-v); dz = -900*u; al = 1-clamp((u-.10)/.28)
            if al <= 0: continue
        if B[0] <= T < G20 and T >= B[n]:
            t = CT[n][LAY[n].index(q)]
            if T >= t: f = max(0, 1-(T-t)/.25); dz -= 26*math.sin(math.pi*clamp((T-t)/.22)); hl = (CY, .50+.3*f) if hid(q) else (GO, .30+.4*f)
        elif G20 <= T < ST: hl = (GO, .55*max(0, 1-(T-G20-.35)/.5)) if T > G20+.35 else None
        cube(c, q, th, dz, al, hl, DICE[q] if sw and q in DICE and T < DUR-.02 else None, jig)
def scene(*fs):
    def f(c, F, sh, lt, dur):
        e = yc(sh.t+lt); c.save(); c.translate(540, 1000); k = 1+.07*e; c.scale(k, k); c.translate(-540, -1000-120*e)
        for g in fs: g(c, F, sh, lt, dur)
        c.restore()
    return f
def img(c, F, n, x, y, w, rot=0., ax=.5, ay=.5, a=1., sh=0):
    im = F.A.cut(n); h = w*im.height()/im.width(); c.save(); c.translate(x, y); c.rotate(rot); R = skia.Rect.MakeXYWH(-w*ax, -h*ay, w, h)
    if sh: c.save(); c.translate(sh*.7, sh); c.drawImageRect(im, R, MIP, skia.Paint(AntiAlias=True, Alphaf=.38*a, ColorFilter=skia.ColorFilters.Blend(skia.ColorBLACK, skia.BlendMode.kSrcIn), ImageFilter=skia.ImageFilters.Blur(sh*.5, sh*.5))); c.restore()
    c.drawImageRect(im, R, MIP, skia.Paint(AntiAlias=True, Alphaf=a)); c.restore()
def thief(c, F, sh, lt, dur):                                            # рука деда лезет ЗА горку: рисуется между блюдцем и кубиками
    T = sh.t+lt
    if not ST-.05 < T < CR[2]+.5: return
    u = eout((T-ST+.05)/.4)*(1-ease((T-CR[2]-.05)/.4)); near = max(math.exp(-((T-t)/.10)**2) for t in CR); x = lerp(1500, 700, u)-60*near; y = 690+26*math.sin(T*8)
    img(c, F, 'h_grab' if near > .4 or T > CR[2] else 'h_open', x, y, 250, -82, .5, .0, sh=12)
def crumbs(c, F, sh, lt, dur):
    T = sh.t+lt
    for m, t in enumerate(CR):
        q = T-t
        if 0 < q < .7:
            for i in range(12): x = 690+230*(rnd(i, m)-.2)*q*2.2; y = 640-420*q*rnd(i, m+5)+900*q*q; r = 5+8*rnd(i, m+9); c.save(); c.translate(x, y); c.rotate(400*q*rnd(i, 3)); c.drawRect(skia.Rect.MakeXYWH(-r, -r, 2*r, 2*r), skia.Paint(AntiAlias=True, Color=col('#ffffff', 1-q/.7))); c.drawRect(skia.Rect.MakeXYWH(-r, -r, 2*r, 2*r), skia.Paint(AntiAlias=True, Color=col('#4b2a34', 1-q/.7), Style=skia.Paint.kStroke_Style, StrokeWidth=2.5)); c.restore()
def slap(c, F, sh, lt, dur):
    T = sh.t+lt; a, b, d = T0+2.0, T0+3.5, T0+3.76                        # крадётся, шлепок ложкой, удирает
    if a < T < d+.4:
        u = ease((T-a)/(b-a)); y = lerp(2000, 1270, u)+8*math.sin(T*9)*u; z = eout((T-d)/.3) if T > d else 0; img(c, F, 'h_open', 810+20*z, y+800*z, 290, -9+(0 if T < d else 6), .5, .0, sh=14)
    if d-.42 < T < d+.75:
        u = eout((T-d+.42)/.24) if T < d else 1-ease((T-d-.3)/.4); hit = -20*(1-clamp(abs(T-d)/.09)); r = lerp(22, 0, clamp((T-d+.16)/.14)) if T < d+.1 else 9*ease((T-d-.1)/.2)
        c.save(); c.translate(lerp(760, 0, u), 0); c.rotate(r, 1200, 1400); img(c, F, 'spoon', 735, 1420+hit, 170, 79, .5, 1., sh=16); c.restore()
def timer(c, F, sh, lt, dur):
    T = sh.t+lt; x, y, R = 540, 1530, 74; z = clamp((T-OUT-.35)/.2)
    if STOP+.05 <= T and not z: return
    if z: T = 0
    u = clamp((T-T0)/TL_); n = max(1, math.ceil(TL_-(T-T0)-1e-6)) if T >= T0 else int(TL_); q = ((T-T0) % 1.) if T >= T0 else 1; k = (1+.10*max(0, 1-q/.2))*(back(z) if z else 1); hot = GO if n > 2 else '#ff5a4a'
    c.save(); c.translate(x, y); c.scale(k, k); c.drawCircle(0, 0, R+10, skia.Paint(AntiAlias=True, Color=col(INK, .92))); o = skia.Rect.MakeLTRB(-R, -R, R, R); c.drawArc(o, -90, 360*(1-u), False, skia.Paint(AntiAlias=True, Color=col(hot), Style=skia.Paint.kStroke_Style, StrokeWidth=13, StrokeCap=skia.Paint.kRound_Cap)); F.text(c, str(n), 0, 29, 82, 'black', '#ffffff'); c.restore()
def cap(tx, a, b, co=GO, y=TY):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt
        if a <= T < b: line(c, F, tx, 62, co, back((T-a)/.16), y)
    return f
def folk(c, F, sh, lt, dur):
    T = sh.t+lt; o = OUT-sh.t; r = RV-sh.t; w = WR-sh.t
    if T >= RV-.1: F.sprite(c, Sp([(0,'p_sly'),(r+1.95,'p_laugh')], .27, 1.05, .30, enter='up', t=r-.1, talk=[(r+.1, r+1.95)], move=[(o,.27,1.05),(o+.35,.27,1.45)], shadow=False, calm=1.2), T, lt, dur, 3)
    if T >= RV+.35: F.sprite(c, Sp([(0,'g_side'),(w-.1,'g_point'),(w+1.7,'g_smug')], .75, 1.05, .28, enter='up', t=r+.35, talk=[(w, w+1.7)], move=[(o,.75,1.05),(o+.35,.75,1.45)], shadow=False, calm=1.), T, lt, dur, 5)
S = []; A_ = (.5, .5, 1.)
def top(t, **k): S.append(Shot(t, 'table', (A_, A_), sp=[scene(saucer, thief, pile), crumbs, slap], ui=k.pop('ui', [])+[count, timer, head], vig=.30, **k))
top(0); top(CNT-.02, trans='punch'); top(G20)
S.append(Shot(STOP+.48, 'kitchen', ((.5,.33,1.5),(.5,.335,1.58)), sp=[Sp('p_inno', .5, .735, .43, enter='up', t=-.2, shadow=False, calm=2.)], ui=[head], vig=.45))
q = DS-CH; r = RP-CH; s = GN-CH
S.append(Shot(CH, 'kitchen', ((.5,.40,1.24),(.5,.405,1.30)), sp=[Sp([(0,'g_shout'),(r,'g_side'),(s-.05,'g_point')], .715, .795, .335, enter='right', t=0, talk=[(q, q+.7), (s, s+1.2)], shadow=False), Sp([(0,'p_chew'),(s+.1,'p_inno')], .33, .81, .375, shadow=False, calm=3., talk=[(0, q), (r, r+1.)])], ui=[cap('Дед!', DS, RP-.05), cap('Всё на месте!', RP, GN-.04, '#ffffff'), cap('А ну-ка, поверни!', GN, BK)], trans='punch', vig=.45))
top(BK, trans='punch', ui=[folk])
S.sort(key=lambda s: s.t); S[-1].end = DUR
X = [(T0+i, 'tick', .5) for i in range(6)]+[(T0+2.0, 'swish', .2), (T0+3.76, 'tap0', .95), (T0+3.80, 'swish', .4), (STOP, 'ding', .55), (STOP+.48, 'swish', .3), (CNT-.02, 'whoosh_big', .22), (G20+.05, 'win', .32), (ST, 'swish', .35), (CH+.02, 'chew', .5), (BK+.1, 'whoosh_big', .4), (RV-.05, 'sting', .30), (RV-.1, 'pop', .3), (RV+.35, 'pop', .3), (OUT, 'whoosh_big', .3)]
X += [(t, f'k{i+1}', .36 if i < 10 else .48) for i, t in enumerate(ALL)]+[(b-.32, 'swish', .28) for b in B[1:]]+[(G20+.14+i*.13, 'tap0', .5) for i in range(3)]+[(t, 'snap', .6) for t in CR]+[(t+.05, 'chew', .5) for t in CR]; S[0].sfx = sorted(X)
A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920, fps=30)
def SND(n): return next(p for p in (f'{HERE}/../shoko/snd/{n}.mp3', f'{HERE}/../drob/snd/{n}.mp3', f'{ROOT}/assets/sfx/{n}.mp3') if os.path.exists(p))
def do_mix(o):
    film(); m = f'{ROOT}/assets/music/'
    mixer.mix(o, TL, {k: f'{HERE}/vo/{k}.mp3' for k in 'ngp'}, S, DUR, [(m+'quirky.mp3', 0, 0, STOP, .55, .02, .05), (m+'funny.mp3', 0, CNT-.05, ST-.03, .5, .05, .04), (m+'quirky.mp3', 8, DS-.05, DUR, .5, .05, .12)], SND)
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=16)
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] == '--at': film().still(float(v[2]), v[3], w=None)
    elif v[1] == '--sheet':
        f = film(); ts = [float(x) for x in v[3:]] or [i*DUR/31.99 for i in range(32)]; im = Image.new('RGB', (8*270, ((len(ts)+7)//8)*480))
        for i, t in enumerate(ts): im.paste(f.still(t, w=270), (i%8*270, i//8*480))
        im.save(v[2]); print('DUR', DUR, dict(STOP=STOP, CNT=CNT, B=B, G20=G20, ST=ST, CH=CH, RP=RP, GN=GN, BK=BK, RV=RV, QS=QS, WR=WR, OUT=OUT))
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=2, seg=6.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]]); [os.remove(v[2]+e) for e in ('.v.mp4', '.v.mp4.txt', '.m4a')]
