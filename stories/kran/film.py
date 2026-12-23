"""Shorts «Как слезает кран» (формат 11, загадка на макете). film.py --sheet s.png | --strip s.png a b | --seg a b file | --mix m.m4a | --all out.mp4
Картинки: фоны и детали кранов от нейросети, вся механика (стрелы, тросы, разборка, лифт, губы) = код."""
import sys, os, json, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer, film3d
WJ = {k: [(w['text'], w['start'], w['end']) for w in v] for k, v in json.load(open(f'{HERE}/vo/words.json')).items()}
CL = [('n',0.116,1.170,.06),('n',1.268,2.750,.12),('o',.05,1.80,.12),('n',2.911,4.179,.22),('n',5.312,6.571,.12),('n',7.259,8.500,.25),('n',9.482,10.268,.10),('n',10.884,13.143,.25),('n',13.982,14.866,.10),('n',15.134,16.625,.28),
      ('n',17.696,18.714,.10),('n',18.839,21.902,.10),('n',21.920,23.554,.06),('n',23.562,26.018,.14),('n',26.062,27.339,.30),('n',28.339,31.750,.65),('n',32.196,33.286,.35),('n',33.482,34.304,.32),('n',34.554,35.589,.40),
      ('n',36.321,39.464,.06),('n',39.464,41.857,.30),('g',.12,.66,.28),('g',1.33,3.42,.30),('o',3.08,4.02,.75),('n',42.125,44.348,.14),('n',44.348,46.929,.85),('o',5.08,7.04,.34)]
TL = []; q_ = .02
for s_, i_, o_, g_ in CL: TL.append((s_, i_, o_, q_)); q_ += o_-i_+g_
DUR = round(q_*24)/24
def a(s, x):
    for k, i, o, t in TL:
        if k == s and i-.06 <= x <= o+.06: return t+x-i
    raise ValueError((s, x))
MW = {'op': [], 'ba': [], 'li': []}
for s_, i_, o_, t_ in TL:
    for w_, b_, e_ in WJ[s_]:
        if i_-.05 <= b_ <= o_: 
            k_ = 'ba' if s_ == 'g' else 'li' if s_ == 'o' and 3 < b_ < 4.1 else 'op' if s_ == 'o' else None
            if k_: MW[k_].append((w_, t_+b_-i_, t_+e_-i_))
MO = {k: film3d.mouth(v, None, DUR+1, gain=1.25) for k, v in MW.items()}
# ---------------- подписи ----------------
CAPS = []; NOEND = {'на', 'с', 'и', 'а', 'за', 'что', 'но', 'его', 'сам', 'ты', 'как', 'такой', 'самый'}
def split(P):
    """Фраза -> ровные куски до 21 знака, не обрывая на предлоге"""
    tx = ' '.join(w for w, _ in P)
    if len(tx) <= 21 or len(P) < 2: return [P]
    best = min(range(1, len(P)), key=lambda k: abs(len(' '.join(w for w, _ in P[:k]))-len(tx)/2)+(9 if P[k-1][0].lower() in NOEND else 0)); return split(P[:best])+split(P[best:])
for s_, i_, o_, t_ in TL:
    ph = []
    for w_, b_, e_ in WJ[s_]:
        if not (i_-.06 <= b_ <= o_): continue
        ph.append((w_, max(0, t_+b_-i_)))
        if w_[-1] in '.!?,':
            for q in split(ph): CAPS.append((q[0][1], ' '.join(w for w, _ in q).rstrip('.,'), s_))
            ph = []
CAPS = [(t, x.replace('копейка', '«копейка»'), s) for t, x, s in CAPS]; ENDS = sorted(t+o-i for s, i, o, t in TL)
def caps(c, F, sh, lt, dur):
    t = sh.t+lt; k = [q for q in CAPS if q[0] <= t+1e-6]
    if not k: return
    t0, tx, s = k[-1]; stop = min([e for e in ENDS if e > t0] or [DUR])+.06
    if t > stop: return
    size = 54; y = F.H*.765
    while font('bold', size).measureText(tx) > F.W*.7: size -= 2
    u = back((t-t0)/.14) if t0 > .2 else 1; c.save(); c.translate(F.W/2, y); c.scale(.88+.12*u, .88+.12*u)
    F.text(c, tx, 0, 0, size, 'bold', {'n': '#ffffff', 'g': '#ffd23a', 'o': '#ffb45a'}[s], stroke='#120c08', sw=size*.2, shadow=1); c.restore()
def title(c, F, sh, lt, dur):
    t = sh.t+lt; al = 1-ease((t-2.55)/.25)
    if al > 0: F.text(c, 'Кран на крыше.', F.W/2, 250, 78, 'black', '#ffffff', al, stroke='#120c08', sw=14, shadow=1); F.text(c, 'Как он слезет?', F.W/2, 345, 78, 'black', '#ffd23a', al, stroke='#120c08', sw=14, shadow=1)
# ---------------- краны ----------------
WARM = '#f6e2cc'
def pic(c, F, n, x, y, w, h, tint=WARM, al=1.):
    p = skia.Paint(AntiAlias=True, Alphaf=al)
    if tint: p.setColorFilter(skia.ColorFilters.Blend(col(tint), skia.BlendMode.kModulate))
    c.drawImageRect(F.A.cut(n), skia.Rect.MakeXYWH(x, y, w, h), MIP, p)
def rope(c, x0, y0, x1, y1, w=2.6, cl='#2a2420'): c.drawLine(x0, y0, x1, y1, skia.Paint(AntiAlias=True, Color=col(cl, .92), StrokeWidth=w))
def shade(c, F, x, y, w, al=.5):
    p = skia.Paint(AntiAlias=True, Alphaf=al); p.setColorFilter(skia.ColorFilters.Blend(skia.ColorBLACK, skia.BlendMode.kSrcIn)); c.drawImageRect(F.glow_, skia.Rect.MakeXYWH(x-w/2, y-w*.08, w, w*.16), LIN, p)
def hook(c, F, x, y, s): pic(c, F, 'hook', x-52*s, y, 105*s, 295*s)   # y = верх крюка; зев на y+270s
def yellow(c, F, X, Y, s, yaw=1., tr=.7, drop=None, load=None, mh=1., mast=1., cab=1, jib=1, cj=1, tilt=0., flip=1, face=1, sway=0.):
    """X,Y = подошва мачты. yaw: разворот стрелы (сжатие), mast: сколько мачты осталось, mh: высота"""
    c.save(); c.translate(X, Y); c.rotate(tilt); H = 822*mh*s; top = -H*mast
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-80*s, top, 80*s, 20)); n = math.ceil(mh)
    for i in range(n): pic(c, F, 'mast', -46*s, -822*s*(i+1), 92*s, 823*s)
    c.restore(); c.save(); c.translate(0, top); c.scale(flip, 1); yj = -262*s; ap = -378*s; L = 1325*yaw*s
    if cj: pic(c, F, 'cjib', -596*yaw*s, yj-30*s, 600*yaw*s, 122*s); (rope(c, 0, ap, -430*yaw*s, yj-22*s, 5*s) if cab else 0)
    if jib: pic(c, F, 'jib', 0, yj-20*s, L, 79*s); ([rope(c, 0, ap, L*k, yj-18*s, 5*s) for k in (.36, .72)] if cab else 0)
    if cab:
        if face: c.save(); c.clipRect(skia.Rect.MakeXYWH(42*s, -225*s, 76*s, 145*s)); pic(c, F, 'face', 24*s, -238*s, 128*s, 170*s, '#ffffff'); c.restore()
        c.save(); pic(c, F, 'cab', -110*s, -378*s, 254*s, 383*s)
        if face: c.clipRect(skia.Rect.MakeXYWH(50*s, -220*s, 68*s, 74*s)); pic(c, F, 'face', 44*s, -222*s, 78*s, 103*s, '#e8d8c8', .9)
        c.restore()
    if jib and drop is not None:
        x = L*tr; yb = yj+58*s; dx = math.sin(sway)*drop; rope(c, x-9*s, yb, x-9*s+dx, yb+drop, 4*s); rope(c, x+9*s, yb, x+9*s+dx, yb+drop, 4*s); hook(c, F, x+dx, yb+drop, s*.8)
        if load: c.save(); c.translate(x+dx, yb+drop+215*s); c.scale(flip, 1); load(c); c.restore()
    c.restore(); c.restore()
K = {'r': dict(b=(458,438), p=(292,238), ap=(292,16), bm=(550,64)), 'b': dict(b=(365,348), p=(233,192), ap=(225,14), bm=(442,59)), 'w': dict(b=(275,269), p=(186,146), ap=(180,12), bm=(337,50))}
GREEN = '#6fa562'
def derrick(c, F, X, Y, s, k='r', ang=45, flip=1, bl=1.45, drop=None, load=None, boom=1, sway=0., tilt=0):
    """X,Y = середина основания. Стрела под углом ang"""
    q = K[k]; tn = GREEN if k == 'w' else WARM; w, h = q['b']; c.save(); c.translate(X, Y); c.rotate(tilt); c.scale(flip*s, s); c.translate(-w/2, -h); px, py = q['p']; ax, ay = q['ap']; L = q['bm'][0]*bl; bh = q['bm'][1]*1.15; r = math.radians(ang); tx, ty = px+L*.97*math.cos(r), py-L*.97*math.sin(r)
    if boom: rope(c, ax, ay, tx, ty, 5); rope(c, ax, ay, w*.2, h*.36, 5)
    pic(c, F, k+'_base', 0, 0, w, h, tn)
    if boom:
        c.save(); c.translate(px, py); c.rotate(-ang); pic(c, F, k+'_boom', -L*.03, -bh/2, L, bh, tn); c.restore()
        if drop is not None:
            d = drop/s; dx = math.sin(sway)*d*.6; rope(c, tx, ty, tx+dx, ty+d, 5); hs = {'r': .62, 'b': .5, 'w': .36}[k]; hook(c, F, tx+dx, ty+d, hs)
            if load: c.save(); c.translate(tx+dx, ty+d+270*hs); c.scale(flip/s, 1/s); load(c); c.restore()
    c.restore()
def ld(F, n, w, h, tint=WARM, rot=0., sl=.32):
    """Груз на стропах: деталь n размером w x h"""
    def f(c):
        g = w*sl; hh = 34; rope(c, 0, 0, -g, hh, 3); rope(c, 0, 0, g, hh, 3); c.save(); c.translate(0, hh); c.rotate(rot); pic(c, F, n, -w/2, 0, w, h, tint); c.restore()
    return f
# ---------------- сцены ----------------
WX, WY = 540, 842       # крыша на общем плане
RY = 1128               # крыша на крупном
def T(sh, lt): return sh.t+lt
def talk(k, ey=None):
    def f(c, F, sh, lt, dur):
        t = sh.t+lt; m = float(MO[k][min(len(MO[k])-1, int(t*24+.5))]); R = skia.Rect.MakeWH(1080, 1920)
        def lay(i, al): c.drawImageRect(F.A.bg(f'{k}{i}'), R, LIN, skia.Paint(Alphaf=clamp(al)))
        b = (t+.7*len(k)+sh.t*.37) % 2.6
        if m < .12 and b < .13: lay(3, 1)
        if m > .10: lay(1, (m-.10)/.12)
        if m > .42: lay(2, (m-.42)/.12)
    return f
def fg(fn): return lambda c, F, sh, lt, dur: fn(c, F, T(sh, lt), lt, dur)
S = []
def ad(t, *p, **k): k['ui'] = list(k.get('ui', []))+[caps]; S.append(Shot(t, *p, **k))
SN = snow(46, .25, .55)
SNL = snow(10, .25, .4)   # у лица снега почти нет
idle = lambda t: .80+.16*math.sin(t*1.1)
# 1. Дом достроили, кран остался
def s1(c, F, t, lt, dur): shade(c, F, WX, WY, 150); yellow(c, F, WX-20, WY, .50, yaw=.86+.08*math.sin(t*1.5), tr=.62, drop=120+14*math.sin(t*1.3), sway=.10*math.sin(t*2.1), mh=.62)
ad(0, 'wide', ((.53,.43,1.24),(.5,.36,1.44)), fx=[fg(s1)], ui=[title], sfx=[(.0,'boom',.45),(a('n',1.429),'creak2',.35)], vig=.45)
# 2. Мужики, а я?
ad(a('o',.05)-.05, 'op0', ((.44,.36,1.06),(.42,.31,1.22)), fx=[talk('op')], ui=[SNL], trans='punch', vig=.35, sfx=[(0,'whoosh_big',.35)])
# 3. И как ты его снимешь
def s3(c, F, t, lt, dur): shade(c, F, 430, RY, 260); yellow(c, F, 430, RY, .60, yaw=.55+.35*ease(lt/dur), tr=.55, drop=170, sway=.12*math.sin(t*2.4), mh=.62)
ad(a('n',2.911)-.05, 'roof', ((.46,.44,1.02),(.44,.36,1.18)), fx=[fg(s3)], vig=.4, sfx=[(0,'clank1',.35)])
# 4. Кран повыше, и ещё выше
T4 = a('n',5.312)-.08; T4b = a('n',7.259)-.06
def s4(c, F, t, lt, dur):
    u = back(lt/.55); v = back((t-T4b)/.5) if t > T4b else 0
    if v > 0: shade(c, F, 965, 1395, 200, .6); yellow(c, F, 965, 1400, .50, yaw=.75, flip=-1, tr=.6, drop=90, mh=2.55*max(.05, v), face=0)
    if u > 0: shade(c, F, 150, 1330, 190, .6); yellow(c, F, 150, 1335, .42, yaw=.80+.05*math.sin(t*2), tr=.74, drop=60+30*math.sin(t*2), sway=.1*math.sin(t*2.5), mh=2.2*max(.05, u), face=0)
    shade(c, F, WX, WY, 150); yellow(c, F, WX-20, WY, .30, yaw=.8, tr=.72, drop=70, mh=.5)
ad(T4, 'wide', ((.46,.47,1.22),(.5,.45,1.0)), fx=[fg(s4)], vig=.4, sfx=[(.0,'swish',.7),(.35,'clank1',.7),(T4b-T4,'whoosh_big',.6),(T4b-T4+.35,'thud',.8)], shake=lambda lt: 2.2*max(math.exp(-((lt-x)*12)**2) for x in (.38, T4b-T4+.36)))
# 5. Столкнуть
T5 = a('n',9.482)-.08
def s5(c, F, t, lt, dur):
    u = ease((lt-.12)/.5); tl = -17*ease((lt-.42)/.5)+1.2*math.sin(t*16)*(lt > .6); shade(c, F, 330, RY, 240)
    yellow(c, F, 330, RY, .56, yaw=.42, tr=.6, drop=130, sway=.4*u, mh=.62, tilt=tl); c.save(); c.translate(1130-722*u-112*ease((lt-.42)/.5), 800); pic(c, F, 'hand', 0, -100, 560, 243, '#fff4e8'); c.restore()
ad(T5, 'roof', ((.5,.42,1.03),(.42,.40,1.13)), fx=[fg(s5)], vig=.4, sfx=[(.1,'swish',.6),(.45,'creak2',.9)])
T6 = a('n',10.884)-.06
def s6(c, F, t, lt, dur):   # тень крана ползёт на машину
    u = ease(lt/dur); c.save(); c.translate(lerp(1250, 560, u), lerp(250, 640, u)); c.rotate(lerp(-60, -28, u)); P = skia.Paint(AntiAlias=True, Color=col('#120a20', .42), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7), Style=skia.Paint.kStroke_Style, StrokeWidth=13)
    for y in (-34, 34): c.drawLine(-420, y, 760, y, P)
    for i in range(15): x = -420+i*79; c.drawLine(x, -34 if i % 2 else 34, x+79, 34 if i % 2 else -34, P)
    c.restore()
ad(T6, 'yard', ((.5,.55,1.0),(.52,.41,2.0)), fx=[fg(s6)], ui=[SN], vig=.5, sfx=[(a('n',12.545)-T6,'alarmcar',.35),(a('n',11.875)-T6,'boom',.35)])
# 7. Вертолёт
T7 = a('n',13.982)-.08
def s7(c, F, t, lt, dur):
    u = eout(lt/.7); st = ease((lt-.9)/.5); hx = 610+math.sin(t*3.1)*18+st*math.sin(t*31)*7; hy = lerp(-160, 300, u)+math.sin(t*4.3)*12-26*st+st*math.sin(t*37)*6; up = 46*st*(.7+.3*math.sin(t*5)); tl = st*5*math.sin(t*3.3)
    shade(c, F, 540, RY, 300, .5-.2*st); yellow(c, F, 500, RY-up, .46, yaw=.62, tr=.6, drop=90, sway=.5*st*math.sin(t*3), mh=.55, tilt=tl)
    ax, ay = 500+math.sin(math.radians(tl))*380, RY-up-820*.46*.55-378*.46
    if lt > .55: rope(c, hx-6, hy+150, ax, ay+8, 5)
    c.save(); c.translate(hx, hy); c.rotate(4+3*math.sin(t*2.7)+st*3*math.sin(t*23)); pic(c, F, 'heli', -265, -10, 460, 303, '#fff2e4'); w = 330*(.55+.45*abs(math.cos(t*47)))
    for al, h_ in ((.28, 17), (.5, 6)): c.drawOval(skia.Rect.MakeXYWH(27-w, -14-h_/2, 2*w, h_), skia.Paint(AntiAlias=True, Color=col('#3a4250', al)))
    c.restore()
ad(T7, 'roof', ((.5,.40,1.0),(.52,.36,1.14)), fx=[fg(s7)], vig=.4, sfx=[(0,'heli',1.1),(1.0,'creak2',.8)], shake=lambda lt: .9*ease((lt-.9)/.4))
# 8. А теперь смотри
T8 = a('n',17.696)-.06
ad(T8, 'op0', ((.40,.30,1.35),(.40,.27,1.62)), fx=[talk('op')], ui=[SNL], vig=.4, trans='punch', sfx=[(0,'pop',.7)])
# 9. Большой поднимает кран поменьше
T9 = a('n',18.839)-.06; T10 = a('n',21.920)-.05
def s9(c, F, t, lt, dur):
    u = ease((lt-.1)/(dur*.60)); v = ease((lt-dur*.60)/(dur*.30)); s = .40; tr = lerp(.86, .27, v); s_ = .30
    dr = lerp(700, 6, u)+lerp(0, 40, ease((lt-dur*.86)/.3)); X = 470; shade(c, F, X, WY, 140)
    yellow(c, F, X, WY, s, yaw=1., tr=tr, drop=dr, sway=.05*math.sin(t*2.6)*(1-v), mh=.62, load=lambda c: (c.translate(0, 30+438*s_), rope(c, 6, -30-438*s_, 6, -438*s_+8, 3), derrick(c, F, 0, 0, s_, 'r', 24, bl=1.0)))
ad(T9, 'wide', ((.60,.60,1.24),(.55,.40,1.42)), fx=[fg(s9)], vig=.4, sfx=[(0,'winch',.8),(3.05,'clank1',.8)])
# 10. Тот разбирает большого
def s10(c, F, t, lt, dur):
    u = ease((lt-.45)/(dur-.5)); shade(c, F, 285, RY, 240); shade(c, F, 800, RY, 330); s = .52
    yellow(c, F, 285, RY, s, mh=.62, jib=lt < .45, yaw=.92, drop=None, cj=1)
    L = 1325*.92*s; jx = 285+L*.5; jy = RY-822*.62*s-262*s-20*s; ang = lerp(40, 66, u); r = math.radians(ang); f = .80; q = K['r']; Lb = 550*1.75*.97; tx = 800-f*((q['p'][0]-229)+Lb*math.cos(r)); ty = RY-f*(438-q['p'][1])-f*Lb*math.sin(r)
    dr = max(20, jy-34-270*.62*f-ty-70*u); derrick(c, F, 800, RY, f, 'r', ang, flip=-1, bl=1.75, drop=dr, load=ld(F, 'jib', L, 79*s, rot=5*math.sin(t*3)*u) if lt >= .45 else None, sway=0)
ad(T10, 'roof', ((.46,.38,1.0),(.52,.34,1.08)), fx=[fg(s10)], vig=.4, trans='punch', sfx=[(.42,'clank1',.9),(.1,'winch',.5)])
# 11. Кусок за куском вниз
T11 = a('n',23.562)-.04; D11 = a('n',26.062)-.04-T11; PC = [('jib', 330, 24), ('cjib', 230, 47), ('cab', 92, 139)]
def s11(c, F, t, lt, dur):
    n = 3; q = lt/dur*n; i = min(n-1, int(q)); p = q-i; shade(c, F, 440, WY, 100); shade(c, F, 615, WY, 170)
    yellow(c, F, 425, WY, .34, mh=.62, cab=i < 2, jib=0, cj=i < 1, mast=1 if i < 2 else 1-.75*ease(p), face=0)
    G = [('jib', 900, 1500, 300, 22, -4), ('cjib', 905, 1448, 210, 43, 3), ('cab', 900, 1345, 78, 117, 0)]
    for j in range(i): nm, x, y, w, h, ro = G[j]; shade(c, F, x, y+h, w*1.1, .5); c.save(); c.translate(x, y); c.rotate(ro); pic(c, F, nm, -w/2, 0, w, h); c.restore()
    nm, x, y, w, h, ro = G[i]; f = .36; ang = 30; r = math.radians(ang); L = 550*1.55*.97; tx = 615+f*(292-229+L*math.cos(r)); ty = WY-f*(200)-f*L*math.sin(r); mx = y-34-270*.62*f-ty
    derrick(c, F, 615, WY, f, 'r', ang, bl=1.55, drop=lerp(60, mx, p**1.25), load=ld(F, nm, w, h), sway=.02*math.sin(t*4))
ad(T11, 'wide', ((.60,.40,1.30),(.62,.62,1.22)), fx=[fg(s11)], vig=.4, sfx=[(0,'winch',.8)]+[(D11/3*k-.03,'clank1',.8) for k in (1, 2, 3)])
# 12. Большого нет
T12 = a('n',26.062)-.05
def s12(c, F, t, lt, dur): shade(c, F, 530, RY, 380); derrick(c, F, 530, RY, .80+.05*(1-back(lt/.3)), 'r', 48+10*math.sin(t*1.6), bl=1.45, drop=190, sway=.15*math.sin(t*2.6))
ad(T12, 'roof', ((.5,.42,1.0),(.52,.40,1.08)), fx=[fg(s12)], ui=[confetti(70, .05)], vig=.35, trans='punch', sfx=[(0,'win',.55),(.02,'pop',.6)])
# 13. Но теперь стоит этот
T13 = a('n',28.339)-.08; T13b = a('n',30.402)-.03; T14 = a('n',31.750)+.02
ad(T13, 'roof', ((.52,.44,1.25),(.52,.46,1.75)), fx=[fg(s12)], vig=.6, sfx=[(0,'sting',.35)])
ad(T13b, 'op0', ((.42,.33,1.12),(.41,.30,1.30)), fx=[talk('op')], ui=[SNL], vig=.45, trans='punch', sfx=[(0,'heart',.6),(.9,'heart',.6)])
# 14. Ещё меньше, ещё меньше
T14 = a('n',32.196)-.10; T15 = a('n',33.482)-.08; T16 = a('n',34.554)-.10; T17 = a('n',36.321)-.08
def swap(kb, sb, xb, ks, ss, xs, t0):
    """Маленький ks выскакивает рядом, большой kb по частям уезжает вверх на его тросе"""
    def f(c, F, t, lt, dur):
        q = t-t0; u = back(q/.32); g = ease((q-.55)/.7)
        if g < 1:
            shade(c, F, xb, RY, 458*sb, .5*(1-g)); c.save(); c.translate(-520*g*g, -900*g*g+10*math.sin(q*30)*(0 < g < .3)); derrick(c, F, xb, RY, sb, kb, 48, flip=-1, tilt=-9*g)
            if g > 0: rope(c, xb-20*sb, RY-430*sb, xb+500, RY-1700, 4)
            c.restore()
        if u > .02: shade(c, F, xs, RY, 458*ss*.9); derrick(c, F, xs, RY, ss*u, ks, 55+6*math.sin(t*2.2), flip=1, drop=90*ss, sway=.2*math.sin(t*3))
    return f
ad(T14, 'roof', ((.5,.43,1.06),(.54,.46,1.2)), fx=[fg(swap('r', .80, 390, 'b', .66, 760, T14+.05))], vig=.4, sfx=[(.05,'boing',.6),(.6,'clank1',.7),(.7,'whoosh_big',.4)])
def s15(c, F, t, lt, dur): shade(c, F, 760, RY, 270); derrick(c, F, 760, RY, .66, 'b', 55+6*math.sin(t*2.2), drop=60, sway=.2*math.sin(t*3))
ad(T15, 'roof', ((.68,.47,1.5),(.69,.48,1.9)), fx=[fg(s15)], vig=.6, trans='punch', sfx=[(0,'sting',.3)])
ad(T16, 'roof', ((.54,.45,1.12),(.62,.52,1.75)), fx=[fg(swap('b', .66, 430, 'w', .42, 740, T16+.05))], vig=.4, sfx=[(.05,'boing',.8),(.6,'clank1',.7),(.7,'whoosh_big',.4)])
# 17. Руками
ad(T17, 'hands', ((.5,.52,1.0),(.53,.44,1.22)), ui=[SN], vig=.35, sfx=[(0,'pop',.4),(1.5,'scratch',.4),(2.3,'scratch',.4),(3.0,'clank1',.5)])
# 18. Лифт
T18 = a('n',40.286)-.06; OP = a('n',40.786)-T18
def doors(c, F, sh, lt, dur):
    u = ease((lt-OP)/.75); W2 = 432
    if u >= 1: return
    x0, x1, y0 = 100, 1090, -10
    for sg in (0, 1):
        w = (x1-x0)/2*(1-u); L = x0 if not sg else x1-w; R = skia.Rect.MakeXYWH(L, y0, w, 1960); g = skia.GradientShader.MakeLinear([(L, 0), (L+max(w, 1), 0)], [col('#5d3d22'), col('#8a6038')] if not sg else [col('#80582f'), col('#573820')])
        c.drawRect(R, skia.Paint(AntiAlias=True, Shader=g)); ex = L+w if not sg else L
        for k in range(1, 4): xx = L+w*k/4; c.drawLine(xx, y0, xx, 1960, skia.Paint(Color=col('#2c1a0c', .28), StrokeWidth=3))
        c.drawRect(skia.Rect.MakeXYWH(ex-(12 if not sg else 0), y0, 12, 1960), skia.Paint(Color=col('#241509')))
    if u > 0: F.glow(c, 540, 700, 700, '#ffcf80', .16*(1-u))
    for y in (0, 1): pass
    c.drawRect(skia.Rect.MakeXYWH(x0, -10, x1-x0, 1960), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1920)], [col('#ffd9a0', .20*(1-u)), col('#000000', .38*(1-u))])))
ad(T18, 'ba0', ((.5,.42,1.0),(.5,.40,1.03)), fx=[talk('ba'), doors], vig=.4, sfx=[(OP-.35,'ding',.6),(OP-.1,'lift2',.9)], trans='cut')
GX = a('g',.12)-.12
ad(GX, 'ba0', ((.5,.36,1.12),(.5,.32,1.3)), fx=[talk('ba')], vig=.4)
ad(a('g',1.33)-.04, 'ba0', ((.52,.30,1.65),(.52,.29,1.8)), fx=[talk('ba')], vig=.4, trans='punch', sfx=[(0,'pop',.5)])
LX = a('o',3.08)-.22
ad(LX, 'li0', ((.5,.44,1.0),(.5,.38,1.12)), fx=[talk('li')], vig=.4, sfx=[(0,'thud',.6)])
# 19. Самый большой построил, последним уехал маленький
T19 = a('n',42.125)-.08; T20 = a('n',44.348)-.03; T21 = a('n',46.929)+.02
def s19(c, F, t, lt, dur): shade(c, F, WX, WY, 150); yellow(c, F, WX-40, WY, .42, yaw=.7+.28*ease(lt/dur), tr=.7, drop=150, sway=.06*math.sin(t*2), mh=.66)
ad(T19, 'wide', ((.5,.66,1.65),(.5,.33,1.42)), fx=[fg(s19)], ui=[dust(26, '#ffd890', .5)], vig=.4, trans='cut')
ad(T20, 'exit', ((.5,.44,1.0),(.5,.38,1.20)), ui=[SN], vig=.3, sfx=[(.1,'snowsteps',.55)])
# 20. Опять
T22 = a('o',5.08)-.03
def s21(c, F, t, lt, dur):
    e = 1-eout(lt/.26); y = 1500-900*e; shade(c, F, 890, 1500, 470*(1-.4*e), .65); h = 440; w = h*181/326
    shade(c, F, WX, WY, 10, 0); c.save(); c.translate(890, y); k = 1+.06*math.sin(min(1, max(0, (lt-.26)/.2))*math.pi); c.scale(k, 2-k); pic(c, F, 'house', -w*.72, -h*1.44, w*1.44, h*1.44, '#fff2e2'); yellow(c, F, -20, -h*1.44+34, .36, yaw=.8, flip=-1, tr=.6, drop=80, sway=.3*math.sin(t*9)*math.exp(-lt*2), mh=.55); c.restore()
S.append(Shot(T21, 'wide', ((.60,.46,1.10),(.62,.44,1.16)), fx=[fg(s21)], ui=[caps], vig=.4, sfx=[(.22,'thud',1.0),(.24,'boom',.6)], shake=lambda lt: 3*math.exp(-((lt-.27)*11)**2)))
ad(T22+.10, 'op0', ((.43,.33,1.25),(.42,.29,1.55)), fx=[talk('op')], ui=[SNL], vig=.4, trans='punch', sfx=[(0,'whoosh_big',.4)])
S.sort(key=lambda s: s.t); S[-1].end = DUR
A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920)
def snd(n):
    n = {'creak2': 'creak'}.get(n, n); p = f'{HERE}/snd/{n}.mp3'; return p if os.path.exists(p) else f'{ROOT}/assets/sfx/{n}.mp3'
def do_mix(o):
    film(); m = f'{HERE}/snd/music.mp3'; e = LX+.1
    mixer.mix(o, TL, {k: f'{HERE}/vo/{k}.mp3' for k in 'nog'}, S, DUR, [(m, 0, 0, T13, .62, .02, .12), (m, 27, T14, LX+.15, .55, .05, .06), (m, 36, T19, T21+.15, .7, .15, .10)], snd, gain={'g': 1.1, 'o': 1.05, 'n': 1.05}, cut=('winch', 'heli', 'alarmcar', 'heart', 'snowsteps', 'creak2'))
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=17)
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] in ('--sheet', '--strip'):
        f = film(); ts = [x for s in S for x in (s.t+.1, s.t+(s.end-s.t)*.5, s.end-.06)] if v[1] == '--sheet' else [float(v[3])+(float(v[4])-float(v[3]))*i/11 for i in range(12)]; w = 200 if v[1] == '--sheet' else 300; n = 12 if w == 200 else 6
        if len(v) > 3 and v[1] == '--sheet': ts = ts[int(v[3]):int(v[4])]
        im = Image.new('RGB', (n*w, ((len(ts)+n-1)//n)*w*16//9))
        for i, t in enumerate(ts): im.paste(f.still(t, w=w).resize((w, w*16//9)), (i%n*w, i//n*(w*16//9)))
        im.save(v[2]); print(DUR, [(s.bg, round(s.t, 2), round(s.end-s.t, 2)) for s in S])
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=2, seg=6.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]])
