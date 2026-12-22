"""Shorts «Не моргай» (новая подача: мини-фильм 9:16 с поворотом). film.py --sheet s.png | --seg a b file | --all out.mp4 | --mix out.m4a"""
import sys, os, json, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer
WJ = {k: [(w['text'], w['start'], w['end']) for w in v if not (w['text'].startswith('[') or w['text'].endswith(']'))] for k, v in json.load(open(f'{HERE}/vo/words.json')).items()}
CL = [('n',.17,1.04,.30),('n',1.68,2.96,.22),('n',3.40,5.55,.72),('n',6.53,7.30,.16),('n',7.67,8.76,.42),('n',9.35,10.07,.18),('n',10.35,11.52,1.45),('n',12.17,13.70,1.25),
      ('g',.03,1.68,.30),('n',14.47,16.86,.28),('g',3.03,4.68,.22),('g',6.17,8.02,.40)]
TL = []; q_ = .04
for s_, i_, o_, g_ in CL: TL.append((s_, i_, o_, q_)); q_ += o_-i_+g_
DUR = round(q_*24)/24
def a(s, x):
    for k, i, o, t in TL:
        if k == s and i-.05 <= x <= o+.05: return t+x-i
    raise ValueError((s, x))
# моменты моргания = смена места тени
B1, B2, B3, B4 = a('n',5.55)+.36, a('n',7.30)+.08, a('n',8.76)+.21, a('n',10.07)+.09
BL = [B1, B2, B3, B4, DUR]
def lids(c, F, sh, lt, dur):
    t = sh.t+lt; u = 0
    for b in BL:
        d = t-b; u = max(u, 1-(abs(d)-.045)/.11 if abs(d) < .155 else 0)
    if u <= 0: return
    u = ease(min(1, u)); W, H = F.W, F.H; P = skia.Paint(AntiAlias=True, Color=col('#04050a'))
    for sg in (0, 1):
        e = lerp(-.12, .56, u)*H; m = lerp(-.30, .52, u)*H; p = skia.Path(); y = (lambda v: v) if not sg else (lambda v: H-v)
        p.moveTo(-10, y(-20)); p.lineTo(-10, y(e)); p.quadTo(W/2, y(2*m-e if u < .99 else e), W+10, y(e)); p.lineTo(W+10, y(-20)); p.close(); c.drawPath(p, P)
CAPS = []
def _caps():
    for s, i, o, t in TL:
        cur, t0 = [], 0
        for w, b, e in WJ[s]:
            if not (i-.06 <= b <= o): continue
            if cur and (len(cur) == 3 or len(' '.join(cur+[w])) > 15): CAPS.append((t0, ' '.join(cur), s)); cur = []
            if not cur: t0 = max(0, t+b-i) if t > .1 else (0 if b < .5 else t+b-i)
            cur.append(w)
            if w[-1] in '.!?,': CAPS.append((t0, ' '.join(cur).rstrip('.,'), s)); cur = []
        if cur: CAPS.append((t0, ' '.join(cur).rstrip('.,'), s))
_caps(); ENDS = {round(t+o-i, 2) for s, i, o, t in TL}
def caps(c, F, sh, lt, dur):
    t = sh.t+lt; k = None
    for j, (t0, tx, s) in enumerate(CAPS):
        if t0 <= t: k = j
    if k is None: return
    t0, tx, s = CAPS[k]; stop = min([e for e in ENDS if e > t0] or [DUR])+.22
    if t > stop: return
    g = s == 'g'; size = 122 if not g else 138; y = F.H*(.17 if t < 1.1 else .775 if sh.bg == 'yard' else .735)
    if tx == 'Не моргай' and t < 1.2: size = 176; tx = 'НЕ МОРГАЙ'
    while font('black', size).measureText(tx) > F.W*.86: size -= 5
    u = back((t-t0)/.16) if t0 > .1 else 1; c.save(); c.translate(F.W/2, y); c.scale(.8+.2*u, .8+.2*u); 
    if g: c.rotate(-3)
    F.text(c, tx, 0, 0, size, 'black', '#ffd23a' if g else '#ffffff', stroke='#0a0c18', sw=size*.2, shadow=1); c.restore()
S = []
def ad(t, *p, **k): k['ui'] = list(k.get('ui', []))+[caps, lids]; S.append(Shot(t, *p, **k))
def shadow(x, y, h, eyes=1., sway=1., t_eye=0., im_='shadow'):
    """Тень с горящими глазами: стоит неподвижно"""
    def f(c, F, sh, lt, dur):
        T = sh.t+lt; im = F.A.cut(im_); H = h*1920; W = im.width()*H/im.height(); X, Y = x*1080+math.sin(T*.8)*2*sway, y*1920
        p = skia.Paint(AntiAlias=True, Alphaf=.75); p.setColorFilter(skia.ColorFilters.Blend(skia.ColorBLACK, skia.BlendMode.kSrcIn)); c.drawImageRect(F.glow_, skia.Rect.MakeXYWH(X-W*.7, Y-H*.05, W*1.4, H*.1), LIN, p)
        c.save(); c.translate(X, Y); c.scale(1, 1+.004*math.sin(T*2)); c.drawImageRect(im, skia.Rect.MakeXYWH(-W/2, -H, W, H), MIP, skia.Paint(AntiAlias=True))
        a_ = eyes*ease((lt-t_eye)/.25)
        if a_ > 0:
            for rx in (.418, .572): F.glow(c, (rx-.5)*W, -H*(1-.147), W*.11, '#ffffff', .55*a_); c.drawOval(skia.Rect.MakeXYWH((rx-.5)*W-W*.027, -H*(1-.147)-W*.034, W*.054, W*.068), skia.Paint(AntiAlias=True, Color=col('#ffffff', a_)))
        c.restore()
    return f
def cone(x, y, r, a_=.3, c_='#ffd890'): return lamp(x, y, r, c_, a_, .35)
def feet(knock=None):
    def f(c, F, sh, lt, dur):
        P = skia.Paint(AntiAlias=True, Color=col('#0a0508')); 
        for i, x in enumerate((.40, .545)):
            c.drawRect(skia.Rect.MakeXYWH(x*1080, .6985*1920, 74, 16), P); p = skia.Path(); X = x*1080; p.moveTo(X, .708*1920); p.lineTo(X+74, .708*1920); d = -60 if i == 0 else 60; p.lineTo(X+74+d+20, 1920); p.lineTo(X+d-20, 1920); p.close()
            c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#05030a', .55), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
    return f
def peep(c, F, sh, lt, dur):
    W, H = F.W, F.H; r = W*.47*(1+.012*math.sin(lt*7)); p = skia.Path(); p.addRect(skia.Rect.MakeWH(W, H)); p.addCircle(W/2, H*.45, r); p.setFillType(skia.PathFillType.kEvenOdd)
    c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#030308'))); 
    for k, (w_, al) in enumerate(((90,.55),(46,.6),(16,.9))): c.drawCircle(W/2, H*.45, r-w_*.25, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w_, Color=col('#030308', al), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)))
    c.drawCircle(W/2, H*.45, r+8, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7, Color=col('#b98a3a')))
def opening(t0, d):
    def f(c, F, sh, lt, dur):
        u = clamp((lt-t0)/d)
        if u <= 0: return
        w_ = (u**1.6)*.45*1080; x = .277*1080; y0, y1 = .082*1920, .706*1920; c.drawRect(skia.Rect.MakeLTRB(x, y0, x+w_, y1), skia.Paint(AntiAlias=True, Color=col('#fff0c0'), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
        p = skia.Path(); p.moveTo(x, y1); p.lineTo(x+w_, y1); p.lineTo(x+w_*3.2, 1920); p.lineTo(x-w_*1.2, 1920); p.close(); c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#ffe6a0', .5), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 20)))
        F.glow(c, x+w_/2, .4*1920, 300+1300*u, '#ffd070', .3+.6*u)
    return f
E1 = 1.0
ad(0, 'yard', ((.5,.44,1.35),(.5,.44,1.62)), fx=[cone(.495,.30,.33,.30), shadow(.545,.572,.155,1.,t_eye=-1)], ui=[snow(70,.25,.7)], sfx=[(0,'sting',.35),(1.1,'snowsteps',.10)], vig=.7)
ad(a('n',3.40)-.05, 'face', ((.5,.44,1.0),(.5,.42,1.10)), trans='punch', sfx=[(0,'heart',.8),(.85,'heart',.8)], vig=.6)
ad(a('n',4.5), 'yard', ((.5,.44,1.62),(.5,.45,1.95)), fx=[cone(.495,.30,.33,.30), shadow(.545,.572,.155,1.)], ui=[snow(70,.25,.7)], vig=.75, sfx=[(0,'heart',.8)])
ad(B1, 'yard', ((.5,.55,1.12),(.5,.55,1.2)), fx=[cone(.495,.30,.33,.30), shadow(.5,.83,.40,1.)], ui=[snow(70,.25,.7)], vig=.7, sfx=[(-.05,'sting',.8),(.1,'boom',.4)])
ad(B2, 'stairs', ((.55,.34,1.25),(.53,.34,1.4)), fx=[cone(.505,.13,.32,.30), shadow(.60,.468,.265,1.)], vig=.7, sfx=[(-.05,'sting',.7),(.05,'boom',.4)])
ad(B3, 'stairs', ((.5,.47,1.05),(.5,.44,1.2)), fx=[cone(.505,.13,.32,.25), shadow(.5,.90,.66,1.)], vig=.8, shake=.5, sfx=[(-.05,'sting',.9),(.0,'boom',.6)])
ad(B4, 'door', ((.5,.5,1.02),(.5,.52,1.16)), fx=[feet()], vig=.6, sfx=[(-.05,'sting',.5)])
KN = a('n',11.52)+.12
ad(KN, 'door', ((.5,.42,1.3),(.5,.38,1.5)), fx=[feet()], vig=.6, shake=lambda lt: 5.*max(math.exp(-((lt-x)*14)**2) for x in (.06,.5,.95)), sfx=[(-1.04,'knock',1.5)])
ad(KN+.98, 'face', ((.5,.44,1.35),(.5,.43,1.6)), trans='punch', vig=.7, sfx=[(0,'heart',.9)])
ad(a('n',12.17)-.05, 'stairs', ((.57,.36,1.5),(.535,.435,3.4)), fx=[cone(.505,.13,.32,.3), shadow(.60,.468,.27,1.,im_='shadow2')], ui=[peep], vig=0, sfx=[(0,'boom',.35)])
OP = a('n',13.70)+.06; G0 = a('g',.05)
ad(OP, 'door', ((.5,.46,1.05),(.5,.44,1.25)), fx=[feet(), opening(.25, G0-OP-.25)], vig=.5, sfx=[(0,'creak',1.2)], shake=.4)
SH = '#fff4e4'
ad(G0-.02, 'open', ((.5,.46,1.0),(.5,.46,1.06)), sp=[Sp('granny_2',.475,.80,.60,enter='pop',talk=[(0,1.6)],shake=.0015)], trans='flash', shake=lambda lt: 2.5*max(0, .5-lt), sfx=[(-.03,'scratch',.8),(.05,'boom',.7)], vig=.25)
ad(a('g',.98), 'open', ((.47,.36,1.75),(.47,.35,2.0)), sp=[Sp('granny_2',.475,.80,.60,talk=[(0,1.)],shake=.002)], trans='punch', sfx=[(0,'boing',.5)], vig=.25)
ad(a('n',14.47)-.12, 'hat', ((.5,.46,1.32),(.5,.47,1.0)), trans='punch', vig=.25, sfx=[(0,'pop',.7),(1.25,'ding',.4)])
ad(a('g',3.03)-.1, 'open', ((.5,.42,1.15),(.5,.38,1.55)), sp=[Sp('granny_3',.48,.86,.70,talk=[(.1,1.8)])], trans='punch', vig=.3, sfx=[(0,'whoosh_big',.6),(.1,'boom',.5)])
ad(a('g',6.17)-.08, 'open', ((.44,.38,1.9),(.42,.375,2.6)), sp=[Sp('granny_3',.48,.86,.70,talk=[(0,2)],shake=.0012)], trans='punch', vig=.4, sfx=[(0,'thud',.7),(.55,'boom',.4),(1.0,'boom',.5)])
S.sort(key=lambda s: s.t); S[-1].end = DUR
A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920)
def snd(n): return f'{ROOT}/assets/sfx/{n}.mp3'
def do_mix(o):
    film(); m = f'{ROOT}/assets/music/story/'
    mixer.mix(o, TL, {'n': f'{HERE}/vo/n.mp3', 'g': f'{HERE}/vo/g.mp3'}, S, DUR, [(m+'m_horror.mp3', 20-(G0-.05), 0, G0-.05, .8, .02, .03), (m+'m_fun.mp3', .0, a('g',1.68), DUR, .8, .05, .25)], snd, gain={'g': 1.15, 'n': 1.05})
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=17)
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] == '--sheet':
        f = film(); ts = [x for s in S for x in (s.t+.17, s.t+(s.end-s.t)*.7)]; im = Image.new('RGB', (9*216, ((len(ts)+8)//9)*384))
        for i, t in enumerate(ts): im.paste(f.still(t, w=216), (i%9*216, i//9*384))
        im.save(v[2]); print(DUR, [(s.bg, round(s.t, 2)) for s in S]); print(CAPS)
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=2, seg=6.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]])
