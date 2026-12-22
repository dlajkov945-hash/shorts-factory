"""Film3D: живой 3D-мультфильм из листов 2x2 (четыре состояния одного кадра), без платного оживления.
Лист: 0 = рот закрыт, 1 = приоткрыт, 2 = широко, 3 = глаза закрыты (или 4 позы одного действия).
Губы идут по буквам слов, моргание, дыхание, покачивание головы, глубина (Depth Anything) для движения камеры. Описание: engine/SERIAL.md"""
import cv2, numpy as np, os, math, subprocess, sys, functools
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS = 1080, 1920, 24
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'motion', 'fonts')
def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def ease(x): x = clamp(x); return x*x*(3-2*x)
def eout(x): return 1-(1-clamp(x))**3
def lerp(a, b, u): return a+(b-a)*u
def rnd(i, k=0): return (math.sin(i*127.1+k*311.7)*43758.5453) % 1.0

# ---------- подготовка листа: выравнивание, маски, потоки, глубина ----------
def flow(a, b):
    f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f.setFinestScale(1)
    g = [cv2.cvtColor(cv2.resize(x, (W//2, H//2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for x in (a, b)]
    q = f.calc(g[0], g[1], None); return cv2.GaussianBlur(q, (0, 0), 3)*2
def align(base, im):
    g = [cv2.cvtColor(cv2.resize(x, (W//3, H//3), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for x in (base, im)]
    M = np.eye(2, 3, dtype=np.float32)
    try: _, M = cv2.findTransformECC(g[0], g[1], M, cv2.MOTION_EUCLIDEAN, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5), None, 5)
    except cv2.error: return im
    M[:, 2] *= 3; return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
def dmask(a, b, thr=14, grow=31, blur=17):
    d = cv2.absdiff(cv2.GaussianBlur(a, (0, 0), 3), cv2.GaussianBlur(b, (0, 0), 3)).max(2); m = (d > thr).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); return m
def depth(im, onnx):
    import onnxruntime as ort
    s = ort.InferenceSession(onnx, providers=['CPUExecutionProvider']); w, h = 294, 518
    x = cv2.cvtColor(cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32)/255; x = ((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = s.run(None, {s.get_inputs()[0].name: x})[0][0]; a, b = np.percentile(d, 2), np.percentile(d, 98); d = np.clip((d-a)/(b-a), 0, 1)
    d = cv2.dilate(d.astype(np.float32), np.ones((5, 5))); return cv2.GaussianBlur(cv2.resize(d, (W//4, H//4)), (0, 0), 5)
def prep(src, out, kind, onnx, face=None):
    """kind: talk | pose | single. face=(x0,y0,x1,y1) в долях: где искать рот и глаза"""
    if os.path.exists(out): return
    im = cv2.imread(src); r = {}
    if kind == 'single': C = [cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)]
    else:
        h, w = im.shape[0]//2, im.shape[1]//2; q = 4; C = [im[y*h+q:(y+1)*h-q, x*w+q:(x+1)*w-q] for y in (0, 1) for x in (0, 1)]; C = [cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC) for c in C]
        C = [C[0]]+[align(C[0], c) for c in C[1:]]
    C = [cv2.addWeighted(c, 1.35, cv2.GaussianBlur(c, (0, 0), 1.6), -.35, 0) for c in C]
    r['C'] = np.stack(C); r['D'] = depth(C[0], onnx).astype(np.float16)
    if kind == 'talk':
        fx0, fy0, fx1, fy1 = [int(v*s) for v, s in zip(face, (W, H, W, H))]; F = np.zeros((H, W), np.uint8); F[fy0:fy1, fx0:fx1] = 1
        m = (dmask(C[0], C[2]) | dmask(C[0], C[1]))*F; e = dmask(C[0], C[3], 16)*F
        ys = np.where(m.any(1))[0]; e[int(fy0+(fy1-fy0)*.62):] = 0
        for n, k, g, b in (('M', m, 41, 15), ('E', e, 25, 9)):
            k = cv2.dilate(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (g, g))); r[n] = (cv2.GaussianBlur(k.astype(np.float32), (0, 0), b)*255).clip(0, 255).astype(np.uint8)
        P = ((0, 1), (1, 2))
    else: P = ((0, 1), (1, 2), (2, 3), (3, 0)) if kind == 'pose' else ()
    for a, b in P: r[f'f{a}{b}'] = cv2.resize(flow(C[a], C[b]), (W//4, H//4)).astype(np.float16); r[f'f{b}{a}'] = cv2.resize(flow(C[b], C[a]), (W//4, H//4)).astype(np.float16)
    np.savez(out, **r)

GX, GY = np.meshgrid(np.arange(W//4, dtype=np.float32)*4+1.5, np.arange(H//4, dtype=np.float32)*4+1.5)
def warp(im, dx, dy, roi=None):
    mx, my = cv2.resize(GX+dx, (W, H)), cv2.resize(GY+dy, (W, H)); return cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
def morph(C, r, a, b, t):
    if t <= .01: return C[a]
    if t >= .99: return C[b]
    f, g = r[f'f{a}{b}'], r[f'f{b}{a}']; A = warp(C[a], -f[..., 0]*t, -f[..., 1]*t); B = warp(C[b], -g[..., 0]*(1-t), -g[..., 1]*(1-t)); return cv2.addWeighted(A, 1-t, B, t, 0)
def paste(base, top, mask, k=1.):
    x, y, w, h = cv2.boundingRect(mask)
    if not w: return base
    s = np.s_[y:y+h, x:x+w]; m = cv2.merge([mask[s]]*3)
    if k < 1: m = cv2.convertScaleAbs(m, alpha=k)
    o = base.copy(); o[s] = cv2.add(cv2.multiply(base[s], 255-m, scale=1/255), cv2.multiply(top[s], m, scale=1/255)); return o

# ---------- губы ----------
VO = {'а':1.,'я':.95,'о':.72,'ё':.72,'э':.62,'е':.55,'у':.34,'ю':.34,'и':.4,'ы':.42,'б':0.,'п':0.,'м':0.,'в':.12,'ф':.12}
def mouth(words, t0s, dur, fps=FPS, gain=1.):
    """words: [(слово, с, по)] уже в общем времени -> открытость рта по кадрам"""
    n = int(dur*fps)+2; k = 4; a = np.zeros(n*k, np.float32)
    for w, s, e in words:
        L = [c for c in w.lower() if c.isalpha()]
        if not L: continue
        ws = [1.6 if c in 'аяоёэеуюиы' else .8 for c in L]; tot = sum(ws); t = s; e = min(e, s+.16*len(L)+.12)
        for c, q in zip(L, ws): d = (e-s)*q/tot; a[int(t*fps*k):max(int(t*fps*k)+1, int((t+d)*fps*k))] = VO.get(c, .24); t += d
    g = np.exp(-.5*(np.arange(-8, 9)/3.0)**2); a = np.convolve(a, g/g.sum(), 'same'); return (a[::k][:n]*gain).clip(0, 1)

class Sheets:
    def __init__(s, d): s.d, s._ = d, {}
    def __call__(s, n):
        if n not in s._:
            if len(s._) > 5: s._.pop(next(iter(s._)))
            z = np.load(f'{s.d}/{n}.npz'); s._[n] = {k: (z[k].astype(np.float32) if z[k].dtype == np.float16 else z[k]) for k in z.files}
        return s._[n]
@functools.lru_cache(64)
def label(txt, size, color=(255, 255, 255), font='InterDisplay-SemiBold.otf', maxw=.72, tr=0):
    f = ImageFont.truetype(f'{FD}/{font}', size); L = ['']
    for w in txt.split():
        if f.getlength((L[-1]+' '+w).strip()) > W*maxw: L.append(w)
        else: L[-1] = (L[-1]+' '+w).strip()
    lh = int(size*1.24); im = Image.new('RGBA', (W, lh*len(L)+60), (0, 0, 0, 0)); sh = Image.new('L', im.size, 0); d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for i, l in enumerate(L): x = (W-f.getlength(l))/2; ds.text((x, 30+i*lh), l, font=f, fill=235, stroke_width=3, stroke_fill=235)
    S = cv2.GaussianBlur(np.array(sh), (0, 0), 7).astype(np.float32)*.85
    for i, l in enumerate(L): x = (W-f.getlength(l))/2; d.text((x, 30+i*lh), l, font=f, fill=color+(255,))
    a = np.array(im).astype(np.float32); A = a[..., 3:]/255; sa = np.maximum(S/255*.8, 0)[..., None]; out = A+sa*(1-A); rgb = a[..., 2::-1]*A/np.maximum(out, 1e-3); return rgb.astype(np.float32), out.astype(np.float32), len(L)
def put(fr, lab, y, a=1., s=1.):
    rgb, al, _ = lab; h = rgb.shape[0]; y = int(y); r = fr[y:y+h].astype(np.float32); k = al[:len(r)]*a; fr[y:y+h] = (r*(1-k)+rgb[:len(r)]*k).astype(np.uint8)

class Shot:
    """sheet; cam ((x,y,zoom),(x,y,zoom)); talk = открытость рта; poses [(сек, номер), ...] ; head=(x,y) центр головы для покачивания; fx [fn(fr,sh,t,lt,dur)] до камеры (в листе), ui после"""
    def __init__(s, t, sheet, cam=((.5,.5,1.02),(.5,.5,1.1)), poses=None, pd=.18, head=None, sway=1., par=1., fx=(), ui=(), sfx=(), trans='cut', shake=0., grade=None, blink=True, talk=True, gain=1., td=.4, emo=0):
        s.__dict__.update(locals()); del s.__dict__['s']; s.end = None
class Film:
    def __init__(s, shots, sheets, mouthf, subs, dur, mark='лайков'):
        s.S = sorted(shots, key=lambda q: q.t); s.A, s.m, s.subs, s.dur, s.mark = sheets, mouthf, subs, dur, mark
        for a, b in zip(s.S, s.S[1:]): a.end = b.t
        s.S[-1].end = dur
        yy, xx = np.mgrid[0:H//8, 0:W//8]; d = np.hypot(xx/(W/8)-.5, (yy/(H/8)-.5)*.86); v = 1-.42*np.clip((d-.36)/.4, 0, 1)**1.7; s.vig = cv2.merge([cv2.resize((v*255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)]*3)
        r = np.random.default_rng(1); s.grain = [cv2.merge([cv2.resize(r.normal(0, 1.8, (H//2, W//2)).clip(-20, 20).astype(np.int16), (W, H), interpolation=cv2.INTER_LINEAR)]*3) for _ in range(4)]
    def shot(s, sh, t):
        r = s.A(sh.sheet); C = r['C']; lt = t-sh.t; dur = sh.end-sh.t
        if sh.poses:
            P = sh.poses; k = 0
            for i, (x, p) in enumerate(P):
                if lt >= x: k = i
            fr = C[P[k][1]]
            if k and lt-P[k][0] < sh.pd:
                a, b = P[k-1][1], P[k][1]; u = ease((lt-P[k][0])/sh.pd)
                fr = morph(C, r, a, b, u) if f'f{a}{b}' in r else cv2.addWeighted(C[a], 1-u, C[b], u, 0)
        elif 'M' in r:
            m = float(s.m[min(len(s.m)-1, int(t*FPS+.5))])*sh.gain if sh.talk else 0.
            m = min(1., m); fr = C[0]
            if m > .02:
                top = morph(C, r, 0, 1, m/.45) if m < .45 else morph(C, r, 1, 2, (m-.45)/.55); fr = paste(C[0], top, r['M'])
            if sh.blink:
                bt = (t+rnd(int(sh.t*7)))*1.0; c = bt % 2.9
                if .04 < c < .165: fr = paste(fr, C[3], r['E'])   # моргание: три кадра, без полупрозрачных фаз
        else: fr = C[0]
        if sh.fx:
            fr = fr.copy()
            for f in sh.fx: f(fr, sh, t, lt, dur)
        (x0, y0, z0), (x1, y1, z1) = sh.cam; u = clamp(lt/dur); u = u*.6+ease(u)*.4; z = z0*(z1/z0)**u; x, y = lerp(x0, x1, u), lerp(y0, y1, u)
        if sh.trans == 'punch' and lt < .28: z *= 1+.10*(1-eout(lt/.28))
        k = sh.shake(lt) if callable(sh.shake) else sh.shake; x += .0022*math.sin(t*.9)+k*.004*math.sin(t*51); y += .0018*math.sin(t*.7+1)+k*.004*math.sin(t*43+1)
        x = clamp(x, .5/z, 1-.5/z); y = clamp(y, .5/z, 1-.5/z); X, Y = x*W, y*H
        D = r['D']; px = (17*math.sin(t*.55+sh.t)+22*(u-.5))*sh.par; py = (6*math.sin(t*.43+2))*sh.par
        ox = X+(GX-W/2)/z; oy = Y+(GY-H/2)/z; d = cv2.remap(D, (ox-1.5)/4, (oy-1.5)/4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)-.45
        zz = 1-.035*(u-.3)*d*sh.par; ox = X+(ox-X)*zz; oy = Y+(oy-Y)*zz; ox += px*d; oy += py*d
        if sh.head and sh.sway:
            hx, hy = sh.head[0]*W, sh.head[1]*H; w_ = np.exp(-(((ox-hx)/(W*.30))**2+((oy-hy)/(H*.19))**2)**1.5); ta = float(s.m[min(len(s.m)-1, int(t*FPS+.5))]) if sh.talk and 'M' in r else 0
            an = (.011*math.sin(t*1.25+sh.t)+.006*math.sin(t*2.9))*sh.sway; ny = hy+H*.17; nod = (4*math.sin(t*1.7)+7*ta)*sh.sway
            ox += w_*((oy-ny)*an); oy += w_*(-(ox-hx)*an-nod)
        br = 3.2*math.sin(t*1.9+sh.t); oy += np.clip((oy/H-.45)*2.5, 0, 1)*br*(d+.45)
        out = cv2.remap(fr, cv2.resize(ox.astype(np.float32), (W, H)), cv2.resize(oy.astype(np.float32), (W, H)), cv2.INTER_LINEAR if z < 1.6 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
        if sh.grade is not None: out = cv2.multiply(out, np.array(sh.grade+(1.,), np.float64)[:4])
        for f in sh.ui: f(out, sh, t, lt, dur)
        return out
    def frame(s, t, subs=True):
        i = 0
        for j, sh in enumerate(s.S):
            if sh.t <= t+1e-6: i = j
        sh = s.S[i]; lt = t-sh.t; fr = s.shot(sh, t)
        if sh.trans == 'fade' and i and lt < sh.td: fr = cv2.addWeighted(s.shot(s.S[i-1], t), 1-ease(lt/sh.td), fr, ease(lt/sh.td), 0)
        if sh.trans == 'glow' and i and lt < sh.td:
            u = ease(lt/sh.td); fr = cv2.addWeighted(s.shot(s.S[i-1], t), 1-u, fr, u, 0); w_ = int(150*math.sin(math.pi*u)); fr = cv2.add(fr, np.full_like(fr, (w_*3//4, w_*9//10, w_)))
        fr = cv2.multiply(fr, s.vig, scale=1/255); fr = cv2.add(fr, s.grain[int(t*FPS) % 4], dtype=cv2.CV_8U)
        if sh.trans == 'flash' and lt < .25: w_ = int(170*(1-lt/.25)); fr = cv2.add(fr, np.full_like(fr, (w_,)*3))
        if subs:
            for a, b, tx, c in s.subs:
                if a <= t < b: put(fr, label(tx, 50, c), H*.745-(label(tx, 50, c)[2]-1)*31, min(1, (t-a)/.1, (b-t)/.1+.2))
        if s.mark: put(fr, label(s.mark, 25, (255, 255, 255)), H*.815, .26)
        return fr
    def render(s, out, t0, t1, crf=17):
        p = subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','format=yuv420p','-c:v','libx264','-threads','1','-preset','veryfast','-crf',str(crf),'-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out], stdin=subprocess.PIPE)
        for f in range(round(t0*FPS), round(t1*FPS)): p.stdin.write(s.frame(f/FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0

# ---------- эффекты (ui: поверх, fx: в листе) ----------
def _dot(r, col):
    n = max(3, int(r*2.6))|1; y, x = np.mgrid[0:n, 0:n]; d = np.hypot(x-n//2, y-n//2)/(n/2); return (np.clip(1-d, 0, 1)**1.6)[..., None]*np.array(col, np.float32)
def specks(n, col=(255, 255, 255), size=(3, 11), v=(0, 90), wind=30, a=.8, tw=False, seed=0):
    """снег (v>0), мука и пыль в свете (v<0)"""
    B = [_dot(lerp(size[0], size[1], rnd(i, 3+seed)**2), col)*a*(.35+.65*rnd(i, 5+seed)) for i in range(n)]
    def f(fr, sh, t, lt, dur):
        for i, b in enumerate(B):
            k = b.shape[0]; sp = lerp(v[0], v[1], .3+.7*rnd(i, 3+seed)); y = int((rnd(i, 1+seed)*(H+80)+t*sp) % (H+80)-40); x = int((rnd(i, 2+seed)*(W+80)+t*wind*(.4+rnd(i, 4+seed))+16*math.sin(t*.9+i)) % (W+80)-40)
            if x < 0 or y < 0 or x+k >= W or y+k >= H: continue
            q = b*(.45+.55*abs(math.sin(t*1.3+i))) if tw else b; r = fr[y:y+k, x:x+k]; r[:] = np.minimum(255, r+q).astype(np.uint8)
    return f
def fade(kind='out', d=.8):
    def f(fr, sh, t, lt, dur):
        u = clamp((lt-(dur-d))/d) if kind == 'out' else 1-clamp(lt/d)
        if u > 0: fr[:] = cv2.convertScaleAbs(fr, alpha=1-ease(u))
    return f
def haze(col=(120, 200, 255), a=.16):
    yy, xx = np.mgrid[0:H//16, 0:W//16]; m = np.clip(1-np.hypot((xx/(W/16)-.75)*1.0, (yy/(H/16)-.1)*.9), 0, 1)**1.5; L = cv2.resize((m[..., None]*np.array(col)*a).astype(np.float32), (W, H)).astype(np.uint8)
    def f(fr, sh, t, lt, dur): cv2.add(fr, cv2.convertScaleAbs(L, alpha=.8+.2*math.sin(t*1.3)), dst=fr)
    return f
def text(txt, y, size, color=(255, 255, 255), t0=0., font='InterDisplay-ExtraBold.otf', d=.4):
    def f(fr, sh, t, lt, dur):
        if lt > t0: put(fr, label(txt, size, color, font), y*H, ease((lt-t0)/d))
    return f
def run_all(script, dur, out, seg=12., n=2):
    P = []; a = 0.
    while a < dur-1e-3: b = min(dur, a+seg); P.append((a, b, f'{out}.{len(P):03d}.mp4')); a = b
    q, r = list(P), []
    while q or r:
        while q and len(r) < n: p = q.pop(0); r.append(subprocess.Popen([sys.executable, script, '--seg', str(p[0]), str(p[1]), p[2]]))
        assert r.pop(0).wait() == 0
    open(out+'.txt', 'w').write(''.join(f"file '{os.path.abspath(p[2])}'\n" for p in P)); subprocess.check_call(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',out+'.txt','-c','copy',out]); [os.remove(p[2]) for p in P]; os.remove(out+'.txt')
