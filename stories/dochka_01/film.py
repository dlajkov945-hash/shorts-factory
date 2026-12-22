"""Сериал «Лишняя дочь», серия 1. film.py --sheet s.png | --still t f | --seg a b f | --mix f | --all out.mp4. Данные: EP=/папка с sh/ vo/ snd/"""
import sys, os, json, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
from film3d import *
import mixer
EP = os.environ.get('EP', HERE); WJ = json.load(open(f'{EP}/vo/words.json'))
TL, WD, SUB, cur = [], [], [], [0.]; PAD = [.16]  # общая пауза между репликами
def gap(s): cur[0] += s
def say(k, i, o, after=.15, sub=True):
    """реплика: трек k с i по o; возвращает время начала"""
    t = cur[0]; TL.append((k, i, o, t)); ws = [(w, t+b-i, t+e-i) for w, b, e in WJ[k] if i-.08 <= b < o]; WD.extend(ws); L, a0 = [], None
    for n, (w, b, e) in enumerate(ws):
        if not L: a0 = b
        L.append(w); s = ' '.join(L); end = n == len(ws)-1
        if sub and (end or (w[-1] in '.!?' and len(s) > 9) or len(s) > 30 or (w[-1] == ',' and len(s) > 20)): SUB.append([a0-.04, (ws[n+1][1]-.05 if not end else e+.18), s.rstrip('.,') if not s.endswith('...') else s, (255,255,255)]); L = []
    cur[0] += o-i+after+PAD[0]; return t
S = []
def sh(t, *p, **k): S.append(Shot(t, *p, **k)); return S[-1]
# ---------- рисунки на телефоне и билете
PQ = np.float32([[401,233],[689,218],[709,747],[420,758]]); NUM = ['7', '19', '31', '42']
def dark(t0, d):
    def f(fr, sh_, t, lt, dur):
        if lt > t0: fr[:] = cv2.convertScaleAbs(fr, alpha=1-ease((lt-t0)/d))
    return f
def F_(n, s): return ImageFont.truetype(f'{FD}/{n}', s)
def phone(state):
    """state(t) -> (сколько чисел совпало, показать выигрыш 0..1)"""
    def f(fr, sh_, t, lt, dur):
        k, win = state(t); im = Image.new('RGB', (580, 1060), (12, 30, 92)); d = ImageDraw.Draw(im); c = lambda tx, y, fo, col: d.text((290, y), tx, font=fo, fill=col, anchor='mm')
        for r in range(8): d.ellipse((290-60*r-80, 420-60*r-80, 290+60*r+80, 420+60*r+80), outline=(24, 50, 128), width=3)
        c('НОВОГОДНИЙ', 110, F_('InterDisplay-ExtraBold.otf', 52), (255, 255, 255)); c('ТИРАЖ', 168, F_('InterDisplay-ExtraBold.otf', 52), (255, 214, 90))
        if win <= 0:
            c('Выпали числа', 300, F_('InterDisplay-SemiBold.otf', 40), (170, 190, 245))
            for i, n in enumerate(NUM):
                x, y = 160+(i % 2)*260, 460+(i//2)*250; on = i < k; d.ellipse((x-100, y-100, x+100, y+100), fill=(255, 206, 70) if on else (236, 240, 255)); d.text((x, y), n, font=F_('InterDisplay-Black.otf', 104), fill=(60, 34, 0) if on else (20, 34, 90), anchor='mm')
            c(f'Совпало {k} из 4', 950, F_('InterDisplay-SemiBold.otf', 40), (255, 214, 90) if k else (170, 190, 245))
        else:
            c('Ваш выигрыш', 390, F_('InterDisplay-SemiBold.otf', 46), (200, 214, 255)); v = int(120e6*eout(win)); c(f'{v:,}'.replace(',', ' '), 510, F_('InterDisplay-Black.otf', 92), (255, 210, 74)); c('Совпало 4 из 4', 640, F_('InterDisplay-SemiBold.otf', 42), (255, 255, 255))
        a = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR); M = cv2.getPerspectiveTransform(np.float32([[0,0],[580,0],[580,1060],[0,1060]]), PQ); w = cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_AREA); m = cv2.warpPerspective(np.full((1060, 580), 255, np.uint8), M, (W, H)); m = cv2.GaussianBlur(m, (3, 3), 0)
        x, y, ww, hh = 395, 212, 322, 552; q = np.s_[y:y+hh, x:x+ww]; k3 = cv2.merge([m[q]]*3); fr[q] = cv2.add(cv2.multiply(fr[q], 255-k3, scale=1/255), cv2.multiply(w[q], k3, scale=1/255))
        im = Image.fromarray(np.ascontiguousarray(fr[1120:1250, 430:750, ::-1])); d = ImageDraw.Draw(im)
        for i, n in enumerate(NUM):
            x, y = 58+i*68, 64+i; d.text((x, y), n, font=F_('InterDisplay-Black.otf', 44), fill=(38, 60, 78), anchor='mm')
            if i < k: d.ellipse((x-34, y-34, x+34, y+34), outline=(214, 60, 40), width=5)
        fr[1120:1250, 430:750] = np.array(im)[:, :, ::-1]
    return f
SNOW = specks(80, (255, 255, 255), (3, 13), (90, 260), 60, .8); SNOWB = specks(26, (255, 250, 245), (14, 34), (260, 420), 120, .34, seed=9)
FLOUR = specks(46, (150, 205, 255), (3, 10), (-26, -4), 9, .7, tw=True, seed=3); DUSTR = specks(34, (120, 180, 255), (3, 8), (-14, 10), 7, .5, tw=True, seed=5); GOLD = specks(60, (140, 220, 255), (4, 18), (-40, -10), 16, .6, tw=True, seed=7)
WARM = haze((110, 190, 255), .20)
hD, hZ, hF, hM, hI, hJ = (.50, .31), (.55, .33), (.54, .28), (.53, .33), (.42, .33), (.56, .25)
# ================= СЦЕНА 1. ПЕКАРНЯ
gap(.75); a1 = say('d1', .2, 3.65, 1.0, sub=False); w3 = [t for w, t, e in WD if w[:3] in ('Сем', 'Дев', 'Три')]; b1 = say('d1', 4.75, 6.05, .25)
NT = w3+[b1+.75]
st = lambda t: (sum(t >= x+.35 for x in NT), clamp((t-(b1+1.75))/1.1))
sh(0, 'ticket', ((.52,.36,1.12),(.53,.40,1.38)), fx=[phone(st)], ui=[FLOUR, WARM, fade('in', .5)], sfx=[(x+.35, 'ding', .28) for x in w3])
sh(b1-.75, 'd_shock', ((.5,.40,1.05),(.5,.38,1.22)), head=(.52,.36), ui=[FLOUR], sfx=[(0, 'heart', .8), (.8, 'heart', .9)])
PH2 = b1+1.42; sh(PH2, 'ticket', ((.52,.27,1.9),(.52,.255,2.3)), fx=[phone(st)], ui=[FLOUR], trans='punch', sfx=[(.3, 'win', .6), (.35, 'cash', .3)])
cur[0] = PH2+2.1; c1 = say('d1', 6.65, 9.35, .1); sh(c1-.45, 'd_shock', ((.5,.38,1.25),(.5,.38,1.1)), head=(.52,.36), ui=[FLOUR], gain=1.1)
z1 = say('z', .12, 2.65, .2); sh(z1-.1, 'z_close', ((.55,.40,1.02),(.55,.38,1.12)), head=hZ, ui=[FLOUR, WARM])
d1 = say('d1', 10.2, 13.36, .25); sh(d1-.12, 'tray', ((.42,.34,1.25),(.45,.32,1.5)), poses=[(0, 0)], ui=[FLOUR], talk=False)
z2 = say('z', 3.7, 5.42, -.16); sh(z2-.12, 'z_close', ((.54,.36,1.35),(.54,.34,1.7)), head=hZ, ui=[FLOUR], sfx=[(.4, 'heart', .7)])
z3 = say('z', 5.42, 6.34, .75); sh(z3-.02, 'tray', ((.55,.40,1.12),(.55,.42,1.0)), poses=[(0, 0), (.12, 1), (.55, 2), (1.0, 3)], pd=.1, talk=False, ui=[FLOUR], sfx=[(.05, 'tray', 1.0)], shake=lambda lt: 2.4*math.exp(-((lt-.95)*5)**2) if lt > .5 else 0)
e1 = say('d2', 1.35, 5.6, .15); sh(e1-.1, 'd_happy', ((.5,.38,1.05),(.5,.35,1.24)), head=hD, ui=[FLOUR, WARM])
z4 = say('z', 7.33, 10.45, .3); sh(z4-.08, 'hug', ((.52,.30,1.0),(.50,.25,1.35)), ui=[FLOUR, WARM], sfx=[(0, 'swish', .3)])
f1 = say('d2', 7.0, 10.68, .06); sh(f1-.12, 'd_dream', ((.55,.40,1.0),(.55,.34,1.2)), head=(.55,.25), ui=[FLOUR])
f2 = say('d2', 10.76, 14.05, .2); sh(f2+.05, 'm_dream', ((.52,.36,1.02),(.54,.33,1.2)), poses=[(0, 0), (.75, 1), (1.35, 2), (2.7, 3)], pd=.2, trans='glow', td=.45, head=hM, talk=False, ui=[GOLD])
f3 = say('d2', 14.48, 18.68, .15); sh(f3-.1, 'boat', ((.62,.36,1.0),(.60,.30,1.28)), trans='glow', td=.45, ui=[GOLD], par=1.5)
f4 = say('d2', 18.98, 20.75, .2); sh(f4-.12, 'd_dream', ((.55,.32,1.2),(.55,.32,1.3)), head=(.55,.25), trans='glow', td=.35, ui=[FLOUR])
z5 = say('z', 11.32, 12.45, .55); sh(z5-.1, 'z_close', ((.54,.38,1.15),(.54,.37,1.22)), head=hZ, ui=[FLOUR])
g1 = say('d2', 22.3, 23.45, .1); sh(g1-.5, 'd_dream', ((.55,.27,1.5),(.55,.28,1.62)), head=(.55,.25), ui=[FLOUR])
g2 = say('d2', 23.6, 26.45, .2); sh(g2-.1, 'hands', ((.55,.40,1.0),(.62,.50,1.32)), ui=[FLOUR, WARM])
z6 = say('z', 13.32, 14.96, .12); sh(z6-.1, 'z_close', ((.54,.40,1.0),(.54,.39,1.08)), head=hZ, ui=[FLOUR])
h1 = say('d2', 27.0, 30.4, .35); sh(h1-.08, 'd_happy', ((.5,.33,1.3),(.5,.36,1.08)), head=hD, ui=[FLOUR, WARM])
# ================= СЦЕНА 2. БЕЖИТ ДОМОЙ
RUN = cur[0]; run = [(i*.135, (0, 1, 2, 3, 2, 1)[i % 6]) for i in range(60)]
sh(RUN, 'run', ((.5,.42,1.02),(.5,.32,1.45)), poses=run, pd=.135, trans='glow', td=.35, talk=False, ui=[SNOW, SNOWB], sfx=[(0, 'runsnow', .8), (0, 'whoosh_big', .35)], shake=.6, par=1.6)
cur[0] = RUN+4.4; i1 = say('d3', .1, 2.15, .6); STR = cur[0]-.1
sh(STR, 'stairs', ((.5,.36,1.0),(.56,.27,1.4)), ui=[SNOW, DUSTR][1:], sfx=[(.3, 'keys', .9)]); cur[0] = STR+3.7
# ================= СЦЕНА 3. ЗА ДВЕРЬЮ
PAD[0] = .34
i2 = cur[0]+.35; cur[0] = i2; say('d3', 3.12, 4.3, .3); HL = i2-.45
CO = (.93, .96, 1.0)
sh(HL, 'd_hurt', ((.45,.30,1.02),(.42,.30,1.15)), poses=[(0, 0)], head=(.45,.27), trans='fade', td=.3, talk=False, ui=[DUSTR])
k1 = say('f', .25, 3.1, -.16); sh(k1-.15, 'gap', ((.62,.40,1.0),(.62,.34,1.35)), ui=[DUSTR], par=1.7)
k2 = say('f', 3.1, 4.75, .15); sh(k2+.02, 'f_close', ((.54,.36,1.15),(.54,.34,1.28)), head=hF, ui=[DUSTR])
j1 = say('j', .05, 3.55, .15); sh(j1-.1, 'j_close', ((.55,.38,1.05),(.55,.32,1.25)), head=hJ, ui=[DUSTR])
m1 = say('m', .15, 3.35, .15); sh(m1-.1, 'm_close', ((.53,.36,1.1),(.53,.34,1.3)), head=hM, ui=[DUSTR], sfx=[(1.6, 'icicle', .15)])
R1 = cur[0]; cur[0] += 2.0; sh(R1, 'd_hurt', ((.44,.29,1.25),(.44,.28,1.4)), poses=[(0, 0), (.35, 1)], pd=.6, head=(.45,.27), talk=False, ui=[DUSTR], sfx=[(.5, 'heart', .8)])
q1 = say('i', .25, 4.0, .1); sh(q1-.1, 'i_close', ((.45,.38,1.0),(.45,.34,1.18)), head=hI, ui=[DUSTR])
k3 = say('f', 5.62, 7.52, .1); sh(k3-.1, 'f_close', ((.54,.31,1.4),(.54,.30,1.55)), head=hF, ui=[DUSTR])
R2 = cur[0]; cur[0] += 2.7; sh(R2, 'd_hurt', ((.44,.27,1.5),(.44,.26,1.75)), poses=[(0, 1), (.4, 2)], pd=.8, head=(.45,.27), talk=False, ui=[DUSTR], sfx=[(.2, 'heart', .9), (1.2, 'heart', .8)])
q2 = say('i', 6.12, 9.98, .1); sh(q2-.1, 'i_close', ((.44,.34,1.2),(.44,.32,1.35)), head=hI, ui=[DUSTR])
j2 = say('j', 4.95, 8.86, .1); sh(j2-.1, 'j_close', ((.56,.36,1.12),(.58,.40,1.25)), head=hJ, ui=[DUSTR])
m2 = say('m', 4.22, 8.72, .0); sh(m2-.1, 'm_laugh', ((.53,.37,1.05),(.53,.33,1.3)), head=hM, ui=[DUSTR])
R3 = cur[0]; sh(R3, 'd_hurt', ((.44,.27,1.6),(.44,.27,1.7)), poses=[(0, 2)], head=(.45,.27), talk=False, ui=[DUSTR]); cur[0] += 1.3
n1 = say('d3', 5.48, 6.95, .15); n2 = say('d3', 7.15, 8.95, .4)
sh(n1+.35, 'm_laugh', ((.53,.33,1.3),(.53,.31,1.5)), poses=[(0, 2), (.5, 3), (1.1, 2), (1.6, 3)], pd=.35, head=hM, talk=False, trans='fade', td=.3, ui=[DUSTR], grade=(.86, .84, .80), blink=False)
sh(n2+1.0, 'd_hurt', ((.44,.27,1.5),(.44,.29,1.25)), poses=[(0, 2), (.5, 3)], pd=.7, head=(.45,.27), talk=False, trans='fade', td=.35, ui=[DUSTR]); cur[0] += 1.7
FI = cur[0]; sh(FI, 'fist', ((.55,.42,1.0),(.62,.42,1.45)), ui=[DUSTR], sfx=[(.6, 'heart', .9), (1.5, 'heart', .9)], par=1.4); cur[0] += 2.7
# ================= СЦЕНА 4. ОНА ВХОДИТ
TU = cur[0]; sh(TU, 'turn', ((.5,.52,1.18),(.5,.42,1.0)), poses=[(0, 0), (.45, 1), (1.45, 2), (2.35, 3)], pd=.2, talk=False, ui=[DUSTR], sfx=[(.15, 'bark', .55)], shake=lambda lt: .5 if .45 < lt < 1.5 else 0); cur[0] = TU+3.5
m3 = say('m', 9.32, 11.52, .35); sh(m3-.12, 'm_shock', ((.52,.36,1.12),(.52,.34,1.25)), head=hM, blink=False, ui=[DUSTR])
p1 = say('d3', 10.0, 13.05, .3); sh(p1-.35, 'd_enter', ((.53,.36,1.0),(.53,.31,1.22)), head=(.53,.26), ui=[DUSTR])
k4 = say('f', 8.68, 11.9, -.16); sh(k4-.1, 'f_paper', ((.5,.45,1.0),(.48,.40,1.15)), head=(.48,.21), ui=[DUSTR]); k5 = say('f', 11.9, 13.44, .45); sh(k5+.0, 'f_paper', ((.47,.27,1.6),(.47,.26,1.75)), head=(.48,.21), ui=[DUSTR])
p2 = say('d3', 13.95, 15.02, 1.0); sh(p2-.3, 'd_enter', ((.53,.27,1.5),(.53,.26,1.6)), head=(.53,.26), ui=[DUSTR])
p3 = say('d3', 16.08, 18.48, .55); sh(p3-.75, 'd_final', ((.5,.38,1.05),(.5,.33,1.35)), head=(.5,.33), ui=[DUSTR], sfx=[(.05, 'heart', .9)])
PA = cur[0]; sh(PA, 'm_palm', ((.52,.36,1.1),(.52,.33,1.35)), poses=[(0, 0), (.45, 3)], pd=.13, head=hM, talk=False, blink=False, ui=[DUSTR], sfx=[(.45, 'boom', .6)]); cur[0] += 1.9
EN = cur[0]; sh(EN, 'd_final', ((.5,.31,1.5),(.5,.30,1.75)), head=(.5,.33), talk=False, ui=[DUSTR, dark(1.3, .8), text('Лишняя дочь', .455, 74, t0=2.1, d=.5), text('Продолжение следует', .505, 40, (214, 220, 235), t0=2.5, d=.5, font='InterDisplay-SemiBold.otf')], sfx=[(0, 'heart', 1.), (2.05, 'boom', .7)]); cur[0] += 4.4
DUR = round(cur[0]*24)/24
MO = mouth(WD, 0, DUR)
def laugh(a, b, hz=4.6, lo=.55, hi=1.):
    for f in range(int(a*24), int(b*24)): MO[f] = max(MO[f], lerp(lo, hi, .5+.5*math.sin((f/24-a)*2*math.pi*hz))*min(1, (f/24-a)/.15, (b-f/24)/.2+.1))
laugh(m2+3.2, R3); laugh(q1+3.3, q1+3.75, 4, .2, .5)
for a_ in SUB: a_[0] = max(0, a_[0])
for a_, b_ in zip(SUB, SUB[1:]): a_[1] = min(a_[1], b_[0]-.02)
A = Sheets(f'{EP}/sh')
def film(): return Film(S, A, MO, [tuple(x) for x in SUB], DUR)
def snd(n): p = f'{EP}/snd/{n}.mp3'; return p if os.path.exists(p) else f'{ROOT}/assets/sfx/{n}.mp3'
def do_mix(o):
    film(); h, b = f'{EP}/snd/m_hope.mp3', f'{EP}/snd/m_betray.mp3'
    mixer.mix(o, TL, {k: f'{EP}/vo/{k}.mp3' for k in {x[0] for x in TL}}, S, DUR, [(h, 0, 0, RUN+.2, .9, .3, 1.2), (h, 54, RUN-.3, HL+.5, 1.15, .5, 1.3), (b, 0, HL+.3, DUR, 1.0, 1.0, .5)], snd, gain={'d1': 1.15, 'd3': 1.15, 'z': 1., 'f': 1.1, 'm': 1.05, 'i': 1.05, 'j': 1.}, cut=('runsnow', 'bark', 'keys'), duck=.62)
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film().render(v[4], float(v[2]), float(v[3]))
    elif v[1] == '--mix': do_mix(v[2])
    elif v[1] == '--still': cv2.imwrite(v[3], film().frame(float(v[2])))
    elif v[1] == '--info':
        film(); print(DUR); [print(round(s.t, 2), round(s.end-s.t, 2), s.sheet) for s in S]; [print(x) for x in SUB]
    elif v[1] == '--sheet':
        f = film(); ts = [s.t+(s.end-s.t)*.62 for s in S]; w = 236; n = 9; im = np.zeros((((len(ts)+n-1)//n)*420, n*w, 3), np.uint8)
        for i, t in enumerate(ts): im[i//n*420:i//n*420+420, i%n*w:i%n*w+w] = cv2.resize(f.frame(t), (w, 420), interpolation=cv2.INTER_AREA)
        cv2.imwrite(v[2], im)
    elif v[1] == '--all':
        do_mix(v[2]+'.m4a'); run_all(os.path.abspath(__file__), DUR, v[2]+'.v.mp4'); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]])
