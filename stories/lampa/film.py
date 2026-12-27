"""Shorts «Соврал, погасла» (формат 15: мир с одним странным правилом). film.py --info | --sheet s.png | --at t f.png | --mix m.m4a | --all out.mp4
ГОЛОС: пока нет vo/cues.json, длины реплик черновые (по числу букв) и звук без голоса. После озвучки: python3 voice.py, и весь монтаж сам встаёт по голосу."""
import sys, os, json, math, re; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer
# (имя, кто, текст, пауза после)
LINES = [
 ('n1','n','В нашем дворе у каждого над головой лампочка.',.10), ('n2','n','Соврал, погасла.',.42),
 ('s1','s','Рыба свежая!',.62), ('d1','d','Уже выхожу!',.65),
 ('n3','n','Дядя Витя рыбак.',.12), ('n4','n','Третий год ходит в темноте.',.50),
 ('n5','n','А мамина не гасла никогда.',.32), ('n6','n','Только вечером. Один раз.',.42),
 ('n7','n','Думал, контакт отходит. Подкрутил.',.45), ('n8','n','Назавтра опять.',.48),
 ('n9','n','На третий день я не стал чинить.',.22), ('n10','n','Стал слушать.',.60),
 ('m1','m','Да не устала я.',1.40), ('n11','n','Я ничего не сказал.',.45),
 ('n12','n','Помыл посуду.',.80), ('n13','n','Криво.',.62),
 ('n14','n','Уложил брата.',.85), ('n15','n','Он уложил меня.',.80),
 ('n16','n','Утром мама вышла на кухню.',.35), ('m2','m','Выспалась.',.80), ('n17','n','Горит.',.70),
 ('n18','n','А теперь ты.',.25), ('n19','n','Скажи вслух: у меня всё хорошо.',1.45), ('n20','n','Горит?',.75)]
CU = json.load(open(f'{HERE}/vo/cues.json')) if os.path.exists(f'{HERE}/vo/cues.json') else None
L = {}; TL = []; q_ = .05
for id_, who, tx, gap in LINES:
    if CU: k = CU[id_]; d = k['out']-k['in']; ws = [(w, b-k['in'], e-k['in']) for w, b, e in k['words']]; TL.append((who, k['in'], k['out'], q_))
    else:
        d = .18+len(tx)/15.6; n = len(tx); p = 0; ws = []
        for w in tx.split(): ws.append((w, d*p/n, d*(p+len(w))/n)); p += len(w)+1
    L[id_] = dict(t=q_, e=q_+d, who=who, tx=tx, w=ws); q_ += d+gap
DUR = round(q_*30)/30
def T(i): return L[i]['t']
def E(i): return L[i]['e']
def W(i, s):
    for w, b, e in L[i]['w']:
        if w.lower().startswith(s.lower()): return T(i)+b
    raise KeyError((i, s))
YEL, WHT = '#ffd23a', '#ffffff'
CAPS = []
for i, l in L.items():
    cur = []; t0 = 0
    for w, b, e in l['w']:
        if cur and (len(cur) == 4 or len(' '.join(cur+[w])) > 21): 
            tail = [cur.pop()] if len(cur) > 1 and cur[-1].lower() in ('у','в','на','не','и','а','я') else []; CAPS.append((t0, l['e'], ' '.join(cur), l['who'])); cur = tail
            if tail: t0 = tb
        if not cur: t0 = l['t']+b if l['t']+b > .1 else 0
        cur.append(w); tb = l['t']+b
        if w[-1] in '.,!?:': CAPS.append((t0, l['e'], ' '.join(cur).rstrip('.,:'), l['who'])); cur = []
def caps(c, F, sh, lt, dur):
    t = sh.t+lt; k = None
    for q in CAPS:
        if q[0] <= t+1e-6: k = q
    if k is None or t > k[1]+.24: return
    t0, _, tx, who = k; size = 58
    while font('black', size).measureText(tx) > F.W*.7: size -= 2
    u = back((t-t0)/.16) if t0 > .1 else 1; c.save(); c.translate(F.W/2, F.H*getattr(sh, 'cy', .765)); c.scale(.82+.18*u, .82+.18*u); F.text(c, tx, 0, 0, size, 'black', YEL if who != 'n' else WHT, stroke='#0a0c18', sw=size*.2, shadow=1); c.restore()
# ---------- лампочка
def level(t, ev):
    """ev: [(время, 1|0)], до первого события горит обратное первому"""
    v = 1-ev[0][1] if ev else 1
    for a, s in ev:
        q = t-a
        if q < 0: break
        if s == 0: v = (0 if q > .20 or .04 < q < .09 else .55*(1-q/.2)) if v else 0
        else: v = 1 if q > .30 else (.8 if q < .05 or .11 < q < .17 or q > .24 else .1)
    return v
def bulb(c, F, x, y, r, lv, t, seed=0, sway=1., cord=None):
    """x,y: центр колбы в пикселях мира. Провод уходит вверх и растворяется"""
    H = cord or r*7; ang = (math.sin(t*1.5+seed*1.7)*2.6+math.sin(t*2.3+seed)*1.1)*sway; ink = '#1c1420'
    c.save(); c.translate(x, y-H); c.rotate(ang); c.translate(0, H)
    if lv > 0: F.glow(c, 0, 0, r*7.5, '#ff9a34', .34*lv); F.glow(c, 0, 0, r*3.4, '#ffc45a', .62*lv)
    sh = skia.GradientShader.MakeLinear([skia.Point(0, -H), skia.Point(0, -r*1.9)], [col('#15121c', 0), col('#15121c', 1)]); c.drawLine(0, -H, 0, -r*1.8, skia.Paint(AntiAlias=True, Shader=sh, StrokeWidth=max(3, r*.14)))
    p = skia.Path(); p.moveTo(-r*.40, -r*1.25); p.cubicTo(-r*.42, -r*.85, -r, -r*.62, -r, r*.08); p.cubicTo(-r, r*.66, -r*.55, r*1.05, 0, r*1.05); p.cubicTo(r*.55, r*1.05, r, r*.66, r, r*.08); p.cubicTo(r, -r*.62, r*.42, -r*.85, r*.40, -r*1.25); p.close()
    mix = lambda a, b: '#%02x%02x%02x' % tuple(int(lerp(int(a[i:i+2], 16), int(b[i:i+2], 16), lv)) for i in (1, 3, 5))
    g = skia.GradientShader.MakeRadial(skia.Point(0, 0), r*1.15, [col(mix('#59637a', '#fffbe0')), col(mix('#475066', '#ffe27a')), col(mix('#343c52', '#ffb43c'))], [0, .55, 1])
    c.drawPath(p, skia.Paint(AntiAlias=True, Shader=g, Alphaf=lerp(.88, 1, lv)))
    f = skia.Path(); f.moveTo(-r*.22, -r*1.1); f.lineTo(-r*.34, -r*.05)
    for i in range(5): f.lineTo(-r*.34+r*.17*(i+.5), r*(.12 if i % 2 else -.2))
    f.lineTo(r*.34, -r*.05); f.lineTo(r*.22, -r*1.1)
    c.drawPath(f, skia.Paint(AntiAlias=True, Color=col(mix('#1f2433', '#ff8a1e')), Style=skia.Paint.kStroke_Style, StrokeWidth=max(2, r*.075), StrokeJoin=skia.Paint.kRound_Join))
    c.drawPath(p, skia.Paint(AntiAlias=True, Color=col(ink), Style=skia.Paint.kStroke_Style, StrokeWidth=max(3, r*.12), StrokeJoin=skia.Paint.kRound_Join))
    h = skia.Path(); h.addArc(skia.Rect.MakeLTRB(-r*.72, -r*.58, r*.72, r*.78), 195, 55); c.drawPath(h, skia.Paint(AntiAlias=True, Color=col('#ffffff', .75), Style=skia.Paint.kStroke_Style, StrokeWidth=r*.13, StrokeCap=skia.Paint.kRound_Cap))
    c.drawRoundRect(skia.Rect.MakeLTRB(-r*.46, -r*1.95, r*.46, -r*1.12), r*.12, r*.12, skia.Paint(AntiAlias=True, Color=col('#4a3a34'))); c.drawRoundRect(skia.Rect.MakeLTRB(-r*.46, -r*1.95, r*.46, -r*1.12), r*.12, r*.12, skia.Paint(AntiAlias=True, Color=col(ink), Style=skia.Paint.kStroke_Style, StrokeWidth=max(3, r*.1)))
    for i in (0, 1): c.drawLine(-r*.44, -r*(1.32+.22*i), r*.44, -r*(1.36+.22*i), skia.Paint(AntiAlias=True, Color=col('#8a7468'), StrokeWidth=r*.07))
    if lv > 0: F.glow(c, 0, 0, r*1.7, '#fff2c0', .55*lv)
    c.restore()
def mul(lv, a='#6470a2', b='#fff4e2'): return '#%02x%02x%02x' % tuple(int(lerp(int(a[i:i+2], 16), int(b[i:i+2], 16), lv)) for i in (1, 3, 5))
def P(pose, x, y, h, ev=(), bx=0., by=None, r=30, seed=1, dark='#6470a2', lamp_=True, sway=1., cord=None, **k):
    """Герой со своей лампочкой: ev = события лампы (абсолютное время), bx,by = сдвиг лампы от макушки"""
    def f(c, F, sh, lt, dur):
        t = sh.t+lt; lv = level(t, ev); X = x; 
        if k.get('move'):
            m = k['move']; u = clamp((lt-m[0][0])/(m[-1][0]-m[0][0])); X = lerp(m[0][1], m[-1][1], u)
        F.sprite(c, Sp(pose, x, y, h, tint=mul(lv, dark), **k), t, lt, dur, seed)
        if lamp_ and lt >= k.get('t', 0): bulb(c, F, (X+bx)*1080, (y-h-(by if by is not None else .062))*1920, r, lv, t, seed, sway, cord)
    return f
def dim(ev=None, a=.55, co='#070a1c', base=0.):
    """Темнота в комнате, когда лампа не горит"""
    def f(c, F, sh, lt, dur):
        lv = level(sh.t+lt, ev) if ev is not None else 1; c.drawColor(col(co, base+(a-base)*(1-lv)))
    return f
def pool(x, y, rx, ry, ev=(), a=.33, co='#ffb457'):
    """Пятно света на полу"""
    def f(c, F, sh, lt, dur):
        lv = level(sh.t+lt, ev)
        if lv > 0: c.save(); c.translate(x*1080, y*1920); c.scale(1, ry*1920/(rx*1080)); F.glow(c, 0, 0, rx*1080, co, a*lv); c.restore()
    return f
def drift(y, co='#9fb0dc'):
    """Сугроб на переднем плане"""
    def f(c, F, sh, lt, dur):
        p = skia.Path(); p.moveTo(-40, 1960); p.lineTo(-40, (y+.02)*1920); p.cubicTo(200, (y-.012)*1920, 420, (y+.004)*1920, 560, (y-.004)*1920); p.cubicTo(760, (y-.016)*1920, 900, (y+.012)*1920, 1120, (y+.004)*1920); p.lineTo(1120, 1960); p.close()
        c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([skia.Point(0, y*1920), skia.Point(0, 1920)], [col('#c3cff0'), col('#6f82bd')]))); c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#39477c'), Style=skia.Paint.kStroke_Style, StrokeWidth=4))
    return f
def foam(x, y, n=16, t0=0.):
    def f(c, F, sh, lt, dur):
        for i in range(n):
            a = ((lt-t0)*(.35+.3*rnd(i, 1))+rnd(i, 2)) % 1; X = (x+(rnd(i, 3)-.5)*.26+.02*math.sin(lt*2+i))*1080; Y = (y-a*.20)*1920; r = 7+17*rnd(i, 4); al = math.sin(a*math.pi)
            c.drawCircle(X, Y, r, skia.Paint(AntiAlias=True, Color=col('#d9f1ff', .30*al))); c.drawCircle(X, Y, r, skia.Paint(AntiAlias=True, Color=col('#ffffff', .85*al), Style=skia.Paint.kStroke_Style, StrokeWidth=2.5)); c.drawCircle(X-r*.35, Y-r*.35, r*.2, skia.Paint(AntiAlias=True, Color=col('#ffffff', .9*al)))
    return f
def shards(x, y, t0):
    def f(c, F, sh, lt, dur):
        q = lt-t0
        if q < 0: return
        for i in range(9):
            a = rnd(i, 1)*math.pi; v = 260+420*rnd(i, 2); X = x*1080+math.cos(a)*v*min(q, .75); Y = min(y*1920, y*1920-250*rnd(i, 3)-80+(-math.sin(a)*v*q+1500*q*q)); s = 12+16*rnd(i, 4)
            c.save(); c.translate(X, Y); c.rotate(rnd(i, 5)*360+(q if q < .6 else .6)*500); p = skia.Path(); p.moveTo(-s, s*.5); p.lineTo(s*.2, -s); p.lineTo(s, s*.6); p.close(); c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#f3f3f0'))); c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#2a2430'), Style=skia.Paint.kStroke_Style, StrokeWidth=3)); c.restore()
    return f
def plates(c, F, sh, lt, dur):
    """Криво расставленная посуда в сушилке"""
    for i, (dx, rot, dy) in enumerate(((0, -14, 0), (.055, 9, 3), (.10, -27, 8), (.165, 21, 2))):
        c.save(); c.translate((.745+dx)*1080, .405*1920+dy); c.rotate(rot); R = 58
        o = skia.Rect.MakeLTRB(-R*.42, -R, R*.42, R); c.drawOval(o, skia.Paint(AntiAlias=True, Color=col('#f4f3ee'))); c.drawOval(o, skia.Paint(AntiAlias=True, Color=col('#2a2430'), Style=skia.Paint.kStroke_Style, StrokeWidth=4)); c.drawOval(skia.Rect.MakeLTRB(-R*.24, -R*.62, R*.24, R*.62), skia.Paint(AntiAlias=True, Color=col('#8fb2d8'), Style=skia.Paint.kStroke_Style, StrokeWidth=4)); c.restore()
def post(x, y0, y1):
    """Столб, в который врезается дядя Витя"""
    def f(c, F, sh, lt, dur):
        c.save(); c.translate(x*1080, y1*1920); hit = lt-(HIT-sh.t); c.rotate(1.6*math.sin(hit*34)*math.exp(-hit*6) if hit > 0 else 0); r = skia.Rect.MakeLTRB(-26, (y0-y1)*1920, 26, 6)
        c.drawRect(r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([skia.Point(-26, 0), skia.Point(26, 0)], [col('#4a4458'), col('#25233a')]))); c.drawRect(r, skia.Paint(AntiAlias=True, Color=col('#12101c'), Style=skia.Paint.kStroke_Style, StrokeWidth=5)); c.restore()
        if 0 < hit < 1.1:
            for i in range(5):
                a = hit*5+i*1.257; X, Y = (x-.13)*1080+math.cos(a)*105, (y1-.375)*1920+math.sin(a)*26; F.text(c, '★', X, Y, 46, 'black', YEL, clamp(1.1-hit)*1.)
    return f
def sunray(a=.5):
    def f(c, F, sh, lt, dur):
        p = skia.Path(); p.moveTo(-60, 120); p.lineTo(-60, 620); p.lineTo(900, 1920); p.lineTo(1500, 1920); p.close(); c.drawPath(p, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeLinear([skia.Point(0, 200), skia.Point(900, 1700)], [col('#ffd98a', a), col('#ffd98a', 0)]), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 40)))
    return f
S = []
def ad(t, *p, **k): k['ui'] = list(k.get('ui', []))+[caps]; cy = k.pop('cy', .765); S.append(Shot(max(0, t), *p, **k)); S[-1].cy = cy
CLK = []
def clk(t): CLK.append(t); return (t, 0)
SN = snow(70, .25, .8)
exec(open(f'{HERE}/board.py', encoding='utf8').read())
S.sort(key=lambda s: s.t); S[-1].end = DUR
A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920, fps=30)
def SND(n): return next(p for p in (f'{HERE}/snd/{n}.mp3', f'{ROOT}/assets/sfx/{n}.mp3') if os.path.exists(p))
def do_mix(o):
    film(); m = f'{ROOT}/assets/music/'
    if CU: mixer.mix(o, TL, {k: f'{HERE}/vo/{k}.mp3' for k in 'nsdm'}, S, DUR, MU(m), SND, gain={'s': 1.05, 'd': 1.0, 'm': 1.05})
    else: mixer.mix(o, [], {}, S, DUR, MU(m), SND, lufs=-18)
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=17)
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] == '--at': film().still(float(v[2]), v[3], w=None)
    elif v[1] == '--info':
        for a, b in zip(S, S[1:]+[None]): print(f'{a.t:6.2f} {(a.end or DUR)-a.t if b is None else b.t-a.t:5.2f} {a.bg}')
        print('DUR', DUR, 'голос', bool(CU)); [print(i, round(T(i), 2), round(E(i), 2), L[i]['tx']) for i in L]
    elif v[1] == '--sheet':
        f = film(); ts = [float(x) for x in v[3:]] or [x for s in S for x in (s.t+.12, s.t+(s.end-s.t)*.55, s.end-.06)]; im = Image.new('RGB', (9*220, ((len(ts)+8)//9)*392))
        for i, t in enumerate(ts): im.paste(f.still(t, w=220), (i%9*220, i//9*392))
        im.save(v[2]); print('DUR', DUR, len(S))
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=2, seg=8.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]]); [os.remove(v[2]+e) for e in ('.v.mp4', '.v.mp4.txt', '.m4a')]
