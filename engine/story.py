"""Story engine: длинные мультистории 16:9 (и вертикальные тизеры из тех же сцен).
Фоны и позы героев = картинки от нейросети (прозрачные спрайты), камера, свет, снег, текст, движение = код (skia).
Сцена = Shot. Мир 1920x1080, координаты 0..1. Подробно: engine/STORY.md"""
import skia, numpy as np, math, os, subprocess, sys, functools
from PIL import Image, ImageFilter

WW, WH = 1920, 1080
def world(w, h):
    """Размер мира. Для родных вертикальных Shorts: world(1080, 1920) ДО создания Film (фоны тогда рисовать 9:16)"""
    global WW, WH; WW, WH = w, h
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'motion', 'fonts')
LIN = skia.SamplingOptions(skia.FilterMode.kLinear)
MIP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def ease(x): x = clamp(x); return x*x*(3-2*x)
def eout(x): x = clamp(x); return 1-(1-x)**3
def back(x): x = clamp(x); c = 1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def lerp(a, b, u): return a+(b-a)*u
def rnd(i, k=0): return (math.sin(i*127.1+k*311.7)*43758.5453) % 1.0
def col(h, a=1.0):
    h = h.lstrip('#'); return skia.Color(int(h[:2],16), int(h[2:4],16), int(h[4:6],16), int(255*clamp(a)))

@functools.lru_cache(None)
def font(name, size):
    m = {'black':'InterDisplay-Black.otf','bold':'InterDisplay-ExtraBold.otf','semi':'InterDisplay-SemiBold.otf','hand':'Caveat.ttf','wide':'Unbounded.ttf','mono':'JetBrainsMono.ttf'}
    f = skia.Font(skia.Typeface.MakeFromFile(os.path.join(FD, m[name])), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f

def find(d, n):
    for e in ('jpg','webp','png'):
        if os.path.exists(f'{d}/{n}.{e}'): return f'{d}/{n}.{e}'
    raise FileNotFoundError(f'{d}/{n}')
class Assets:
    def __init__(s, bgdir, cutdir): s.b, s.c, s._ = bgdir, cutdir, {}
    def bg(s, n):
        if n not in s._:
            im = Image.open(find(s.b, n)).convert('RGB').resize((WW*6//5, WH*6//5), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 70, 2))
            a = np.dstack([np.array(im), np.full((WH*6//5, WW*6//5),255,np.uint8)]); s._[n] = skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
        return s._[n]
    def cut(s, n):
        if n not in s._:
            im = Image.open(find(s.c, n)).convert('RGBA'); k = min(3, max(1, 1150/im.height))
            p = 6; q = Image.new('RGBA', (im.width+2*p, im.height+p), (0,0,0,0)); q.paste(im, (p, p)); im = q
            a = np.array(im).astype(np.float32); al = a[...,3:]/255; a[...,:3] *= al
            pm = Image.fromarray(a.clip(0,255).astype(np.uint8), 'RGBA')
            z = np.stack([np.array(pm.getchannel(c).resize((int(im.width*k), int(im.height*k)), Image.BICUBIC).filter(ImageFilter.UnsharpMask(1.4, 60, 2))) for c in 'RGBA'], -1)
            z[...,:3] = np.minimum(z[...,:3], z[...,3:])
            s._[n] = skia.Image.fromarray(np.ascontiguousarray(z), colorType=skia.kRGBA_8888_ColorType, copy=True) if False else skia.Image.MakeRasterCopy(skia.Pixmap(skia.ImageInfo.Make(z.shape[1], z.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), np.ascontiguousarray(z), z.shape[1]*4)).withDefaultMipmaps()
        return s._[n]

class Sp:
    """Герой на сцене. x,y = точка ног (0..1), h = рост в долях кадра. pose: имя или [(сек, имя), ...].
    enter: pop left right up drop fade; move: [(сек,x,y),...]; walk: прыгающая походка; talk: [(с,по),...]; tint: цвет умножения; blink: имя с закрытыми глазами"""
    def __init__(s, pose, x, y, h, flip=False, enter=None, t=0., out=None, move=None, walk=False, talk=(), tint=None, shadow=True, blink=None, rot=0., spin=0., par=1., alpha=1., shake=0., calm=1., scale=None):
        s.__dict__.update(locals()); del s.__dict__['s']

class Shot:
    """bg: имя картинки или '#цвет'. cam: ((x,y,zoom),(x,y,zoom)). sp: [Sp]. fx: [fn(c,film,shot,lt,dur)] в мире; ui: то же на экране.
    trans: cut | fade | punch | flash; sfx: [(сек, имя, громкость)]; fxv: центр x для вертикального кадра"""
    def __init__(s, t, bg, cam=((.5,.5,1.02),(.5,.5,1.1)), sp=(), fx=(), ui=(), trans='cut', sfx=(), shake=0., grade=None, gain=1., vig=.55, fxv=None, fade=.35):
        s.__dict__.update(locals()); del s.__dict__['s']; s.end = None

class Film:
    def __init__(s, shots, assets, W=1920, H=1080, fps=24, mark='лайков'):
        s.S = sorted(shots, key=lambda q: q.t); s.A = assets; s.W, s.H, s.fps, s.mark = W, H, fps, mark
        for a, b in zip(s.S, s.S[1:]): a.end = b.t
        s.base = max(W/WW, H/WH); s.vert = H > W
        yy, xx = np.mgrid[0:H//4, 0:W//4].astype(np.float32); d = np.hypot((xx/(W/4)-.5)*1.0, (yy/(H/4)-.5)*.9)
        v = np.zeros((H//4, W//4, 4), np.uint8); v[...,3] = (np.clip((d-.38)/.42, 0, 1)**1.6*255).astype(np.uint8)
        s.vig = skia.Image.fromarray(v, colorType=skia.kRGBA_8888_ColorType)
        n = 128; yy, xx = np.mgrid[0:n, 0:n]; d = np.hypot(xx-63.5, yy-63.5)/64; g = (np.clip(1-d, 0, 1)**2.2*255).astype(np.uint8)
        s.glow_ = skia.Image.MakeRasterCopy(skia.Pixmap(skia.ImageInfo.Make(n, n, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), np.ascontiguousarray(np.stack([g]*4, -1)), n*4))
    # ---- помощники рисования
    def glow(s, c, x, y, r, color, a=1., add=True):
        p = skia.Paint(AntiAlias=True, Alphaf=clamp(a)); p.setColorFilter(skia.ColorFilters.Blend(col(color), skia.BlendMode.kModulate))
        if add: p.setBlendMode(skia.BlendMode.kPlus)
        c.drawImageRect(s.glow_, skia.Rect.MakeXYWH(x-r, y-r, 2*r, 2*r), LIN, p)
    def text(s, c, txt, x, y, size, f='black', color='#ffffff', a=1., align='c', stroke=None, sw=0, shadow=0):
        ft = font(f, round(size, 1)); w = ft.measureText(txt); x0 = x-w/2 if align == 'c' else x-w if align == 'r' else x
        if shadow: c.drawString(txt, x0, y+size*.05, ft, skia.Paint(AntiAlias=True, Color=skia.Color(0,0,0,int(170*clamp(a)*shadow)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size*.09)))
        if stroke: c.drawString(txt, x0, y, ft, skia.Paint(AntiAlias=True, Color=col(stroke, a), Style=skia.Paint.kStroke_Style, StrokeWidth=sw or size*.14, StrokeJoin=skia.Paint.kRound_Join))
        c.drawString(txt, x0, y, ft, skia.Paint(AntiAlias=True, Color=col(color, a))); return w
    # ---- кадр
    def sprite(s, c, k, t, lt, dur, seed):
        if lt < k.t or (k.out and lt > k.out): return
        q = lt-k.t; pose = k.pose; since = 9.
        if not isinstance(pose, str):
            cur = pose[0]
            for it in pose:
                if lt >= it[0]: cur = it
            since = lt-cur[0] if cur is not pose[0] else 9.; pose = cur[1]
        if k.blink and pose == (k.pose if isinstance(k.pose, str) else k.pose[0][1]) and ((t+seed*1.3) % 3.1) < .13: pose = k.blink
        im = s.A.cut(pose); x, y, rot, a = k.x, k.y, k.rot, k.alpha; vx = 0
        if k.move:
            m = k.move
            if lt <= m[0][0]: x, y = m[0][1:3]
            elif lt >= m[-1][0]: x, y = m[-1][1:3]
            else:
                for p, r in zip(m, m[1:]):
                    if p[0] <= lt <= r[0]:
                        u = (lt-p[0])/(r[0]-p[0]); u = u if k.walk else ease(u); x, y = lerp(p[1], r[1], u), lerp(p[2], r[2], u); vx = 1
        sx = sy = 1.
        if k.enter and q < .6:
            u = q/.42
            if k.enter == 'pop': z = back(u); sx, sy = z, z
            elif k.enter == 'left': x += (eout(u)-1)*.35
            elif k.enter == 'right': x -= (eout(u)-1)*.35
            elif k.enter == 'up': y += (1-back(u))*.45
            elif k.enter == 'drop': y -= (1-eout(u))*.6
            a *= clamp(q/.16) if k.enter == 'fade' or k.enter == 'pop' else 1
            if k.enter == 'fade': a *= ease(q/.5)
        if since < .3: z = math.sin(since/.3*math.pi); sy *= 1-.05*z; sx *= 1+.04*z
        ph = t*1.9+seed*2.1; sy *= 1+.0075*math.sin(ph)*k.calm; sk = .012*math.sin(t*.9+seed)*k.calm
        if k.walk and vx: hop = abs(math.sin(t*7.5)); y -= hop*.014; rot += math.sin(t*7.5)*2.2; sk += .03
        for p, r in k.talk:
            if p <= t <= r: b = abs(math.sin((t-p)*8.5)); sy *= 1+.014*b; rot += math.sin((t-p)*5.1)*.6
        if k.shake: x += math.sin(t*61)*k.shake; y += math.sin(t*47)*k.shake*.6
        if k.spin: rot += k.spin*q
        H = k.h*WH; W = im.width()*H/im.height(); X, Y = x*WW, y*WH
        if k.shadow:
            p = skia.Paint(AntiAlias=True, Alphaf=.33*a); p.setColorFilter(skia.ColorFilters.Blend(skia.ColorBLACK, skia.BlendMode.kSrcIn))
            g = clamp(1-(k.y-y)*3, .3, 1); c.drawImageRect(s.glow_, skia.Rect.MakeXYWH(X-W*.55*g, k.y*WH-H*.05, W*1.1*g, H*.1), LIN, p)
        c.save(); c.translate(X, Y); c.rotate(rot); c.skew(sk, 0); c.scale(sx*(-1 if k.flip else 1), sy)
        p = skia.Paint(AntiAlias=True, Alphaf=clamp(a))
        if k.tint: p.setColorFilter(skia.ColorFilters.Blend(col(k.tint), skia.BlendMode.kModulate))
        c.drawImageRect(im, skia.Rect.MakeXYWH(-W/2, -H, W, H), MIP, p); c.restore()
    def shot(s, c, sh, t, alpha=1.):
        lt = t-sh.t; dur = (sh.end or sh.t+4)-sh.t; u = clamp(lt/dur)
        (x0,y0,z0),(x1,y1,z1) = sh.cam; e = u*.55+ease(u)*.45
        z = z0*(z1/z0)**e; x, y = lerp(x0,x1,e), lerp(y0,y1,e)
        if sh.trans == 'punch' and lt < .3: z *= 1+.16*(1-eout(lt/.3))
        if sh.shake:
            k = sh.shake if not callable(sh.shake) else sh.shake(lt); x += math.sin(t*53)*k*.004; y += math.sin(t*41+1)*k*.006
        z *= s.base
        vw, vh = s.W/z/WW, s.H/z/WH
        if s.vert: x = (sh.fxv if sh.fxv is not None else x)
        x += math.sin(t*.43)*.0025; y += math.sin(t*.37+2)*.003
        x = clamp(x, vw/2, 1-vw/2) if vw < 1 else .5; y = clamp(y, vh/2, 1-vh/2) if vh < 1 else .5
        if alpha < 1: c.saveLayerAlpha(None, int(255*alpha))
        c.save(); c.translate(s.W/2, s.H/2); c.scale(z, z); c.translate(-x*WW, -y*WH)
        if sh.bg.startswith('#'): c.drawColor(col(sh.bg))
        else:
            p = skia.Paint()
            if sh.gain != 1: g = sh.gain; r_ = [int(sh.grade[i:i+2],16)/255 if sh.grade else 1 for i in (1,3,5)]; p.setColorFilter(skia.ColorFilters.Matrix([g*r_[0],0,0,0,0, 0,g*r_[1],0,0,0, 0,0,g*r_[2],0,0, 0,0,0,1,0]))
            elif sh.grade: p.setColorFilter(skia.ColorFilters.Blend(col(sh.grade), skia.BlendMode.kModulate))
            c.drawImageRect(s.A.bg(sh.bg), skia.Rect.MakeWH(WW, WH), LIN, p)
        for i, k in enumerate(sh.sp):
            if callable(k): k(c, s, sh, lt, dur)
            else: s.sprite(c, k, t, lt, dur, i+1)
        for f in sh.fx: f(c, s, sh, lt, dur)
        c.restore()
        if sh.vig: c.drawImageRect(s.vig, skia.Rect.MakeWH(s.W, s.H), LIN, skia.Paint(Alphaf=sh.vig))
        for f in sh.ui: f(c, s, sh, lt, dur)
        if sh.trans == 'flash' and lt < .35: c.drawColor(skia.Color(255,255,255,int(235*(1-lt/.35)**1.5)))
        if alpha < 1: c.restore()
    def frame(s, c, t):
        i = 0
        for j, sh in enumerate(s.S):
            if sh.t <= t+1e-6: i = j
        sh = s.S[i]; lt = t-sh.t
        if sh.trans == 'fade' and lt < sh.fade and i:
            s.shot(c, s.S[i-1], t); s.shot(c, sh, t, clamp(lt/sh.fade))
        else: s.shot(c, sh, t)
        if s.mark: s.text(c, s.mark, s.W-34, s.H-30 if not s.vert else s.H*.79, 26*max(1, s.base*.8), 'semi', a=.32, align='r')
    def render(s, out, t0, t1, crf=20, preset='veryfast'):
        sf = skia.Surface.MakeRasterN32Premul(s.W, s.H); buf = np.zeros((s.H, s.W, 4), np.uint8)
        p = subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{s.W}x{s.H}','-r',str(s.fps),'-i','-','-vf','format=yuv420p','-c:v','libx264','-threads','1','-preset',preset,'-crf',str(crf),'-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out], stdin=subprocess.PIPE)
        for f in range(round(t0*s.fps), round(t1*s.fps)):
            with sf as c: c.resetMatrix(); c.clear(skia.ColorBLACK); s.frame(c, f/s.fps)
            sf.readPixels(skia.ImageInfo.Make(s.W, s.H, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType), buf, s.W*4); p.stdin.write(buf)
        p.stdin.close(); p.wait()
    def still(s, t, path=None, w=640):
        sf = skia.Surface.MakeRasterN32Premul(s.W, s.H)
        with sf as c: c.clear(skia.ColorBLACK); s.frame(c, t)
        a = sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]; im = Image.fromarray(np.ascontiguousarray(a))
        if w: im = im.resize((w, round(w*s.H/s.W)), Image.LANCZOS)
        if path: im.save(path, quality=92)
        return im

# ==================== готовые эффекты ====================
def snow(n=110, wind=.3, a=.85, world=False, speed=1.):
    def f(c, F, sh, lt, dur):
        W, H = F.W, F.H; T = sh.t+lt; p = skia.Paint(AntiAlias=True)
        for i in range(n):
            d = .35+.65*rnd(i, 3); r = (1.6+4.6*d*d)*H/1080; sp = (55+130*d)*speed
            y = (rnd(i, 1)*1300+T*sp) % 1150-30; x = (rnd(i, 2)*2100+T*sp*wind+22*math.sin(T*.8+i)) % 2100-60
            p.setColor(skia.Color(255,255,255,int(255*a*(.35+.6*d)))); c.drawCircle(x*W/1920, y*H/1080, r, p)
    return f
def dust(n=36, color='#ffe0a0', a=.6):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt
        for i in range(n):
            x = (rnd(i,1)*1900+18*math.sin(T*.5+i))*F.W/1920; y = (1080-(rnd(i,2)*1100+T*(9+16*rnd(i,3))) % 1100)*F.H/1080
            F.glow(c, x, y, 5+9*rnd(i,4), color, a*(.35+.65*abs(math.sin(T*.9+i*1.7))))
    return f
def tree(x0, y0, x1, y1, n=26, seed=0, r=26):
    C = ['#ff5040','#ffc030','#50ff70','#50a0ff']
    def f(c, F, sh, lt, dur):
        T = sh.t+lt
        for i in range(n):
            v = rnd(i+seed, 2); half = .5*(v+.08); x = lerp(x0,x1,.5+(rnd(i+seed,1)*2-1)*half); y = lerp(y0,y1,v)
            F.glow(c, x*WW, y*WH, r, C[(i+int(T*1.6))%4], .85*(.35+.65*abs(math.sin(T*1.7+i*2.4))))
    return f
def lamp(x, y, r=.35, color='#ff9a3c', a=.35, fl=.25):
    def f(c, F, sh, lt, dur):
        T = sh.t+lt; F.glow(c, x*WW, y*WH, r*WW*(1+.02*math.sin(T*9)), color, a*(1-fl+fl*(.5+.5*math.sin(T*7.3)*math.sin(T*3.1+1))))
    return f
def carlights(pts, r=.05):
    def f(c, F, sh, lt, dur):
        if ((sh.t+lt)*2.2) % 1 < .55:
            for x, y in pts: F.glow(c, x*WW, y*WH, r*WW, '#ff9020', 1.); F.glow(c, x*WW, y*WH, r*WW*.4, '#ffe0a0', 1.)
    return f
def darken(a, color='#000000', t0=0, d=.01):
    def f(c, F, sh, lt, dur): c.drawColor(col(color, a*ease((lt-t0)/d)))
    return f
def fadeout(d=.6, color='#000000'):
    def f(c, F, sh, lt, dur): c.drawColor(col(color, ease((lt-(dur-d))/d)))
    return f
def fadein(d=.8, color='#000000'):
    def f(c, F, sh, lt, dur): c.drawColor(col(color, 1-ease(lt/d)))
    return f
def _pos(F, x, y): return x*F.W, y*F.H
def chip(txt, sub=None, t=0., x=.045, y=.11, out=None, color='#ffffff'):
    """Время или день в левом верхнем углу"""
    def f(c, F, sh, lt, dur):
        if lt < t or (out and lt > out): return
        k = F.H/1080 if not F.vert else F.W/1080*.95; u = back((lt-t)/.3); X, Y = _pos(F, x, y if not F.vert else y+.09); s = 74*k
        c.save(); c.translate(X, Y); c.scale(u, u)
        ft = font('wide', round(s,1)); w = ft.measureText(txt); ws = font('bold', round(s*.5,1)).measureText(sub) if sub else 0; w = max(w, ws)
        c.drawRoundRect(skia.Rect.MakeXYWH(-26*k, -s*1.08, w+52*k, s*(1.42 if not sub else 2.05)), 22*k, 22*k, skia.Paint(AntiAlias=True, Color=skia.Color(10,14,28,170)))
        F.text(c, txt, 0, -s*.12, s, 'wide', color, align='l')
        if sub: F.text(c, sub, 2, s*.62, s*.5, 'bold', '#ffd27a', align='l')
        c.restore()
    return f
def day(n, frm=None, t=0., d=1.2):
    """Счётчик дней: ДЕНЬ N, можно с прокруткой от frm"""
    def f(c, F, sh, lt, dur):
        v = n if frm is None else int(round(lerp(frm, n, eout((lt-t)/d)))); chip(f'{v}', 'ДЕНЬ', t if frm is None else 0)(c, F, sh, max(lt, .31) if frm is not None else lt, dur)
    return f
def big(txt, t=0., out=None, size=150, y=.56, x=.5, color='#ffffff', f_='black', anim='pop', a=1.):
    def f(c, F, sh, lt, dur):
        if lt < t or (out and lt > out): return
        k = F.H/1080 if not F.vert else F.W/1080*.62; u = back((lt-t)/.28) if anim == 'pop' else 1; al = ease((lt-t)/.5) if anim == 'fade' else 1
        X, Y = _pos(F, x if not F.vert else .5, y); c.save(); c.translate(X, Y); c.scale(u, u); F.text(c, txt, 0, 0, size*k, f_, color, a*al, shadow=1); c.restore()
    return f
def sub(txt, t=0., out=None):
    """Реплика героя внизу кадра (только прямая речь)"""
    def f(c, F, sh, lt, dur):
        if lt < t or (out and lt > out): return
        a = ease((lt-t)/.2); k = F.H/1080 if not F.vert else F.W/1080*1.05; size = 58*k; mx = F.W*(.8 if not F.vert else .86); ft = font('bold', round(size,1)); L = ['']
        for w in txt.split():
            if ft.measureText((L[-1]+' '+w).strip()) > mx: L.append(w)
            else: L[-1] = (L[-1]+' '+w).strip()
        for i, l in enumerate(L): F.text(c, l, F.W/2, F.H*(.9 if not F.vert else .70)-(len(L)-1-i)*size*1.2, size, 'bold', '#fff3d6', a, stroke='#10131f', sw=size*.2, shadow=1)
    return f
def hand(lines, x, y, size, rot, color='#2b3a6b', t=0., d=1.2, blot=None):
    """Рукописный текст на бумаге (в мире), пишется слева направо"""
    def f(c, F, sh, lt, dur):
        u = (lt-t)/d
        if u <= 0: return
        c.save(); c.translate(x*WW, y*WH); c.rotate(rot); ft = font('hand', size); n = len(lines); a = 1.
        for i, l in enumerate(lines):
            w = ft.measureText(l); q = clamp(u*n-i); Y = (i-(n-1)/2)*size*.95+size*.3; c.save(); c.clipRect(skia.Rect.MakeXYWH(-w/2-10, Y-size, (w+20)*q, size*1.5))
            P = skia.Paint(AntiAlias=True, Color=col(color, a), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=size*.02)
            if blot: P.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blot))
            c.drawString(l, -w/2, Y, ft, P); c.restore()
        c.restore()
    return f
def hands(x, y, R, h, m, shake=0., speed=0.):
    """Стрелки часов: h,m; speed = минут в секунду"""
    def f(c, F, sh, lt, dur):
        M = h*60+m+lt*speed; X, Y = x*WW, y*WH; T = sh.t+lt
        if shake: X += math.sin(T*70)*shake
        for ang, L, w in ((M/720*360, .5, .075), (M/60*360, .78, .05)):
            c.save(); c.translate(X, Y); c.rotate(ang); c.drawLine(0, R*.1, 0, -R*L, skia.Paint(AntiAlias=True, Color=col('#1a2238'), StrokeWidth=R*w, StrokeCap=skia.Paint.kRound_Cap)); c.restore()
        c.save(); c.translate(X, Y); c.rotate((T % 60)*6 if not speed else T*400); c.drawLine(0, R*.15, 0, -R*.85, skia.Paint(AntiAlias=True, Color=col('#e04030'), StrokeWidth=R*.018)); c.restore(); c.drawCircle(X, Y, R*.055, skia.Paint(AntiAlias=True, Color=col('#1a2238')))
    return f
def confetti(n=90, t=0.):
    C = ['#ffcf3a','#ff5a5a','#5ad1ff','#7cff8a','#ff8af0']
    def f(c, F, sh, lt, dur):
        q = lt-t
        if q < 0: return
        for i in range(n):
            x = (.5+(rnd(i,1)-.5)*1.3)*F.W+60*math.sin(q*2+i); y = (-.2-rnd(i,2)*.9+q*(.35+.3*rnd(i,3)))*F.H
            if -20 < y < F.H+20:
                c.save(); c.translate(x, y); c.rotate(q*200*(rnd(i,4)-.5)*3+i*40); c.scale(1, abs(math.cos(q*5+i))+.1); c.drawRect(skia.Rect.MakeXYWH(-9,-6,18,12), skia.Paint(AntiAlias=True, Color=col(C[i%5]))); c.restore()
    return f

def render_parallel(script, dur, out, n=2, seg=30.):
    """Рендер кусками в n процессов: script.py --seg a b file"""
    parts = []; a = 0.
    while a < dur-1e-3: b = min(dur, a+seg); parts.append((a, b, f'{out}.{len(parts):03d}.mp4')); a = b
    run = []; q = list(parts)
    while q or run:
        while q and len(run) < n: p = q.pop(0); run.append(subprocess.Popen([sys.executable, script, '--seg', str(p[0]), str(p[1]), p[2]]))
        r = run.pop(0); assert r.wait() == 0
    open(out+'.txt', 'w').write(''.join(f"file '{os.path.abspath(p[2])}'\n" for p in parts))
    subprocess.check_call(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',out+'.txt','-c','copy',out]); [os.remove(p[2]) for p in parts]
