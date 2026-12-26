"""Нарезка: фон без лишнего верха, плитка ровно 4x4, отломанный угол (правая нижняя долька), девочка, руки, ложка. Звуки кодом: ноты счёта, хруст."""
import numpy as np, cv2, subprocess
from PIL import Image
t = Image.open('raw/table.png').convert('RGB'); t.crop((31, 110, 833, 1536)).resize((1080, 1920), Image.LANCZOS).save('bg/table.jpg', quality=93)
Image.open('../drob/bg/kitchen.jpg').save('bg/kitchen.jpg', quality=93)
# плитка
P = 256; N = 4*P; b = np.array(Image.open('raw/bar.png').convert('RGB').crop((57, 58, 968, 957)).resize((N, N), Image.LANCZOS)).astype(np.int32)
g = (b[..., 1] > b[..., 0]+25)&(b[..., 1] > b[..., 2]+25); al = cv2.GaussianBlur(cv2.erode((~g).astype(np.uint8)*255, np.ones((5, 5))), (0, 0), 1.1); b[..., 1] = np.minimum(b[..., 1], b[..., 0])
bar = np.dstack([b.astype(np.uint8), al]); Image.fromarray(bar).save('cut/bar.webp', quality=95)
R = np.random.default_rng(7); n = np.arange(P+1); jag = lambda s: np.interp(n, np.arange(0, P+17, 16), 9+R.uniform(-7, 9, len(np.arange(0, P+17, 16))))
jx, jy = jag(0), jag(1); yy, xx = np.mgrid[0:N, 0:N]; X0 = Y0 = 3*P
ex = X0+jx[np.clip(yy-Y0, 0, P)]; ey = Y0+jy[np.clip(xx-X0, 0, P)]; gone = (xx > ex)&(yy > ey)
o = bar.copy(); rim = (~gone)&(((xx > X0-7)&(yy > ey-8*0)&(yy > Y0-7))|((yy > Y0-7)&(xx > X0-7))); o[rim, :3] = (176, 112, 66)
d = cv2.distanceTransform((~gone).astype(np.uint8), cv2.DIST_L2, 5); o[(~gone)&(d < 4)] = (70, 32, 14, 255); o[gone] = 0; Image.fromarray(o).save('cut/bar_bit.webp', quality=95)
p = bar.copy(); p[~gone] = 0; Image.fromarray(p[Y0:, X0:]).save('cut/piece.webp', quality=95)
def cells(n, c, r, names):
    im = np.array(Image.open(f'raw/{n}.png').convert('RGBA')); im[im[..., 3] < 90] = 0; H, W = im.shape[:2]; a = (im[..., 3] > 60).astype(np.uint8); M, L, st, ce = cv2.connectedComponentsWithStats(cv2.dilate(a, np.ones((9, 9))))
    for i in range(1, M):
        if st[i][4] < 3000: continue
        nm = names[min(r-1, int(ce[i][1]/H*r))*c+min(c-1, int(ce[i][0]/W*c))]; m = (L == i)&(a > 0); ys, xs = np.where(m); q = im.copy(); q[~m] = 0; q = q[ys.min():ys.max()+1, xs.min():xs.max()+1]; Image.fromarray(q).save(f'cut/{nm}.webp', quality=95); print(nm, q.shape)
cells('girl', 2, 2, ['d_sly', 'd_angel', 'd_chew', 'd_grin']); cells('hands', 3, 1, ['h_open', 'h_grab', 'spoon'])
for k in ('g_shout', 'g_smug', 'g_wait', 'g_point'): Image.open(f'../drob/cut/{k}.webp').save(f'cut/{k}.webp', quality=95)
# звуки
SR = 48000
def save(n, x): x = x/np.abs(x).max()*.9; subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','192k',f'snd/{n}.mp3'], input=np.concatenate([x, np.zeros(2400)]).astype(np.float32).tobytes(), check=True)
t = np.arange(int(.55*SR))/SR; SC = [0, 2, 4, 7, 9]
for i in range(30): f = 392*2**((SC[i%5]+12*(i//5)-(0 if i < 15 else 12))/12); f = f if f < 3000 else f/2; save(f'k{i+1}', sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k, a, q in ((1, 1, 9), (3.93, .32, 22), (9.2, .08, 40))))
def crunch(T, hits, seed):
    r = np.random.default_rng(seed); x = np.zeros(int(T*SR))
    for h, v in hits:
        L = int(.05*SR); q = np.arange(L)/SR; y = r.normal(size=L); y = y-np.convolve(y, np.ones(14)/14, 'same'); y = y*np.exp(-q*110)+.9*np.sin(2*np.pi*240*q)*np.exp(-q*70); i = int(h*SR); L = min(L, len(x)-i); x[i:i+L] += v*y[:L]
    return x
save('snap', crunch(.3, [(0, 1.), (.012, .8), (.03, .45), (.055, .25), (.085, .18)], 1)); save('chew', crunch(.3, [(0, .5), (.02, .6), (.05, .5), (.09, .3), (.12, .2)], 2))
for k, f in {'n': 'n', 'g': 'g'}.items(): open(f'vo/{k}.mp3', 'wb').write(open(f'../drob/vo/{f}.mp3', 'rb').read())
