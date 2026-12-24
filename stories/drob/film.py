"""Shorts «Барабань пальцами» (тест со счётом, рисованный). film.py --sheet s.png | --at t f.png | --seg a b file | --all out.mp4 | --mix out.m4a"""
import sys, os, json, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer
# ---- голос: (трек, с, по, пауза после, [(слова подписи, время в треке)])
T10 = 10.
CL = [('n',.03,1.80,.06,[('Побарабань пальцами',.08),('по столу',1.16)]), ('n',1.96,3.74,.10,[('От мизинца',2.0),('к указательному',2.76)]), ('n',3.82,4.86,.12,[('Это один раз',3.84)]),
      None, ('n',6.28,8.0,.03,[('Правой рукой',6.32),('десять секунд',7.24)]), ('n',8.0,8.52,T10+.10,[('Считай!',8.05)]),
      ('n',9.70,10.2,.10,[('Стоп!',9.72)]), ('n',10.42,11.33,.10,[('Запомни число',10.48)]), ('n',11.48,12.86,.12,[('У меня восемнадцать',11.52)]), ('n',13.04,13.90,.03,[('Теперь левой',13.1)]), ('n',13.98,14.70,T10+.05,[('Поехали!',14.0)]),
      ('n',15.83,16.38,.12,[('Стоп!',15.9)]), ('n',16.72,18.14,.12,[('Одиннадцать',17.3)]), ('n',18.42,19.98,.14,[('У тебя левая',18.46),('тоже отстала?',19.1)]),
      ('n',20.18,21.76,.08,[('А теперь',20.2),('самое подлое',20.8)]), ('n',21.86,23.18,.08,[('В обратную сторону!',21.9)]), ('n',23.32,24.98,2.35,[('От указательного',23.36),('к мизинцу',24.24)]), ('n',26.3,28.02,.12,[('Пальцы запутались, да?',26.8)]),
      ('g',.03,1.55,.05,[('Хватит стучать!',.08)]), ('g',1.62,2.36,2.3,[('Дай сюда',1.66)]), ('g',3.90,4.74,.10,[('Тридцать',3.92)]), ('g',4.82,5.92,.12,[('И это левой',4.86)]),
      ('n',29.34,32.22,.22,[('Она сорок лет',29.55),('печатала',30.9),('на машинке!',31.32)]), ('g',6.68,7.12,.10,[('Ну?',6.75)]), ('g',7.34,8.54,.05,[('Правая, левая',7.36)]), ('g',8.58,9.52,.25,[('Сколько у тебя?',8.62)]), ('g',10.36,11.12,.10,[('Пиши',10.4)]), ('g',11.14,12.0,.45,[('Я жду',11.26)])]
TL, CAPS, ST = [], [], []; q_ = .02
for c_ in CL:
    if not c_: ST.append(q_); continue
    s_, i_, o_, g_, cp = c_
    TL.append((s_, i_, o_, q_)); ST.append(q_); CAPS += [(max(0, q_+t-i_) if q_ > .1 else (0 if t < .5 else q_+t-i_), x, s_, q_+o_-i_+.12) for x, t in cp]; q_ += o_-i_+g_
DUR = round(q_*24)/24
CAPS = [(t, x, s, min(e, CAPS[j+1][0]) if j+1 < len(CAPS) else e) for j, (t, x, s, e) in enumerate(CAPS)]
E = lambda k: ST[k]+CL[k][2]-CL[k][1]
R0 = E(5)+.05; R1 = R0+T10; L0 = E(10)+.02; L1 = L0+T10; B0 = E(16)+.1; G0 = E(19)+.12; G1 = G0+2.05
# ---- удары пальцев: (время, палец 0 мизинец .. 3 указательный)
TAP = []
def roll(t, d, order=(0,1,2,3), j=0.): TAP.extend((t+k*d+j*(rnd(len(TAP), 5)-.5), f) for k, f in enumerate(order))
for k in range(2): roll(.10+k*.72, .09)
DEMO = [ST[1]+.25+k*.36 for k in range(4)]; TAP += [(t, k) for k, t in enumerate(DEMO)]
roll(ST[2]+.25, .09)
for k in range(3): roll(ST[3]+.05+k*.9, .10)
for k in range(18): roll(R0+.05+k*.553, .092, j=.012)
for k in range(11): roll(L0+.05+k*.90, .150, j=.09)
REV = [ST[16]+.15+k*.36 for k in range(4)]; TAP += [(t, 3-k) for k, t in enumerate(REV)]
for t, f in ((.10,3),(.32,2),(.62,0),(.80,1),(1.10,3),(1.18,1),(1.36,2),(1.62,0),(1.66,3),(1.88,3),(1.96,2),(2.12,1)): TAP.append((B0+t, f))
GT = []
for k in range(17): GT += [(G0+.03+k*.118+f*.027, f) for f in range(4)]
END0 = ST[25]; 
k = 0
while END0+k*.62 < DUR-.3: GT += [(END0+k*.62+f*.085, f) for f in range(4)]; k += 1
TAP.sort(); GT.sort(); BY = {'h': [[t for t, f in TAP if f == i] for i in range(4)], 'b': [[t for t, f in GT if f == i] for i in range(4)]}
import bisect
def lift(h, f, T):
    """Высота пальца 0 (на столе) .. 1"""
    L = BY[h][f]; j = bisect.bisect_left(L, T); v = .28
    if j < len(L):
        d = L[j]-T
        if d < .15: v = lerp(.28, 1., ease((.15-d)/.08)) if d > .05 else (d/.05)**.7
    if j:
        d = T-L[j-1]
        if d < .16: v = min(v, 0 if d < .06 else .28*ease((d-.06)/.10)) if not (j < len(L) and L[j]-T < .12) else v
    return v
META = json.load(open(f'{HERE}/cut/hand.json'))
def quad(q, u, reach=.20, wide=.10):
    bl, br, tr, tl = [np.array(p) for p in q]; m = (tl+tr)/2; b = (bl+br)/2; m2 = b+(m-b)*(1-reach*u); return [bl, br, m2+(tr-m)*(1+wide*u), m2+(tl-m)*(1+wide*u)]
def hand(c, F, T, x, y, s, h='h', right=True, pov=True, rot=0., ring=True):
    """Рука: x,y = середина кончиков пальцев (px мира), s = масштаб листа, pov = от зрителя (снизу)"""
    A = F.A; bob = sum(math.exp(-((T-t)/.05)**2) for t in BY[h][0][max(0, bisect.bisect(BY[h][0], T)-2):][:3])*4
    c.save(); c.translate(x, y); c.rotate(rot+(180 if pov else 0)); c.scale(s*(1 if right else -1), s); c.translate(-300, -745+bob)
    R = skia.Rect.MakeWH(680, 864); U = [lift(h, i, T) for i in range(4)]
    def dr(n, a=1.):
        im = A.cut(n); k = 864/(im.height()-6*im.height()/870); c.drawImageRect(im, skia.Rect.MakeXYWH(-6, -6, 692, 870), MIP, skia.Paint(AntiAlias=True, Alphaf=a))
    def fin(i, n, a, reach, wide, off=(0, 0)):
        c.save(); c.translate(*off); q = META[h][i]; M = skia.Matrix(); M.setPolyToPoly([skia.Point(*p) for p in q], [skia.Point(*map(float, p)) for p in quad(q, U[i], reach, wide)]); c.concat(M); dr(n, a); c.restore()
    sg = -1 if pov else 1; mx = 1 if right else -1
    c.save(); c.translate(16*mx*sg, 20*sg); dr(f'{h}_spalm', .42); c.restore()
    for i in range(4): fin(i, f'{h}_s{i}', .5-.12*U[i], .04, .0, ((8+20*U[i])*mx*sg, (6+34*U[i])*sg))
    dr(f'{h}_palm')
    for i in range(4): fin(i, f'{h}_f{i}', 1., .27, .13)
    if ring:
        for i in range(4):
            L = BY[h][i]; j = bisect.bisect(L, T)
            if j and T-L[j-1] < .28:
                u = (T-L[j-1])/.28; q = META[h][i]; px, py = (np.array(q[2])+np.array(q[3]))/2; d = (np.array(q[2])+np.array(q[3])-np.array(q[0])-np.array(q[1])); d = d/np.linalg.norm(d); px, py = np.array([px, py])+d*6
                for a_ in (-50, -18, 18, 50):
                    g = math.atan2(d[1], d[0])+math.radians(a_); r0, r1 = 30+38*eout(u), 38+58*eout(u); c.drawLine(px+math.cos(g)*r0, py+math.sin(g)*r0, px+math.cos(g)*r1, py+math.sin(g)*r1, skia.Paint(AntiAlias=True, Color=col('#fff6d8', (1-u)*.95), StrokeWidth=7, StrokeCap=skia.Paint.kRound_Cap))
    c.restore()
def tip(i, x, y, s, right, pov=True, h='h'):
    q = META[h][i]; px, py = (np.array(q[2])+np.array(q[3]))/2; X = (px-300)*s*(1 if right else -1); Y = (py-745)*s; return (x-X, y-Y) if pov else (x+X, y+Y)
# ---- сцены
S = []
def caps(yc):
    def f(c, F, sh, lt, dur):
        t = sh.t+lt
        for t0, tx, s, e in CAPS:
            if t0 <= t < e:
                size = 56; 
                while font('black', size).measureText(tx) > F.W*.7: size -= 2
                u = back((t-t0)/.16) if t0 > .1 else 1; c.save(); c.translate(F.W/2, F.H*yc); c.scale(.85+.15*u, .85+.15*u); F.text(c, tx, 0, 0, size, 'black', '#ffd23a' if s == 'g' else '#ffffff', stroke='#0a0c18', sw=size*.2, shadow=1); c.restore()
    return f
def add(t, *p, cap=.80, **k): k['ui'] = list(k.get('ui', []))+[caps(cap)]; k.setdefault('vig', .35); S.append(Shot(t, *p, **k))
def timer(t0, label, color, end=10., fast=1.):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt; q = (T-t0)*fast
        if q < -.05 or q > end+.45: return
        q = clamp(q, 0, end); left = end-q; n = max(0, math.ceil(left-1e-3)); X, Y, r = F.W/2, F.H*.125, 92; pu = 1+.10*max(0, 1-(q % 1)/.18)*(1 if left < 3.05 else .35)
        cl = color if left > 3 else '#ff5a4a'; w = font('black', 50).measureText(label)
        c.save(); c.translate(X, Y); c.scale(pu, pu); c.drawCircle(0, 0, r+14, skia.Paint(AntiAlias=True, Color=col('#0c1022', .86)))
        P = lambda k, a: skia.Paint(AntiAlias=True, Color=col(k, a), Style=skia.Paint.kStroke_Style, StrokeWidth=15, StrokeCap=skia.Paint.kRound_Cap)
        c.drawCircle(0, 0, r-6, P('#ffffff', .16)); c.drawArc(skia.Rect.MakeLTRB(-r+6, -r+6, r-6, r-6), -90, 360*left/end, False, P(cl, 1)); F.text(c, str(n), 0, 30, 86, 'black'); c.restore()
        c.drawRoundRect(skia.Rect.MakeXYWH(X-w/2-26, Y+124, w+52, 72), 36, 36, skia.Paint(AntiAlias=True, Color=col('#0c1022', .86))); F.text(c, label, X, Y+178, 50, 'black', cl)
    return f
def pill(txt, t0, y=.13, color='#ffffff', size=80, out=99, dot=None):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt
        if not t0 <= T < t0+out: return
        u = back((T-t0)/.22) if t0 > .05 else 1; w = font('black', size).measureText(txt); c.save(); c.translate(F.W/2, F.H*y); c.scale(u, u); c.drawRoundRect(skia.Rect.MakeXYWH(-w/2-36, -size*.95, w+72, size*1.42), size*.6, size*.6, skia.Paint(AntiAlias=True, Color=col('#0c1022', .86))); F.text(c, txt, 0, size*.12, size, 'black', color); c.restore()
    return f
def nums(times, order, x, y, s, right):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt
        for k, (t, i) in enumerate(zip(times, order)):
            if T < t: continue
            X, Y = tip(i, x, y, s, right); u = back((T-t)/.2); c.save(); c.translate(X, Y-105); c.scale(u, u); c.drawCircle(0, 0, 44, skia.Paint(AntiAlias=True, Color=col('#0c1022', .9))); F.text(c, str(k+1), 0, 21, 60, 'black', '#ffd23a'); c.restore()
    return f
def hop(T, h='h', a=1.):
    """Подскок предметов от ударов"""
    L = TAP if h == 'h' else GT; j = bisect.bisect(L, (T, 9)); return a*math.exp(-(T-L[j-1][0])*16)*abs(math.sin((T-L[j-1][0])*40)) if j else 0
def obj(n, x, y, h, a=.004, flip=False, src='h', rock=2.5):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt; u = hop(T, src); F.sprite(c, Sp(n, x, y-u*a, h, flip=flip, rot=math.sin(T*31)*u*rock, shadow=True, calm=.4), T, lt, dur, 3)
    return f
def tea(x=.845, y=.742, h=.135, **k): return obj('tea', x, y, h, **k)
def cat(n, x=.17, y=.735, h=.095, **k): return obj(n, x, y, h, a=.002, rock=.4, **k)
def gran(p, x=.5, h=.375, talk=(), shake=0., y=.6535, **k): return Sp(p, x, y, h, talk=list(talk), shake=shake, shadow=False, calm=.7, **k)
def edge(c, F, sh, lt, dur):
    """Край стола поверх бабушки: тень на клеёнку"""
    c.drawRect(skia.Rect.MakeLTRB(180, .653*1920, 900, .653*1920+34), skia.Paint(AntiAlias=True, Color=col('#5a1010', .30), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12)))
def pov(right=True, x=None, y=1395, s=.92, **k):
    x_ = x if x is not None else (.545 if right else .455)*1080
    return lambda c, F, sh, lt, dur: hand(c, F, sh.t+lt, x_, y, s, right=right, **k)
CX, CY, CS = 555, 880, 1.46
def close(right=True, **k): return pov(right, x=CX if right else 1080-CX, y=CY, s=CS, **k)
K = 'kitchen'; TB = 'table'; YEL, BLU = '#ffd23a', '#6fd3ff'
C1 = .628
# 1. начало: рука уже барабанит
add(0, K, ((.5,.60,1.06),(.5,.62,1.16)), sp=[gran('g_side'), edge, cat('cat_sleep'), tea()], fx=[pov()], ui=[pill('10 секунд. Сколько успеешь?', 0, .115, YEL, 48, out=ST[1])], cap=C1)
add(ST[1]-.04, TB, ((.5,.5,1.03),(.5,.46,1.10)), fx=[close(), nums(DEMO, (0,1,2,3), CX, CY, CS, True)], trans='punch', ui=[pill('1 раз', ST[2]+.1, .16, YEL, 84)])
add(ST[3]-.04, K, ((.5,.58,1.22),(.5,.60,1.10)), sp=[gran('g_side'), edge, cat('cat_sleep'), tea()], fx=[pov()], ui=[pill('ПРАВАЯ', ST[4], .13, YEL, 72, out=R0-ST[4])], cap=C1)
tm = timer(R0, 'ПРАВАЯ', YEL)
add(R0, K, ((.5,.62,1.10),(.5,.63,1.24)), sp=[gran('g_side'), edge, cat('cat_sleep'), tea()], fx=[pov()], ui=[tm], trans='punch', cap=C1)
add(R0+2.4, TB, ((.5,.5,1.04),(.5,.5,1.12)), fx=[close()], ui=[tm])
add(R0+4.4, K, ((.80,.68,2.5),(.82,.68,2.9)), sp=[gran('g_side'), edge, tea(a=.007, rock=5)], ui=[tm])
add(R0+6.0, K, ((.18,.69,2.6),(.17,.69,3.0)), sp=[gran('g_side'), edge, obj('cat_sleep', .17, .735, .095, a=.001, rock=.3, )], ui=[tm])
S[-1].sp[-1] = lambda c, F, sh, lt, dur: cat('cat_sleep' if lt < .75 else 'cat_eye', h=.095 if lt < .75 else .112)(c, F, sh, lt, dur)
add(R0+7.6, K, ((.5,.50,1.35),(.5,.47,1.85)), sp=[gran('g_down', shake=.0010), edge, cat('cat_eye', h=.112), tea()], fx=[pov()], ui=[tm], cap=C1)
add(R1, TB, ((.5,.5,1.10),(.5,.5,1.04)), fx=[close()], trans='flash', ui=[tm, pill('правая 18', ST[8]+.35, .15, YEL, 80)])
add(ST[9]-.04, K, ((.5,.60,1.06),(.5,.62,1.14)), sp=[gran('g_down'), edge, cat('cat_eye', h=.112), tea()], fx=[pov(False)], ui=[pill('ЛЕВАЯ', ST[9], .13, BLU, 72, out=L0-ST[9])], trans='punch', cap=C1)
tl = timer(L0, 'ЛЕВАЯ', BLU)
add(L0, TB, ((.5,.5,1.12),(.5,.5,1.04)), fx=[close(False)], trans='punch', ui=[tl])
def cpaw(c, F, sh, lt, dur):
    T = sh.t+lt; u = hop(T)
    F.sprite(c, Sp('cat_paw', .17, .74, .15, flip=False, rot=-7*u, calm=.5), T, lt, dur, 2)
add(L0+2.3, K, ((.30,.66,1.55),(.27,.66,1.85)), sp=[gran('g_side'), edge, cpaw, tea()], fx=[pov(False, x=440)], ui=[tl], cap=C1)
add(L0+4.3, K, ((.5,.62,1.10),(.5,.62,1.28)), sp=[gran('g_down', shake=.0008), edge, cpaw, tea(a=.006, rock=4)], fx=[pov(False)], ui=[tl], cap=C1)
add(L0+6.2, TB, ((.5,.5,1.04),(.52,.5,1.14)), fx=[close(False)], ui=[tl])
add(L0+7.9, K, ((.5,.47,1.7),(.5,.46,2.15)), sp=[gran('g_down', shake=.0016, tint='#ffc4b4')], fx=[lamp(.5,.42,.5,'#ff3010',.22)], ui=[tl], vig=.6)
S[-1].sp.append(edge)
add(L1, TB, ((.5,.5,1.10),(.5,.5,1.04)), fx=[close(False)], trans='flash', ui=[tl, pill('левая 11', ST[12]+.6, .15, BLU, 80)])
add(ST[13]-.04, K, ((.5,.60,1.10),(.5,.60,1.2)), sp=[gran('g_side'), edge, cat('cat_eye', h=.112), tea()], fx=[pov(False)], trans='punch', cap=C1)
add(ST[14]-.04, K, ((.17,.68,2.3),(.17,.68,2.7)), sp=[gran('g_side'), edge, cat('cat_paw', h=.15, y=.74)], trans='punch')
add(ST[15]-.04, TB, ((.5,.5,1.04),(.5,.5,1.14)), fx=[close(), nums(REV, (3,2,1,0), CX, CY, CS, True)], trans='punch', ui=[pill('НАОБОРОТ', ST[15]+.05, .15, '#ff8a5a', 80)])
add(B0+.02, K, ((.5,.62,1.15),(.5,.63,1.35)), sp=[gran('g_down', shake=.0012), edge, cat('cat_eye', h=.112), tea(a=.008, rock=6)], fx=[pov(rot=0)], trans='punch', cap=C1)
add(ST[17]-.05, K, ((.17,.66,2.0),(.17,.665,2.4)), sp=[gran('g_down'), edge, cat('cat_shock', h=.16, y=.745)], trans='punch')
add(ST[18]-.05, K, ((.5,.52,1.3),(.5,.50,1.48)), sp=[gran('g_shout', x=.52, h=.39, shake=.0014, talk=[(0,1.5)]), edge, tea()], trans='flash', shake=lambda lt: 2.5*max(0, .5-lt), vig=.45)
# бабушкина рука сверху (со своей стороны стола), левая
def gh(t0=None):
    def f(c, F, sh, lt, dur):
        d = 0 if t0 is None else (1-eout((sh.t+lt-t0)/.16))*-900; T = sh.t+lt; j = 5*math.sin(T*70)*(1 if t0 is not None and T > G0 else 0)
        hand(c, F, T, 545+j, 1125+d, 1.52, h='b', right=False, pov=False)
    return f
add(ST[19]-.02, TB, ((.5,.5,1.04),(.5,.5,1.08)), fx=[gh(ST[19]+.18)], shake=lambda lt: 3*max(0, .45-abs(lt-.34)) if lt > .3 else 0)
def counter(c, F, sh, lt, dur):
    T = sh.t+lt; n = int(clamp((T-G0)/(G1-G0))*30); F.text(c, str(n), F.W/2, F.H*.815, 92, 'black', YEL, stroke='#0a0c18', sw=18, shadow=1)
tg = timer(G0, 'БАБУШКА', '#ff9ae0', fast=T10/(G1-G0))
add(G0-.02, TB, ((.5,.5,1.10),(.5,.5,1.2)), fx=[gh(ST[19]+.18)], shake=.5, ui=[tg, counter], trans='punch')
S[-1].ui.pop(-1)
add(G1+.02, K, ((.5,.52,1.3),(.5,.50,1.5)), sp=[gran('g_smug', talk=[(.1,2.2)]), edge, cat('cat_shock', h=.15, y=.74), tea()], ui=[pill('левой 30', ST[20]+.05, .13, '#ff9ae0', 80)], trans='punch')
add(ST[22]-.08, K, ((.80,.34,1.7),(.90,.335,3.0)), sp=[gran('g_smug'), edge], trans='punch')
add(ST[22]+.72, 'typist', ((.5,.42,1.32),(.5,.45,1.04)), trans='flash', shake=.35, vig=.45, fx=[dust(24, '#ffd890', .5)])
add(ST[23]-.05, K, ((.5,.50,1.35),(.5,.48,1.6)), sp=[gran('g_point', h=.385, talk=[(0,2.6)]), edge, cat('cat_shock', h=.15, y=.74), tea()], ui=[pill('правая ?   левая ?', ST[24]+.05, .13, YEL, 72)], trans='punch', cap=.76)
add(ST[25]-.02, K, ((.5,.55,1.2),(.5,.60,1.06)), sp=[gran('g_wait'), edge, cat('cat_eye', h=.112), tea(src='b')], fx=[], ui=[pill('правая ?   левая ?', 0, .13, YEL, 72)], cap=.655)
# рука бабушки в финале: тянется к нам из-под шали, барабанит
S[-1].fx.append(lambda c, F, sh, lt, dur: hand(c, F, sh.t+lt, 725, 1628, .5, h='b', right=False, pov=False))
S.sort(key=lambda s: s.t); S[-1].end = DUR
# ---- звуки
def sfx():
    s0 = S[0]; X = s0.sfx = []
    for t, f in TAP: X.append((t, f'tap{f}', .62 if t < R0 or t > L1 else .5))
    for t, f in GT: X.append((t, f'tap{f}', .5))
    for t, f in TAP:
        if R0+4.4 < t < R0+6. and f in (0, 2): X.append((t, f'ting{f//2}', .16))
        elif f == 0 and R0 < t < L1: X.append((t, 'ting0', .035))
    for a_ in (R0, L0):
        X.append((a_-.02, 'ding', .45))
        for k in (7, 8, 9): X.append((a_+k, 'tick', .8))
        X.append((a_+T10, 'bell', .5))
    X += [(ST[2]+.1, 'pop', .6), (ST[8]+.35, 'pop', .7), (ST[12]+.6, 'pop', .7), (ST[9], 'swish', .5), (R0+6.75, 'boing', .3), (L0+2.3, 'pop', .4), (L0+7.9, 'riser', .35), (ST[14], 'sting', .25), (ST[15], 'whoosh_big', .4), (B0+1.7, 'glitch', .25), (ST[17]-.05, 'meow', .45), (ST[18]-.05, 'scratch', .6), (ST[18], 'boom', .45), (ST[19]+.32, 'thud', 1.), (G0, 'whoosh_big', .4), (G1, 'win', .3), (ST[20]+.05, 'pop', .6), (ST[22]-.05, 'swish', .3), (ST[22]+.7, 'whoosh_big', .4), (ST[23]-.03, 'boing', .35)]
    t = ST[22]+.75
    while t < ST[23]-.15: X.append((t, 'key', .26+.1*rnd(int(t*100)))); t += .062+.03*rnd(int(t*57))
    X.append((ST[23]-.32, 'ding', .4)); X.sort()
sfx()
A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920)
def snd(n): p = f'{HERE}/snd/{n}.mp3'; return p if os.path.exists(p) else f'{ROOT}/assets/sfx/{n}.mp3'
def do_mix(o):
    film(); m = f'{ROOT}/assets/music/'
    mixer.mix(o, TL, {'n': f'{HERE}/vo/n.mp3', 'g': f'{HERE}/vo/g.mp3'}, S, DUR, [(m+'sitcom.mp3', 0, 0, R0, .55, .02, .1), (m+'quirky.mp3', 0, R0, R1, .38, .05, .05), (m+'sitcom.mp3', 0, R1, L0, .5, .05, .1), (m+'quirky.mp3', 10, L0, L1, .42, .05, .05), (m+'sitcom.mp3', 6, L1, ST[18]-.05, .5, .05, .02), (m+'sitcom.mp3', 0, G1, DUR, .6, .05, .15)], snd, gain={'g': 1.1, 'n': 1.05})
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=17)
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] == '--at': film().still(float(v[2]), v[3], w=None)
    elif v[1] == '--sheet':
        f = film(); ts = [x for s in S for x in (s.t+.2, s.t+(s.end-s.t)*.8)]; im = Image.new('RGB', (12*216, ((len(ts)+11)//12)*384))
        for i, t in enumerate(ts): im.paste(f.still(t, w=216), (i%12*216, i//12*384))
        im.save(v[2]); print(DUR, 'R0', R0, 'L0', L0, 'B0', B0, 'G0', G0, [round(s.t, 2) for s in S])
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=2, seg=6.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]]); [os.remove(v[2]+e) for e in ('.v.mp4', '.v.mp4.txt', '.m4a')]
