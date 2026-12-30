"""Нарезка: стол светлее и теплее, пирог ровным квадратом, бабушка и внучка по 4 позы, рука бабушки. Ноты и хруст берутся из stories/shoko/snd."""
import numpy as np, cv2, os
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
t = np.array(Image.open('raw/table.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)).astype(np.float32); yy, xx = np.mgrid[0:1920, 0:1080]
g = np.exp(-(((xx-540)/620)**2+((yy-930)/900)**2))[..., None]; t = t*(1.16+.62*g)+np.array([26, 20, 4])*g; Image.fromarray(t.clip(0, 255).astype(np.uint8)).save('bg/table.jpg', quality=93)
Image.open('../drob/bg/kitchen.jpg').save('bg/kitchen.jpg', quality=93)
def key(a):                                                              # зелёный фон в прозрачность
    a = a.astype(np.int32); r, gg, b = a[..., 0], a[..., 1], a[..., 2]; k = np.clip((gg-np.maximum(r, b)-14)/70., 0, 1); al = ((1-k)*255); a[..., 1] = np.minimum(gg, np.maximum(r, b)+6); return np.dstack([a[..., :3], al]).clip(0, 255).astype(np.uint8)
p = key(np.array(Image.open('raw/pie.png').convert('RGB'))); Image.fromarray(p[57:968, 59:967]).resize((1000, 1000), Image.LANCZOS).save('cut/pie.webp', quality=95)
def cells(im, c, r, names):
    im = im.copy(); im[im[..., 3] < 90] = 0; H, W = im.shape[:2]; a = (im[..., 3] > 60).astype(np.uint8); M, L, st, ce = cv2.connectedComponentsWithStats(cv2.dilate(a, np.ones((5, 5))))
    for i in range(1, M):
        if st[i][4] < 6000: continue
        nm = names[min(r-1, int(ce[i][1]/H*r))*c+min(c-1, int(ce[i][0]/W*c))]; m = (L == i)&(a > 0); ys, xs = np.where(m); q = im.copy(); q[~m] = 0; q = q[ys.min():ys.max()+1, xs.min():xs.max()+1]; Image.fromarray(q).save(f'cut/{nm}.webp', quality=95); print(nm, q.shape)
R = lambda n: np.array(Image.open(f'raw/{n}.png').convert('RGBA'))
cells(R('granny'), 2, 2, ['b_chew', 'b_inno', 'b_sly', 'b_yum']); cells(R('girl'), 2, 2, ['d_shock', 'd_strict', 'd_count', 'd_laugh']); cells(key(R('hands')[..., :3]), 2, 1, ['h_open', 'h_grab'])
Image.open('../shoko/cut/spoon.webp').save('cut/spoon.webp', quality=95)
