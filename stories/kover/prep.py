"""Нарезка: пол светлее, комната, две плитки узора ковра, 9 котов клубком, злой рыжий, тёмный кот (идёт, сидит), бабушка с ковром 4 позы. Звук шипения hiss кодом."""
import numpy as np, cv2, os, subprocess
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
t = np.array(Image.open('raw/floor.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)).astype(np.float32); yy, xx = np.mgrid[0:1920, 0:1080]
g = np.exp(-(((xx-540)/700)**2+((yy-930)/1000)**2))[..., None]; t = t*(1.25+.45*g)+np.array([14, 12, 8])*g; Image.fromarray(t.clip(0, 255).astype(np.uint8)).save('bg/floor.jpg', quality=93)
Image.fromarray((np.array(Image.open('raw/room.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)).astype(np.float32)*1.15).clip(0, 255).astype(np.uint8)).save('bg/room.jpg', quality=93)
a = np.array(Image.open('raw/tiles.png').convert('RGB')).astype(int); k = ~((a[..., 1] > 150)&(a[..., 0] < 110)&(a[..., 2] < 110))
for n, (x0, x1) in zip('ab', ((0, 768), (768, 1536))):
    m = k[:, x0:x1]; ys = np.where(m.mean(1) > .5)[0]; xs = np.where(m.mean(0) > .5)[0]; q = a[ys[0]+9:ys[-1]-8, x0+xs[0]+9:x0+xs[-1]-8].astype(np.uint8); q = np.array(Image.fromarray(q).resize((256, 256), Image.LANCZOS)).astype(np.float32); B = np.array([[176, 52, 58], [70, 138, 146]][n == 'b'], np.float32); l = (q.mean(-1, keepdims=True)-q.mean())/90; q = B*(1+.16*np.clip(l, -1, 1.6))+np.array([20, 16, 6])*np.clip(l, 0, 1.6)*.9; Image.fromarray(q.clip(0, 255).astype(np.uint8)).save(f'cut/t_{n}.webp', quality=95); print(n, q.shape)
def cells(f, c, r, names):
    im = np.array(Image.open(f'raw/{f}.png').convert('RGBA')); im[im[..., 3] < 90] = 0; H, W = im.shape[:2]; a = (im[..., 3] > 60).astype(np.uint8); M, L, st, ce = cv2.connectedComponentsWithStats(cv2.dilate(a, np.ones((5, 5))))
    for i in range(1, M):
        if st[i][4] < 6000: continue
        nm = names[min(r-1, int(ce[i][1]/H*r))*c+min(c-1, int(ce[i][0]/W*c))]; m = (L == i)&(a > 0); ys, xs = np.where(m); q = im.copy(); q[~m] = 0; q = q[ys.min():ys.max()+1, xs.min():xs.max()+1]; Image.fromarray(q).save(f'cut/{nm}.webp', quality=95); print(nm, q.shape)
cells('cats', 4, 2, [f'c{i}' for i in range(8)]); cells('cat2', 2, 2, ['hiss', 'walk', 'sit', 'c8']); cells('granny', 2, 2, ['g_carry', 'g_wink', 'g_shock', 'g_point'])
for n in ('d_count', 'd_strict', 'd_laugh', 'd_shock'): Image.open(f'../pirog/cut/{n}.webp').save(f'cut/{n}.webp', quality=95)
SR = 48000; rng = np.random.default_rng(4); n = int(.55*SR); w = rng.normal(0, 1, n); w = np.diff(w, prepend=0); u = np.arange(n)/SR; e = np.minimum(1, u/.03)*np.exp(-u*5)*(1+.3*np.sin(u*190)); y = w*e; y = y/np.abs(y).max()*.9
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'highpass=f=1500,lowpass=f=9000', 'snd/hiss.mp3'], input=y.astype(np.float32).tobytes(), check=True)
