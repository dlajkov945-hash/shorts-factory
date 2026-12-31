"""Нарезка: стол теплее, дед 4 позы, рука деда. Бабушка и кухня из stories/drob, ложка и ноты из stories/shoko."""
import numpy as np, cv2, os, shutil
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
t = np.array(Image.open('raw/table.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)).astype(np.float32); yy, xx = np.mgrid[0:1920, 0:1080]
g = np.exp(-(((xx-540)/560)**2+((yy-1050)/760)**2))[..., None]; t = t*(1.10+.28*g)+np.array([10, 8, 8])*g; Image.fromarray(t.clip(0, 255).astype(np.uint8)).save('bg/table.jpg', quality=93)
shutil.copy('../drob/bg/kitchen.jpg', 'bg/kitchen.jpg')
def key(a):
    a = a.astype(np.int32); r, gg, b = a[..., 0], a[..., 1], a[..., 2]; k = np.clip((gg-np.maximum(r, b)-14)/70., 0, 1); al = ((1-k)*255); a[..., 1] = np.minimum(gg, np.maximum(r, b)+6); return np.dstack([a[..., :3], al]).clip(0, 255).astype(np.uint8)
def cells(im, c, r, names):
    im = im.copy(); im[im[..., 3] < 90] = 0; H, W = im.shape[:2]; a = (im[..., 3] > 60).astype(np.uint8); M, L, st, ce = cv2.connectedComponentsWithStats(cv2.dilate(a, np.ones((5, 5))))
    for i in range(1, M):
        if st[i][4] < 6000: continue
        nm = names[min(r-1, int(ce[i][1]/H*r))*c+min(c-1, int(ce[i][0]/W*c))]; m = (L == i)&(a > 0); ys, xs = np.where(m); q = im.copy(); q[~m] = 0; q = q[ys.min():ys.max()+1, xs.min():xs.max()+1]; Image.fromarray(q).save(f'cut/{nm}.webp', quality=95); print(nm, q.shape)
R = lambda n: np.array(Image.open(f'raw/{n}.png').convert('RGBA'))
cells(R('ded'), 2, 2, ['p_chew', 'p_inno', 'p_sly', 'p_laugh']); cells(key(R('hands')[..., :3]), 2, 1, ['h_open', 'h_grab'])
for n in ('g_shout', 'g_point', 'g_smug', 'g_side', 'g_wait'): shutil.copy(f'../drob/cut/{n}.webp', f'cut/{n}.webp')
shutil.copy('../shoko/cut/spoon.webp', 'cut/spoon.webp')
