"""Shorts «Куда крутится ёлка?» (загадка-иллюзия, рисованный). film.py --sheet s.png | --at t f.png | --seg a b file | --all out.mp4 | --mix out.m4a
Ёлка двусмысленная ЧЕСТНО: в обычном режиме кадр зависит только от x = r*cos(угол), глубина (sin) в рисовании не участвует.
Поэтому линии одной толщины и яркости, цвета складываются (порядок не важен), камера ровно сбоку. Глубина нужна только в подсказке hl."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer
# ---- голос: (трек, с, по, пауза после, [(подпись, время в треке)])
CL = [('n',.05,3.30,.10,[]), ('n',4.12,5.12,.22,[('Запомни ответ',4.16)]), ('n',6.38,9.20,.62,[('А теперь смотри',6.4),('на нижнюю ветку',7.44),('и моргни',8.5)]), ('n',10.22,10.86,.62,[('Ещё раз',10.24)]),
      ('n',11.66,14.36,.16,[('Поехала обратно?',11.68),('А я её не трогал',13.04)]), ('n',14.70,16.42,.10,[('Не вышло?',14.72),('Помогу',15.68)]), ('n',16.78,18.12,.55,[('Вот так влево',16.8)]), ('n',18.46,20.0,.55,[('А вот так вправо',18.48)]),
      ('n',20.38,21.68,.10,[('Линии те же самые',20.4)]), ('n',24.06,26.12,.12,[('Остальное придумал',24.08),('твой мозг',25.16)]),
      ('g',.14,1.68,.04,[('Влево она крутится!',.16)]), ('h',1.50,2.62,.12,[('Вправо же!',1.52)]), ('n',28.86,30.06,.42,[('Напиши первый ответ',28.88)])]
TL, CAPS, ST = [], [], []; q_ = .0
for s_, i_, o_, g_, cp in CL:
    TL.append((s_, i_, o_, q_)); ST.append(q_); CAPS += [(q_+t-i_, x, s_, q_+o_-i_+.14) for x, t in cp]; q_ += o_-i_+g_
DUR = round(q_*24)/24
CAPS = [(t, x, s, min(e, CAPS[j+1][0]) if j+1 < len(CAPS) else e) for j, (t, x, s, e) in enumerate(CAPS)]
E = lambda k: ST[k]+CL[k][2]-CL[k][1]
TURNS = 5; W0 = 2*math.pi*TURNS/DUR        # целое число оборотов: конец стыкуется с началом
B1, B2 = E(2)+.24, E(3)+.24; BL = [B1, B2] # моргания
HL = [(ST[6]-.02, ST[7]-.06, 1), (ST[7]-.06, ST[8]-.04, -1)]
# ---- ёлка: всё в цилиндрических координатах (радиус, высота, угол)
CX, STAR, FL = 540, 372, 1432
TIER = [(575,125,5),(760,190,6),(945,250,7),(1130,305,8),(1312,352,9)]
GR, GD, WH_ = '#12b85e', '#e09a2c', '#ffe9b0'; BC = ['#ff4b5c', '#ffd23a', '#4db8ff', '#ff7ad9']
LN = []; DOT = []; HERO = None; n_ = 0
for i, (y, r, n) in enumerate(TIER):
    tips = []
    for k in range(n):
        f = 2*math.pi*(k+.30*(rnd(n_, 5)-.5))/n+i*.7; y0 = y-158; big = i == 4 and k == 0
        rr = r*(1.09 if big else .93+.12*rnd(n_, 7)); yt = y+(8 if big else 16*(rnd(n_, 9)-.5)); tips.append((rr, yt, f)); P = []
        for j in range(13):
            u = j/12; P.append((rr*u, lerp(y0, yt, u)+30*math.sin(math.pi*u)-10*u**6, f))
        LN.append((P, WH_ if big else GR, big))
        for u in ((.50, .76) if i else (.62,)):                      # хвоя: пары веточек в обе стороны
            a = P[int(u*12)]; L = 20+rr*.10
            for sg in (-1, 1):
                x3, y3 = (a[0]+L*.75), sg*L*.75; LN.append(([a, (math.hypot(x3, y3), a[1]+9, f+math.atan2(y3, x3))], WH_ if big else GR, big))
        DOT.append((rr, yt+13, f, '#ff4b5c' if big else BC[(k+i) % 4], 25 if big else 13)); n_ += 1
    for a, b in zip(tips, tips[1:]+tips[:1]):                          # гирлянда провисает между концами веток
        x0, z0, x1, z1 = a[0]*math.cos(a[2]), a[0]*math.sin(a[2]), b[0]*math.cos(b[2]), b[0]*math.sin(b[2]); P = []
        for j in range(9):
            u = j/8; x, z = lerp(x0, x1, u), lerp(z0, z1, u); P.append((math.hypot(x, z), lerp(a[1], b[1], u)+(26+6*i)*4*u*(1-u), math.atan2(z, x)))
        LN.append((P, GD, False))
for j in range(10):                                                    # звезда плоская, крутится вместе с ёлкой
    a = [(-90+36*q)*math.pi/180 for q in (j, j+1)]; R_ = [58 if q % 2 == 0 else 25 for q in (j, j+1)]
    LN.append(([(abs(R*math.cos(g)), STAR+R*math.sin(g), 0 if math.cos(g) > 0 else math.pi) for g, R in zip(a, R_)], '#ffe27a', False))
def tree_(c, F, T, hl=0., big=1., x=CX):
    """hl: 0 обычная; +1 ближняя сторона едет влево; -1 вправо (подсказка светом)"""
    a = W0*T; B = {}
    def br(f, r=1.):
        if not hl: return 1.
        d = math.sin(f+a)*(1 if hl > 0 else -1); return round(lerp(1., max(.06, clamp(.5+.8*d)**1.6), abs(hl))*12)/12
    for P, co, big_ in LN:
        for p, q in zip(P, P[1:]) if hl else [(None, None)]:
            seg = P if not hl else [p, q]; k = (co, 1. if not hl else br((p[2] if p[0] > q[0] else q[2])), 8.5 if big_ else 5.)
            pa = B.setdefault(k, skia.Path()); pa.moveTo(x+seg[0][0]*math.cos(seg[0][2]+a), seg[0][1]); [pa.lineTo(x+s[0]*math.cos(s[2]+a), s[1]) for s in seg[1:]]
    def lines(ex, al):
        for (co, v, w), pa in B.items():
            c.drawPath(pa, skia.Paint(AntiAlias=True, Color=col(co, al*max(v, .05)), Style=skia.Paint.kStroke_Style, StrokeWidth=w+ex, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, BlendMode=skia.BlendMode.kPlus))
    trunk = skia.Paint(AntiAlias=True, Color=col('#c98a52', .8), StrokeWidth=9, StrokeCap=skia.Paint.kRound_Cap, BlendMode=skia.BlendMode.kPlus)
    c.saveLayer(None, skia.Paint(BlendMode=skia.BlendMode.kPlus, ImageFilter=skia.ImageFilters.Blur(13, 13))); lines(9, .5); c.restore()
    c.drawLine(x, STAR+30, x, FL-26, trunk); lines(0, .86)
    for r, y, f, co, R in DOT:
        X, v = x+r*math.cos(f+a), br(f); F.glow(c, X, y, R*3.2, co, .42*v)
        c.drawCircle(X, y, R*(1 if not hl else .6+.6*v), skia.Paint(AntiAlias=True, Color=col(co, max(v, .08)), BlendMode=skia.BlendMode.kPlus)); c.drawCircle(X, y, R*.36, skia.Paint(AntiAlias=True, Color=col('#ffffff', .5*v), BlendMode=skia.BlendMode.kPlus))
def hlv(T):
    for t0, t1, s in HL:
        if t0 <= T < t1: return s*ease((T-t0)/.22)*(1 if s > 0 or T < t1-.25 else ease((t1-T)/.25))
    return 0.
def stand(c, F, sh, lt, dur):
    F.glow(c, CX, 930, 900, '#ff9a4a', .20); F.glow(c, CX, 1010, 560, '#3ad88a', .13)
    c.save(); c.translate(CX, FL+50); c.scale(1, .20); F.glow(c, 0, 0, 620, '#ffb055', .55); c.restore()
    c.drawPath(skia.Path().moveTo(CX-74, FL-34).lineTo(CX+74, FL-34).lineTo(CX+56, FL+44).lineTo(CX-56, FL+44).close(), skia.Paint(AntiAlias=True, Color=col('#7a2430'))); c.drawRoundRect(skia.Rect.MakeXYWH(CX-84, FL-52, 168, 28), 8, 8, skia.Paint(AntiAlias=True, Color=col('#a5323f')))
def main(c, F, sh, lt, dur): tree_(c, F, sh.t+lt, hlv(sh.t+lt))
def lids(c, F, sh, lt, dur):
    t = sh.t+lt; u = max([0]+[1-(abs(t-b)-.05)/.12 for b in BL if abs(t-b) < .17])
    if u <= 0: return
    u = ease(min(1, u)); W, H = F.W, F.H; P = skia.Paint(AntiAlias=True, Color=col('#04050a'))
    for sg in (0, 1):
        e, m = lerp(-.12, .56, u)*H, lerp(-.30, .52, u)*H; y = (lambda v: v) if not sg else (lambda v: H-v); p = skia.Path()
        p.moveTo(-10, y(-20)); p.lineTo(-10, y(e)); p.quadTo(W/2, y(2*m-e if u < .99 else e), W+10, y(e)); p.lineTo(W+10, y(-20)); p.close(); c.drawPath(p, P)
def caps(c, F, sh, lt, dur):
    t = sh.t+lt
    for t0, tx, s, e in CAPS:
        if t0 <= t < e:
            u = back((t-t0)/.16); c.save(); c.translate(F.W/2, (F.H*.795 if t < ST[10]-.13 else 290)); c.scale(.85+.15*u, .85+.15*u); F.text(c, tx, 0, 0, 58, 'black', {'g': '#ffd23a', 'h': '#8fe3a6'}.get(s, '#ffffff'), stroke='#0a0c18', sw=12, shadow=1); c.restore()
def head(t0, t1, pop=True):
    """Вопрос сверху: влево или вправо"""
    def f(c, F, sh, lt, dur):
        T = sh.t+lt
        if not t0 <= T < t1: return
        u = back((T-t0)/.22) if pop else 1; y = 200; c.save(); c.translate(540, y); c.scale(u, u); F.text(c, 'Влево или вправо?', 0, 0, 80, 'black', '#ffffff', stroke='#0a0c18', sw=16, shadow=1); c.restore()
    return f
def arrow(c, F, sh, lt, dur):
    T = sh.t+lt
    for t0, t1, s in HL:
        if not t0 <= T < t1: continue
        u = ease((T-t0)/.4); a = min(1, (T-t0)/.15, (t1-T)/.12); c.save(); c.translate(540, 1385); c.scale(-s, 1); R = skia.Rect.MakeLTRB(-335, -52, 335, 68)
        p = skia.Path(); p.addArc(R, 158, -136*u); P = lambda w, k: skia.Paint(AntiAlias=True, Color=col(k, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
        g = math.radians(158-136*u); X, Y = 335*math.cos(g), 8+60*math.sin(g); d = math.atan2(-60*math.cos(g), 335*math.sin(g))
        for da in (2.5, -2.5): p.moveTo(X, Y); p.lineTo(X+62*math.cos(d+da), Y+62*math.sin(d+da))
        c.drawPath(p, P(34, '#0a0c18')); c.drawPath(p, P(17, '#ffd23a')); c.restore()
        F.text(c, 'влево' if s > 0 else 'вправо', 540, 215, 88, 'black', '#ffd23a', a, stroke='#0a0c18', sw=17, shadow=1)
def bubble(x, y, r, s, t0, flip):
    """Мысль героя: та же ёлка, но с одной стороной в свете"""
    def f(c, F, sh, lt, dur):
        T = sh.t+lt; u = back((T-t0)/.28)
        if T < t0: return
        c.save(); c.translate(x, y); c.scale(u, u)
        for dx, dy, q in ((.55, 1.22, .13), (.72, 1.52, .075)): c.drawCircle(dx*r*flip, dy*r, q*r, skia.Paint(AntiAlias=True, Color=col('#eaf0ff')))
        c.drawCircle(0, 0, r+9, skia.Paint(AntiAlias=True, Color=col('#eaf0ff'))); c.drawCircle(0, 0, r, skia.Paint(AntiAlias=True, Color=col('#0b1026')))
        c.clipPath(skia.Path().addCircle(0, 0, r), True); k = r*1.55/1000; c.scale(k, k); c.translate(-CX, -850); tree_(c, F, T, s); c.restore()
    return f
def cat(n, **k): return Sp(n, k.pop('x', .125), .782, k.pop('h', .085), tint='#b9a6c4', shadow=True, calm=.5, **k)
S = []
def add(t, cam, sp=(), ui=(), **k): k.setdefault('vig', .4); S.append(Shot(t, 'room', cam, sp=[stand, main]+list(sp), ui=list(ui)+[caps, lids], gain=2.1, grade='#ffe6dc', **k))
FAR = (.5, .5, 1.)
add(0, (FAR, (.5,.49,1.06)), [cat('cat_eye')], [head(0, ST[1]+.9, False)])
add(ST[2]-.05, ((.5,.52,1.06),(.5,.70,1.5)), [cat('cat_eye')])
add(ST[4]-.05, ((.5,.52,1.10),FAR), [cat('cat_shock', h=.115)], trans='punch')
add(ST[5]-.05, ((.5,.5,1.),(.5,.505,1.05)), [cat([(0,'cat_shock'),(.55,'cat_paw')], h=.115)])
add(HL[0][0], ((.5,.505,1.05),(.5,.5,1.)), [cat('cat_paw', h=.115, flip=True)], [arrow], trans='punch')
add(HL[1][0], ((.5,.5,1.),(.5,.505,1.05)), [cat('cat_paw', h=.115, flip=True)], [arrow], trans='punch')
add(HL[1][1], ((.5,.505,1.03),(.5,.5,1.10)), [cat('cat_shock', h=.115)])
g0, h0, n0 = ST[10], ST[11], ST[12]
def folk(c, F, sh, lt, dur):
    T = sh.t+lt
    F.sprite(c, Sp([(0,'g_shout'),(h0-sh.t+.1,'g_side'),(n0-sh.t,'g_point')], .245, 1.02, .30, enter='up', talk=[(g0, E(10))], shadow=False, calm=.7, tint='#dccadf'), T, lt, dur, 3)
    if T > h0-.25: F.sprite(c, Sp('hero_med_4', .80, 1.02, .33, enter='up', t=h0-.22-sh.t, talk=[(h0, E(11))], shadow=False, calm=.7, tint='#cfd0e2', flip=True), T, lt, dur, 5)
S.append(Shot(g0-.12, 'room', (FAR, FAR), sp=[stand, main, folk], ui=[bubble(205, 1130, 150, 1, g0+.25, 1), bubble(875, 1090, 150, -1, h0+.05, -1), head(n0-.05, 99), caps], gain=2.1, grade='#ffe6dc', trans='punch', vig=.4))
S.sort(key=lambda s: s.t); S[-1].end = DUR
def sfx():
    X = [(ST[1]-.02, 'pop', .35), (ST[2]-.05, 'swish', .3), (B1-.1, 'thud', .55), (B2-.1, 'thud', .55), (ST[4]-.08, 'glitch', .28), (ST[4]+.05, 'meow', .25), (ST[5]+1., 'pop', .4), (HL[0][0], 'ding', .5), (HL[0][0], 'whoosh_big', .3), (HL[1][0], 'ding', .5), (HL[1][0], 'whoosh_big', .3), (HL[1][1], 'swish', .35), (g0-.1, 'boing', .3), (h0-.2, 'swish', .35), (h0+.05, 'pop', .4), (g0+.25, 'pop', .4), (n0-.05, 'ding', .45)]
    S[0].sfx = sorted(X)
sfx()
A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920, fps=30)
def do_mix(o):
    film(); m = f'{ROOT}/assets/music/'
    mixer.mix(o, TL, {k: f'{HERE}/vo/{k}.mp3' for k in 'ngh'}, S, DUR, MU(m), lambda n: f'{ROOT}/assets/sfx/{n}.mp3', gain={'g': 1.05, 'h': 1.05})
def MU(m): return [(m+'mystery.mp3', 0, 0, g0-.1, .62, .02, .1), (m+'quirky.mp3', 0, g0-.1, DUR, .5, .03, .12)]
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=16)
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] == '--at': film().still(float(v[2]), v[3], w=None)
    elif v[1] == '--sheet':
        f = film(); ts = [x for s in S for x in (s.t+.25, s.t+(s.end-s.t)*.5, s.end-.12)]; im = Image.new('RGB', (8*270, ((len(ts)+7)//8)*480))
        for i, t in enumerate(ts): im.paste(f.still(t, w=270), (i%8*270, i//8*480))
        im.save(v[2]); print(DUR, 'blink', B1, B2, 'hl', HL, [round(s.t, 2) for s in S])
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=2, seg=6.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]]); [os.remove(v[2]+e) for e in ('.v.mp4', '.v.mp4.txt', '.m4a')]
