"""Shorts «Сколько конфет съела внучка? Не две» (история + загадка со счётом, линия «бабка и внучка»). film.py --sheet s.png [t..] | --at t f.png | --seg a b file | --all out.mp4 | --mix out.m4a
Счёт честный: W = 9 видимых фантиков, U3 = 3 под котом, всего 12. На бабушке GR = 5, это число в ролике не звучит."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import story; story.world(1080, 1920)
from story import *
import mixer
GO = '#ffd23a'; TY = 452; TB = .655
# ---- фантики: x, y (доли кадра), ширина, поворот, рисунок
W = [(.135,.775,165,-8,0), (.445,.715,140,14,3), (.285,.858,172,-20,4), (.115,.925,170,24,5), (.492,.522,112,-6,1), (.322,.128,120,68,2), (.862,.352,124,8,7), (.735,.772,120,-16,6), (.088,.590,92,96,3)]
U3 = [(.735,.832,140,-14,2), (.765,.925,146,10,1), (.885,.868,136,-30,7)]
assert len(W) == 9 and len(U3) == 3
# ---- время
T0, TL_ = 4.15, 5.0; STOP = T0+TL_; CNT = STOP+1.72
Q = [(7.98,9.32),(10.16,11.24),(12.32,13.64),(14.48,15.80),(16.72,18.04),(18.72,20.36)]; QT = []; t_ = CNT
for a, b in Q: QT.append(t_); t_ += b-a+.05
CT = [QT[0]+.12+i*.27 for i in range(4)]+[QT[1]+.55, QT[2]+.62, QT[3]+.70, QT[4]+.62, QT[5]+.92]
UC = t_+.05; JP = UC+.95; C3 = [JP+.32+i*.2 for i in range(3)]; TW = JP+.95; OY = TW+.98; BC = OY+1.30; NM = OY+2.66; WR = NM+1.72; OUT = WR+2.85; DUR = round((OUT+.12)*30)/30
TL = [('d',.16,2.14,.05), ('g',.20,.72,2.02), ('g',1.02,2.60,2.52), ('g',4.36,4.92,STOP), ('g',5.10,6.24,STOP+.52)]+[('g',a-.02,b+.02,t) for (a, b), t in zip(Q, QT)]+[('g',21.50,22.44,UC), ('g',23.71,24.62,TW), ('d',4.14,6.80,OY), ('g',25.56,26.20,NM), ('g',26.52,27.50,NM+.66), ('d',7.93,10.70,WR)]
def line(c, F, tx, sz, co, u=1., y=TY, a=1.):
    c.save(); c.translate(540, y); c.scale(u, u); F.text(c, tx, 0, 0, sz, 'black', co, a, stroke='#2a120a', sw=sz*.2, shadow=1); c.restore()
def head(c, F, sh, lt, dur):
    T = sh.t+lt
    H = [(-9, STOP, 'Сколько съела внучка?', 72, '#ffffff'), (STOP, STOP+.50, 'Стоп!', 84, GO), (STOP+.50, CNT, 'Запомни число', 74, '#ffffff'), (UC, JP+.2, 'А под котом?', 74, '#ffffff'), (TW, OY, 'Двенадцать!', 78, GO), (WR, DUR+1, 'Пиши: внучка и бабушка', 68, GO)]
    for a, b, tx, sz, co in H:
        if a <= T < b: line(c, F, tx, sz, co, back((T-a)/.2) if a > 0 else 1, TY-46 if a < 0 else TY)
    if T < STOP: line(c, F, 'подсказка: не две', 50, GO, 1, TY+22)
def count(c, F, sh, lt, dur):
    T = sh.t+lt; A = CT+C3; n = sum(1 for t in A if t <= T)
    if T < CNT or T >= TW or not n or UC <= T < C3[0]: return
    z = clamp((T-A[n-1])/.16); line(c, F, str(n), 96, GO if n > 2 else '#ffffff', 1+.24*(1-z), TY)
def img(c, F, n, x, y, w, rot=0., a=1., sh=0, ay=.5):
    im = F.A.cut(n); h = w*im.height()/im.width(); c.save(); c.translate(x, y); c.rotate(rot); R = skia.Rect.MakeXYWH(-w/2, -h*ay, w, h)
    if sh: c.save(); c.rotate(-rot); c.translate(sh*.5, sh); c.rotate(rot); c.drawImageRect(im, R, MIP, skia.Paint(AntiAlias=True, Alphaf=.36*a, ColorFilter=skia.ColorFilters.Blend(skia.ColorBLACK, skia.BlendMode.kSrcIn), ImageFilter=skia.ImageFilters.Blur(sh*.6, sh*.6))); c.restore()
    c.drawImageRect(im, R, MIP, skia.Paint(AntiAlias=True, Alphaf=a)); c.restore()
def wrap(c, F, T, q, t, sh=7):
    x, y, w, r, k = q; X, Y = x*1080, y*1920; u = clamp((T-t)/.30) if t else 0; s = 1+.24*math.sin(u*math.pi) if 0 < u < 1 else 1
    if t and t <= T < t+1.15:                                           # обводка посчитанного
        a = min(1, (t+1.15-T)/.3); R = w*.66*(1+.25*(1-eout(u))); c.drawOval(skia.Rect.MakeLTRB(X-R, Y-R*.82, X+R, Y+R*.82), skia.Paint(AntiAlias=True, Color=col('#2a120a', .75*a), Style=skia.Paint.kStroke_Style, StrokeWidth=17)); c.drawOval(skia.Rect.MakeLTRB(X-R, Y-R*.82, X+R, Y+R*.82), skia.Paint(AntiAlias=True, Color=col(GO, a), Style=skia.Paint.kStroke_Style, StrokeWidth=9))
    img(c, F, f'w{k}', X, Y, w*s, r+(8*math.sin(T*2.1+x*9) if y < .2 else 0), sh=sh)
def back_(c, F, sh, lt, dur):                                          # то, что за героями: окно, люстра, холодильник
    T = sh.t+lt
    for i in (4, 5, 6): wrap(c, F, T, W[i], CT[i], 5 if i != 5 else 0)
def table(c, F, sh, lt, dur):                                          # стол поверх героев
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-200, TB*1920, 1300, 2200)); c.drawImageRect(F.A.bg('kitchen'), skia.Rect.MakeWH(1080, 1920), LIN, skia.Paint()); c.restore()
    c.drawRect(skia.Rect.MakeLTRB(-50, TB*1920-3, 1130, TB*1920+5), skia.Paint(AntiAlias=True, Color=col('#5a1f1a', .55)))
def front(c, F, sh, lt, dur):
    T = sh.t+lt
    for i in range(4): wrap(c, F, T, W[i], CT[i])
    if T > JP-.05:
        for i, q in enumerate(U3): wrap(c, F, T, q, C3[i])
    x, y = .735*1080, .872*1920
    if T < JP:
        b = 1+.018*math.sin(T*2.3); wob = 3*math.sin(T*40)*clamp((T-JP+.45)/.4) if T > JP-.45 else 0; c.save(); c.translate(x, y); c.scale(b, 1/b**.5); c.translate(-x, -y); img(c, F, 'cat', x, y, 395, wob, sh=14); c.restore()
        wrap(c, F, T, W[7], CT[7], 4)
    else:
        u = (T-JP)/.55; z = math.sin(min(1, u)*math.pi)*520; X = lerp(x, .525*1080, ease(min(1, u))); Y = lerp(y+150, .955*1920, ease(min(1, u)))-z; sq = 1-.10*math.sin(clamp((u-1)/.35)*math.pi) if u > 1 else 1.06
        c.save(); c.translate(X, Y); c.scale(2-sq if u > 1 else .96, sq); img(c, F, 'cat_shock', 0, 0, 300, 0, sh=10 if u > 1 else 0, ay=1.); c.restore()
        f = clamp((T-JP)/.9); wrap(c, F, T, (W[7][0]+.185*f, W[7][1]-.16*math.sin(f*math.pi)-.030*f, 120, -16+356*f, 6), None, 4)   # фантик с кота улетает и ложится на стол
def braid(c, F, sh, lt, dur): T = sh.t+lt; x, y, w, r, k = W[8]; wrap(c, F, T, (x, y+.0012*math.sin(T*2), w, r+3*math.sin(T*1.3), k), CT[8], 3)
def timer(c, F, sh, lt, dur):
    T = sh.t+lt; x, y, R = 540, 610, 62
    if T < T0-.1 or T >= STOP+.05: return
    u = clamp((T-T0)/TL_); n = max(1, math.ceil(TL_-(T-T0)-1e-6)); q = ((T-T0) % 1.); k = (1+.10*max(0, 1-q/.2))*back((T-T0+.1)/.2); hot = GO if n > 2 else '#ff5a4a'
    c.save(); c.translate(x, y); c.scale(k, k); c.drawCircle(0, 0, R+10, skia.Paint(AntiAlias=True, Color=col('#2a120a', .92))); c.drawArc(skia.Rect.MakeLTRB(-R, -R, R, R), -90, 360*(1-u), False, skia.Paint(AntiAlias=True, Color=col(hot), Style=skia.Paint.kStroke_Style, StrokeWidth=12, StrokeCap=skia.Paint.kRound_Cap)); F.text(c, str(n), 0, 25, 70, 'black', '#ffffff'); c.restore()
GT = [(2.0, 4.1), (STOP, STOP+1.6)]+[(t, t+b-a) for (a, b), t in zip(Q, QT)]+[(UC, UC+.9), (TW, TW+.9)]
def folk(c, F, sh, lt, dur):
    T = sh.t+lt; k = T >= WR-.02
    d = [(-1,'d_sly'),(0,'d_angel')] if k else [(0,'d_angel'),(T0,'d_sly'),(QT[5],'d_chew'),(TW,'d_sly')]
    F.sprite(c, Sp([(a-(WR if k else 0)*0, n) for a, n in d] if not k else 'd_sly', .25, .70, .315, shadow=False, calm=1.6, talk=[(.05, 2.0), (WR, WR+2.8)]), T, T, dur, 5); braid(c, F, sh, lt, dur)
    g = 'g_smug' if k else [(0,'g_wait'),(2.0,'g_shout'),(T0,'g_wait'),(STOP,'g_point'),(QT[0],'g_wait'),(QT[2],'g_point'),(QT[3],'g_wait'),(QT[5],'g_shout'),(UC,'g_wait'),(TW,'g_shout')]
    F.sprite(c, Sp(g, .795, .70, .298, flip=True, shadow=False, calm=.8, talk=GT), T, T, dur, 3)
GR = [(-.245,-.34,118,-24,0), (.235,-.40,120,30,4), (.150,-.205,112,-12,2), (-.065,-.945,92,18,5), (-.19,-.205,108,40,7)]   # на бабушке: от точки ног, в долях роста
def gran(c, F, sh, lt, dur):
    T = sh.t+lt; x, y, h = .5, .70, .40; H = h*1920; u = clamp((T-NM)/.3)
    F.sprite(c, Sp([(0,'g_smug'),(NM-sh.t,'g_shock')], x, y, h, shadow=False, calm=1., talk=[(NM, NM+1.6)]), T, lt, dur, 3)
    for i, (dx, dy, w, r, k) in enumerate(GR): img(c, F, f'w{k}', x*1080+dx*H*(1.0), y*1920+dy*H+2.2*math.sin(T*1.9+6.3), w, r+2*math.sin(T*1.7+i), sh=4)
S = []; A_ = (.5,.5,1.)
def main_(t, cam, **k): S.append(Shot(t, 'kitchen', cam, sp=[back_, folk, table, front], ui=[count, timer, head], vig=.34, **k))
main_(0, (A_, (.5,.5,1.03))); main_(T0, (A_, (.5,.5,1.02))); main_(CNT, (A_, A_), trans='punch'); main_(UC, ((.5,.5,1.),(.56,.60,1.12)), trans='punch'); main_(JP+.9, (A_, (.5,.5,1.03)), trans='punch')
S.append(Shot(OY, 'kitchen', ((.5,.33,1.5),(.5,.34,1.58)), sp=[Sp([(0,'d_sly'),(.55,'d_grin')], .5, .70, .44, shadow=False, calm=1.6, talk=[(OY, OY+2.6)])], trans='punch', vig=.45))
S.append(Shot(BC, 'kitchen', ((.5,.38,1.22),(.5,.39,1.34)), sp=[gran, table], trans='punch', vig=.42))
main_(WR, ((.5,.5,1.05), A_), trans='punch')
S.sort(key=lambda s: s.t); S[-1].end = DUR
def sfx():
    X = [(T0+i, 'tick', .5) for i in range(5)]+[(STOP, 'ding', .5), (STOP+.5, 'swish', .25), (CNT-.05, 'swish', .3), (UC-.05, 'whoosh_big', .22), (JP, 'meow', .75), (JP+.05, 'swish', .45), (JP+.55, 'thud', .5), (OY, 'swish', .3), (BC, 'sting', .24), (NM, 'boing', .3), (WR, 'pop', .4)]+[(t, 'k%d' % (3+2*i), .55) for i, t in enumerate(CT+C3)]
    S[0].sfx = sorted(X)
sfx()
A = Assets(f'{HERE}/bg', f'{HERE}/cut')
def film(): return Film(S, A, W=1080, H=1920, fps=30)
def SND(n): return next(p for p in (f'{HERE}/snd/{n}.mp3', f'{HERE}/../shoko/snd/{n}.mp3', f'{ROOT}/assets/sfx/{n}.mp3') if os.path.exists(p))
def do_mix(o):
    film(); m = f'{ROOT}/assets/music/'
    mixer.mix(o, TL, {k: f'{HERE}/vo/{k}.mp3' for k in 'dg'}, S, DUR, [(m+'sitcom.mp3', 0, 0, STOP, .46, .02, .05), (m+'sitcom.mp3', 12, CNT-.05, JP-.02, .42, .05, .03), (m+'sitcom.mp3', 4, TW, DUR, .44, .1, .12)], SND, gain={'g': 1.05, 'd': 1.08})
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]), crf=16)
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] == '--at': film().still(float(v[2]), v[3], w=None)
    elif v[1] == '--sheet':
        f = film(); ts = [float(x) for x in v[3:]] or [0, 2.3, T0+2, STOP+.3, CT[3]+.1, CT[4]+.1, CT[5]+.1, CT[6]+.1, CT[7]+.1, CT[8]+.1, UC+.3, JP+.2, C3[2]+.1, TW+.4, OY+.3, OY+1., BC+.3, NM+.4, WR+.5, DUR-.03]; im = Image.new('RGB', (7*360, ((len(ts)+6)//7)*640))
        for i, t in enumerate(ts): im.paste(f.still(t, w=360), (i%7*360, i//7*640))
        im.save(v[2]); print('DUR', DUR, dict(STOP=STOP, CNT=CNT, UC=UC, JP=JP, TW=TW, OY=OY, BC=BC, NM=NM, WR=WR))
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), DUR, v[2]+'.v.mp4', n=2, seg=6.); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]]); [os.remove(v[2]+e) for e in ('.v.mp4', '.v.mp4.txt', '.m4a')]
