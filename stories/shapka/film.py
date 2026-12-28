"""Shorts «Найди, кто без шапки» (загадка на внимательность, рисованный). film.py --sheet s.png | --at t f.png | --seg a b file | --all out.mp4 | --mix out.m4a
Голос: готовые записи Babushka Valya (short_blink, drob) и Denis (drob): 28.12 ElevenLabs не оплачен.
40 разных жителей в шапках и один без (HERO). Толпу собирает код из ROWS."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer
YEL, WHT, RED = '#ffd23a', '#ffffff', '#ff5a4a'
# ---- время
T0 = 1.80; TS = 10.; STOP = T0+TS; HA = STOP+1.45; HV = HA+.22; HON = HV+1.50; B2 = HA+2.95; T2 = B2+.35; ST2 = T2+3.0
GP = ST2+.05; KN = GP+1.98; ASK = KN+.28; LIFT = ASK+2.75; DUR = round((LIFT+.42)*24)/24
TL = [('g',.03,1.70,.06), ('n',9.70,10.14,STOP+.02), ('g',6.17,8.24,HV), ('g',3.03,4.70,GP+.12), ('g2',8.56,9.48,ASK), ('g2',10.36,11.0,ASK+1.02), ('g2',11.15,11.86,ASK+1.80)]
# ---- толпа: ряды сзади наперёд, у = ноги
ROWS = [(.292,.112,'p1_7 p2_8 p1_5 p4_3 p2_1 p1_8'), (.365,.122,'p3_6 p4_9 p2_3 p1_2 p3_7 p4_4'), (.443,.134,'p2_5 p4_8 p3_3 p2_2 p3_8'), (.528,.146,'p1_3 p2_6 p4_6 p1_1 p2_0'),
        (.617,.157,'p3_9 p2_9 p1_6 p3_0 p4_7'), (.710,.168,'p4_1 p2_7 p4_5 p3_2 p1_0'), (.812,.180,'p3_5 p1_9 p3_1 p2_4'), (.925,.194,'p4_2 p3_4 p1_4 p4_0')]
CR = []
for r, (y, h, s) in enumerate(ROWS):
    q = s.split(); n = len(q)
    for i, p in enumerate(q):
        x = (i+.5)/n+(.030 if r%2 else -.030)*(n < 6 or 0)+(rnd(r*7+i, 5)-.5)*.022; yy = y+(rnd(r*7+i, 6)-.5)*.012
        CR.append(dict(p=p, x=x, y=yy, h=h, s=r*7+i))
HERO = dict(p='HERO', x=.650, y=.400, h=.121, s=99); CR.insert(12, HERO)   # выглядывает из-за дворничихи
HX, HY, HH = HERO['x'], HERO['y'], HERO['h']
def hop(t, x, y, ev):
    """подпрыгивания: ev = (время, сила, скорость волны, откуда x,y)"""
    v = 0
    for t0, k, sp, ox, oy in ev:
        q = t-t0-math.hypot((x-ox), (y-oy)*1.6)*sp
        if 0 < q < .34: v += k*math.sin(q/.34*math.pi)
    return v
EV = [(.12,.016,.10,.5,1.), (T0+3.3,.013,1.1,0,.6), (T0+7.0,.013,1.1,1,.6), (B2+.02,.014,.15,.5,1.)]
def crowd(pose='h_eat', dim=0., back=0):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt; dk = dim(T) if callable(dim) else dim
        for pas in ((0, 1) if dk > 0 else (0,)):
            if pas: c.drawRect(skia.Rect.MakeXYWH(-200, -200, 1500, 2400), skia.Paint(Color=col('#0a1024', dk)))
            for k in CR:
                me = k is HERO
                if pas and not me or back and (me or k['y'] > .46): continue
                po = (pose(T) if callable(pose) else pose) if me else k['p']; im = F.A.cut(po)
                H = k['h']*1920*({'h_eat':727,'h_shock':723,'h_hat':757,'h_shrug':736}[po]/720 if me else (im.height()/RAW[po])/400*0+PX[po]/400); W = im.width()*H/im.height()
                X, Y = k['x']*1080, k['y']*1920; u = hop(T, k['x'], k['y'], EV)*1920; s = k['s']
                p = skia.Paint(AntiAlias=True, Alphaf=.30); p.setColorFilter(skia.ColorFilters.Blend(col('#23407a'), skia.BlendMode.kSrcIn)); c.drawImageRect(F.glow_, skia.Rect.MakeXYWH(X-W*.6, Y-H*.06, W*1.2, H*.12), LIN, p)
                br = math.sin(T*(1.7+rnd(s,1)*.9)+s*2.1); c.save(); c.translate(X, Y-u); c.rotate(1.1*math.sin(T*(.8+rnd(s,2)*.8)+s)); c.scale(1-.004*br, 1+.010*br); c.drawImageRect(im, skia.Rect.MakeXYWH(-W/2, -H, W, H), MIP); c.restore()
    return f
PX = {}; RAW = {}
for k in CR:
    if k['p'] != 'HERO': PX[k['p']] = Image.open(find(f'{HERE}/cut', k['p'])).height; RAW[k['p']] = 1
# ---- надписи
def tx(c, F, s, y, size, co=WHT, u=1., a=1., mw=.86):
    while font('black', size).measureText(s) > F.W*mw: size -= 2
    c.save(); c.translate(540, y); c.scale(u, u); F.text(c, s, 0, 0, size, 'black', co, a, stroke='#0a0c18', sw=size*.22, shadow=1); c.restore()
def bar(c, F, u, y, n):
    w = 560; x = 540-w/2-40; co = '#59e08a' if u > .55 else YEL if u > .3 else RED; P = lambda q, a=1.: skia.Paint(AntiAlias=True, Color=col(q, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(x-7, y-7, w+14, 38), 19, 19, P('#0a0c18', .85)); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, 24), 12, 12), True); c.drawRect(skia.Rect.MakeXYWH(x, y, w*u, 24), P(co)); c.restore()
    F.text(c, str(n), x+w+62, y+32, 60, 'black', co, stroke='#0a0c18', sw=13, shadow=1)
def ui(c, F, sh, lt, dur):
    T = sh.t+lt
    if T < STOP:
        tx(c, F, 'Кто без шапки?', 210, 90)
        if T >= T0-.1: r = clamp((STOP-T)/TS); bar(c, F, r, 250, max(1, math.ceil(STOP-T-1e-6)) if T >= T0 else 10)
        h = T0+5.4
        if h <= T < h+2.6: tx(c, F, 'подсказка: он жуёт', 356, 54, YEL, back((T-h)/.2))
    elif T < HA: tx(c, F, 'Вот он!', 330, 88, YEL, back((T-STOP-.12)/.2) if T > STOP+.12 else 0)
    if B2 <= T < ST2:
        tx(c, F, 'Без шапки ещё один', 210, 84, WHT, back((T-B2)/.2))
        if T >= T2-.2: bar(c, F, clamp((ST2-T)/3.), 250, max(1, min(3, math.ceil(ST2-T-1e-6))))
CAPS = [(.0,1.95,'Ты почему без шапки?!'), (HV,HV+.95,'А ну, быстро'), (HV+.98,HV+2.3,'шапку надел!'), (GP+.12,GP+.98,'А ты чего'), (GP+.80,KN+.05,'раздетый сидишь?')]
def caps(c, F, sh, lt, dur):
    T = sh.t+lt; q = None
    for k in CAPS:
        if k[0] <= T < k[1]: q = k
    if q: tx(c, F, q[2], .79*1920, 60, YEL, .8+.2*back((T-q[0])/.16) if T > .1 else 1, mw=.7)
# ---- герои поверх толпы (координаты экрана)
def scr(p, x, y, h, a=0, talk=(), rot=0, wob=1, ent=None, ex=None):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt; im = F.A.cut(p); H = h*1920; W = im.width()*H/im.height(); dy = 0; sy = 1; r = rot
        if ent is not None: dy += (1-back((T-ent)/.3))*900
        if ex is not None and T > ex: dy += ease((T-ex)/.28)*1100
        for i, o in talk:
            if i <= T <= o: b = abs(math.sin((T-i)*8.5)); sy = 1+.016*b; r += math.sin((T-i)*5.1)*.8
        c.save(); c.translate(x*1080, y*1920+dy); c.rotate(r+.5*math.sin(T*1.6)); c.scale(1, sy*(1+.004*math.sin(T*2.)))
        c.drawImageRect(im, skia.Rect.MakeXYWH(-W/2, -H, W, H), MIP, skia.Paint(AntiAlias=True, ImageFilter=skia.ImageFilters.DropShadow(0, 10, 16, 16, col('#0a1230', .45)))); c.restore()
    return f
def ring(c, F, sh, lt, dur):
    u = eout((lt-.12)/.35)
    if u <= 0: return
    X, Y, R = HX*1080, (HY-HH*.80)*1920, HH*1920*.36; p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(X-R, Y-R, 2*R, 2*R), -100, 359.9*u)
    for w, q in ((11, '#0a0c18'), (6, RED)): c.drawPath(p, skia.Paint(AntiAlias=True, Color=col(q), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap))
def knit(c, F, sh, lt, dur):
    T = sh.t+lt; dn = back((T-KN)/.30); up = ease((T-LIFT)/.34)
    y = (dn-1)*2050-up*2150; im = F.A.bg('knit')
    if T < KN: return
    if up >= 1: return
    c.save(); c.translate(0, y+6*math.sin(T*2.2)); c.drawImageRect(im, skia.Rect.MakeXYWH(-60, -210, 1200, 2133+60), LIN)
    # отворот снизу
    R = skia.Rect.MakeXYWH(-60, 1935, 1200, 70); c.drawRect(R, skia.Paint(Color=col('#6d0a10'))); c.restore()
    if T >= ASK-.02 and T < LIFT+.02:
        tx(c, F, 'За сколько секунд нашёл?', 850, 72, WHT, back((T-ASK+.02)/.2))
        if T >= ASK+1.0: tx(c, F, 'Пиши число', 965, 84, YEL, back((T-ASK-1.0)/.2))
S = []
def ad(t, *p, **k): k['ui'] = [snow(46,.25,.8)]+list(k.get('ui', []))+[ui, caps]; k.setdefault('vig', .16); S.append(Shot(t, *p, **k))
FULL = ((.5,.5,1.0),(.5,.5,1.0)); C0 = scr('granny_2', .5, 1.15, .66, talk=[(.05,1.7)], ex=1.62)
tick = [(T0+i-0, 'tick', .5+.05*i) for i in range(10)]+[(STOP-2.5+i, 'tick', .8) for i in range(3)]
ad(0, 'yard', FULL, fx=[crowd()], ui=[C0], shake=lambda lt: 2.2*max(0, .5-lt), sfx=[(0,'boom',.45),(1.62,'swish',.6)]+[(a, n, v) for a, n, v in tick]+[(T0+3.3,'swish',.4),(T0+5.4,'pop',.7),(T0+7.0,'swish',.4),(T0+8.2,'heart',.6),(T0+9.2,'heart',.8)])
zc = (HX, HY-HH*.62)
ad(STOP, 'yard', ((zc[0],zc[1],2.9),(zc[0],zc[1],3.4)), fx=[crowd(lambda T: 'h_eat' if T < STOP+.55 else 'h_shock', dim=.62), ring], trans='punch', sfx=[(0,'sting',.7),(.12,'pencil',.6),(.55,'boing',.8)], vig=.4)
def hat_scene(c, F, sh, lt, dur):
    T = sh.t+lt; on = T >= HON; q = T-HON
    k = Sp('h_shock' if not on else 'h_hat' if q < .62 else 'h_shrug', .70, .80, .47 if not on else .492 if q < .62 else .478, shake=.0015 if not on else 0, rot=0); k.shadow = True
    c.save()
    if on and q < .3: c.translate(.70*1080, .80*1920); z = math.sin(q/.3*math.pi); c.scale(1+.10*z, 1-.13*z); c.translate(-.70*1080, -.80*1920)
    F.sprite(c, k, T, 9., 9., 3); c.restore()
    F.sprite(c, Sp('granny_3' if T < HV+1.0 or q > .45 else 'granny_2', .285, .80, .50, talk=[(0,HV+2.05-sh.t)]), T, lt, 9., 1)
    if on and q < .4:
        for i in range(12): a = i*math.pi/6; r = 150+520*eout(q/.4); c.drawCircle(.70*1080+math.cos(a)*r, .40*1920+math.sin(a)*r*.7, 13*(1-q/.4), skia.Paint(AntiAlias=True, Color=col('#ffffff')))
ad(HA, 'yard', ((.5,.60,1.06),(.5,.58,1.16)), fx=[crowd(back=1), hat_scene], trans='punch', shake=lambda lt: 3.5*max(0, .3-abs(lt-(HON-HA))), sfx=[(0,'whoosh_big',.5),(HON-HA-.02,'thud',1.),(HON-HA+.04,'pop',.8),(HON-HA+.62,'boing',.5)])
ad(B2, 'yard', FULL, fx=[crowd('h_shrug')], trans='punch', sfx=[(0,'ding',.6),(T2-B2,'tick',.9),(T2-B2+1,'tick',.9),(T2-B2+1.6,'heart',.7),(T2-B2+2,'tick',1.),(T2-B2+2.5,'tick',1.)])
ad(GP, 'yard', ((.5,.62,1.5),(.5,.62,1.6)), fx=[crowd('h_shrug', dim=.0)], ui=[scr('granny_3', .5, 1.36, 1.02, talk=[(GP+.12,GP+1.8)]), knit], trans='punch', shake=lambda lt: 2.5*max(0, .4-lt), sfx=[(0,'sting',.7),(.05,'boom',.6),(KN-GP-.12,'swish',.8)], vig=.3)
def back0(c, F, sh, lt, dur):   # под шапкой уже первый кадр, стык по кругу
    crowd()(c, F, sh, lt, dur)
ad(KN+.30, 'yard', FULL, fx=[back0], ui=[scr('granny_2', .5, 1.15, .66), lambda c, F, sh, lt, dur: tx(c, F, 'Кто без шапки?', 210, 90), knit], sfx=[(0,'thud',.8),(ASK+1.0-KN-.30,'pop',.6),(LIFT-KN-.30,'swish',.9)])
S.sort(key=lambda s: s.t); S[-1].end = DUR
A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920)
def snd(n): return f'{ROOT}/assets/sfx/{n}.mp3'
def do_mix(o):
    film(); m = f'{ROOT}/assets/music/'
    mixer.mix(o, TL, {k: f'{HERE}/vo/{k}.mp3' for k in ('g','g2','n')}, S, DUR, [(m+'quirky.mp3', 0, .9, STOP, .75, .3, .05), (m+'sitcom.mp3', 0, HON+.1, ST2, 1.3, .1, .05), (m+'quirky.mp3', 0, KN+.3, DUR, .6, .1, .2)], snd, gain={'g': 1.15, 'g2': 1.1, 'n': 1.05}, lufs=-13.2)
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=17)
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] == '--at': film().still(float(v[2]), v[3], w=1080)
    elif v[1] == '--sheet':
        f = film(); ts = [0,.8,1.75,T0+1,T0+4,T0+6,STOP-.3,STOP+.3,STOP+1.2,HA+.3,HV+1.3,HON+.15,HON+1,B2+.6,ST2-.3,GP+.4,GP+1.5,KN+.12,ASK+.5,ASK+1.6,LIFT+.15,DUR-.03]; im = Image.new('RGB', (8*240, 3*427))
        for i, t in enumerate(ts): im.paste(f.still(t, w=240), (i%8*240, i//8*427))
        im.save(v[2]); print(DUR)
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=2, seg=6.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]])
