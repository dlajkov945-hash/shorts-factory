"""Сериал «Бездомная миллионерша» (рабочее имя «Лишняя дочь»), серия 1. film.py --sheet s.png | --still t f | --seg a b f | --mix f | --all out.mp4. Данные: EP=/папка с sh/ vo/ snd/"""
import sys, os, json, math; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
from film3d import *
import mixer
EP = os.environ.get('EP', HERE); WJ = {k: [x for x in v if any('а' <= c <= 'я' or c == 'ё' for c in x[0].lower())] for k, v in json.load(open(f'{EP}/vo/words.json')).items()}
TL, WD, SUB, cur = [], [], [], [0.]; PAD = [.16]  # общая пауза между репликами
def gap(s): cur[0] += s
def say(k, i, o, after=.15, sub=True):
    """реплика: трек k с i по o; возвращает время начала"""
    t = cur[0]; TL.append((k, i, o, t)); ws = [(w, t+b-i, t+e-i) for w, b, e in WJ[k] if i-.08 <= b < o]; WD.extend(ws); L, a0 = [], None
    for n, (w, b, e) in enumerate(ws):
        if not L: a0 = b
        L.append(w); s = ' '.join(L); end = n == len(ws)-1
        if sub and (end or (w[-1] in '.!?' and len(s) > 9) or len(s) > 37 or (w[-1] == ',' and len(s) > 20)): SUB.append([a0-.04, (ws[n+1][1]-.05 if not end else e+.18), s.rstrip('.,') if not s.endswith('...') else s, (255,255,255)]); L = []
    cur[0] += o-i+after+PAD[0]; return t
S = []
def sh(t, *p, **k): S.append(Shot(t, *p, **k)); return S[-1]
# ---------- рисунки на телефоне и билете
PQ = np.float32([[556,439],[814,451],[780,904],[517,879]]); NUM = ['7', '19', '31', '42']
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
            c('Ваш выигрыш', 390, F_('InterDisplay-SemiBold.otf', 46), (200, 214, 255)); v = int(120e6*eout(win)); c(f'{v:,}'.replace(',', ' '), 505, F_('InterDisplay-Black.otf', 92), (255, 210, 74)); c('рублей', 596, F_('InterDisplay-ExtraBold.otf', 56), (255, 210, 74)); c('Совпало 4 из 4', 720, F_('InterDisplay-SemiBold.otf', 42), (255, 255, 255))
        a = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR); M = cv2.getPerspectiveTransform(np.float32([[0,0],[580,0],[580,1060],[0,1060]]), PQ); w = cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_AREA); m = cv2.warpPerspective(np.full((1060, 580), 255, np.uint8), M, (W, H)); m = cv2.GaussianBlur(m, (3, 3), 0)
        x, y, ww, hh = 505, 430, 320, 484; q = np.s_[y:y+hh, x:x+ww]; k3 = cv2.merge([m[q]]*3); fr[q] = cv2.add(cv2.multiply(fr[q], 255-k3, scale=1/255), cv2.multiply(w[q], k3, scale=1/255))
        im = Image.fromarray(np.ascontiguousarray(fr[1140:1310, 570:910, ::-1])); d = ImageDraw.Draw(im)
        for i, n in enumerate(NUM):
            x, y = 56+i*75, 95-i*7; d.text((x, y), n, font=F_('InterDisplay-Black.otf', 46), fill=(38, 60, 78), anchor='mm')
            if i < k: d.ellipse((x-36, y-36, x+36, y+36), outline=(214, 60, 40), width=5)
        fr[1140:1310, 570:910] = np.array(im)[:, :, ::-1]
    return f
SNOW = specks(80, (255, 255, 255), (3, 13), (90, 260), 60, .8); SNOWB = specks(26, (255, 250, 245), (14, 34), (260, 420), 120, .34, seed=9)
FLOUR = specks(46, (150, 205, 255), (3, 10), (-26, -4), 9, .7, tw=True, seed=3); DUSTR = specks(34, (120, 180, 255), (3, 8), (-14, 10), 7, .5, tw=True, seed=5); GOLD = specks(60, (140, 220, 255), (4, 18), (-40, -10), 16, .6, tw=True, seed=7)
WARM = haze((110, 190, 255), .20)
hD, hZ, hF, hM, hI, hJ, hW = (.51, .35), (.54, .25), (.52, .37), (.57, .25), (.56, .29), (.52, .22), (.52, .22)
hL, hS, hU, hE, hP, hN = (.57, .40), (.48, .37), (.37, .22), (.53, .26), (.47, .26), (.53, .35)
# ================= СЦЕНА 1. ПЕКАРНЯ
gap(.75); a1 = say('d1', .2, 3.65, 1.0, sub=False); w3 = [t for w, t, e in WD if w[:3] in ('Сем', 'Дев', 'Три')]; b1 = say('d1', 4.75, 6.05, .25)
NT = w3+[b1+.75]
st = lambda t: (sum(t >= x+.35 for x in NT), clamp((t-(b1+1.75))/1.1))
sh(0, 'ticket', ((.60,.40,1.05),(.62,.47,1.38)), fx=[phone(st)], ui=[FLOUR, WARM, fade('in', .5)], sfx=[(x+.35, 'ding', .28) for x in w3])
sh(b1-.75, 'd_shock', ((.52,.40,1.05),(.53,.38,1.25)), head=(.54,.37), ui=[FLOUR], sfx=[(0, 'heart', .8), (.8, 'heart', .9)])
PH2 = b1+1.42; sh(PH2, 'ticket', ((.62,.35,1.9),(.615,.34,2.3)), fx=[phone(st)], ui=[FLOUR], trans='punch', sfx=[(.3, 'win', .6), (.35, 'cash', .3)])
cur[0] = PH2+2.75; c1 = say('d1', 6.65, 9.35, .1); sh(c1-.45, 'd_shock', ((.53,.38,1.3),(.52,.38,1.12)), head=(.54,.37), ui=[FLOUR], gain=1.1)
z1 = say('z', .12, 2.68, .2); sh(z1-.1, 'z_close', ((.54,.33,1.18),(.54,.28,1.35)), head=hZ, ui=[FLOUR, WARM])
d1 = say('d1', 10.2, 13.36, .25); sh(d1-.12, 'tray', ((.52,.32,1.2),(.56,.24,1.55)), poses=[(0, 0)], ui=[FLOUR], talk=False)
z2 = say('z', 4.28, 5.95, -.16); sh(z2-.12, 'z_close', ((.54,.27,1.5),(.54,.25,1.85)), head=hZ, ui=[FLOUR], sfx=[(.4, 'heart', .7)])
z3 = say('z', 5.95, 8.02, .5); sh(z3+.3, 'tray', ((.58,.36,1.15),(.56,.48,1.04)), poses=[(0, 0), (.12, 1), (.55, 2), (1.0, 3)], pd=.1, talk=False, ui=[FLOUR], sfx=[(.05, 'tray', 1.0)], shake=lambda lt: 2.4*math.exp(-((lt-.95)*5)**2) if lt > .5 else 0)
e1 = say('d2', 1.28, 4.7, -.16); sh(e1-.1, 'd_happy', ((.5,.38,1.08),(.51,.36,1.2)), head=hD, ui=[FLOUR, WARM]); sh(e1+1.0, 'post', ((.62,.40,1.05),(.60,.50,1.42)), par=1.3, sfx=[(0, 'swish', .25)])
e2 = say('d2', 4.7, 7.0, .15); sh(e2+.35, 'd_happy', ((.51,.36,1.3),(.51,.35,1.42)), head=hD, ui=[FLOUR, WARM])
z4 = say('z', 8.95, 12.1, .3); sh(z4-.08, 'hug', ((.52,.32,1.05),(.52,.21,1.6)), ui=[FLOUR, WARM], sfx=[(0, 'swish', .3)])
f1 = say('d2', 8.3, 9.92, .06); sh(f1-.12, 'd_dream', ((.52,.32,1.12),(.52,.28,1.25)), head=hW, ui=[FLOUR])
f2 = say('d2', 10.32, 11.86, .0); f2b = say('d0', 10.72, 14.2, .1)
sh(f2+.12, 'm_hide', ((.48,.36,1.08),(.47,.31,1.32)), poses=[(0, 0), (f2b-f2+1.2, 1), (f2b-f2+1.55, 2), (f2b-f2+2.3, 3), (f2b-f2+2.95, 2)], pd=.16, trans='glow', td=.45, head=(.47,.3), talk=False, blink=False, ui=[GOLD])
MD = cur[0]-.1; sh(MD, 'm_dream', ((.47,.31,1.32),(.47,.31,1.42)), poses=[(0, 2), (.55, 3)], pd=.25, trans='glow', td=.35, head=(.47,.3), talk=False, blink=False, ui=[GOLD]); cur[0] = MD+1.5
f3 = say('d2', 16.55, 21.0, .15); sh(f3-.1, 'boat', ((.55,.40,1.0),(.62,.24,1.5)), trans='glow', td=.45, ui=[GOLD], par=1.5)
f4 = say('d2', 22.25, 25.78, .2); sh(f4-.12, 'd_dream', ((.52,.27,1.4),(.52,.24,1.65)), head=hW, trans='glow', td=.35, ui=[FLOUR])
z5 = say('z', 12.88, 14.06, .5); sh(z5-.1, 'z_close', ((.54,.29,1.35),(.54,.28,1.42)), head=hZ, ui=[FLOUR])
g1 = say('d2', 26.8, 29.2, .0); sh(g1-.4, 'd_dream', ((.52,.24,1.75),(.52,.24,1.9)), head=hW, ui=[FLOUR])
g2 = say('d2', 29.65, 31.0, .5); sh(g2-.35, 'hands', ((.52,.44,1.05),(.58,.50,1.4)), ui=[FLOUR, WARM])
z6 = say('z', 14.8, 16.45, .12); sh(z6-.1, 'z_close', ((.54,.33,1.2),(.54,.31,1.32)), head=hZ, ui=[FLOUR])
h1 = say('d2', 32.15, 36.0, .3); sh(h1-.08, 'd_happy', ((.51,.35,1.42),(.5,.37,1.12)), head=hD, ui=[FLOUR, WARM])
# ================= СЦЕНА 2. БЕЖИТ ДОМОЙ
RUN = cur[0]; run = [(i*.15, i % 4) for i in range(60)]
sh(RUN, 'run', ((.5,.44,1.02),(.5,.30,1.5)), poses=run, pd=.15, trans='glow', td=.35, talk=False, ui=[SNOW, SNOWB], sfx=[(0, 'runsnow', .8), (0, 'whoosh_big', .35)], shake=.6, par=1.3)
cur[0] = RUN+4.2; i1 = say('d3', .1, 2.45, .5); STR = cur[0]-.1
sh(STR, 'stairs', ((.56,.36,1.02),(.60,.27,1.5)), ui=[SNOW, DUSTR][1:], sfx=[(.3, 'keys', .9)]); cur[0] = STR+3.4
# ================= СЦЕНА 3. ЗА ДВЕРЬЮ
PAD[0] = .3
i2 = cur[0]+.35; cur[0] = i2; say('d3', 3.2, 4.4, .3); HL = i2-.45
sh(HL, 'd_hurt', ((.40,.30,1.12),(.38,.26,1.35)), poses=[(0, 0)], head=hU, trans='fade', td=.3, talk=False, ui=[DUSTR])
k1 = say('f', .25, 3.42, -.16); sh(k1-.15, 'gap', ((.60,.46,1.02),(.60,.40,1.55)), ui=[DUSTR], par=1.4)
k2 = say('f', 4.55, 6.3, .15); sh(k2-.1, 'f_close', ((.52,.40,1.08),(.52,.37,1.25)), head=hF, ui=[DUSTR])
j1 = say('j', .03, 3.65, .15); sh(j1-.1, 'j_close', ((.55,.38,1.05),(.54,.28,1.35)), head=hJ, ui=[DUSTR])
m1 = say('m', .15, 3.5, .15); sh(m1-.1, 'm_close', ((.56,.34,1.15),(.57,.28,1.4)), head=hM, ui=[DUSTR]); sh(m1+1.75, 'serv', ((.52,.50,1.02),(.60,.52,1.55)), ui=[DUSTR], par=1.3, sfx=[(.1, 'icicle', .25)])
R1 = cur[0]; cur[0] += 1.8; sh(R1, 'd_hurt', ((.38,.26,1.4),(.37,.24,1.6)), poses=[(0, 0), (.35, 1)], pd=.6, head=hU, talk=False, ui=[DUSTR], sfx=[(.5, 'heart', .8)])
q1 = say('i', .25, 4.7, .05); sh(q1-.1, 'i_close', ((.52,.40,1.05),(.55,.31,1.35)), head=hI, ui=[DUSTR])
k3 = say('f', 7.05, 9.25, .1); sh(k3-.1, 'f_close', ((.52,.36,1.35),(.52,.35,1.5)), head=hF, ui=[DUSTR])
R2 = cur[0]; cur[0] += 2.3; sh(R2, 'd_hurt', ((.37,.24,1.6),(.37,.23,1.85)), poses=[(0, 1), (.4, 2)], pd=.8, head=hU, talk=False, ui=[DUSTR], sfx=[(.2, 'heart', .9), (1.2, 'heart', .8)])
q2 = say('i', 5.95, 10.48, .1); sh(q2-.1, 'i_close', ((.55,.32,1.4),(.56,.30,1.65)), head=hI, ui=[DUSTR])
j2 = say('j', 4.55, 9.5, .1); sh(j2-.1, 'j_close', ((.53,.26,1.45),(.58,.42,1.25)), head=hJ, ui=[DUSTR])
m2 = say('m', 4.4, 9.3, .0); sh(m2-.1, 'm_laugh', ((.55,.42,1.05),(.57,.40,1.45)), head=hL, ui=[DUSTR])
sh(m2+3.3, 'm_cover', ((.57,.40,1.45),(.57,.40,1.55)), poses=[(0, 0), (.4, 1), (.65, 2), (1.1, 3), (1.6, 2)], pd=.15, head=hL, talk=False, blink=False, ui=[DUSTR]); cur[0] += .6
R3 = cur[0]; sh(R3-.1, 'd_hurt', ((.37,.23,1.75),(.37,.23,1.85)), poses=[(0, 2)], head=hU, talk=False, ui=[DUSTR]); cur[0] += .9
n1 = say('d3', 5.4, 8.5, .5)
sh(n1+1.45, 'm_cover', ((.57,.40,1.45),(.57,.41,1.7)), poses=[(0, 0), (.6, 1), (.95, 2), (1.4, 3)], pd=.3, head=hL, talk=False, trans='fade', td=.3, ui=[DUSTR], grade=(.86, .84, .80), blink=False)
sh(n1+3.25, 'd_hurt', ((.37,.23,1.7),(.38,.25,1.4)), poses=[(0, 2), (.5, 3)], pd=.7, head=hU, talk=False, trans='fade', td=.35, ui=[DUSTR]); cur[0] += 1.4
FI = cur[0]; sh(FI, 'fist', ((.48,.45,1.02),(.42,.47,1.6)), ui=[DUSTR], sfx=[(.6, 'heart', .9), (1.5, 'heart', .9)], par=1.4); cur[0] += 2.5
# ================= СЦЕНА 4. ОНА ВХОДИТ
TU = cur[0]; sh(TU, 'turn', ((.5,.52,1.35),(.5,.42,1.14)), poses=[(0, 0), (.45, 1), (1.45, 2), (2.35, 3)], pd=.2, talk=False, ui=[DUSTR], sfx=[(.15, 'bark', .55)], shake=lambda lt: .5 if .45 < lt < 1.5 else 0); cur[0] = TU+3.4
m3 = say('m', 9.45, 11.9, .35); sh(m3-.12, 'm_say', ((.48,.40,1.1),(.48,.37,1.3)), head=hS, blink=False, ui=[DUSTR])
p1 = say('d3', 9.5, 12.8, .3); sh(p1-.35, 'd_enter', ((.53,.34,1.14),(.53,.28,1.45)), head=hE, ui=[DUSTR])
k4 = say('f', 10.55, 13.8, -.16); sh(k4-.1, 'f_paper', ((.48,.42,1.04),(.47,.34,1.25)), head=hP, ui=[DUSTR]); k5 = say('f', 15.0, 16.8, .45); sh(k5-.05, 'f_paper', ((.47,.28,1.6),(.47,.27,1.78)), head=hP, ui=[DUSTR])
p2 = say('d3', 13.65, 14.95, .9); sh(p2-.3, 'd_enter', ((.53,.27,1.6),(.53,.26,1.75)), head=hE, ui=[DUSTR])
p3 = say('d3', 15.75, 18.24, .55); sh(p3-.75, 'd_final', ((.52,.42,1.05),(.53,.36,1.4)), head=hN, ui=[DUSTR], sfx=[(.05, 'heart', .9)])
PA = cur[0]; sh(PA, 'm_shock', ((.48,.38,1.2),(.48,.36,1.45)), poses=[(0, 0), (.7, 2)], pd=.16, head=hS, talk=False, blink=False, ui=[DUSTR], sfx=[(.7, 'boom', .5)]); cur[0] += 1.8
SV = cur[0]; sh(SV, 'serv', ((.56,.50,1.3),(.60,.52,2.0)), ui=[DUSTR], par=1.3, sfx=[(.1, 'icicle', .3)]); cur[0] += 1.7
EN = cur[0]; sh(EN, 'd_final', ((.53,.35,1.5),(.53,.34,1.75)), head=hN, talk=False, ui=[DUSTR, dark(1.3, .8), text('Бездомная миллионерша', .455, 66, t0=2.1, d=.5), text('Продолжение следует', .556, 40, (214, 220, 235), t0=2.5, d=.5, font='InterDisplay-SemiBold.otf')], sfx=[(0, 'heart', 1.), (2.05, 'boom', .7)]); cur[0] += 4.4
DUR = round(cur[0]*24)/24
MO = mouth(WD, 0, DUR)
def laugh(a, b, hz=4.6, lo=.55, hi=1.):
    for f in range(int(a*24), int(b*24)): MO[f] = max(MO[f], lerp(lo, hi, .5+.5*math.sin((f/24-a)*2*math.pi*hz))*min(1, (f/24-a)/.15, (b-f/24)/.2+.1))
laugh(m2+3.35, R3-.1); laugh(q1+3.6, q1+4.4, 4, .2, .5); laugh(e2+1.0, e2+2.2, 4.4, .2, .6)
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
