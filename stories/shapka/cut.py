"""raw/*.png -> cut/*.webp, bg/*.jpg. Запускать из stories/shapka."""
import numpy as np, cv2
from PIL import Image
def cells(n, c, r, names):
    im = np.array(Image.open(f'raw/{n}.png').convert('RGBA')); print(n, im.shape, 'alpha0', (im[..., 3] == 0).mean().round(2)); 
    if (im[..., 3] == 0).mean() < .1:
        f = im[..., :3].astype(int); g = f[..., 1]-np.maximum(f[..., 0], f[..., 2]); im[..., 3] = np.clip(255-(g-40)*4, 0, 255); im[..., 1] = np.minimum(f[..., 1], np.maximum(f[..., 0], f[..., 2])+20)
    im[im[..., 3] < 40] = 0
    H, W = im.shape[:2]; a = (im[..., 3] > 60).astype(np.uint8); N, L, st, ce = cv2.connectedComponentsWithStats(cv2.dilate(a, np.ones((5, 5)))); g = {}
    for i in range(1, N):
        if st[i][4] > 150: g.setdefault((min(r-1, int(ce[i][1]/H*r)), min(c-1, int(ce[i][0]/W*c))), []).append(i)
    for (y, x), ids in sorted(g.items()):
        nm = names[y*c+x]; m = np.isin(L, ids); ys, xs = np.where(m&(a > 0)); o = im.copy(); o[~m] = 0; o = o[ys.min():ys.max()+1, xs.min():xs.max()+1]
        Image.fromarray(o).save(f'cut/{nm}.webp', quality=95); print(' ', nm, o.shape[1], o.shape[0], len(ids))
for k in range(1, 5): cells(f'p{k}', 5, 2, [f'p{k}_{j}' for j in range(10)])
cells('hero', 4, 1, ['h_eat', 'h_shock', 'h_hat', 'h_shrug'])
for n in ('yard', 'knit'): Image.open(f'raw/{n}.png').convert('RGB').save(f'bg/{n}.jpg', quality=94)
# меховые шапки цвета волос перекрашены, чтобы никто не спорил, что это волосы
def recol(n, y1, mul, off, x=(0, 1), T=12):
    a = np.array(Image.open(f'cut/{n}.webp').convert('RGBA')).astype(float); r = a[:y1]; f = r[..., :3]; L = f.mean(-1); sp = f.max(-1)-f.min(-1)
    m = np.clip((130-f[..., 0])/25, 0, 1)*(r[..., 3] > 0); X = np.arange(r.shape[1])/r.shape[1]; m *= ((X >= x[0])&(X <= x[1]))[None]
    fade = np.clip((y1-np.arange(y1))/3, 0, 1)[:, None]; m = (m*fade)[..., None]; t = np.clip(L[..., None]*np.array(mul)+np.array(off)*np.clip((L[..., None]-T)/22, 0, 1), 0, 255); r[..., :3] = f*(1-m)+t*m; a[:y1] = r
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(f'cut/{n}.webp', quality=95)
if __name__ == '__main__':
    recol('p2_4', 52, (1.5,1.7,2.1), (70,85,110)); recol('p4_9', 46, (1.3,1.3,1.3), (150,142,128)); recol('p2_8', 50, (1.6,1.6,1.7), (88,92,102), (0,.55), -14)
    a = np.array(Image.open('cut/p1_1.webp').convert('RGBA')); M = np.zeros(a.shape[:2], np.uint8); M[15:28, 172:184] = 255
    a[..., :3] = cv2.inpaint(a[..., :3].copy(), M, 4, cv2.INPAINT_TELEA); Image.fromarray(a).save('cut/p1_1.webp', quality=95)
