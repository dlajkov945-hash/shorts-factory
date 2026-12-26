"""Shorts «Сколько квадратов в шоколадке?» (загадка со счётом, рисованный). film.py --sheet s.png | --at t f.png | --seg a b file | --all out.mp4 | --mix out.m4a
Голос: готовые записи Denis и Babushka Valya из stories/drob (26.12 ElevenLabs не принял оплату). Всё остальное понятно с экрана.
Счёт честный: группы квадратов перебирает код (SQ), 16+9+4+1 = 30, без угла 26."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer
P_ = 200; X0, Y0 = 540-2*P_, 560; TY = 452            # плитка 800x800, строка текста над ней
SQ = lambda k, gone=False: [(i, j) for j in range(5-k) for i in range(5-k) if not (gone and i+k == 4 and j+k == 4)]
assert sum(len(SQ(k)) for k in (1, 2, 3, 4)) == 30 and sum(len(SQ(k, True)) for k in (1, 2, 3, 4)) == 26
# ---- время
T0, TL_ = .62, 6.0; STOP = T0+TL_                     # таймер 6 секунд
CNT = STOP+1.62; C1 = [CNT+.12+i*.075 for i in range(16)]; W1 = C1[-1]+.75
C2 = W1+.18; W2 = C2+1.05; C3 = [W2+.15+i*.19 for i in range(9)]; W3 = C3[-1]+.42; C4 = [W3+.15+i*.30 for i in range(4)]
ALL = C1+[C2]+C3+C4; G30 = C4[-1]+.42; SNAP = G30+1.32; CH = SNAP+.62; DS = CH+.85; BK = DS+1.22; A2 = BK+.10
ASK = A2+2.35; WR = ASK+1.12; DUR = round((WR+1.95)*24)/24
TL = [('n',7.93,8.42,.04), ('n',9.70,10.14,STOP), ('n',10.41,11.32,STOP+.56), ('g',6.64,7.05,T0+3.30), ('g',3.89,4.68,G30), ('g',1.58,2.30,DS), ('n',20.18,20.60,A2), ('n',7.93,8.42,A2+.47), ('g',8.56,9.48,ASK), ('g',10.36,11.0,WR), ('g',11.15,11.86,WR+.72)]
GO, CY, PK = '#ffd23a', '#59e0ff', '#ff86c8'
def line(c, F, tx, sz, co, u=1., y=TY, a=1.):
    c.save(); c.translate(540, y); c.scale(u, u); F.text(c, tx, 0, 0, sz, 'black', co, a, stroke='#2a120a', sw=sz*.2, shadow=1); c.restore()
def head(c, F, sh, lt, dur):
    T = sh.t+lt
    H = [(-9, STOP, 'Сколько квадратов?', 84, '#ffffff'), (STOP, STOP+.52, 'Стоп!', 84, GO), (STOP+.52, CNT, 'Запомни число', 76, '#ffffff'), (BK, ASK, 'А теперь сколько?', 84, '#ffffff'), (ASK, WR-.05, 'Сколько у тебя?', 80, GO), (WR-.05, 99, 'Пиши: было и стало', 76, '#ffffff')]
    for a, b, tx, sz, co in H:
        if a <= T < b: line(c, F, tx, sz, co, back((T-a)/.2) if a > 0 else 1, TY-52 if a < 0 else TY)
    if T < STOP: line(c, F, 'подсказка: не 16', 56, GO, 1, TY+24)
def count(c, F, sh, lt, dur):
    T = sh.t+lt; n = sum(1 for t in ALL if t <= T)
    if T < CNT or T >= CH: return
    if n: q = clamp((T-ALL[n-1])/.16); line(c, F, str(n), 92, GO if n > 16 else '#ffffff', 1+.22*(1-q), TY-62)
    for a, b, tx, co in ((CNT, W1, 'по одной дольке' if T < C1[-1]+.3 else 'это ещё не всё', '#ffffff'), (W1, W2, 'вся плитка', GO), (W2, W3, 'по четыре дольки', CY), (W3, G30, 'по девять долек', PK), (G30, CH, 'Тридцать!', GO)):
        if a <= T < b: line(c, F, tx, 56, co, back((T-a)/.18), TY+22)
def rr(i, j, k, ins): return skia.Rect.MakeXYWH(X0+i*P_+ins, Y0+j*P_+ins, k*P_-2*ins, k*P_-2*ins)
def box(c, F, i, j, k, co, a, fill, w, ins, u=1.):
    r = rr(i, j, k, ins); c.save(); c.translate(r.centerX(), r.centerY()); c.scale(u, u); c.translate(-r.centerX(), -r.centerY())
    if fill: c.drawRoundRect(r, 22, 22, skia.Paint(AntiAlias=True, Color=col(co, a*fill)))
    S = lambda w, k_, al: skia.Paint(AntiAlias=True, Color=col(k_, al), Style=skia.Paint.kStroke_Style, StrokeWidth=w)
    c.drawRoundRect(r, 22, 22, S(w+9, '#2a120a', a*.8)); c.drawRoundRect(r, 22, 22, S(w, co, a)); c.restore()
def groups(c, F, sh, lt, dur):
    T = sh.t+lt
    if T < CNT or T >= SNAP: return
    if T < W1:
        for (i, j), t in zip(SQ(1), C1):
            if T >= t: box(c, F, i, j, 1, '#ffffff', 1, .10+.35*max(0, 1-(T-t)/.25), 7, 13, 1+.08*max(0, 1-(T-t)/.18))
    elif T < W2:
        if T >= C2: box(c, F, 0, 0, 4, GO, 1, .20+.3*max(0, 1-(T-C2)/.3), 14, 4, 1+.05*max(0, 1-(T-C2)/.2))
    elif T < G30:
        k, ts, co = (2, C3, CY) if T < W3 else (3, C4, PK); q = [n for n, t in enumerate(ts) if t <= T]
        if q: (i, j), t = SQ(k)[q[-1]], ts[q[-1]]; box(c, F, i, j, k, co, 1, .24+.25*max(0, 1-(T-t)/.15), 13, 7, 1+.05*max(0, 1-(T-t)/.14))
    else:
        b = .5+.5*math.sin((T-G30)*14); a = ease((SNAP-.25-T)/.2)
        if a > 0: box(c, F, 0, 0, 4, GO, a, .08*b, 14, 4)
def img(c, F, n, x, y, w, rot=0., ax=.5, ay=.5, a=1., sh=0):
    im = F.A.cut(n); h = w*im.height()/im.width(); c.save(); c.translate(x, y); c.rotate(rot); R = skia.Rect.MakeXYWH(-w*ax, -h*ay, w, h)
    if sh: c.save(); c.translate(sh*.7, sh); c.drawImageRect(im, R, MIP, skia.Paint(AntiAlias=True, Alphaf=.38*a, ColorFilter=skia.ColorFilters.Blend(skia.ColorBLACK, skia.BlendMode.kSrcIn), MaskFilter=None, ImageFilter=skia.ImageFilters.Blur(sh*.5, sh*.5))); c.restore()
    c.drawImageRect(im, R, MIP, skia.Paint(AntiAlias=True, Alphaf=a)); c.restore()
FO = []; n_ = 44                                                       # мятая фольга под плиткой
for q in range(n_):
    f = 2*math.pi*q/n_; e = 1/max(abs(math.cos(f)), abs(math.sin(f))); R = e*(448+34*(rnd(q, 3)-.5)+(16 if q%2 else -8)); FO.append((540+R*math.cos(f), Y0+400+R*math.sin(f)))
def foil(c, F, sh, lt, dur):
    p = skia.Path(); p.addPoly([skia.Point(*q) for q in FO], True); c.save(); c.translate(12, 22); c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#3a1c08', .42), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))); c.restore()
    for q in range(n_):
        a, b = FO[q], FO[(q+1)%n_]; v = .70+.30*rnd(q, 8); h = '#%02x%02x%02x' % (int(236*v), int(226*v), int(214*v)); t = skia.Path(); t.addPoly([skia.Point(540, Y0+400), skia.Point(*a), skia.Point(*b)], True); c.drawPath(t, skia.Paint(AntiAlias=True, Color=col(h))); c.drawPath(t, skia.Paint(AntiAlias=True, Color=col(h), Style=skia.Paint.kStroke_Style, StrokeWidth=2))
    c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#4a3a30'), Style=skia.Paint.kStroke_Style, StrokeWidth=5, StrokeJoin=skia.Paint.kRound_Join))
def bar(c, F, sh, lt, dur):
    T = sh.t+lt; bit = SNAP <= T; k = 1+.02*max(0, 1-abs(T-SNAP)/.12); jig = 4*math.sin(T*70)*max(0, 1-(T-(T0+3.72))/.25) if T > T0+3.72 else 0
    c.save(); c.translate(540+jig, Y0+400); c.scale(k, k); c.translate(-540, -Y0-400); img(c, F, 'bar_bit' if bit else 'bar', 540, Y0+400, 800, sh=12)
    if T > .15 and T < T0+TL_:                                           # блик проходит по плитке
        u = ((T-.3) % 3.)/.8
        if u < 1: c.save(); c.clipRect(skia.Rect.MakeXYWH(X0+8, Y0+8, 784, 784)); c.rotate(18, 540, 960); c.drawRect(skia.Rect.MakeXYWH(lerp(-300, 1250, u), 300, 110, 1400), skia.Paint(AntiAlias=True, Color=col('#fff2d8', .16), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26))); c.restore()
    c.restore()
    if bit:
        for i in range(16):                                              # крошки
            q = min(1, (T-SNAP)/.3); d = eout(q)*(50+190*rnd(i, 1)); f = -.5+2.2*rnd(i, 2); x, y = 790+d*math.cos(f), 1210+d*math.sin(f); r = 4+8*rnd(i, 3)
            c.save(); c.translate(x, y); c.rotate(360*rnd(i, 4)+q*120); c.drawRect(skia.Rect.MakeXYWH(-r, -r*.7, 2*r, 1.4*r), skia.Paint(AntiAlias=True, Color=col('#6b3417'))); c.restore()
def arm(c, F, sh, lt, dur):
    T = sh.t+lt; a, b, d = T0+2.0, T0+3.5, T0+3.76                        # крадётся, шлепок ложкой, удирает
    if a < T < d+.4:
        u = ease((T-a)/(b-a)); y = lerp(2000, 1335, u)+8*math.sin(T*9)*u; z = eout((T-d)/.3) if T > d else 0; img(c, F, 'h_open', 865+20*z, y+760*z, 225, -7+(0 if T < d else 6), .5, .0, sh=14)
    if d-.42 < T < d+.75:
        u = eout((T-d+.42)/.24) if T < d else 1-ease((T-d-.3)/.4); hit = -20*(1-clamp(abs(T-d)/.09)); r = lerp(22, 0, clamp((T-d+.16)/.14)) if T < d+.1 else 9*ease((T-d-.1)/.2)
        c.save(); c.translate(lerp(760, 0, u), 0); c.rotate(r, 1200, 1450); img(c, F, 'spoon', 800, 1478+hit, 170, 79, .5, 1., sh=16); c.restore()
    g = SNAP-.62
    if g < T < SNAP+.62:
        u = ease((T-g)/.52); z = ease((T-SNAP-.06)/.45); y = lerp(2050, 1250, u)+900*z; x = 846+60*z
        if T >= SNAP: img(c, F, 'piece', x-4, y-6, 196, 16*z, sh=16)
        img(c, F, 'h_grab', x+4, y-30, 205, -5+8*z, .55, .0, sh=14)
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
    T = sh.t+lt
    if T >= ASK-.2: F.sprite(c, Sp([(0,'g_wait'),(WR-.05-sh.t,'g_point'),(WR+.7-sh.t,'g_wait')], .27, 1.065, .315, enter='up', t=ASK-.2-sh.t, talk=[(ASK, ASK+.9), (WR, WR+.6), (WR+.72, WR+1.4)], shadow=False, calm=.7), T, lt, dur, 3)
    if T >= ASK+.35: F.sprite(c, Sp('d_grin', .74, 1.065, .315, enter='up', t=ASK+.35-sh.t, shadow=False, calm=1.), T, lt, dur, 5)
S = []
def top(t, cam, **k): S.append(Shot(t, 'table', cam, sp=[foil, bar, groups, arm], ui=[count, timer, head]+k.pop('ui', []), vig=.38, **k))
A_ = (.5, .5, 1.)
top(0, ((.5,.5,1.06),A_)); S[0].cam = (A_, (.5,.5,1.03))
top(CNT-.02, (A_, (.5,.5,1.03)), trans='punch'); top(W1, ((.5,.5,1.),(.5,.5,1.05)), trans='punch'); top(W2, (A_, A_), trans='punch'); top(W3, (A_, A_), trans='punch'); top(G30, (A_, (.5,.5,1.05)), trans='punch')
S.append(Shot(STOP+.52, 'kitchen', ((.5,.33,1.5),(.5,.335,1.6)), sp=[Sp('d_sly', .5, .745, .48, enter='up', t=-.2, shadow=False)], ui=[head], trans='cut', vig=.45))
S.append(Shot(CH, 'kitchen', ((.5,.33,1.5),(.5,.34,1.62)), sp=[Sp([(0,'d_chew'),(DS-CH+.30,'d_angel')], .335, .67, .42, shadow=False, calm=2.2, talk=[(CH, DS+.2)]), Sp('g_shout', .685, .67, .345, flip=True, enter='right', t=DS-CH-.12, shadow=False, talk=[(DS, DS+.72)])], ui=[cap('Дай сюда!', DS, BK, GO, TY/1920)], trans='punch', vig=.45))
top(BK, (A_, A_), trans='punch'); S[-1].ui.insert(0, folk)
S.sort(key=lambda s: s.t); S[-1].end = DUR
def sfx():
    X = [(T0+i, 'tick', .5) for i in range(6)]+[(T0+2.0, 'swish', .2), (T0+3.76, 'tap0', .95), (T0+3.80, 'swish', .4), (STOP, 'ding', .55), (STOP+.5, 'swish', .3), (CNT-.02, 'whoosh_big', .25), (W1, 'whoosh_big', .3), (W2, 'swish', .3), (W3, 'swish', .3), (G30, 'win', .35), (SNAP-.5, 'swish', .3), (SNAP, 'snap', 1.), (CH+.1, 'chew', .55), (CH+.42, 'chew', .5), (DS-.1, 'sting', .22), (BK, 'whoosh_big', .3), (ASK-.2, 'boing', .25), (ASK+.35, 'pop', .4), (WR, 'pop', .35)]+[(t, f'k{i+1}', .30 if i < 16 else .5) for i, t in enumerate(ALL)]
    X += [(A2+1.05+i*.5, 'tick', .45) for i in range(2)]; S[0].sfx = sorted(X)
sfx()
A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920, fps=30)
def SND(n): return next(p for p in (f'{HERE}/snd/{n}.mp3', f'{HERE}/../drob/snd/{n}.mp3', f'{ROOT}/assets/sfx/{n}.mp3') if os.path.exists(p))
def do_mix(o):
    film(); m = f'{ROOT}/assets/music/'
    mixer.mix(o, TL, {k: f'{HERE}/vo/{k}.mp3' for k in 'ng'}, S, DUR, [(m+'quirky.mp3', 0, 0, STOP, .55, .02, .05), (m+'funny.mp3', 0, CNT-.05, SNAP-.03, .5, .05, .04), (m+'quirky.mp3', 8, DS-.05, DUR, .5, .05, .12)], SND, gain={'g': 1.05})
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=16)
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] == '--at': film().still(float(v[2]), v[3], w=None)
    elif v[1] == '--sheet':
        f = film(); ts = [float(x) for x in v[3:]] or [x for s in S for x in (s.t+.12, s.t+(s.end-s.t)*.5, s.end-.08)]; im = Image.new('RGB', (8*270, ((len(ts)+7)//8)*480))
        for i, t in enumerate(ts): im.paste(f.still(t, w=270), (i%8*270, i//8*480))
        im.save(v[2]); print('DUR', DUR, dict(STOP=STOP, CNT=CNT, W1=W1, W2=W2, W3=W3, G30=G30, SNAP=SNAP, CH=CH, DS=DS, BK=BK, ASK=ASK, WR=WR))
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=2, seg=6.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]]); [os.remove(v[2]+e) for e in ('.v.mp4', '.v.mp4.txt', '.m4a')]
