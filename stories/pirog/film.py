"""Shorts «Сколько треугольников в пироге?» (загадка со счётом, продолжение stories/shoko). film.py --sheet s.png | --at t f.png | --seg a b file | --all out.mp4 | --mix out.m4a
Счёт честный: TRI проверяется перебором троек прямых: 8+4+4 = 16, без любого куска 12."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer
from itertools import combinations
X0, Y0, U = 140, 560, 400; TY = 452                    # пирог 800x800, строка текста над ним
C_ = (1, 1); PT = [(0,0),(1,0),(2,0),(2,1),(2,2),(1,2),(0,2),(0,1)]; GONE = 4   # кусок i = центр, PT[i], PT[i+1]
T1 = [([C_, PT[i], PT[(i+1)%8]], {i}) for i in range(8)]
T2 = [([C_, PT[i-1], PT[(i+1)%8]], {i-1, i}) for i in (1, 3, 5, 7)]
T4 = [([PT[a], PT[(a+2)%8], PT[(a+4)%8]], {(a+k)%8 for k in range(4)}) for a in (0, 2, 4, 6)]
def brute():
    L = [(1,0,0),(1,0,2),(0,1,0),(0,1,2),(1,0,1),(0,1,1),(1,-1,0),(1,1,2)]; R = set()
    def X(p, q):
        d = p[0]*q[1]-q[0]*p[1]; return None if d == 0 else ((p[2]*q[1]-q[2]*p[1])/d, (p[0]*q[2]-q[0]*p[2])/d)
    for a in combinations(L, 3):
        P = [X(a[0], a[1]), X(a[1], a[2]), X(a[0], a[2])]
        if None not in P and len(set(P)) == 3 and all(0 <= v <= 2 for p in P for v in p): R.add(frozenset(P))
    return R
assert {frozenset(map(tuple, t[0])) for t in T1+T2+T4} == brute() and len(brute()) == 16 and all(sum(g not in t[1] for t in T1+T2+T4) == 12 for g in range(8))
# ---- время
T0, TL_ = .95, 6.0; STOP = T0+TL_                     # таймер 6 секунд
CNT = STOP+1.55; C1 = [CNT+.12+i*.115 for i in range(8)]; W1 = C1[-1]+1.62
C2 = [W1+.18+i*.34 for i in range(4)]; W2 = C2[-1]+.50; C4 = [W2+.18+i*.38 for i in range(4)]
ALL = C1+C2+C4; G16 = C4[-1]+.42; SNAP = G16+1.42; CH = SNAP+.60; DS = CH+.50; RP = DS+1.10; BK = RP+2.38; A2 = BK+.08
ASK = A2+2.10; WR = ASK+.30; DUR = round((WR+2.75)*30)/30
TL = [('n',.05,1.36,.03), ('n',3.0,3.42,STOP), ('n',3.72,4.64,STOP+.50), ('d',.10,.86,T0+3.42), ('g',.05,.60,T0+3.86), ('n',5.86,7.28,C1[-1]+.16), ('g',2.10,3.40,G16), ('d',2.46,3.60,DS), ('g',4.48,6.84,RP), ('n',8.48,9.42,A2), ('g',8.40,11.02,WR)]
GO, CY, PK = '#ffd23a', '#7ff0ff', '#ff9ad2'
def line(c, F, tx, sz, co, u=1., y=TY, a=1.):
    c.save(); c.translate(540, y); c.scale(u, u); F.text(c, tx, 0, 0, sz, 'black', co, a, stroke='#2a120a', sw=sz*.2, shadow=1); c.restore()
def head(c, F, sh, lt, dur):
    T = sh.t+lt
    H = [(-9, STOP, 'Сколько треугольников?', 68, '#ffffff'), (STOP, STOP+.50, 'Стоп!', 84, GO), (STOP+.50, CNT, 'Запомни число', 76, '#ffffff'), (BK, WR-.05, 'А теперь сколько?', 84, '#ffffff'), (WR-.05, 99, 'Пиши: было и стало', 76, GO)]
    for a, b, tx, sz, co in H:
        if a <= T < b: line(c, F, tx, sz, co, back((T-a)/.2) if a > 0 else 1, TY-52 if a < 0 else TY)
    if T < STOP: line(c, F, 'подсказка: не 8', 56, GO, 1, TY+24)
def count(c, F, sh, lt, dur):
    T = sh.t+lt; n = sum(1 for t in ALL if t <= T)
    if T < CNT or T >= CH: return
    if n: q = clamp((T-ALL[n-1])/.16); line(c, F, str(n), 92, GO if n > 8 else '#ffffff', 1+.22*(1-q), TY-62)
    for a, b, tx, co in ((CNT, W1, 'по одному куску' if T < C1[-1]+.2 else 'это ещё не всё', '#ffffff'), (W1, W2, 'по два куска', CY), (W2, G16, 'по четыре куска', PK), (G16, CH, 'Шестнадцать!', GO)):
        if a <= T < b: line(c, F, tx, 56, co, back((T-a)/.18), TY+22)
def px(p): return skia.Point(X0+p[0]*U, Y0+p[1]*U)
def poly(P, ins=0.):
    q = [(X0+x*U, Y0+y*U) for x, y in P]
    if ins:                                                              # отступ внутрь: сжать к центру вписанной окружности
        d = [math.dist(q[1], q[2]), math.dist(q[0], q[2]), math.dist(q[0], q[1])]; s_ = sum(d); ix = sum(a*p[0] for a, p in zip(d, q))/s_; iy = sum(a*p[1] for a, p in zip(d, q))/s_
        ar = abs((q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[2][0]-q[0][0])*(q[1][1]-q[0][1]))/2; k = 1-ins/(2*ar/s_); q = [(ix+(x-ix)*k, iy+(y-iy)*k) for x, y in q]
    p = skia.Path(); p.addPoly([skia.Point(*v) for v in q], True); return p
def tri(c, P, co, a, fill, w, ins, u=1.):
    p = poly(P, ins); b = p.getBounds(); c.save(); c.translate(b.centerX(), b.centerY()); c.scale(u, u); c.translate(-b.centerX(), -b.centerY())
    if fill: c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#ffffff' if co == CY else co, a*fill)))
    S = lambda w, k_, al: skia.Paint(AntiAlias=True, Color=col(k_, al), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeJoin=skia.Paint.kRound_Join)
    c.drawPath(p, S(w+10, '#2a120a', a*.85)); c.drawPath(p, S(w, co, a)); c.restore()
def groups(c, F, sh, lt, dur):
    T = sh.t+lt
    if T < CNT or T >= SNAP: return
    if T < W1:
        for (P, _), t in zip(T1, C1):
            if T >= t: tri(c, P, '#ffffff', 1, .12+.40*max(0, 1-(T-t)/.25), 8, 20, 1+.07*max(0, 1-(T-t)/.18))
    elif T < G16:
        G, ts, co = (T2, C2, CY) if T < W2 else (T4, C4, PK); q = [n for n, t in enumerate(ts) if t <= T]
        if q: P, t = G[q[-1]][0], ts[q[-1]]; tri(c, P, co, 1, .34+.25*max(0, 1-(T-t)/.15), 14, 12, 1+.05*max(0, 1-(T-t)/.14))
    else:
        a = ease((SNAP-.25-T)/.2); n = int((T-G16)/.13)                  # все шестнадцать пробегают ещё раз
        A_L = T1+T2+T4; b = n < 16
        if b: tri(c, A_L[n % 16][0], GO, 1, .30, 13, 12)
def img(c, F, n, x, y, w, rot=0., ax=.5, ay=.5, a=1., sh=0):
    im = F.A.cut(n); h = w*im.height()/im.width(); c.save(); c.translate(x, y); c.rotate(rot); R = skia.Rect.MakeXYWH(-w*ax, -h*ay, w, h)
    if sh: c.save(); c.translate(sh*.7, sh); c.drawImageRect(im, R, MIP, skia.Paint(AntiAlias=True, Alphaf=.38*a, ColorFilter=skia.ColorFilters.Blend(skia.ColorBLACK, skia.BlendMode.kSrcIn), MaskFilter=None, ImageFilter=skia.ImageFilters.Blur(sh*.5, sh*.5))); c.restore()
    c.drawImageRect(im, R, MIP, skia.Paint(AntiAlias=True, Alphaf=a)); c.restore()
FO = []; n_ = 60                                                       # пергамент под пирогом, ровный цвет: лишних треугольников быть не должно
for q in range(n_):
    f = 2*math.pi*q/n_; e = 1/max(abs(math.cos(f)), abs(math.sin(f))); R = min(e, 1.36)*(446+16*(rnd(q, 3)-.5)); FO.append((540+R*math.cos(f), Y0+400+R*math.sin(f)))
def paper(c, F, sh, lt, dur):
    p = skia.Path(); p.addPoly([skia.Point(*q) for q in FO], True); c.save(); c.translate(12, 22); c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#04141c', .5), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))); c.restore()
    c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#f3e6cb'))); c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#4a3a30'), Style=skia.Paint.kStroke_Style, StrokeWidth=5, StrokeJoin=skia.Paint.kRound_Join))
def piece(c, F, i):
    im = F.A.cut('pie'); c.save(); c.clipPath(poly(T1[i][0]), skia.ClipOp.kIntersect, True); c.saveLayer(); c.drawImageRect(im, skia.Rect.MakeXYWH(X0, Y0, 2*U, 2*U), MIP)
    for co, w in (('#ffd37a', 27), ('#4a1a06', 21), ('#a83c0c', 9)):     # разрез: корка, начинка, блик
        for q in (i, (i+1)%8): c.drawLine(px(C_), px(PT[q]), skia.Paint(AntiAlias=True, Color=col(co), StrokeWidth=w, BlendMode=skia.BlendMode.kSrcATop))
    c.restore(); c.restore(); p = poly(T1[i][0]); return p
def loose(c, F, dx, dy, rot, a=1.):                                      # кусок в руке
    b = poly(T1[GONE][0]).getBounds(); c.save(); c.translate(dx, dy); c.rotate(rot, b.centerX(), b.centerY())
    c.save(); c.translate(12, 20); c.drawPath(poly(T1[GONE][0]), skia.Paint(AntiAlias=True, Color=col('#1a0a02', .35), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))); c.restore(); piece(c, F, GONE)
    c.drawPath(poly(T1[GONE][0]), skia.Paint(AntiAlias=True, Color=col('#4a1c08'), Style=skia.Paint.kStroke_Style, StrokeWidth=6, StrokeJoin=skia.Paint.kRound_Join)); c.restore()
def pie(c, F, sh, lt, dur):
    T = sh.t+lt; bit = SNAP <= T; k = 1+.02*max(0, 1-abs(T-SNAP)/.12); jig = 4*math.sin(T*70)*max(0, 1-(T-(T0+3.72))/.25) if T > T0+3.72 else 0
    c.save(); c.translate(540+jig, Y0+400); c.scale(k, k); c.translate(-540, -Y0-400); live = [i for i in range(8) if not (bit and i == GONE)]
    c.save(); c.translate(8, 14)
    for i in live: c.drawPath(poly(T1[i][0]), skia.Paint(AntiAlias=True, Color=col('#5a3210', .45), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))
    c.restore()
    for i in live: piece(c, F, i)
    if bit:
        for q in (GONE, GONE+1): c.drawLine(px(C_), px(PT[q]), skia.Paint(AntiAlias=True, Color=col('#4a1c08'), StrokeWidth=7, StrokeCap=skia.Paint.kRound_Cap))
    if T > .15 and T < STOP:                                             # блик проходит по корке
        u = ((T-.3) % 3.)/.8
        if u < 1: c.save(); c.clipRect(skia.Rect.MakeXYWH(X0+8, Y0+8, 784, 784)); c.rotate(18, 540, 960); c.drawRect(skia.Rect.MakeXYWH(lerp(-300, 1250, u), 300, 110, 1400), skia.Paint(AntiAlias=True, Color=col('#fff2d8', .20), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26))); c.restore()
    c.restore()
    if bit:
        for i in range(18):                                              # крошки
            q = min(1, (T-SNAP)/.3); x = lerp(673, 580+240*rnd(i, 1), eout(q)); y = lerp(1227, 1180+230*rnd(i, 2), eout(q)); r = 4+7*rnd(i, 3)
            c.save(); c.translate(x, y); c.rotate(360*rnd(i, 4)+q*120); c.drawOval(skia.Rect.MakeXYWH(-r, -r*.7, 2*r, 1.4*r), skia.Paint(AntiAlias=True, Color=col('#c9741c' if i % 3 else '#7a3a10'))); c.restore()
def arm(c, F, sh, lt, dur):
    T = sh.t+lt; a, b, d = T0+2.0, T0+3.5, T0+3.76                        # крадётся, шлепок ложкой, удирает
    if a < T < d+.4:
        u = ease((T-a)/(b-a)); y = lerp(2000, 1335, u)+8*math.sin(T*9)*u; z = eout((T-d)/.3) if T > d else 0; img(c, F, 'h_open', 800+20*z, y+760*z, 330, -7+(0 if T < d else 6), .5, .0, sh=14)
    if d-.42 < T < d+.75:
        u = eout((T-d+.42)/.24) if T < d else 1-ease((T-d-.3)/.4); hit = -20*(1-clamp(abs(T-d)/.09)); r = lerp(22, 0, clamp((T-d+.16)/.14)) if T < d+.1 else 9*ease((T-d-.1)/.2)
        c.save(); c.translate(lerp(760, 0, u), 0); c.rotate(r, 1200, 1450); img(c, F, 'spoon', 735, 1478+hit, 170, 79, .5, 1., sh=16); c.restore()
    g = SNAP-.62
    if g < T < SNAP+.62:
        u = ease((T-g)/.52); z = ease((T-SNAP-.06)/.45); y = lerp(2050, 1262, u)+950*z; x = 700+70*z
        if T >= SNAP: loose(c, F, 70*z, 950*z-6, 14*z)
        img(c, F, 'h_grab', x, y, 270, -4+8*z, .5, .0, sh=14)
def timer(c, F, sh, lt, dur):
    T = sh.t+lt; x, y, R = 540, 1505, 74
    if T >= STOP+.05: return
    u = clamp((T-T0)/TL_); n = max(1, math.ceil(TL_-(T-T0)-1e-6)) if T >= T0 else int(TL_); q = ((T-T0) % 1.) if T >= T0 else 1; k = 1+.10*max(0, 1-q/.2); hot = GO if n > 2 else '#ff5a4a'
    c.save(); c.translate(x, y); c.scale(k, k); c.drawCircle(0, 0, R+10, skia.Paint(AntiAlias=True, Color=col('#2a120a', .92))); o = skia.Rect.MakeLTRB(-R, -R, R, R); c.drawArc(o, -90, 360*(1-u), False, skia.Paint(AntiAlias=True, Color=col(hot), Style=skia.Paint.kStroke_Style, StrokeWidth=13, StrokeCap=skia.Paint.kRound_Cap)); F.text(c, str(n), 0, 29, 82, 'black', '#ffffff'); c.restore()
def cap(tx, a, b, co=GO, y=.765):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt
        if a <= T < b: line(c, F, tx, 58, co, back((T-a)/.16), F.H*y)
    return f
def folk(c, F, sh, lt, dur):
    T = sh.t+lt; q = WR-sh.t
    if T >= ASK-.25: F.sprite(c, Sp([(0,'b_yum'),(q-.05,'b_sly'),(q+1.36,'b_yum')], .28, 1.06, .315, enter='up', t=ASK-.25-sh.t, talk=[(q, q+1.3), (q+1.4, q+2.6)], shadow=False, calm=1.2), T, lt, dur, 3)
    if T >= ASK+.25: F.sprite(c, Sp([(0,'d_count'),(q+1.5,'d_laugh')], .75, 1.06, .30, enter='up', t=ASK+.25-sh.t, shadow=False, calm=1.), T, lt, dur, 5)
S = []
def top(t, cam, **k): S.append(Shot(t, 'table', cam, sp=[paper, pie, groups, arm], ui=[count, timer, head]+k.pop('ui', []), vig=.30, **k))
A_ = (.5, .5, 1.)
top(0, (A_, (.5,.5,1.03)))
top(CNT-.02, (A_, (.5,.5,1.03)), trans='punch'); top(W1, (A_, (.5,.5,1.02)), trans='punch'); top(W2, (A_, A_), trans='punch'); top(G16, (A_, (.5,.5,1.04)), trans='punch')
S.append(Shot(STOP+.50, 'kitchen', ((.5,.33,1.5),(.5,.335,1.6)), sp=[Sp('d_count', .5, .745, .46, enter='up', t=-.2, shadow=False)], ui=[head], trans='cut', vig=.45))
q = DS-CH; r = RP-CH
S.append(Shot(CH, 'kitchen', ((.5,.33,1.5),(.5,.335,1.56)), sp=[Sp([(0,'b_chew'),(r,'b_inno'),(r+.95,'b_sly')], .645, .69, .40, shadow=False, calm=2., talk=[(0, q), (r, r+.65), (r+.95, r+2.3)]), Sp([(0,'d_shock'),(r-.05,'d_strict')], .315, .69, .335, enter='left', t=q-.12, shadow=False, talk=[(q, q+1.)])], ui=[cap('Бабушка!', DS, RP-.05, GO, TY/1920), cap('Я только попробовала', RP+.95, BK, '#ffffff', TY/1920)], trans='punch', vig=.45))
top(BK, (A_, A_), trans='punch'); S[-1].ui.insert(0, folk)
S.sort(key=lambda s: s.t); S[-1].end = DUR
def sfx():
    X = [(T0+i, 'tick', .5) for i in range(6)]+[(T0+2.0, 'swish', .2), (T0+3.76, 'tap0', .95), (T0+3.80, 'swish', .4), (STOP, 'ding', .55), (STOP+.5, 'swish', .3), (CNT-.02, 'whoosh_big', .25), (W1, 'whoosh_big', .3), (W2, 'swish', .3), (G16, 'win', .35), (SNAP-.5, 'swish', .3), (SNAP, 'snap', .8), (CH+.05, 'chew', .55), (CH+.32, 'chew', .5), (DS-.1, 'sting', .22), (BK, 'whoosh_big', .3), (ASK-.25, 'boing', .25), (ASK+.25, 'pop', .4), (WR+2.62, 'chew', .3)]+[(t, f'k{i+1}', .34 if i < 8 else .5) for i, t in enumerate(ALL)]
    X += [(A2+1.05+i*.5, 'tick', .45) for i in range(2)]; S[0].sfx = sorted(X)
sfx()
A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920, fps=30)
def SND(n): return next(p for p in (f'{HERE}/../shoko/snd/{n}.mp3', f'{HERE}/../drob/snd/{n}.mp3', f'{ROOT}/assets/sfx/{n}.mp3') if os.path.exists(p))
def do_mix(o):
    film(); m = f'{ROOT}/assets/music/'
    mixer.mix(o, TL, {k: f'{HERE}/vo/{k}.mp3' for k in 'ngd'}, S, DUR, [(m+'quirky.mp3', 0, 0, STOP, .55, .02, .05), (m+'funny.mp3', 0, CNT-.05, SNAP-.03, .5, .05, .04), (m+'quirky.mp3', 8, DS-.05, DUR, .5, .05, .12)], SND, gain={'g': 1.05, 'd': .95})
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=16)
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] == '--at': film().still(float(v[2]), v[3], w=None)
    elif v[1] == '--sheet':
        f = film(); ts = [float(x) for x in v[3:]] or [x for s in S for x in (s.t+.12, s.t+(s.end-s.t)*.5, s.end-.08)]; im = Image.new('RGB', (8*270, ((len(ts)+7)//8)*480))
        for i, t in enumerate(ts): im.paste(f.still(t, w=270), (i%8*270, i//8*480))
        im.save(v[2]); print('DUR', DUR, dict(STOP=STOP, CNT=CNT, W1=W1, W2=W2, G16=G16, SNAP=SNAP, CH=CH, DS=DS, RP=RP, BK=BK, ASK=ASK, WR=WR))
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=2, seg=6.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]]); [os.remove(v[2]+e) for e in ('.v.mp4', '.v.mp4.txt', '.m4a')]
