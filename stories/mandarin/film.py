"""Shorts «Мандарины против башни» (формат 24: спор, ответ меняется дважды). film.py --info | --sheet s.png | --at t f.png | --mix m.m4a | --all out.mp4
Весы собирает код: стойка, коромысло, чаши, стрелка. Масса M(t) задана от реплик, наклон считает пружина, поэтому всё качается само."""
import sys, os, json, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer
LINES = [
 ('n1','n','Что тяжелее: Эйфелева башня или мандарины, которые съедят сегодня ночью?',.12), ('n2','n','Выбирай. Один или два.',.30),
 ('n3','n','Башня. Десять тысяч сто тонн.',.12), ('n4','n','Мандарин. Крупный. Восемьдесят граммов.',.22),
 ('n5','n','Смешно?',.12), ('n6','n','Дадим по одному каждому жителю России.',.30),
 ('n7','n','Три тысячи тонн.',.22), ('n8','n','Семь.',.28), ('n9','n','Десять!',.38), ('n10','n','Одиннадцать тысяч шестьсот!',.03), ('n11','n','Мандарины победили!',.55),
 ('v1','v','Стоп! А вы их с кожурой взвесили?',.72), ('n12','n','Чистим.',.75), ('n13','n','Восемь тысяч шестьсот.',.12), ('n14','n','Башня победила.',.28),
 ('g1','g','Кожуру не выбрасывать!',.03), ('g2','g','Я её на батарею!',.75), ('n15','n','Так с кожурой считается или нет?',1.05)]
CU = json.load(open(f'{HERE}/vo/cues.json')); L = {}; TL = []; q_ = .04
for id_, who, tx_, gap in LINES:
    k = CU[id_]; d = k['out']-k['in']; TL.append((who, k['in'], k['out'], q_)); L[id_] = dict(t=q_, e=q_+d, who=who, w=[(w, b-k['in'], e-k['in']) for w, b, e in k['words']]); q_ += d+gap
DUR = round(q_*30)/30
T = lambda i: L[i]['t']; E = lambda i: L[i]['e']
def W(i, s): return next(T(i)+b for w, b, e in L[i]['w'] if w.lower().startswith(s.lower()))
YEL, WHT, RED, ORG, BLU = '#ffd23a', '#ffffff', '#ff4a3a', '#ff9a1f', '#8fd0ff'
# ---------- время событий
RAIN = E('n6')+.05; TOP = E('n10')-.35; PEEL = T('n12')+.10; PDUR = 1.15; LAND = E('g2')+.42
OFF, ON = W('n15','считается')+.02, W('n15','нет')-.02; EAT = E('n15')+.38
MK = [(0,0), (RAIN,0), (E('n7')-.1,3000), (T('n8')-.05,3600), (E('n8')-.1,7000), (T('n9')-.05,7600), (E('n9')-.1,10000), (T('n10'),10000), (TOP,11600), (PEEL,11600), (PEEL+PDUR,8600), (LAND,8600), (LAND+.05,11600), (OFF,11600), (OFF+.1,8600), (ON,8600), (ON+.05,11600), (EAT,11600), (EAT+.25,0), (99,0)]
def M(t):
    for a, b in zip(MK, MK[1:]):
        if a[0] <= t <= b[0]: return lerp(a[1], b[1], (t-a[0])/max(1e-6, b[0]-a[0]))
    return 0
def tgt(m): return -(1-m/10100)**.42 if m < 10100 else min(1., ((m-10100)/1500)**.5)
TI = []; x_, v_ = -1., 0.
for i in range(int((DUR+1)*240)):
    w_ = 10.5 if i/240 < EAT else 14.; a_ = w_*w_*(tgt(M(i/240))-x_)-2*(.27 if i/240 < EAT else .72)*w_*v_; v_ += a_/240; x_ += v_/240; TI.append(x_)
def tilt(t): return clamp(TI[min(len(TI)-1, max(0, int(t*240)))], -1.18, 1.22)
# ---------- весы
CX, FOOT, BH, PIV, ARM = 540, 1400, 930, 965, 338
def img(c, F, n, x, y, h, rot=0, a=1., ax=.5, ay=1., sx=1.):
    im = F.A.cut(n); w = im.width()*h/im.height(); c.save(); c.translate(x, y); c.rotate(rot); c.scale(sx, 1); c.drawImageRect(im, skia.Rect.MakeXYWH(-w*ax, -h*ay, w, h), MIP, skia.Paint(AntiAlias=True, Alphaf=clamp(a))); c.restore(); return w
def pan_xy(t, s):   # середина дна чаши; s=-1 левая, 1 правая
    a = math.radians(tilt(t)*15); return CX+s*ARM*math.cos(a), PIV+s*ARM*math.sin(a)-118
HEAP = []
for r, n in enumerate((5,6,5,6,5,4,5,4,3,2,1)):
    for i in range(n): HEAP.append(((i-(n-1)/2)*62+(rnd(r*9+i,1)-.5)*10, -r*50-4+(rnd(r*9+i,2)-.5)*8, r*9+i))
NH = len(HEAP); SEQ = sorted(range(NH), key=lambda i: -HEAP[i][1]+30*rnd(i,4))
RT = {}   # когда падает каждый мандарин
for k_, i in enumerate(SEQ):
    m_ = 11600*(k_+1)/NH; t_ = RAIN
    while M(t_) < m_-1 and t_ < TOP: t_ += 1/120
    RT[i] = t_
def fruit(c, F, t):
    px, py = pan_xy(t, 1); py -= 26
    if t < RAIN+.12 or t > EAT+.30:
        q = clamp((t-EAT-.30)/.25) if t > EAT else 1; img(c, F, 'f00', px, py+22, 128*(back(q) if q < 1 else 1), rot=2*math.sin(t*3)); 
        if t < RAIN: return
    ox = px; tb = math.radians(tilt(t)*4)
    for i in sorted(range(NH), key=lambda i: HEAP[i][1]):
        dx, dy, s = HEAP[i]; q = (t-RT[i])/.30
        if q < 0 or t > EAT+.34: continue
        y = py+24+dy-(1-min(q, 1)**2)*900; x = ox+dx+(1-min(q,1))*(rnd(s,5)-.5)*300-dy*tb*.12
        if q >= 1: b = (t-RT[i]-.30); y += 7*math.sin(b*30)*math.exp(-b*11)
        pt = PEEL+(1-(-dy)/520)*.0+(-dy/520)*.75*PDUR; z = 82; n = 'f01' if s % 2 else 'f00'; z = 84 if n == 'f01' else 98; rot = (rnd(s,6)-.5)*50
        if t > pt: u = clamp((t-pt)/.22); n = 'f02' if s % 2 else 'f22'; z = 74+22*math.sin(u*math.pi); rot += 200*(1-u)
        if t > EAT: u = clamp((t-EAT-.25*rnd(s,8))/.10); z *= 1-u; 
        if z > 2: img(c, F, n, x, y, z, rot=rot, ay=.93)
    for i in range(NH):       # кожура летит в снег
        dx, dy, s = HEAP[i]; pt = PEEL+(-dy/520)*.75*PDUR; b = t-pt
        if 0 < b < .95:
            vx = (rnd(s,7)-.35)*520; X = ox+dx+vx*b; Y = py+dy-420*b+1500*b*b
            if Y < 1500: img(c, F, ('f10','f11','f12')[s%3], X, Y, 74, rot=b*400*(rnd(s,9)-.5)*2, ay=.5)
    # кожура вернулась на чашу
    h = None
    if LAND-.28 < t < EAT+.12:
        if t < LAND: h = -(1-((t-LAND+.28)/.28)**2)*1100
        elif OFF <= t < ON+.02: u = clamp((t-OFF)/(ON-OFF)); h = -300*math.sin(math.pi*u)-60*math.sin(math.pi*u)
        else: h = 0
        if t > EAT: h -= ease((t-EAT)/.12)*1500
        top = py-10*50+18; sq = 1-.18*math.exp(-max(0,t-LAND)*9)*math.cos((t-LAND)*26) if t >= LAND else 1
        img(c, F, 'f20', ox, top+h, 215*sq, rot=3*math.sin(t*5))
def dial(c, F, t):
    y0 = FOOT-BH; cx, cy, R = CX, y0+.178*BH, .150*BH; ink = '#1b2233'
    for i in range(-8, 9):
        a = math.radians(i*9.5); r0 = R*(.80 if i % 4 == 0 else .87); co = ORG if i > 0 else BLU if i < 0 else ink
        c.drawLine(cx+math.sin(a)*r0, cy-math.cos(a)*r0, cx+math.sin(a)*R*.95, cy-math.cos(a)*R*.95, skia.Paint(AntiAlias=True, Color=col('#d9780a' if i > 0 else '#2f7fc4' if i < 0 else ink), StrokeWidth=7 if i % 4 == 0 else 4))
    F.text(c, '1', cx-R*.52, cy+R*.30, 58, 'black', '#2f7fc4'); F.text(c, '2', cx+R*.52, cy+R*.30, 58, 'black', '#e8810c')
    a = tilt(t)*66+1.1*math.sin(t*23)*(.4+.6*(1-abs(tilt(t)))); c.save(); c.translate(cx, cy+R*.12); c.rotate(a); p = skia.Path(); p.moveTo(-9, 26); p.lineTo(0, -R*.98); p.lineTo(9, 26); p.close(); c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#d8261c'))); c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#4a0a08'), Style=skia.Paint.kStroke_Style, StrokeWidth=3)); c.restore(); c.drawCircle(cx, cy+R*.12, 15, skia.Paint(AntiAlias=True, Color=col(ink)))
def ground(c, F, x, y, w, h, a=.34):
    p = skia.Paint(AntiAlias=True, Alphaf=a); p.setColorFilter(skia.ColorFilters.Blend(col('#23407a'), skia.BlendMode.kSrcIn)); c.drawImageRect(F.glow_, skia.Rect.MakeXYWH(x-w/2, y-h/2, w, h), LIN, p)
CROWD = [('p3_1',.36,1352,175),('p1_7',.65,1352,190),('p4_7',.045,1392,190),('p2_1',.955,1397,205),('p1_9',.13,1407,205),('p3_4',.245,1412,212),('p2_6',.755,1412,205),('p1_6',.865,1422,185),('p4_0',.06,1494,150),('p4_2',.94,1492,150)]
def people(c, F, t):
    for i, (n, x, y, h) in enumerate(CROWD):
        k = 0
        for a, b, z in ((TOP, T('v1')-.05, 46), (W('n14','Башня'), E('n14')+.2, 20), (LAND, LAND+.5, 34)):
            if a < t < b: k = z*abs(math.sin((t-a)*8.4+i*.9))*min(1, (b-t)*5)
        ground(c, F, x*1080, y, h*.75, 30); img(c, F, n, x*1080, y-k, h, rot=1.2*math.sin(t*1.4+i)+(2.5*math.sin(t*8+i) if k else 0))
def scale(c, F, sh, lt, dur):
    t = sh.t+lt; people(c, F, t)
    if t > PEEL+.3: u = back((t-PEEL-.3)/.9); (img(c, F, 'f20', 745, 1520, 140*u) if t < LAND-.6 and u > 0 else None)
    ground(c, F, CX, FOOT-6, 560, 74, .5); img(c, F, 'body', CX, FOOT, BH); dial(c, F, t)
    a = tilt(t)*15
    for s in (-1, 1):
        x, y = pan_xy(t, s); img(c, F, 'pan', x, y+118, 150)
    im = F.A.cut('beam'); w = ARM*2+58; h = w*.108; c.save(); c.translate(CX, PIV); c.rotate(a); c.drawImageRect(im, skia.Rect.MakeXYWH(-w/2, -h/2, w, h), MIP); c.restore()
    x, y = pan_xy(t, -1); img(c, F, 'tower', x, y-4, 600, rot=tilt(t)*1.5+.25*math.sin(t*2)); fruit(c, F, t)
    for s in (-1, 1): badge(c, F, t, s)
def fmt(v): v = int(round(v/100)*100); return f'{v//1000} {v%1000:03d}' if v >= 1000 else str(v)
def badge(c, F, t, s):
    co = '#2f7fc4' if s < 0 else '#e8810c'; val = None
    if s < 0 and t > W('n3','Десять'): val = '10 100 т'
    if s > 0:
        if W('n4','Восемьдесят') < t < RAIN+.1: val = '80 г'
        elif RAIN+.1 <= t < EAT+.15: val = fmt(M(t))+' т'
        t0 = W('n4','Восемьдесят')
    else: t0 = W('n3','Десять')
    if t > EAT+.15: val = None
    win = (s < 0) == (tilt(t) < 0) and (TOP < t < T('v1') or T('n14') < t < E('n14')+.3)
    x = CX+s*336; y = 1125; w = 78 if not val else font('black', 50).measureText(val)+104; k = 1+.05*math.sin(t*14) if win else 1
    if not val and .3 < t < T('n3'): k = 1+.10*max(0, math.sin((t-W('n2','Один'))*7 - (0 if s < 0 else 2.6))) if t > W('n2','Один') else 1
    c.save(); c.translate(x, y); c.scale(k, k); r = skia.Rect.MakeXYWH(-w/2, -39, w, 78); c.drawRoundRect(r, 39, 39, skia.Paint(AntiAlias=True, Color=col('#0c1226', .90))); c.drawRoundRect(r, 39, 39, skia.Paint(AntiAlias=True, Color=col(YEL if win else co), Style=skia.Paint.kStroke_Style, StrokeWidth=5))
    c.drawCircle(-w/2+39, 0, 32, skia.Paint(AntiAlias=True, Color=col(co))); F.text(c, '1' if s < 0 else '2', -w/2+39, 17, 46)
    if val: F.text(c, val, 34, 18, 50)
    c.restore()
# ---------- толпа, каждому по мандарину
ROW = [(900,205,'p1_8 p4_3 p2_3 p3_7 p1_5 p4_4'), (1090,240,'p4_9 p3_3 p2_7 p1_3 p4_6'), (1290,270,'p2_0 p1_2 p3_0 p2_5 p1_4'), (1500,300,'p4_2 p3_4 p4_1 p1_6')]
def each(c, F, sh, lt, dur):
    t = sh.t+lt; j = 0
    for y, h, s in ROW:
        q = s.split()
        for i, n in enumerate(q):
            x = (i+.5)/len(q)*1080+(rnd(j,1)-.5)*30; b = lt-(.30+rnd(j,3)*1.15); sq = 1-.10*math.exp(-b*10)*math.cos(b*24) if b > 0 else 1
            ground(c, F, x, y, h*.75, 34); img(c, F, n, x, y, h*sq, rot=1.2*math.sin(t*1.5+j)); u = clamp((b+.32)/.32)
            if u > 0: img(c, F, 'f00' if j % 2 else 'f01', x+(6 if j%2 else -4), y-h*sq+10-(1-u*u)*1100-(26*abs(math.sin(b*10))*math.exp(-b*6) if b > 0 else 0), 62+h*.05, rot=8*math.sin(b*12)*math.exp(-max(0,b)*4))
            j += 1
# ---------- надписи
def tx(c, F, s, y, size, co=WHT, u=1., mw=.78):
    while font('black', size).measureText(s) > F.W*mw: size -= 2
    c.save(); c.translate(540, y); c.scale(u, u); F.text(c, s, 0, 0, size, 'black', co, stroke='#0a0c18', sw=size*.22, shadow=1); c.restore()
CAPS = []
for i, l in L.items():
    cur = []; t0 = l['t']
    for w, b, e in l['w']:
        if cur and (len(cur) == 4 or len(' '.join(cur+[w])) > 21):
            tail = [cur.pop()] if len(cur) > 1 and cur[-1].lower() in ('с','их','не','или','на','её','по') else []; CAPS.append((t0, l['e'], ' '.join(cur), l['who'])); cur = tail; t0 = tb if tail else t0
        if not cur: t0 = l['t']+b
        cur.append(w); tb = l['t']+b
        if w[-1] in '.,!?:': CAPS.append((t0, l['e'], ' '.join(cur).rstrip('.,:'), l['who'])); cur = []
def caps(c, F, sh, lt, dur):
    t = sh.t+lt; k = None
    for q in CAPS:
        if q[0] <= t+1e-6: k = q
    if k is None or k is CAPS[0] or k[1] < sh.t: return
    if t < k[1]+.18: tx(c, F, k[2], sh.cy*1920, 58, YEL if k[3] != 'n' else WHT, .82+.18*back((t-k[0])/.16) if t > .3 else 1, mw=.7)
def title(c, F, sh, lt, dur): tx(c, F, 'Что тяжелее?', 250, 88)
def note(s, t0=0., y=1665):
    def f(c, F, sh, lt, dur):
        if lt > t0: F.text(c, s, 540, y, 40, 'bold', WHT, ease((lt-t0)/.2), stroke='#0a0c18', sw=8, shadow=1)
    return f
def laugh(c, F, sh, lt, dur):
    t = sh.t+lt
    for i, (n, x, y, h) in enumerate((('p1_9',.24,1400,640),('p1_6',.76,1400,560),('p4_0',.5,1480,520))):
        ground(c, F, x*1080, y, h*.7, 60); img(c, F, n, x*1080, y-34*abs(math.sin(t*9+i*.8)), h*(1+.02*math.sin(t*18+i)), rot=4*math.sin(t*9+i))
def fish(c, F, sh, lt, dur):
    t = sh.t+lt
    F.sprite(c, Sp('fish_wide', .5, .735, .43, enter='up', talk=[(T('v1'), E('v1'))]), t, lt, dur, 3)
def gran(c, F, sh, lt, dur):
    t = sh.t+lt; c.save(); c.clipRect(skia.Rect.MakeXYWH(215, 180, 640, 922)); g = E('g1')-sh.t
    F.sprite(c, Sp([(0,'g_shout'),(g+.02,'g_point'),(E('g2')-sh.t-.05,'g_smug')], .5, .585, .335, enter='up', shadow=False, talk=[(T('g1'),E('g1')),(T('g2'),E('g2'))]), t, lt, dur, 2); c.restore()
    b = t-(E('g2')-.10)      # швыряет запас кожуры
    if b > 0:
        for i in range(16):
            q = b-.012*i
            if q > 0: img(c, F, ('f10','f11','f12')[i%3], 540+(rnd(i,1)-.5)*900*q*2, 960-560*q+2600*q*q+rnd(i,2)*50, 110+500*q, rot=q*500*(rnd(i,3)-.5)*2, ay=.5)
S = []
def ad(t, bg, cam, fx, cy=.795, **k): k['ui'] = list(k.get('ui', []))+[caps]; k.setdefault('vig', .12); S.append(Shot(max(0, t), bg, cam, fx=fx, **k)); S[-1].cy = cy
FULL = ((.5,.5,1.),(.5,.5,1.03)); FF = ((.5,.5,1.),(.5,.5,1.)); SN = snow(50,.25,.8); SC = [scale]
ad(0, 'yard', ((.5,.5,1.),(.46,.47,1.10)), SC, ui=[SN, title], sfx=[(0,'thud',.6),(.05,'creak',.35)])
ad(W('n1','или')-.02, 'yard', ((.72,.43,1.75),(.78,.42,1.95)), SC, cy=.70, trans='punch', ui=[SN], sfx=[(0,'pop',.7)])
ad(W('n1','которые')-.04, 'yard', ((.5,.55,1.25),(.5,.55,1.12)), SC, ui=[SN], sfx=[(0,'swish',.4)])
ad(T('n2')-.05, 'yard', ((.5,.38,2.5),(.5,.38,2.75)), SC, trans='punch', ui=[SN], sfx=[(0,'ding',.5),(W('n2','Один')-T('n2')+.05,'tick',.9),(W('n2','два')-T('n2')+.05,'tick',.9)])
ad(T('n3')-.12, 'yard', ((.28,.45,1.75),(.27,.36,1.75)), SC, cy=.855, trans='punch', ui=[SN], sfx=[(0,'boom',.5)])
ad(W('n3','Десять')-.04, 'yard', ((.36,.53,1.28),(.40,.53,1.18)), SC, cy=.855, ui=[SN], sfx=[(0,'creak',.4)])
ad(T('n4')-.10, 'yard', ((.79,.41,2.1),(.76,.40,1.85)), SC, cy=.72, trans='punch', ui=[SN], sfx=[(0,'pop',.7),(W('n4','Восемьдесят')-T('n4')+.10,'ding',.4)])
ad(T('n5')-.08, 'yard', ((.5,.55,1.05),(.5,.55,1.15)), [laugh], trans='punch', ui=[SN], sfx=[(0,'boing',.6)])
ad(T('n6')-.10, 'yard', ((.5,.5,1.),(.5,.52,1.05)), [each], ui=[SN, note('146 млн человек, каждому по 80 г', .5, 1690)], sfx=[(0,'swish',.5)]+[(.30+rnd(j,3)*1.15,'pop',.30+.25*rnd(j,4)) for j in range(0, 20, 2)], cy=.835)
rain = lambda a, b, t0, k=.10: [(a+i*k-t0, 'pop', .22+.2*rnd(i,6)) for i in range(int((b-a)/k))]
t_ = RAIN; ad(t_, 'yard', FULL, SC, ui=[SN], sfx=[(0,'riser',.35)]+rain(t_+.2, T('n8')-.1, t_))
t_ = T('n8')-.10; ad(t_, 'yard', ((.74,.36,1.6),(.74,.34,1.7)), SC, trans='punch', ui=[SN], sfx=rain(t_, T('n9')-.1, t_, .08)+[(0,'creak',.4)])
t_ = T('n9')-.10; ad(t_, 'yard', ((.5,.385,2.1),(.5,.385,2.5)), SC, trans='punch', ui=[SN], sfx=[(0,'heart',.8),(.45,'heart',.9)]+rain(t_, T('n10'), t_, .08))
t_ = T('n10')-.12; ad(t_, 'yard', FF, SC, trans='punch', ui=[SN, confetti(80, TOP-t_)], shake=lambda lt, a=TOP-t_+.1: 7*math.exp(-(lt-a)*5) if lt > a else 0, sfx=[(TOP-t_+.08,'thud',1.),(TOP-t_+.15,'win',.6),(TOP-t_+.2,'fireworks',.5)])
ad(T('v1')-.25, 'yard', ((.5,.55,1.25),(.5,.50,1.42)), [fish], trans='punch', ui=[SN], sfx=[(0,'scratch',.9)])
t_ = E('v1')+.12; ad(t_, 'yard', ((.72,.38,1.55),(.72,.38,1.65)), SC, ui=[SN], sfx=[(.05,'tick',.6)])
t_ = T('n12')-.05; ad(t_, 'yard', ((.5,.5,1.06),(.5,.5,1.)), SC, cy=.845, ui=[SN], sfx=[(.1+i*.10,'swish' if i%3==0 else 'pop',.35) for i in range(11)])
t_ = T('n13')-.05; ad(t_, 'yard', ((.5,.385,2.0),(.5,.385,2.2)), SC, trans='punch', ui=[SN], sfx=[(0,'creak',.6)])
t_ = T('n14')-.05; ad(t_, 'yard', ((.5,.5,1.),(.5,.5,1.03)), SC, cy=.85, trans='punch', ui=[SN, note('кожура весит около четверти мандарина', .05, 1710)], sfx=[(0,'thud',.7),(.05,'ding',.5)])
t_ = T('g1')-.20; ad(t_, 'window', ((.5,.40,1.18),(.5,.41,1.30)), [gran], trans='punch', ui=[SN], sfx=[(0,'knock',.5),(E('g2')-t_-.08,'whoosh_big',.6)], cy=.815)
t_ = LAND-.26; ad(t_, 'yard', FF, SC, ui=[SN], shake=lambda lt: 8*math.exp(-(lt-.27)*5) if lt > .27 else 0, sfx=[(.24,'thud',1.),(.28,'boom',.5)])
t_ = T('n15')-.06; ad(t_, 'yard', ((.55,.47,1.10),(.5,.5,1.)), SC, ui=[SN], sfx=[(OFF-t_,'boing',.6),(ON-t_,'thud',.9)]+[(EAT-t_+i*.05,'pop',.4) for i in range(7)]+[(EAT-t_+.32,'ding',.4)])
S.sort(key=lambda s: s.t); S[-1].end = DUR; A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920, fps=30)
def SND(n): return f'{ROOT}/assets/sfx/{n}.mp3'
def do_mix(o):
    film(); m = f'{ROOT}/assets/music/'; ST = T('v1')-.25
    mixer.mix(o, TL, {k: f'{HERE}/vo/{k}.mp3' for k in 'nvg'}, S, DUR, [(m+'quirky.mp3', 0, 0, ST, .75, .05, .04), (m+'sitcom.mp3', 0, T('n12')-.1, DUR, .75, .2, .4)], SND, gain={'v': 1.05, 'g': 1.05}, lufs=-14)
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=17)
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] == '--at': film().still(float(v[2]), v[3], w=None)
    elif v[1] == '--info': print('DUR', DUR); [print(i, round(T(i),2), round(E(i),2)) for i in L]
    elif v[1] == '--sheet':
        f = film(); ts = [float(x) for x in v[3:]] or [x for s in S for x in (s.t+.08, s.t+(s.end-s.t)*.55, s.end-.05)]; im = Image.new('RGB', (9*220, ((len(ts)+8)//9)*392))
        for i, t in enumerate(ts): im.paste(f.still(t, w=220), (i%9*220, i//9*392))
        im.save(v[2]); print('DUR', DUR, len(S))
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=2, seg=8.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]]); [os.remove(v[2]+e) for e in ('.v.mp4', '.v.mp4.txt', '.m4a')]
