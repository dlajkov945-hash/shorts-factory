"""Shorts «Сколько вареников из этого теста?» (форматы 13 и 34). film.py --sheet s.png [t...] | --at t f.png | --seg a b file | --all out.mp4 | --mix out.m4a
Лист 6,5 x 6,2 стакана. Ровно: 6 рядов по 6 = 36. Со сдвигом на полстакана: 7 рядов по 6 = 42. Число 42 в ролике нигде не звучит и не пишется."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer
U, LW, LH, X0, Y0, TY = 148, 6.5, 6.2, 59, 575, 395
SQ = [(c+.5, r+.5) for r in range(6) for c in range(6)]
HX = [(c+.5+.5*(r % 2), .5+r*math.sqrt(3)/2) for r in range(7) for c in range(6)]
for L_, n in ((SQ, 36), (HX, 42)):                      # счёт и честность: в листе целиком и не пересекаются
    assert len(L_) == n and all(.5-1e-9 <= x <= LW-.5+1e-9 and .5-1e-9 <= y <= LH-.5+1e-9 for x, y in L_) and all(math.dist(a, b) > 1-1e-9 for i, a in enumerate(L_) for b in L_[:i])
assert abs(1-36*math.pi/4/(LW*LH)-.298) < .001
# ---- время (голос n ускорен в 1.1 раза)
k_ = 1/1.1; H = 4.88; D = H+3.52; G = D+1.62; N = G+2.98; NP = N+14.56*k_-10.95; M = N+3.27; Q = M+3.16; T0 = Q+1.0; W = T0+3.0; O = W+1.02; DUR = round((O+1.5)*30)/30
TL = [('n',.05,4.88,0), ('n',7.33,10.88,H), ('p',.20,1.72,D+.04), ('g',.05,3.10,G+.02), ('n',10.95,14.24,N), ('n',14.37,17.60,M), ('n',17.79,18.80,Q), ('g',3.28,4.22,W), ('g',4.39,5.84,O)]
GO, CY, RD = '#ffd23a', '#7ff0ff', '#ff5a4a'
run = lambda a, b, n: [lerp(a, b, i/max(1, n-1)) for i in range(n)]
SA = [-9]*6+run(.28, 2.45, 30)                          # удары стакана: первый лист
SN = run(N+.50, N+1.62, 6)+run(M+.22, M+1.12, 6)+run(M+1.60, M+2.18, 6)+run(M+2.30, M+3.06, 24)
SO = run(O+.42, O+1.12, 6)
px = lambda p: (X0+p[0]*U, Y0+p[1]*U)
def line(c, F, tx, sz, co, u=1., y=TY, a=1., x=540):
    c.save(); c.translate(x, y); c.scale(u, u); F.text(c, tx, 0, 0, sz, 'black', co, a, stroke='#1e0d06', sw=sz*.2, shadow=1); c.restore()
CAP = [(-9, 3.40, 'Сколько вареников?', 76, '#ffffff'), (3.40, H, 'Кот сделал больше!', 76, GO), (H, H+1.60, 'Между ними дыры', 76, '#ffffff'), (H+1.60, D, 'Почти треть в обрезки', 66, RD), (D, G, 'Режь квадратами!', 76, GO),
       (N, N+1.72, 'Новый лист, такой же', 72, '#ffffff'), (NP-.1, M, 'Кот толкнул стакан!', 72, GO), (M, M+1.52, 'Второй ряд в ямки', 72, '#ffffff'), (M+1.52, M+2.25, 'И третий', 76, '#ffffff'), (M+2.25, Q, 'И дальше...', 76, '#ffffff'), (Q, W, 'Сколько теперь?', 84, '#ffffff'), (W, O, 'Пиши число!', 84, GO), (O, O+1.34, 'А я по-старому', 76, '#ffffff'), (O+1.34, 99, 'Сколько вареников?', 76, '#ffffff')]
def head(c, F, sh, lt, dur):
    T = sh.t+lt
    for a, b, tx, sz, co in CAP:
        if a <= T < b: line(c, F, tx, sz, co, back((T-a)/.18) if a > 0 and a != O+1.34 else 1)
    y = TY+84
    if T < 3.40 or T >= O+1.34: n = sum(t <= T for t in SA) if T < 3.4 else 6; line(c, F, f'бабушка: {n}', 56, CY, 1, y, x=310); line(c, F, 'кот: ?', 56, GO, 1, y, x=800)
    elif H <= T < D: line(c, F, 'бабушка: 36', 56, CY, 1, y)
    elif D <= T < G: line(c, F, 'опять 36', 56, CY, back((T-D-.9)/.2), y)
    elif T < H or N <= T < O+1.34:
        line(c, F, 'бабушка: 36', 56, CY, 1, y, x=310); q = T-3.40 if T < H else 9; line(c, F, 'кот: ?', 56, GO, back(q/.2)*(1+.10*math.sin(T*9)*(Q < T < W)), y, x=800)
    if Q+.5 < T < W: line(c, F, 'подсказка: не 36', 50, GO, back((T-Q-.5)/.2), 1555)
# ---- тесто
def tex():
    if not hasattr(tex, 'sh'): tex.im = skia.Image.open(f'{HERE}/bg/dough.jpg'); tex.sh = tex.im.makeShader(skia.TileMode.kMirror, skia.TileMode.kMirror, LIN)
    return tex.sh
def blob(w, h, seed=0, j=3.5, step=26):
    pts = []
    for (ax, ay), (bx, by) in zip([(0,0),(w,0),(w,h),(0,h)], [(w,0),(w,h),(0,h),(0,0)]):
        n = int(math.dist((ax, ay), (bx, by))/step)
        for i in range(1, n): u = i/n; z = 2+j*rnd(len(pts)+seed, 5); nx, ny = (by-ay)/max(w, h), -(bx-ax)/max(w, h); pts.append((lerp(ax, bx, u)+nx*z, lerp(ay, by, u)+ny*z))
    p = skia.Path(); m = lambda a, b: ((a[0]+b[0])/2, (a[1]+b[1])/2); p.moveTo(*m(pts[-1], pts[0]))
    for i, q in enumerate(pts): p.quadTo(*q, *m(q, pts[(i+1) % len(pts)]))
    p.close(); return p
SHEET = blob(LW*U, LH*U)
P_ = lambda co, a=1., **k: skia.Paint(AntiAlias=True, Color=col(co, a), **k)
ST = dict(Style=skia.Paint.kStroke_Style)
def sheet(c, dx=0., dy=0., red=0., rot=0.):
    c.save(); c.translate(X0+dx, Y0+dy); c.rotate(rot)
    c.save(); c.translate(8, 16); c.drawPath(SHEET, P_('#0c0402', .6, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))); c.restore()
    c.drawPath(SHEET, P_('#c89a5c', StrokeWidth=12, **ST)); c.drawPath(SHEET, skia.Paint(AntiAlias=True, Shader=tex()))
    if red: c.drawPath(SHEET, P_('#ff2a1e', red))
    c.drawPath(SHEET, P_('#3a1e10', StrokeWidth=6, **ST)); c.restore()
def disc(c, x, y, q, i, T, gold=0., dx=0., dy=0., sc=1.):
    """Вареник-кружок: вырезан стаканом, в середине вишня. q = секунд после удара"""
    if q < 0: return
    k = sc*(1+.16*(1-eout(q/.22)) if q < .22 else 1); R = U/2-2.5; x, y = X0+x*U+dx, Y0+y*U+dy
    c.save(); c.translate(x, y); c.scale(k, k); c.drawCircle(0, 0, R, P_('#7a4a22'))
    c.save(); p = skia.Path(); p.addCircle(0, 0, R-4); c.clipPath(p, doAntiAlias=True); c.save(); c.rotate(i*47); c.translate(-i*61 % 300, i*37 % 200); c.drawPaint(skia.Paint(Shader=tex())); c.restore()
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(-16, -20), R*1.45, [col('#ffffff', .62), col('#fff3d8', .25), col('#a8662c', .42)], [0, .55, 1])))
    if gold: c.drawPaint(P_(GO, .55*gold))
    c.restore(); c.drawCircle(0, 0, R-2, P_('#3a1e10', StrokeWidth=5, **ST)); c.drawCircle(0, 0, R-13, P_('#c08a50', .55, StrokeWidth=3, PathEffect=skia.DashPathEffect.Make([7, 8], 0), **ST))
    u = back((q-.05)/.2)
    if q > .05: c.scale(u, u); c.drawCircle(2, 4, 19, P_('#5a2a10', .35)); c.drawCircle(0, 0, 18, P_('#3a0610')); c.drawCircle(0, 0, 15, P_('#c4122e')); c.drawCircle(-5, -6, 4.5, P_('#ffb0b4', .95))
    c.restore()
def glass(c, F, x, y, lift=0., a=1.):
    im = F.A.cut('glass'); s = U*1.13*(1+.22*lift); h = s*im.height()/im.width()
    c.save(); c.translate(x, y); c.drawCircle(10+30*lift, 14+44*lift, s*.48, P_('#0c0402', .5-.2*lift, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9+12*lift))); c.drawImageRect(im, skia.Rect.MakeXYWH(-s/2, -h/2-18*lift, s, h), MIP, skia.Paint(AntiAlias=True, Alphaf=.90*a)); c.restore()
def stamper(c, F, T, ts, pts, rest):
    """Стакан прыгает от удара к удару, потом уезжает в rest"""
    P = [(t, *px(p)) for t, p in zip(ts, pts)]
    for a, b in zip(P, P[1:]):
        if a[0] <= T < b[0]:
            u = clamp((T-a[0])/(b[0]-a[0])); return glass(c, F, lerp(a[1], b[1], ease(u)), lerp(a[2], b[2], ease(u)), math.sin(u*math.pi)*min(1, (b[0]-a[0])/.16))
    if T >= P[-1][0]: u = ease((T-P[-1][0])/.5); glass(c, F, lerp(P[-1][1], rest[0], u), lerp(P[-1][2], rest[1], u), math.sin(u*math.pi))
OFF = (1290, 1500)
def board(c, F, sh, lt, dur):
    T = sh.t+lt
    if T < D:
        up = ease((T-H-1.75)/.35)*(1-ease((T-D+.25)/.25)); red = .62*clamp((T-H-.55)/.2)*(.8+.2*math.sin(T*12)) if T > H else 0
        sheet(c, red=red)
        if up: [c.drawCircle(*px(p), U/2-2, P_('#2a130a', .85*up)) for p in SQ]
        for i, (p, t) in enumerate(zip(SQ, SA)): disc(c, *p, T-t, i, T, dy=-16*up, sc=1-.04*up)
        if T < SA[6]: stamper(c, F, T, [-.5, SA[6]], [SQ[6], SQ[6]], OFF) if T < SA[6]-.12 else glass(c, F, *px(SQ[6]), (SA[6]-T)/.12*.5)
        else: stamper(c, F, T, SA[6:], SQ[6:], OFF)
    elif T < G:
        sheet(c); ts = run(D+.16, D+.86, 6); q = T-D-.5
        for i, t in enumerate(ts):                       # нож сверху вниз
            u = clamp((T-t)/.13); x = X0+(i+1)*U; c.drawLine(x, Y0, x, Y0+6*U*u, P_('#3a1e10', StrokeWidth=7)) if u else 0
            v = clamp((T-D-.35-i*.10)/.13); y = Y0+(i+1)*U; c.drawLine(X0, y, X0+6*U*v, y, P_('#3a1e10', StrokeWidth=7)) if v else 0
        for i, p in enumerate(SQ):                       # квадраты складываются в конверты
            z = back((T-D-.98-i*.007)/.2)
            if T > D+.98+i*.007:
                im = F.A.cut('env'); s = (U-12)*z; x, y = px(p); c.drawImageRect(im, skia.Rect.MakeXYWH(x-s/2, y-s/2, s, s), MIP, skia.Paint(AntiAlias=True))
        k = max(0, min(5, int((T-ts[0])/.14))); u = clamp((T-ts[0]-k*.14)/.14); e = clamp((T-D-.95)/.25); im = F.A.cut('knife'); h = 900; w = h*im.width()/im.height(); xx = X0+(k+ease(u))*U+(0 if T > ts[0] else 0); c.save(); c.translate(xx+e*700, Y0+120+700*abs(math.sin(u*math.pi))+e*900); c.rotate(-4); c.drawImageRect(im, skia.Rect.MakeXYWH(-w*.5, 0, w, h), MIP, skia.Paint(AntiAlias=True)); c.restore()
    else:
        old = T < N+.45 or T >= O
        if T >= O: u = ease((T-O)/.42); q = 1-u; sheet(c, dx=-1250*u, rot=-8*u) if u < 1 else 0; [disc(c, *p, 9, i, T, dx=-1250*u) for i, p in enumerate(HX)] if u < 1 else 0
        if T < O: q = 1-ease((T-N)/.42)
        sheet(c, dx=1250*q, rot=6*q)
        if T < O:
            for i, (p, t) in enumerate(zip(HX, SN)): r = i//6; disc(c, *p, T-t, i, T, gold=clamp(1-(T-t-.1)/.5) if r in (1, 2) else 0)
            if T < N+.50: glass(c, F, lerp(1250, px(HX[0])[0], ease((T-N-.1)/.4)), px(HX[0])[1], 1-clamp((T-N-.1)/.4))
            elif T < M:
                if T < SN[5]: stamper(c, F, T, SN[:6], HX[:6], OFF)
                else:
                    a, b, h = px(HX[5]), px(SQ[6]), px(HX[6]); u = clamp((T-SN[5])/.42); v = eout((T-NP-.10)/.22); x, y = (lerp(a[0], b[0], ease(u)), lerp(a[1], b[1], ease(u))) if v <= 0 else (lerp(b[0], h[0], v), lerp(b[1], h[1], v)); glass(c, F, x+(5*math.sin(T*50) if 0 < v < 1 else 0), y, math.sin(u*math.pi))
            elif T < SN[6]: glass(c, F, *px(HX[6]), .5*math.sin(clamp((T-SN[6]+.2)/.2)*math.pi))
            else: stamper(c, F, T, SN[6:], HX[6:], OFF)
            if NP-.35 < T < M+.1:                        # лапа кота снизу слева
                u = ease((T-NP+.35)/.45)*(1-ease((T-NP-.55)/.4)); b = px(HX[6]); im = F.A.cut('paw'); h = 1120; w = h*im.width()/im.height(); c.save(); c.translate(lerp(-120, b[0]-62, u), lerp(1990, b[1]+84, u)); c.rotate(7); c.drawImageRect(im, skia.Rect.MakeXYWH(-w*.44+6, 12, w, h), MIP, P_('#0c0402', .35, ColorFilter=skia.ColorFilters.Blend(skia.ColorBLACK, skia.BlendMode.kSrcIn))); c.drawImageRect(im, skia.Rect.MakeXYWH(-w*.44, 0, w, h), MIP, skia.Paint(AntiAlias=True)); c.restore()
        else:
            for i, (p, t) in enumerate(zip(SQ, SO)): disc(c, *p, T-t, i, T)
            if T < SO[0]: glass(c, F, *px(SQ[0]), clamp((SO[0]-T)/.3))
            else: 
                if T < SO[-1]: stamper(c, F, T, SO, SQ, OFF)
                else: u = ease((T-SO[-1])/(DUR-.06-SO[-1])); a, b = px(SQ[5]), px(SQ[6]); glass(c, F, lerp(a[0], b[0], u), lerp(a[1], b[1], u), math.sin(u*math.pi))
def timer(c, F, sh, lt, dur):
    T = sh.t+lt; x, y, R = 540, 1690, 74
    if not T0-.25 <= T < W+.02: return
    u = clamp((T-T0)/(W-T0)); n = max(1, math.ceil(3-(T-T0)-1e-6)) if T >= T0 else 3; q = (T-T0) % 1. if T >= T0 else 1; k = (1+.10*max(0, 1-q/.2))*back((T-T0+.25)/.2)
    c.save(); c.translate(x, y); c.scale(k, k); c.drawCircle(0, 0, R+10, P_('#2a120a', .92)); c.drawArc(skia.Rect.MakeLTRB(-R, -R, R, R), -90, 360*(1-u), False, P_(GO, StrokeWidth=13, StrokeCap=skia.Paint.kRound_Cap, **ST)); F.text(c, str(n), 0, 29, 82, 'black', '#ffffff'); c.restore()
def pop(pose, x, h, a, b, flip=False, talk=()):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt
        if a <= T < b: o = ease((T-b+.22)/.22); F.sprite(c, Sp(pose, x, 1.03+.30*o, h, enter='up', t=a-sh.t, shadow=False, flip=flip, talk=[(a, b)] if talk else ()), T, lt, dur, 2)
    return f
FOLK = [pop('g_glass', .30, .225, -9, 3.36), pop('c_smug', .5, .24, 3.38, H+.02), pop('g_shock', .5, .215, H+1.9, D), pop('p_laugh', .22, .215, D+.02, G+.3, talk=1), pop('c_inno', .68, .215, NP+.75, M+1.5), pop('c_laugh', .74, .215, W+.05, O+1.1), lambda c, F, sh, lt, dur: F.sprite(c, Sp([(0, 'g_point'), (O+1.0-Q, 'g_glass')], .30, 1.03, .225, enter='up', t=W-sh.t, shadow=False, talk=[(W, O+.95)]), sh.t+lt, lt, dur, 2) if sh.t+lt >= W else None]
def mark(c, F, sh, lt, dur): F.text(c, 'лайков', F.W-34, 548, 26, 'semi', a=.32, align='r')
def cap(tx, a, b, co=GO):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt
        if a <= T < b: line(c, F, tx, 60, co, back((T-a)/.16), 1560)
    return f
A_ = (.5, .5, 1.); Z = (.5, .5, 1.035); S = []
def top(t, cam=(A_, A_), **k): S.append(Shot(t, 'table', cam, sp=[board], ui=[mark, timer, head]+FOLK, vig=.28, **k))
top(0); top(H, trans='cut'); top(D, trans='punch'); top(N, trans='punch'); top(Q, trans='cut')
S.append(Shot(G, 'kitchen', ((.5, .46, 1.18), (.5, .46, 1.34)), sp=[Sp([(0, 'g_env')], .44, .86, .46, enter='up', t=-.1, shadow=False, talk=[(G, G+2.9)], calm=1.3), Sp([(0, 'p_inno')], .83, .88, .25, enter='right', t=.35, shadow=False)], ui=[cap('Это не вареник', G+.05, G+1.72, '#ffffff'), cap('Это конверт!', G+1.72, N), mark], trans='punch', vig=.42))
S.sort(key=lambda s: s.t); S[-1].end = DUR
note = lambda ts, v, o=0: [(t, f'k{1+(i+o) % 15}', v) for i, t in enumerate(ts)]
X = [(t, 'tap0', .5) for t in SA[6::2]+SN[:12]+SN[12:18:2]+SN[18::3]+SO]+note([SA[5+6*i] for i in range(1, 6)], .5)+note([SN[5+6*i] for i in range(7)], .5)
X += [(3.38, 'meow', .32), (H+.5, 'sting', .22), (H+1.75, 'swish', .35), (D+.16, 'swish', .45), (D+.5, 'swish', .4), (D+1.0, 'pop', .4), (G, 'boing', .25), (G+1.75, 'ding', .3), (N, 'whoosh_big', .42), (NP-.2, 'meow', .30), (NP+.1, 'thud', .55), (NP+.12, 'boing', .3), (M+3.1, 'win', .28), (W, 'ding', .45), (O, 'whoosh_big', .42)]+[(T0+i, 'tick', .5) for i in range(3)]
S[0].sfx = sorted(X)
A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920, fps=30, mark=None)
def SND(n): return next(p for p in (f'{HERE}/snd/{n}.mp3', f'{HERE}/../shoko/snd/{n}.mp3', f'{HERE}/../drob/snd/{n}.mp3', f'{ROOT}/assets/sfx/{n}.mp3') if os.path.exists(p))
def do_mix(o):
    m = f'{ROOT}/assets/music/'
    mixer.mix(o, TL, {k: f'{HERE}/vo/{k}.mp3' for k in 'ngp'}, S, DUR, [(m+'quirky.mp3', 0, 0, G, .5, .02, .05), (m+'quirky.mp3', 12, N, Q+.1, .5, .05, .08), (m+'quirky.mp3', 0, W, DUR, .5, .05, .10)], SND, gain={'g': 1.05})
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=16)
    elif v[1] == '--mix': film(); do_mix(v[2])
    elif v[1] == '--at': film().still(float(v[2]), v[3], w=None)
    elif v[1] == '--sheet':
        f = film(); ts = [float(x) for x in v[3:]] or [i*DUR/31.99 for i in range(32)]; im = Image.new('RGB', (8*270, ((len(ts)+7)//8)*480))
        for i, t in enumerate(ts): im.paste(f.still(t, w=270), (i%8*270, i//8*480))
        im.save(v[2]); print('DUR', DUR, dict(H=H, D=D, G=G, N=N, NP=NP, M=M, Q=Q, T0=T0, W=W, O=O))
    elif v[1] == '--all':
        film(); do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=max(2, os.cpu_count() or 2), seg=4.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]]); [os.remove(v[2]+e) for e in ('.v.mp4', '.v.mp4.txt', '.m4a')]
